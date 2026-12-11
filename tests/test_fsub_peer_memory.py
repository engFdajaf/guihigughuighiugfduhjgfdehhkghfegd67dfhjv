import ast
import copy
import time
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parents[1]


def load(path, names, ns):
    src = (ROOT / "bot" / "parts" / path).read_text(encoding="utf-8")
    tree = ast.parse(src)
    body = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            node = copy.deepcopy(node); node.decorator_list = []; body.append(node)
        elif isinstance(node, ast.Assign) and any(getattr(t, "id", "") in names for t in node.targets):
            body.append(copy.deepcopy(node))
    exec(compile(ast.Module(body=body, type_ignores=[]), path, "exec"), ns)
    return ns


class FakeStore(dict):
    def get(self, k):
        return super().get(k)

    def set(self, k, v, *a, **kw):
        self[k] = v


class PeerMemory(unittest.TestCase):
    def ns115(self, api):
        import json, threading, inspect, asyncio
        ns = {"_j115": json, "_th115": threading, "_insp115": inspect, "_aio115": asyncio, "_t115": time,
              "hmshelp": "H", "token": "123:abc", "r": FakeStore(), "app": NS(),
              "jk115_botapi": api}
        load("115_fsub_peer_memory.py", {"JK115_MEMBER_ST", "_JK115_NOT_MEMBER", "jk115_botapi_member",
                                         "jk115_bot_is_admin", "jk115_member_after_peer_error",
                                         "_jk115_member_after_peer_error", "JK115_UNKNOWN_TTL", "_JK115_UNKNOWN"}, ns)
        return ns

    def test_botapi_member_states(self):
        for status, want in (("member", True), ("administrator", True), ("creator", True),
                             ("left", False), ("kicked", False)):
            ns = self.ns115(lambda m, p, timeout=4.0, s=status: {"ok": True, "result": {"status": s}})
            self.assertIs(ns["jk115_botapi_member"](-1001, 5), want)
        ns = self.ns115(lambda m, p, timeout=4.0: {"ok": False, "description": "Bad Request: user not found"})
        self.assertIs(ns["jk115_botapi_member"](-1001, 5), False)
        ns = self.ns115(lambda m, p, timeout=4.0: {"ok": False, "description": "Too Many Requests"})
        self.assertIsNone(ns["jk115_botapi_member"](-1001, 5))
        ns = self.ns115(lambda m, p, timeout=4.0: None)
        self.assertIsNone(ns["jk115_botapi_member"](-1001, 5))

    def test_bot_is_admin(self):
        ns = self.ns115(lambda m, p, timeout=4.0: {"ok": True, "result": {"status": "administrator"}})
        self.assertIs(ns["jk115_bot_is_admin"](-1001), True)
        ns = self.ns115(lambda m, p, timeout=4.0: {"ok": True, "result": {"status": "member"}})
        self.assertIs(ns["jk115_bot_is_admin"](-1001), False)
        ns = self.ns115(lambda m, p, timeout=4.0: None)
        self.assertIsNone(ns["jk115_bot_is_admin"](-1001))

    def test_peer_error_falls_back_to_botapi(self):
        ns = self.ns115(lambda m, p, timeout=4.0: {"ok": True, "result": {"status": "member"}})
        ns["jk115_heal"] = lambda c, chat_id: False          # pyrogram still cannot resolve the channel
        self.assertIs(ns["jk115_member_after_peer_error"](NS(), -1001, 5), True)

    def test_unknown_result_is_cached_so_messages_do_not_hang(self):
        calls = []
        ns = self.ns115(lambda m, p, timeout=4.0: calls.append(1))      # Bot API unreachable -> None
        ns["jk115_heal"] = lambda c, chat_id: False
        self.assertIsNone(ns["jk115_member_after_peer_error"](NS(), -1001, 5))
        self.assertIsNone(ns["jk115_member_after_peer_error"](NS(), -1001, 6))
        self.assertEqual(len(calls), 1)                                  # second message answered instantly

    def test_peer_error_healed_uses_pyrogram(self):
        ns = self.ns115(lambda m, p, timeout=4.0: None)
        ns["jk115_heal"] = lambda c, chat_id: True
        ns["jk115_remember"] = lambda chat_id: True
        c = NS(get_chat_member=lambda chat_id, uid: NS(status=NS(name="MEMBER")))
        self.assertIs(ns["jk115_member_after_peer_error"](c, -1001, 5), True)


class GroupGate(unittest.TestCase):
    def base(self, heal=None, admin=None):
        import json, threading, re
        store = FakeStore()
        sent = []
        ns = {"_g74_tm": time, "_g74_json": json, "_g74_th": threading, "_g74_re": re,
              "JK74_OK": {}, "JK74_OK_TTL": 60, "JK74_MEMBER_STATUS": {"OWNER", "ADMINISTRATOR", "MEMBER"},
              "JK74_NOTICE": {}, "JK74_NOTICE_GAP": 3600, "JK74_NEED_CH_ADMIN": "NEED",
              "hmshelp": "H", "r": store, "jk74_cfg": lambda cid: {"id": -1001, "link": "x"}}
        if heal:
            ns["jk115_member_after_peer_error"] = heal
        if admin:
            ns["jk115_bot_is_admin"] = admin
        load("74_group_fsub.py", {"_jk74_status", "jk74_member_state", "_jk74_remember", "jk74_notice_broken"}, ns)
        ns["_sent"] = sent
        return ns, store, sent

    def client(self, exc_name, sent):
        def boom(chat_id, uid):
            raise type(exc_name, (Exception,), {})("x")
        return NS(get_chat_member=boom, send_message=lambda cid, text: sent.append((cid, text)))

    def test_peer_invalid_is_never_reported_as_bot_not_admin(self):
        ns, _, sent = self.base(heal=lambda c, chat, uid: None)
        state, reason = ns["jk74_member_state"](self.client("PeerIdInvalid", sent), {"id": -1001}, 7)
        self.assertEqual((state, reason), (None, "error"))

    def test_peer_invalid_resolved_by_fallback(self):
        ns, _, sent = self.base(heal=lambda c, chat, uid: True)
        state, reason = ns["jk74_member_state"](self.client("PeerIdInvalid", sent), {"id": -1001}, 7)
        self.assertEqual((state, reason), (True, ""))
        ns, _, sent = self.base(heal=lambda c, chat, uid: False)
        state, _ = ns["jk74_member_state"](self.client("PeerIdInvalid", sent), {"id": -1001}, 7)
        self.assertIs(state, False)

    def test_real_admin_error_still_reported(self):
        ns, _, sent = self.base(heal=lambda c, chat, uid: True)
        state, reason = ns["jk74_member_state"](self.client("ChatAdminRequired", sent), {"id": -1001}, 7)
        self.assertEqual((state, reason), (None, "admin"))

    def test_notice_survives_restart_and_checks_telegram(self):
        ns, store, sent = self.base(admin=lambda chat_id: False)
        c = NS(send_message=lambda cid, text: sent.append((cid, text)))
        ns["jk74_notice_broken"](c, 55)
        self.assertEqual(len(sent), 1)
        ns["JK74_NOTICE"].clear()                          # simulated restart: memory is gone, database stays
        ns["jk74_notice_broken"](c, 55)
        self.assertEqual(len(sent), 1)

    def test_notice_skipped_when_telegram_says_admin(self):
        ns, store, sent = self.base(admin=lambda chat_id: True)
        c = NS(send_message=lambda cid, text: sent.append((cid, text)))
        ns["jk74_notice_broken"](c, 55)
        self.assertEqual(sent, [])


if __name__ == "__main__":
    unittest.main()
