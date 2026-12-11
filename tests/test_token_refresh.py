import importlib.util, os, sys, tempfile, types, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


class FakeDB:
    def __init__(self):
        self.bots = {5: {"bot_id": 5, "owner_id": 10, "token": "5:old", "username": "old", "name": "o", "status": "crashed", "banned": 0}}
        self.sql = []
    def bot(self, i): return self.bots.get(i)
    def x(self, sql, args=()):
        self.sql.append((sql, args))
        if sql.startswith("UPDATE bots SET token"):
            tok, un, nm, bid = args
            self.bots[bid].update(token=tok, username=un, name=nm, status="active")
    def q(self, sql, args=()):
        return [b for b in self.bots.values() if b["status"] == "crashed" and not b["banned"]]
    def is_banned(self, u): return False


class TokenRefreshTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = FakeDB()
        self.started = []
        runner = types.SimpleNamespace(
            _lock=__import__("threading").RLock(), _crashes={5: [1, 2, 3]},
            inst_dir=lambda b: os.path.join(self.tmp.name, str(b)),
            stop=lambda b, s=None: None, is_running=lambda b: False,
            start=lambda b: (self.started.append(b) or (True, "")))
        cfg = types.SimpleNamespace(ROOT=self.tmp.name, FACTORY_TOKEN="1:factory")
        sc = types.SimpleNamespace(log_offset=lambda b: 0, wait_ready=lambda b, o, t=60: (True, ""))
        pg = types.ModuleType("pyrogram"); pg.filters = mock.MagicMock()
        app_mod = types.ModuleType("factory.app")
        app_mod.app = types.SimpleNamespace(on_message=lambda *a, **k: (lambda f: f))
        app_mod.STATES = {}; app_mod.clear_state = lambda u: None; app_mod.is_admin = lambda u: u == 99
        fpkg = types.ModuleType("factory"); fpkg.__path__ = []
        hpkg = types.ModuleType("factory.handlers"); hpkg.__path__ = []
        fpkg.db, fpkg.runner, fpkg.config, fpkg.startcheck = self.db, runner, cfg, sc
        mods = {"pyrogram": pg, "factory": fpkg, "factory.handlers": hpkg, "factory.app": app_mod,
                "factory.db": self.db, "factory.runner": runner, "factory.config": cfg, "factory.startcheck": sc}
        self.p = mock.patch.dict(sys.modules, mods); self.p.start()
        src = ROOT / "factory" / "handlers" / "token_refresh.py"
        spec = importlib.util.spec_from_file_location("factory.handlers.token_refresh", src)
        self.m = importlib.util.module_from_spec(spec)
        with mock.patch("threading.Thread"):      # don't start the real revive loop
            spec.loader.exec_module(self.m)
        self.runner = runner

    def tearDown(self):
        self.p.stop(); self.tmp.cleanup()

    def test_apply_new_token_cleans_everything(self):
        d = os.path.join(self.tmp.name, "5"); os.makedirs(d)
        files = [os.path.join(d, "5r3d.session"), os.path.join(self.tmp.name, "5r3d.session-journal")]
        other = os.path.join(d, "6r3d.session")
        for f in files + [other]: open(f, "w").close()
        b = self.m.apply_new_token(self.db.bots[5], "5:newtoken", {"username": "lola", "first_name": "Lola"})
        self.assertEqual(b["token"], "5:newtoken"); self.assertEqual(b["status"], "active")
        self.assertEqual(b["username"], "lola")
        self.assertTrue(all(not os.path.exists(f) for f in files)); self.assertTrue(os.path.exists(other))
        self.assertNotIn(5, self.runner._crashes)

    def test_can_manage(self):
        b = self.db.bots[5]
        self.assertTrue(self.m.can_manage(10, b)); self.assertTrue(self.m.can_manage(99, b))
        self.assertFalse(self.m.can_manage(11, b))

    def test_token_regex(self):
        self.assertTrue(self.m.TOKEN_RE.match("123456789:AAHdqTcvCH1vGWJxfSeofSAs0K5PALDsaw"))
        self.assertFalse(self.m.TOKEN_RE.match("hello"))


if __name__ == "__main__":
    unittest.main()
