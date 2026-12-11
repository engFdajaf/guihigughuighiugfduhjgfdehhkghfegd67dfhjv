import ast
import re
import unittest
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlparse, unquote

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "factory" / "fsub_proxy.py"


def load_functions(names, namespace):
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    nodes = [node for node in tree.body
             if isinstance(node, ast.FunctionDef) and node.name in names]
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(SOURCE), "exec"), namespace)
    return namespace


class FactoryFSubProxyTests(unittest.TestCase):
    def setUp(self):
        self.settings = {
            "force_sub_enabled": "1",
            "force_sub_scope": "free",
            "force_sub_channel": "https://t.me/News_Group",
        }
        self.calls = []
        self.db = SimpleNamespace(
            get=lambda key, default=None: self.settings.get(key, default),
            one=lambda sql, args: {"status": "active", "banned": 0},
        )
        self.ns = {
            "re": re,
            "urlparse": urlparse,
            "unquote": unquote,
            "db": self.db,
            "normalize_channel": None,
            "_telegram_member": lambda channel, uid: self.calls.append((channel, uid)) or False,
        }
        load_functions({"normalize_channel", "_active_request", "verify_payload"}, self.ns)

    def test_channel_public_url_matches_username(self):
        self.assertEqual(self.ns["normalize_channel"]("https://t.me/News_Group"), "@news_group")
        self.assertEqual(self.ns["normalize_channel"]("@News_Group"), "@news_group")
        self.assertEqual(self.ns["normalize_channel"]("https://t.me/+privateInvite"), "")

    def test_factory_checks_only_the_selected_plan_and_channel(self):
        result = self.ns["verify_payload"]({
            "channel": "@news_group", "user_id": 55, "plan": "free", "bot_id": "123456",
        })
        self.assertEqual(result, {"ok": True, "active": True, "member": False})
        self.assertEqual(self.calls, [("@news_group", 55)])

    def test_out_of_scope_plan_does_not_force_subscription(self):
        result = self.ns["verify_payload"]({
            "channel": "@news_group", "user_id": 55, "plan": "paid", "bot_id": "123456",
        })
        self.assertEqual(result, {"ok": True, "active": False, "member": True})
        self.assertEqual(self.calls, [])

    def test_unresolvable_active_channel_fails_closed(self):
        self.settings["force_sub_channel"] = "https://t.me/+privateInvite"
        with self.assertRaises(ValueError):
            self.ns["verify_payload"]({
                "channel": "@+privateInvite", "user_id": 55, "plan": "free", "bot_id": "123456",
            })


if __name__ == "__main__":
    unittest.main()


class ProxyRetryTests(unittest.TestCase):
    """_ask_telegram retries transient failures; _telegram_member keeps a recently confirmed member."""

    def setUp(self):
        import json, time, threading
        from urllib.error import HTTPError
        import io
        self.HTTPError, self.io, self.json = HTTPError, io, json
        self.script = []
        outer = self

        class Resp:
            def __init__(s, body): s.body = body
            def __enter__(s): return s
            def __exit__(s, *a): return False
            def read(s, n): return s.body

        def urlopen(req, timeout=0):
            a = outer.script.pop(0)
            if isinstance(a, Exception):
                raise a
            return Resp(json.dumps(a).encode())

        self.ns = {
            "json": json, "time": time, "urlopen": urlopen, "HTTPError": HTTPError,
            "_telegram_slots": threading.BoundedSemaphore(4),
            "_TELEGRAM_TRIES": 3, "_ATTEMPT_TIMEOUT": 2.5, "_TOTAL_BUDGET": 6.5, "_NOT_MEMBER_HINTS": ("user_not_participant", "member not found"),
            "_SETUP_HINTS": ("chat_admin_required",), "SetupError": type("SetupError", (RuntimeError,), {}),
            "_record_error": lambda m: None,
            "_telegram_error_text": lambda exc: "",
        }
        load_functions({"_retry_after", "_ask_telegram"}, self.ns)
        import time as _t
        self._sleep = _t.sleep
        _t.sleep = lambda s: None

    def tearDown(self):
        import time as _t
        _t.sleep = self._sleep

    def err(self, code):
        return self.HTTPError("u", code, "x", {}, self.io.BytesIO(b'{"parameters":{"retry_after":1}}'))

    def test_429_then_success(self):
        self.script = [self.err(429), {"ok": True, "result": {"status": "member"}}]
        self.assertEqual(self.ns["_ask_telegram"](object())["result"]["status"], "member")

    def test_timeout_then_success(self):
        self.script = [TimeoutError(), {"ok": True, "result": {"status": "member"}}]
        self.assertTrue(self.ns["_ask_telegram"](object())["ok"])

    def test_gives_up_after_three_tries(self):
        self.script = [self.err(502), self.err(502), self.err(502)]
        with self.assertRaises(RuntimeError):
            self.ns["_ask_telegram"](object())


class MemberNotFoundAndBreaker(unittest.TestCase):
    def test_member_not_found_is_hint(self):
        import os
        s = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "factory/fsub_proxy.py"), encoding="utf-8").read()
        self.assertIn('"member not found"', s)

    def test_child_breaker_fails_fast(self):
        import os, time
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        src = open(os.path.join(root, "bot/parts/26_ui_bank_enhancements.py"), encoding="utf-8").read()
        a = src.index("_JK26_FV_DOWN = ")
        b = src.index("def _fs_factory_verify_member_once")
        ns = {}
        exec(src[a:b] + "\ndef _fs_factory_verify_member_once(c, u):\n    raise OSError('down')\n", ns)
        with self.assertRaises(OSError):
            ns["fs_factory_verify_member"]({}, 1)
        t = time.time()
        with self.assertRaises(RuntimeError):
            ns["fs_factory_verify_member"]({}, 1)           # now instant, no 8s wait
        self.assertLess(time.time() - t, 0.1)
