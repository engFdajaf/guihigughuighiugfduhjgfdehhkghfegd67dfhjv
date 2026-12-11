# -*- coding: utf-8 -*-
import datetime as dt
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bot import adhan_times as T  # noqa: E402


class FakeR:
    def __init__(self):
        self.kv, self.sets = {}, {}

    def get(self, k):
        return self.kv.get(k)

    def set(self, k, v, ex=None, nx=False, **kw):
        if nx and k in self.kv:
            return False
        self.kv[k] = v
        return True

    def sadd(self, k, *v):
        self.sets.setdefault(k, set()).update(str(x) for x in v)

    def srem(self, k, *v):
        self.sets.setdefault(k, set()).difference_update(str(x) for x in v)

    def sismember(self, k, v):
        return str(v) in self.sets.get(k, set())

    def smembers(self, k):
        return set(self.sets.get(k, set()))


class Msg:
    def __init__(self, text, uid=1, cid=-100):
        self.text, self.chat, self.from_user, self.sender_chat = text, NS(id=cid), NS(id=uid) if uid else None, None
        self.out = []

    def reply(self, text, **kw):
        self.out.append(text)


class FakeApp:
    is_connected = True

    def __init__(self):
        self.calls = []

    def on_message(self, *a, **k):
        return lambda f: f

    def send_sticker(self, cid, path):
        self.calls.append(("sticker", cid, path))

    def send_message(self, cid, text):
        self.calls.append(("message", cid, text))

    def get_chat(self, cid):
        return NS(username=None)


def load_part(tmp):
    ns = {"hmshelp": "1", "r": FakeR(), "app": FakeApp(), "filters": NS(group=1, text=2, channel=4),
          "RUNTIME_CONFIG": {}, "get_bot_name": lambda: "جوكر", "admin_pls": lambda uid, cid: uid == 1,
          "jk_assist_ready": lambda: True, "JK_NOW": {}, "JK_Q": {}, "JK_LAST_ERR": {"call": ""},
          "jk_run": lambda coro, t=0: None, "_ensure_in_chat": lambda cid, un: None,
          "JK_I18N": {"ar": {"cmds": "x\n» بنج - سرعة\n"}}}

    class NeedAdmin(Exception):
        pass
    ns["JKNeedAdmin"] = NeedAdmin
    ns["jk_play_safe"] = lambda cid, item, un: ns["JK_NOW"].__setitem__(cid, item)
    src = (ROOT / "bot" / "parts" / "42_adhan.py").read_text(encoding="utf-8")
    cwd = os.getcwd()
    os.chdir(tmp)
    exec(compile(src, "42_adhan.py", "exec"), ns)
    os.chdir(cwd)
    return ns


class TimesTest(unittest.TestCase):
    def test_message_text_is_exact(self):
        self.assertEqual(T.adhan_text("dhuhr"), "حان الان موعد اذان الظهر بتوقيت القاهرة ♥🌿")
        self.assertEqual(T.adhan_text("fajr"), "حان الان موعد اذان الفجر بتوقيت القاهرة ♥🌿")
        self.assertEqual(T.adhan_text("isha"), "حان الان موعد اذان العشاء بتوقيت القاهرة ♥🌿")

    def test_known_cairo_dhuhr_and_dst(self):
        # مرجع منشور: الظهر 12:39 (توقيت صيفي) يوم 23-10-2026 و 11:39 يوم 31-10-2026 بعد انتهاء الصيفي
        a = T.compute(dt.date(2026, 10, 23))["dhuhr"]
        b = T.compute(dt.date(2026, 10, 31))["dhuhr"]
        self.assertLessEqual(abs(a.hour * 60 + a.minute - (12 * 60 + 39)), 1)
        self.assertLessEqual(abs(b.hour * 60 + b.minute - (11 * 60 + 39)), 1)
        self.assertEqual(a.utcoffset(), dt.timedelta(hours=3))
        self.assertEqual(b.utcoffset(), dt.timedelta(hours=2))

    def test_order_all_year(self):
        d = dt.date(2026, 1, 1)
        while d.year == 2026:
            t = T.compute(d)
            vals = [t[k] for k in T.KEYS]
            self.assertEqual(vals, sorted(vals), d)
            d += dt.timedelta(days=9)

    def test_fallback_without_network(self):
        T._CACHE.clear()
        T._FAIL["until"] = 0
        orig = T.fetch_aladhan
        T.fetch_aladhan = lambda *a, **k: (_ for _ in ()).throw(OSError("offline"))
        try:
            got = T.get_times(dt.date(2026, 10, 23))
        finally:
            T.fetch_aladhan = orig
        self.assertEqual(got, T.compute(dt.date(2026, 10, 23)))

    def test_insane_remote_is_ignored(self):
        T._CACHE.clear()
        T._FAIL["until"] = 0
        local = T.compute(dt.date(2026, 10, 23))
        bad = {k: v + dt.timedelta(hours=1) for k, v in local.items()}
        orig = T.fetch_aladhan
        T.fetch_aladhan = lambda *a, **k: bad
        try:
            got = T.get_times(dt.date(2026, 10, 23))
        finally:
            T.fetch_aladhan = orig
            T._CACHE.clear()
            T._FAIL["until"] = 0
        self.assertEqual(got, local)

    def test_good_remote_is_used(self):
        T._CACHE.clear()
        T._FAIL["until"] = 0
        local = T.compute(dt.date(2026, 10, 23))
        good = {k: v + dt.timedelta(minutes=2) for k, v in local.items()}
        orig = T.fetch_aladhan
        T.fetch_aladhan = lambda *a, **k: good
        try:
            got = T.get_times(dt.date(2026, 10, 23))
        finally:
            T.fetch_aladhan = orig
            T._CACHE.clear()
        self.assertEqual(got, good)

    def test_table_text(self):
        T._FAIL["until"] = 1e18
        text = T.table_text(dt.date(2026, 10, 23))
        T._FAIL["until"] = 0
        self.assertIn("الجمعة 23 اكتوبر 2026", text)
        self.assertIn("الظهر: 12:39 م", text)


class PartTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.ns = load_part(self.tmp)
        T._FAIL["until"] = 1e18      # من غير نت
        T._CACHE.clear()

    def tearDown(self):
        T._FAIL["until"] = 0
        T._CACHE.clear()

    def test_commands_recognised(self):
        act = self.ns["jk42_action"]
        self.assertEqual(act("تفعيل الاذان"), "on_all")
        self.assertEqual(act("تفعيل الأذان"), "on_all")
        self.assertEqual(act("جوكر تفعيل الاذان"), "on_all")
        self.assertEqual(act("تفعيل الاذان في الكول"), "on_call")
        self.assertEqual(act("تعطيل الاذان في الكول"), "off_call")
        self.assertEqual(act("تعطيل الاذان"), "off_all")
        self.assertEqual(act("مواقيت الصلاة"), "times")
        self.assertEqual(act("تجربة الاذان"), "test")
        self.assertIsNone(act("شغل اذان"))
        self.assertIsNone(act("تفعيل الالعاب"))

    def test_enable_flow_and_messages(self):
        h = self.ns["jk42_handle"]
        m = Msg("تفعيل الاذان")
        h(m, "on_all")
        self.assertIn("تم تفعيل الاذان في هذه المحادثة بنجاح", m.out[0])
        m = Msg("تفعيل الاذان")
        h(m, "on_all")
        self.assertEqual(m.out[0], "تم تفعيل الاذان في هذه المحادثة بنجاح 🌿❤️")
        m = Msg("تعطيل الاذان")
        h(m, "off_all")
        self.assertIn("تم تعطيل", m.out[0])
        self.assertFalse(self.ns["r"].sismember(self.ns["JK42_CALL_SET"], -100))

    def test_non_admin_blocked_but_times_open(self):
        m = Msg("تفعيل الاذان", uid=5)
        self.ns["jk42_handle"](m, "on_all")
        self.assertEqual(m.out[0], "يجب انت تكون ادمن للقيام بذلك")
        self.assertFalse(self.ns["r"].sismember(self.ns["JK42_TEXT_SET"], -100))
        m = Msg("مواقيت الصلاة", uid=5)
        self.ns["jk42_handle"](m, "times")
        self.assertIn("مواقيت الصلاة بتوقيت القاهرة", m.out[0])

    def test_channel_commands_no_admin_check(self):
        m = Msg("تفعيل الاذان", uid=0, cid=-1001)
        m.chat.type = "ChatType.CHANNEL"
        self.assertTrue(self.ns["jk42_handle"](m, "on_all"))
        self.assertIn("تم تفعيل الاذان", m.out[0])
        self.assertTrue(self.ns["r"].sismember(self.ns["JK42_CALL_SET"], -1001))

    def test_linked_group_copy_of_channel_post_ignored(self):
        m = Msg("تفعيل الاذان", uid=777000, cid=-200)
        m.chat.type = "ChatType.SUPERGROUP"
        m.sender_chat = NS(id=-1001, type="ChatType.CHANNEL")
        self.assertFalse(self.ns["jk42_handle"](m, "on_all"))
        self.assertEqual(m.out, [])

    def test_sticker_then_message_order(self):
        sticker = os.path.join(self.tmp, "s.webp")
        Path(sticker).write_bytes(b"x")
        self.ns["jk42_file_setting"] = lambda k: sticker if k == "adhan_sticker_dhuhr" else ""
        self.ns["jk42_send_alert"](-100, "dhuhr")
        calls = self.ns["app"].calls
        self.assertEqual(calls[0], ("sticker", -100, sticker))
        self.assertEqual(calls[1], ("message", -100, "حان الان موعد اذان الظهر بتوقيت القاهرة ♥🌿"))
        self.ns["app"].calls.clear()
        self.ns["jk42_send_alert"](-100, "asr")        # مفيش ملصق للعصر: الرسالة بس
        self.assertEqual([c[0] for c in self.ns["app"].calls], ["message"])

    def test_call_adhan_plays_and_resumes_music(self):
        audio = os.path.join(self.tmp, "a.mp3")
        Path(audio).write_bytes(b"x")
        self.ns["jk42_audio"] = lambda key: audio
        music = {"title": "song", "stream": "u", "query": "q", "local": False}
        self.ns["JK_NOW"][-100] = music
        self.ns["JK_Q"][-100] = [{"title": "next"}]
        self.assertEqual(self.ns["jk42_call_adhan"](-100, "fajr"), "ok")
        self.assertTrue(self.ns["JK_NOW"][-100]["adhan"])
        self.assertEqual(self.ns["JK_NOW"][-100]["stream"], audio)
        self.assertEqual([x["title"] for x in self.ns["JK_Q"][-100]], ["song", "next"])
        self.assertEqual(self.ns["jk42_call_adhan"](-100, "fajr"), "already")

    def test_call_adhan_failures(self):
        self.ns["jk_assist_ready"] = lambda: False
        self.assertEqual(self.ns["jk42_call_adhan"](-100, "fajr"), "no-assist")
        self.ns["jk_assist_ready"] = lambda: True
        self.ns["jk42_audio"] = lambda key: ""
        self.assertEqual(self.ns["jk42_call_adhan"](-100, "fajr"), "no-audio")
        audio = os.path.join(self.tmp, "a.mp3")
        Path(audio).write_bytes(b"x")
        self.ns["jk42_audio"] = lambda key: audio

        def boom(cid, item, un):
            raise self.ns["JKNeedAdmin"]("no-active-call")
        self.ns["jk_play_safe"] = boom
        self.assertEqual(self.ns["jk42_call_adhan"](-100, "fajr"), "no-call")
        self.assertNotIn(-100, self.ns["JK_Q"])

    def test_tick_fires_once_inside_window(self):
        fired = []
        self.ns["jk42_fire"] = lambda key: fired.append(key)
        t = T.compute(dt.date(2026, 10, 23))
        zone = T.tz()
        when = t["dhuhr"] + dt.timedelta(seconds=40)
        self.ns["JK42_T"] = NS(now=lambda: when, get_times=lambda d: t, KEYS=T.KEYS)
        self.ns["jk42_tick"]()
        self.ns["jk42_tick"]()
        self.assertEqual(fired, ["dhuhr"])
        later = NS(now=lambda: t["dhuhr"] + dt.timedelta(minutes=30), get_times=lambda d: t, KEYS=T.KEYS)
        self.ns["JK42_T"] = later
        self.ns["r"].kv.clear()
        self.ns["jk42_tick"]()
        self.assertEqual(fired, ["dhuhr"])           # بعد الشباك: مفيش ارسال متأخر
        self.assertIsNotNone(zone)

    def test_fire_uses_per_chat_modes(self):
        got = []
        self.ns["jk42_fire_chat"] = lambda cid, key, text, call: got.append((cid, key, text, call))
        self.ns["JK42_POOL"] = NS(submit=lambda f, *a: f(*a))
        r = self.ns["r"]
        r.sadd(self.ns["JK42_TEXT_SET"], 1, 2)
        r.sadd(self.ns["JK42_CALL_SET"], 2, 3)
        self.ns["jk42_fire"]("asr")
        self.assertEqual(sorted(got), [(1, "asr", True, False), (2, "asr", True, True), (3, "asr", False, True)])

    def test_setting_reads_factory_db(self):
        import sqlite3
        db = os.path.join(self.tmp, "f.db")
        con = sqlite3.connect(db)
        con.execute("CREATE TABLE settings(k TEXT PRIMARY KEY, v TEXT)")
        f = os.path.join(self.tmp, "x.webp")
        Path(f).write_bytes(b"1")
        con.execute("INSERT INTO settings VALUES('adhan_sticker_fajr', ?)", (f,))
        con.commit()
        con.close()
        self.ns["RUNTIME_CONFIG"]["factory_db_path"] = db
        self.assertEqual(self.ns["jk42_file_setting"]("adhan_sticker_fajr"), f)
        self.assertEqual(self.ns["jk42_file_setting"]("adhan_sticker_asr"), "")
        # مسار نسبي لفولدر factory_assets (الطريقة اللي المصنع بيخزن بيها)
        rel_dir = os.path.join(self.tmp, "factory_assets", "adhan")
        os.makedirs(rel_dir)
        Path(rel_dir, "s.webp").write_bytes(b"1")
        con = sqlite3.connect(db)
        con.execute("INSERT INTO settings VALUES('adhan_sticker_asr', ?)", (os.path.join("adhan", "s.webp"),))
        con.commit()
        con.close()
        self.assertEqual(self.ns["jk42_file_setting"]("adhan_sticker_asr"), os.path.join(rel_dir, "s.webp"))

    def test_menu_text_patched(self):
        self.assertIn("تفعيل الاذان", self.ns["JK_I18N"]["ar"]["cmds"])


if __name__ == "__main__":
    unittest.main()
