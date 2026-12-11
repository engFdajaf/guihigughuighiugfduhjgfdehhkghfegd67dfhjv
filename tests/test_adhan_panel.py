# -*- coding: utf-8 -*-
"""قسم الاذان في المصنع: زر القسم + حفظ الملصقات/الصوت (بدون اتصال بتيليجرام)."""
import asyncio
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

try:
    import pyrogram  # noqa: F401
except ImportError:         # بيئة اختبار من غير pyrogram: ستَب بسيط يكفي لتحميل ملفات المصنع
    pg = types.ModuleType("pyrogram")

    class _Client:
        def __init__(self, *a, **k):
            pass

        async def send_message(self, *a, **k):
            pass

    class _Markup:
        def __init__(self, keyboard, **k):
            self.keyboard = keyboard

    class _Btn:
        def __init__(self, *a, **k):
            self.text = a[0] if a else ""

    pg.Client, pg.filters = _Client, types.SimpleNamespace()
    pt = types.ModuleType("pyrogram.types")
    pt.ReplyKeyboardMarkup = pt.InlineKeyboardMarkup = _Markup
    pt.InlineKeyboardButton = _Btn
    sys.modules.update({"pyrogram": pg, "pyrogram.types": pt})

_TMP = tempfile.mkdtemp(prefix="jk_adhan_")
from factory import config  # noqa: E402
config.DB_PATH = os.path.join(_TMP, "factory.db")
config.FACTORY_ASSETS_DIR = os.path.join(_TMP, "factory_assets")
os.makedirs(config.FACTORY_ASSETS_DIR, exist_ok=True)
from factory import db, mirror  # noqa: E402
mirror.restore_if_fresh = lambda: None      # الاختبار ما يلمسش Postgres الحقيقي ابدا
db.init()
from factory import app as appmod  # noqa: E402
# نحمّل ملف القسم لوحده: __init__ بتاع handlers بيستورد كل الاقسام وبيشغل النسخة السحابية (Postgres)
_pkg = types.ModuleType("factory.handlers")
_pkg.__path__ = [os.path.join(ROOT, "factory", "handlers")]
sys.modules["factory.handlers"] = _pkg
from factory.handlers import adhan_panel as ap  # noqa: E402


class Msg:
    def __init__(self, text="", sticker=None, audio=None, uid=None):
        self.text = text
        self.sticker, self.audio, self.voice, self.document = sticker, audio, None, None
        self.from_user = NS(id=uid or config.PROGRAMMER_ID)
        self.chat = NS(id=1)
        self.out = []

    async def reply(self, text, **kw):
        self.out.append(text)


class Client:
    def __init__(self):
        self.sent = []

    def download_media(self, m, file_name):
        Path(file_name).write_bytes(b"data")
        return file_name

    async def send_sticker(self, chat, path):
        self.sent.append(path)


def run(coro):
    return asyncio.new_event_loop().run_until_complete(coro)


class AdhanPanelTest(unittest.TestCase):
    def test_imported_before_other_sections(self):
        src = Path(ROOT, "factory", "handlers", "__init__.py").read_text(encoding="utf-8")
        self.assertLess(src.index("adhan_panel"), src.index("start, make_bot"))

    def test_button_added_for_programmer_only(self):
        rows = [[b if isinstance(b, str) else b.text for b in row] for row in appmod.admin_panel(programmer=True).keyboard]
        self.assertIn([ap.SEC_ADHAN], rows)
        rows = [[b if isinstance(b, str) else b.text for b in row] for row in appmod.admin_panel(programmer=False).keyboard]
        self.assertNotIn([ap.SEC_ADHAN], rows)

    def test_patch_is_idempotent(self):
        before = appmod.admin_panel
        ap._install_button()
        self.assertIs(appmod.admin_panel, before)

    def test_routes_registered(self):
        for label in ["قسم الاذان", "ملصق اذان الفجر", "ملصق اذان الظهر", "ملصق اذان العصر", "ملصق اذان المغرب",
                      "ملصق اذان العشاء", "وضع صوت الاذان", "وضع صوت اذان الفجر", "عرض اعدادات الاذان"]:
            self.assertIn(label, appmod.ROUTES, label)
            self.assertTrue(appmod.ROUTES[label][1], "admin only")
        self.assertIn("adhan_sticker", appmod.STATE_HANDLERS)
        self.assertIn("adhan_audio", appmod.STATE_HANDLERS)

    def test_sticker_save_replace_and_clear(self):
        c = Client()
        for ext_flags, ext in (({}, ".webp"), ({"is_animated": True}, ".tgs"), ({"is_video": True}, ".webm")):
            m = Msg(sticker=NS(**{"is_video": False, "is_animated": False, **ext_flags}))
            run(ap.save_sticker(c, m, {"key": "dhuhr"}))
            rel = db.get("adhan_sticker_dhuhr")
            self.assertFalse(os.path.isabs(rel))
            self.assertTrue(rel.endswith(ext), rel)
            self.assertTrue(os.path.isfile(os.path.join(config.FACTORY_ASSETS_DIR, rel)))
        # القديم اتمسح: ملف واحد بس فاضل
        mine = lambda: [f for f in os.listdir(os.path.join(config.FACTORY_ASSETS_DIR, "adhan")) if f.startswith("sticker_dhuhr")]
        self.assertEqual(len(mine()), 1)
        m = Msg("مسح")
        run(ap.save_sticker(c, m, {"key": "dhuhr"}))
        self.assertEqual(db.get("adhan_sticker_dhuhr"), "")
        self.assertEqual(mine(), [])

    def test_sticker_rejects_non_sticker_and_non_programmer(self):
        c = Client()
        m = Msg("hello")
        run(ap.save_sticker(c, m, {"key": "asr"}))
        self.assertIn("ملصق", m.out[0])
        self.assertFalse(db.get("adhan_sticker_asr"))
        m = Msg(sticker=NS(is_video=False, is_animated=False), uid=12345)
        run(ap.save_sticker(c, m, {"key": "asr"}))
        self.assertFalse(db.get("adhan_sticker_asr"))

    def test_audio_save(self):
        c = Client()
        m = Msg(audio=NS(file_name="azan.m4a"))
        run(ap.save_audio(c, m, {"kind": "fajr"}))
        rel = db.get("adhan_audio_fajr_path")
        self.assertTrue(rel.endswith(".m4a"))
        self.assertTrue(ap._has("adhan_audio_fajr_path"))
        m = Msg("مش صوت")
        run(ap.save_audio(c, m, {"kind": "adhan"}))
        self.assertFalse(db.get("adhan_audio_path"))

    def test_path_traversal_blocked(self):
        self.assertIsNone(ap._abs("../../etc/passwd"))
        self.assertIsNone(ap._abs("/etc/passwd"))

    def test_settings_view_and_preview(self):
        c = Client()
        run(ap.save_sticker(c, Msg(sticker=NS(is_video=False, is_animated=False)), {"key": "isha"}))
        m = Msg()
        run(ap.show_settings(c, m))
        text = m.out[0]
        self.assertIn("العشاء: ✅ محدد", text)
        self.assertIn("الفجر: ❌ غير محدد", text)
        self.assertEqual(len(c.sent), 1)


if __name__ == "__main__":
    unittest.main()
