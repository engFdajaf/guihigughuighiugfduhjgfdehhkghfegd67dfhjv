"""End-to-end check of the factory-wide forced subscription for child bots.

Real code under test: factory/fsub_proxy.py (HTTP verifier), the wrapper in factory/handlers/admin2.py,
runner.build_cfg, bot/hooks.py (fs_load/fs_enabled), bot/parts/16_forced_sub.py (gate) and
bot/parts/26_ui_bank_enhancements.py (child -> factory call). Only Telegram itself is faked.
"""
import ast, copy, enum, importlib, io, json, os, sys, tempfile, threading, time, types, unittest
from unittest import mock
from urllib.error import HTTPError

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def extract(path, names):
    path = os.path.join(ROOT, path)
    tree = ast.parse(open(path, encoding="utf-8").read())
    body = []
    for node in tree.body:
        name = node.name if isinstance(node, ast.FunctionDef) else (
            node.targets[0].id if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) else None)
        if name in names:
            node = copy.deepcopy(node)
            if isinstance(node, ast.FunctionDef):
                node.decorator_list = []
            body.append(node)
    return compile(ast.Module(body=body, type_ignores=[]), path, "exec")


class FakeDB:
    def __init__(self):
        self.s = {}
    def get(self, k, d=None): return self.s.get(k, d)
    def put(self, k, v): self.s[k] = str(v)
    def one(self, sql, args=()): return {"status": "active", "banned": 0}


class Status(enum.Enum):
    OWNER = 1; ADMINISTRATOR = 2; MEMBER = 3; RESTRICTED = 4


class Store(dict):
    def get(self, k, d=None): return dict.get(self, k, d)


class FactoryForcedSubscriptionE2E(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        pkg = types.ModuleType("factory"); pkg.__path__ = [os.path.join(ROOT, "factory")]
        cls.db = FakeDB()
        cfgmod = types.ModuleType("factory.config")
        cfgmod.FACTORY_TOKEN = "1:TEST"; cfgmod.DATA_DIR = cls.tmp.name; cfgmod.PROGRAMMER_ID = 1
        dbmod = types.ModuleType("factory.db")
        for name in ("get", "put", "one"):
            setattr(dbmod, name, getattr(cls.db, name))
        cls.saved = {k: sys.modules.get(k) for k in ("factory", "factory.config", "factory.db", "factory.fsub_proxy")}
        sys.modules.update({"factory": pkg, "factory.config": cfgmod, "factory.db": dbmod})
        sys.modules.pop("factory.fsub_proxy", None)
        cls.proxy = importlib.import_module("factory.fsub_proxy")
        cls.endpoint = cls.proxy.endpoint()
        cls.real_member = staticmethod(cls.proxy._telegram_member)

    @classmethod
    def tearDownClass(cls):
        cls.proxy._server.shutdown()
        for k, v in cls.saved.items():
            if v is None: sys.modules.pop(k, None)
            else: sys.modules[k] = v
        cls.tmp.cleanup()

    def setUp(self):
        self.db.s.update(force_sub_enabled="1", force_sub_scope="free", force_sub_channel="@MyChan")
        self.members = {1}
        self.proxy._telegram_member = lambda channel, uid: int(uid) in self.members
        self.proxy._membership_cache.clear()
        self.cfg = {"plan": "free", "bot_id": 111, "owner_id": 555, "force_sub": {"enabled": True, "channel": "@MyChan"},
                    "factory_fsub_proxy": self.endpoint,
                    "factory_db_path": os.path.join(self.tmp.name, "factory.db"),
                    "source_channel_url": "", "source_group_url": ""}

    def child(self, cfg=None, disabled=False):
        cfg = cfg or self.cfg
        ns = {"RUNTIME_CONFIG": cfg, "PROGRAMMER_ID": 9, "owner_id": 555, "hmshelp": "111",
              "SOURCE_RIGHTS": types.SimpleNamespace(SOURCE_CHANNEL_URL="", SOURCE_GROUP_URL=""),
              "_fjson": json, "_ftm": time, "_fth": threading, "_fen": types.SimpleNamespace(ChatMemberStatus=Status),
              "_FUnp": type("U", (Exception,), {}), "_FFlood": type("F", (Exception,), {}),
              "FS_JOIN_BTN": "join", "JK_PROG_ID": 9, "dev_pls": lambda u, c: False, "app": mock.MagicMock()}
        ns["r"] = Store({"disableSubscribe:111": 1} if disabled else {})
        names = {"fs_key", "fs_load_saved", "fs_load", "fs_enabled", "fs_exempt", "FS_OK", "FS_OK_TTL", "FS_MISSING",
                 "FS_MISSING_TTL", "fs_cache_ok", "fs_cache_missing", "FS_MEMBER_ST", "fs_is_member", "fs_missing"}
        exec(extract("bot/parts/16_forced_sub.py", names), ns)
        exec(extract("bot/parts/26_ui_bank_enhancements.py", {"fs_factory_endpoints", "fs_factory_verify_member", "_fs_factory_verify_member_once", "_JK26_FV_DOWN", "_JK26_FSUB_CTX"}), ns)
        from bot import hooks
        try:
            hooks.install(ns)
        except Exception:
            pass  # later, unrelated hook sections need the full bot; the forced-sub part runs first
        return ns

    class NoTelegram:
        def get_chat_member(self, *a):
            raise AssertionError("child bots must not query Telegram for the factory channel")

    def missing(self, ns, uid):
        return [c["id"] for c in ns["fs_missing"](self.NoTelegram(), uid, use_cache=False)]

    def test_member_passes_and_non_member_is_blocked(self):
        ns = self.child()
        self.assertTrue(ns["fs_enabled"]())
        self.assertEqual(self.missing(ns, 1), [])
        self.assertEqual(self.missing(ns, 2), ["@MyChan"])

    def test_owner_cannot_switch_off_the_factory_channel(self):
        ns = self.child(disabled=True)
        self.assertEqual(self.missing(ns, 2), ["@MyChan"])
        self.assertEqual(self.missing(ns, 1), [])

    def test_paid_bots_are_not_forced_when_scope_is_free(self):
        paid = dict(self.cfg, plan="paid", force_sub={"enabled": False, "channel": ""})
        ns = self.child(paid)
        self.assertEqual(self.missing(ns, 2), [])

    def test_survives_factory_restart_with_stale_port(self):
        stale = dict(self.cfg, factory_fsub_proxy={"url": "http://127.0.0.1:9/check", "key": self.endpoint["key"]})
        ns = self.child(stale)
        self.assertEqual(self.missing(ns, 1), [])
        self.assertEqual(self.missing(ns, 2), ["@MyChan"])

    def test_unreachable_factory_fails_closed(self):
        broken = dict(self.cfg, factory_fsub_proxy={"url": "http://127.0.0.1:9/check", "key": "x"},
                      factory_db_path=os.path.join(self.tmp.name, "nowhere", "factory.db"))
        ns = self.child(broken)
        self.assertEqual(self.missing(ns, 1), ["@MyChan"])

    def test_telegram_user_not_found_means_not_member_not_a_setup_error(self):
        self.proxy._telegram_member = self.real_member
        self.proxy._membership_cache.clear()
        err = HTTPError("u", 400, "bad", {}, io.BytesIO(b'{"ok":false,"description":"Bad Request: user not found"}'))
        with mock.patch.object(self.proxy, "urlopen", side_effect=err):
            self.assertIs(self.proxy._telegram_member("@mychan", 7), False)

    def test_bot_not_admin_is_reported_instead_of_silently_blocking(self):
        self.proxy._telegram_member = self.real_member
        self.proxy._membership_cache.clear()
        err = HTTPError("u", 400, "bad", {}, io.BytesIO(
            b'{"ok":false,"description":"Bad Request: member list is inaccessible"}'))
        with mock.patch.object(self.proxy, "urlopen", side_effect=err), \
                mock.patch.object(self.proxy, "_last_alert", 0.0):
            with self.assertRaises(self.proxy.SetupError):
                self.proxy._telegram_member("@mychan", 7)
        self.assertIn("inaccessible", self.proxy.last_error()[1])


    def test_command_check_sees_a_user_who_just_left(self):
        self.proxy._telegram_member = self.real_member
        self.proxy._membership_cache.clear()

        def reply(status):
            class R:
                def __enter__(s): return s
                def __exit__(s, *a): return False
                def read(s, n=-1): return json.dumps({"ok": True, "result": {"status": status}}).encode()
            return R()

        with mock.patch.object(self.proxy, "urlopen", side_effect=[reply("member"), reply("left")]) as up:
            self.assertTrue(self.proxy._telegram_member("@c", 5))
            self.assertTrue(self.proxy._telegram_member("@c", 5))      # plain message: cached answer
            self.assertEqual(up.call_count, 1)
            entry = self.proxy._membership_cache[("@c", 5)]
            self.proxy._membership_cache[("@c", 5)] = (entry[0], entry[1], entry[2] - 5)
            self.assertFalse(self.proxy._telegram_member("@c", 5, fresh=True))   # command: asks Telegram again
            self.assertEqual(up.call_count, 2)

    def test_child_sends_fresh_flag_only_for_commands(self):
        seen = []
        self.proxy._telegram_member = lambda channel, uid, fresh=False: seen.append(fresh) or True
        ns = self.child()
        self.missing(ns, 2)
        ns["_JK26_FSUB_CTX"].fresh = True
        self.missing(ns, 3)
        ns["_JK26_FSUB_CTX"].fresh = False
        self.assertEqual(seen, [False, True])


if __name__ == "__main__":
    unittest.main()
