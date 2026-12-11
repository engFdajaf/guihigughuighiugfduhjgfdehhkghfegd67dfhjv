import asyncio, importlib.util, sys, types, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


class FakeDB:
    def __init__(self, vals=None): self.vals = vals or {}
    def get(self, k, d=None): return self.vals.get(k, d)


class FakeMsg:
    def __init__(self, uid=5):
        self.from_user = types.SimpleNamespace(id=uid)
        self.chat = types.SimpleNamespace(id=uid)
        self.id = 1
        self.sent = []
    async def reply(self, text, reply_markup=None, quote=None):
        self.sent.append(("text", text, reply_markup)); return types.SimpleNamespace(chat=self.chat, id=2)
    async def reply_photo(self, photo, caption=None, reply_markup=None, quote=None):
        self.sent.append(("photo", caption, reply_markup)); return types.SimpleNamespace(chat=self.chat, id=3)
    async def reply_animation(self, *a, **k): raise RuntimeError("no")
    reply_video = reply_animation


def load(db):
    routes = {}
    def route(*texts, admin=False):
        def deco(fn):
            for t in texts: routes[t] = fn
            return fn
        return deco
    ikb = lambda rows: ("INLINE", rows)
    kb = lambda rows: ("REPLY", rows)
    user_panel = lambda uid, as_user=False: ("PANEL", uid, as_user)
    EN = {"Developer": "المطور", "Source channel": "قناه السورس", "Return": "رجوع"}
    app_mod = types.ModuleType("factory.app")
    app_mod.route, app_mod.ikb, app_mod.kb, app_mod.user_panel, app_mod.EN_TO_AR = route, ikb, kb, user_panel, EN
    rg = types.SimpleNamespace(SOURCE_CHANNEL_URL="https://t.me/T4_4C", SOURCE_DEV_URL="https://t.me/V_SA0")
    botlink = types.SimpleNamespace(HAS_RIGHTS=True, rights_guard=rg)
    cfg = types.SimpleNamespace(FACTORY_TOKEN="1:x")
    fpkg = types.ModuleType("factory"); fpkg.__path__ = []
    hpkg = types.ModuleType("factory.handlers"); hpkg.__path__ = []
    mods = {"factory": fpkg, "factory.handlers": hpkg, "factory.app": app_mod, "factory.botlink": botlink,
            "factory.db": db, "factory.config": cfg}
    fpkg.botlink, fpkg.db, fpkg.config = botlink, db, cfg
    src = ROOT / "factory" / "handlers" / "source_info.py"
    spec = importlib.util.spec_from_file_location("factory.handlers.source_info", src)
    mod = importlib.util.module_from_spec(spec)
    with mock.patch.dict(sys.modules, mods):
        spec.loader.exec_module(mod)
    return mod, routes


class SourceInfoMenu(unittest.TestCase):
    def test_menu_has_three_buttons_in_order(self):
        mod, routes = load(FakeDB({"lang:5": "ar"}))
        m = FakeMsg()
        asyncio.run(routes["معلومات السورس"](None, m))
        kind, text, markup = m.sent[0]
        self.assertEqual(markup, ("REPLY", [["المطور"], ["قناه السورس"], ["رجوع"]]))

    def test_menu_english_labels(self):
        mod, routes = load(FakeDB({"lang:5": "en"}))
        m = FakeMsg()
        asyncio.run(routes["معلومات السورس"](None, m))
        self.assertEqual(m.sent[0][2], ("REPLY", [["Developer"], ["Source channel"], ["Return"]]))

    def test_channel_card_uses_stored_channel_link(self):
        db = FakeDB({"source_channel_url": "https://t.me/csszr"})
        mod, routes = load(db)
        self.assertIs(routes["قناه السورس"], routes["قناة السورس"])
        m = FakeMsg()
        with mock.patch.object(mod, "_profile_photo", return_value=None):
            asyncio.run(routes["قناه السورس"](None, m))
        kind, caption, markup = m.sent[0]
        self.assertEqual(caption, "هذه هي قناه السورس .")
        self.assertEqual(markup, ("INLINE", [[("قناة السورس", "https://t.me/csszr")]]))

    def test_channel_falls_back_to_rights_value_and_empty_is_handled(self):
        mod, routes = load(FakeDB())
        m = FakeMsg()
        with mock.patch.object(mod, "_profile_photo", return_value=None):
            asyncio.run(routes["قناه السورس"](None, m))
        self.assertEqual(m.sent[0][2], ("INLINE", [[("قناة السورس", "https://t.me/T4_4C")]]))
        mod2, routes2 = load(FakeDB({"source_channel_url": ""}))
        m2 = FakeMsg()
        asyncio.run(routes2["قناه السورس"](None, m2))
        self.assertIn("غير محددة", m2.sent[0][1])

    def test_developer_card_is_blue_and_links_to_developer(self):
        mod, routes = load(FakeDB())
        m = FakeMsg()
        styled = []
        with mock.patch.object(mod, "_profile_photo", return_value="/p.jpg"), \
             mock.patch.object(mod, "_style_dev_button", side_effect=lambda *a: styled.append(a)):
            asyncio.run(routes["المطور"](None, m))
        kind, caption, markup = m.sent[0]
        self.assertEqual((kind, caption), ("photo", "هذا هو المبرمج ياعزيزي ."))
        self.assertEqual(markup, ("INLINE", [[("مطور السورس", "https://t.me/V_SA0")]]))
        self.assertEqual(styled[0][2], [[("مطور السورس", "https://t.me/V_SA0", "primary")]])

    def test_back_returns_user_panel(self):
        mod, routes = load(FakeDB())
        m = FakeMsg(uid=9)
        asyncio.run(routes["رجوع"](None, m))
        self.assertEqual(m.sent[0][2], ("PANEL", 9, True))


class RealProfilePhoto(unittest.TestCase):
    def _client(self, tmp, calls, photo=True):
        class C:
            async def get_chat(self_, target):
                calls.append(("get_chat", target))
                p = types.SimpleNamespace(big_file_id="BIG", big_photo_unique_id="U1") if photo else None
                return types.SimpleNamespace(photo=p)
            async def download_media(self_, fid, file_name=None):
                calls.append(("download", fid))
                Path(file_name).write_bytes(b"jpg")
                return file_name
        return C()

    def _mod(self, tmp):
        mod, routes = load(FakeDB())
        mod.config.FACTORY_ASSETS_DIR = tmp
        mod._PHOTO_IDS.clear()
        return mod, routes

    def test_username_from_link(self):
        mod, _ = load(FakeDB())
        self.assertEqual(mod._username("https://t.me/T4_4C"), "T4_4C")
        self.assertIsNone(mod._username("https://t.me/+AbCdEfGh"))

    def test_downloads_real_photo_once_and_reuses_cache(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            mod, _ = self._mod(tmp)
            calls = []
            c = self._client(tmp, calls)
            p1 = asyncio.run(mod._profile_photo(c, "channel", "https://t.me/T4_4C"))
            p2 = asyncio.run(mod._profile_photo(c, "channel", "https://t.me/T4_4C"))
            self.assertEqual(p1, p2)
            self.assertTrue(Path(p1).is_file())
            self.assertEqual([x for x in calls if x[0] == "download"], [("download", "BIG")])
            self.assertEqual(calls[0], ("get_chat", "T4_4C"))

    def test_no_photo_means_text_only_never_random(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            mod, _ = self._mod(tmp)
            self.assertIsNone(asyncio.run(mod._profile_photo(self._client(tmp, [], photo=False), "channel", "https://t.me/T4_4C")))

    def test_card_sends_real_photo_and_ignores_source_video(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "v.mp4"; video.write_bytes(b"v")
            mod, routes = load(FakeDB({"source_video_path": str(video)}))
            m = FakeMsg()
            with mock.patch.object(mod, "_profile_photo", return_value="/real.jpg"):
                asyncio.run(routes["قناه السورس"](object(), m))
            self.assertEqual(m.sent[0][0], "photo")


if __name__ == "__main__":
    unittest.main()
