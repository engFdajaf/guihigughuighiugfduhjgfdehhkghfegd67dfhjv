import asyncio, importlib.util, json, sqlite3, sys, types, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
CID = -1004367216063


class FakeDB:
    def __init__(self): self.s = {}
    def get(self, k, d=None): return self.s.get(k, d)
    def put(self, k, v): self.s[k] = str(v)


class Chat:
    def __init__(self, id, title="قناة الرمزيات"): self.id, self.title = id, title


class FakeApp:
    """بيحاكي كاش بايروجرام: get_chat بالرقم ما بينجحش الا لو الـ peer في الجدول"""
    def __init__(self, getchannels_works=False):
        self.storage = types.SimpleNamespace(conn=sqlite3.connect(":memory:"), update_peers=self._update)
        self.storage.conn.execute("CREATE TABLE peers(id INTEGER PRIMARY KEY, access_hash INTEGER, type TEXT, username TEXT, phone_number TEXT)")
        self.getchannels_works = getchannels_works
        self.is_connected = True
        self.invoked = 0
        self.usernames = {}
    async def _update(self, peers):
        self.storage.conn.executemany("REPLACE INTO peers VALUES(?,?,?,?,?)", peers)
    def known(self, cid): return self.storage.conn.execute("SELECT 1 FROM peers WHERE id=?", (cid,)).fetchone()
    async def get_chat(self, ref):
        if isinstance(ref, str) and ref.startswith("@"):
            if ref in self.usernames: return Chat(self.usernames[ref])
            raise KeyError("username")
        if self.known(ref): return Chat(ref)
        raise KeyError(f"ID not found: {ref}")
    async def invoke(self, req):
        self.invoked += 1
        if not self.getchannels_works: raise Exception("CHANNEL_INVALID")
        return types.SimpleNamespace(chats=["x"])
    async def fetch_peers(self, chats): await self._update([(CID, 777, "channel", None, None)])
    async def get_me(self): return types.SimpleNamespace(id=1)
    async def get_chat_member(self, cid, uid): return types.SimpleNamespace(status="ChatMemberStatus.ADMINISTRATOR")
    def on_chat_member_updated(self, *a, **k): return lambda f: f
    def on_message(self, *a, **k): return lambda f: f


class ChannelMemoryTests(unittest.TestCase):
    def load(self, app, botapi_call=lambda m, p: (None, "x")):
        self.db = FakeDB()
        raw = types.SimpleNamespace(functions=types.SimpleNamespace(channels=types.SimpleNamespace(GetChannels=lambda id: ("req", id))),
                                    types=types.SimpleNamespace(InputChannel=lambda channel_id, access_hash: (channel_id, access_hash)))
        pg = types.ModuleType("pyrogram"); pg.filters = types.SimpleNamespace(channel=None); pg.raw = raw
        pg.utils = types.SimpleNamespace(get_channel_id=lambda pid: -1000000000000 - pid)
        app_mod = types.ModuleType("factory.app"); app_mod.app = app
        app_mod.route = lambda *a, **k: (lambda f: f); app_mod.is_programmer = lambda u: True
        cm = types.SimpleNamespace(CHANNEL_KINDS={"avatars": "الرمزيات", "images": "الصور"},
                                   _channel_key=lambda k: f"factorymedia:{k}:channel",
                                   _resolve_factory_channel=None, _ensure_backfill=self._ensure)
        self.backfilled = []
        fpkg = types.ModuleType("factory"); fpkg.__path__ = []
        hpkg = types.ModuleType("factory.handlers"); hpkg.__path__ = []
        botapi = types.SimpleNamespace(call=botapi_call)
        runner = types.SimpleNamespace(notify=lambda *a: None)
        cfg = types.SimpleNamespace(PROGRAMMER_ID=1)
        fpkg.db, fpkg.botapi, fpkg.runner, fpkg.config = self.db, botapi, runner, cfg
        fsp = types.SimpleNamespace(normalize_channel=lambda ref: ref); fpkg.fsub_proxy = fsp
        hpkg.channel_media = cm
        mods = {"pyrogram": pg, "factory": fpkg, "factory.handlers": hpkg, "factory.app": app_mod, "factory.db": self.db,
                "factory.botapi": botapi, "factory.runner": runner, "factory.config": cfg, "factory.fsub_proxy": fsp, "factory.handlers.channel_media": cm}
        self.p = mock.patch.dict(sys.modules, mods); self.p.start(); self.addCleanup(self.p.stop)
        spec = importlib.util.spec_from_file_location("factory.handlers.channel_memory", ROOT / "factory/handlers/channel_memory.py")
        m = importlib.util.module_from_spec(spec)
        with mock.patch("threading.Thread"):
            spec.loader.exec_module(m)
        self.cm = cm
        return m

    async def _ensure(self, kind): self.backfilled.append(kind)

    def test_stored_peer_restored_after_wipe(self):
        app = FakeApp(); m = self.load(app)
        self.db.put("chpeers", json.dumps({str(CID): [777, "channel", None]}))
        chat = asyncio.run(m.resolve_chat(str(CID)))     # الكاش فاضي (بعد مسح data) لكن الـ hash محفوظ
        self.assertEqual(chat.id, CID)

    def test_getchannels_fallback_and_remember(self):
        app = FakeApp(getchannels_works=True); m = self.load(app)
        chat = asyncio.run(m.resolve_chat(str(CID)))
        self.assertEqual(chat.id, CID)
        self.assertIn(str(CID), json.loads(self.db.get("chpeers")))

    def test_public_username_fallback(self):
        app = FakeApp(); app.usernames["@chan"] = CID
        m = self.load(app, lambda meth, p: ({"username": "chan"}, None))
        self.assertEqual(asyncio.run(m.resolve_chat(str(CID))).id, CID)

    def test_unresolvable_raises_and_report_hint(self):
        app = FakeApp(); m = self.load(app)
        self.db.put("factorymedia:avatars:channel", str(CID))
        rep = asyncio.run(m.verify_all())
        self.assertFalse(rep[0][2]); self.assertIn("انشر منشور", rep[0][3])

    def test_verify_all_ok_triggers_backfill(self):
        app = FakeApp(); m = self.load(app)
        self.db.put("chpeers", json.dumps({str(CID): [777, "channel", None]}))
        self.db.put("factorymedia:avatars:channel", str(CID))
        rep = asyncio.run(m.verify_all())
        self.assertTrue(rep[0][2]); self.assertEqual(self.backfilled, ["avatars"])

    def test_patches_channel_media_resolver(self):
        app = FakeApp(); m = self.load(app)
        self.assertIs(self.cm._resolve_factory_channel, m.resolve_factory_channel)
        self.db.put("chpeers", json.dumps({str(CID): [777, "channel", None]}))
        self.assertEqual(asyncio.run(self.cm._resolve_factory_channel(str(CID))), CID)


if __name__ == "__main__":
    unittest.main()
