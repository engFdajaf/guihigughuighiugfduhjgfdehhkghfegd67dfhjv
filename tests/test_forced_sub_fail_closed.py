import ast
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]


def load_named_functions(path, names, namespace):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    selected = [node for node in tree.body
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                and node.name in names]
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), "exec"), namespace)
    return namespace


class FakeStatus:
    OWNER = "owner"
    ADMINISTRATOR = "administrator"
    MEMBER = "member"
    RESTRICTED = "restricted"
    LEFT = "left"
    BANNED = "banned"


class ForcedSubscriptionFailureClosedTests(unittest.TestCase):
    def setUp(self):
        self.channel = {"id": "@source", "title": "source", "link": "https://t.me/source"}
        self.ns = {
            "_fen": SimpleNamespace(ChatMemberStatus=FakeStatus),
            "_FUnp": type("UserNotParticipant", (Exception,), {}),
            "_FFlood": type("FloodWait", (Exception,), {}),
            "FS_MEMBER_ST": {FakeStatus.OWNER, FakeStatus.ADMINISTRATOR, FakeStatus.MEMBER},
            "FS_OK": {},
            "FS_MISSING": {},
            "FS_OK_TTL": 90,
            "hmshelp": "bot-test",
            "_ftm": SimpleNamespace(time=lambda: 100.0),
            "fs_load": lambda: [self.channel],
            "r": SimpleNamespace(get=lambda key: None),
        }
        load_named_functions(ROOT / "bot/parts/16_forced_sub.py",
                             {"fs_is_member", "fs_missing", "fs_cache_ok"}, self.ns)

    def test_api_failure_is_not_treated_as_membership(self):
        class Client:
            def get_chat_member(self, *_args):
                raise RuntimeError("CHAT_ADMIN_REQUIRED")

        missing = self.ns["fs_missing"](Client(), 101, use_cache=False)
        self.assertEqual(missing, [self.channel])

    def test_factory_channel_uses_central_verifier_not_child_bot_api(self):
        calls = []

        class ChildClient:
            def get_chat_member(self, *_args):
                raise AssertionError("child bot must not check factory channels")

        self.ns["fs_factory_verify_member"] = lambda channel, uid: calls.append((channel, uid)) or True
        factory_channel = dict(self.channel, factory=True)
        self.assertTrue(self.ns["fs_is_member"](ChildClient(), factory_channel, 101))
        self.assertEqual(calls, [(factory_channel, 101)])

    def test_non_member_is_blocked_but_confirmed_member_passes(self):
        class Client:
            status = FakeStatus.LEFT

            def get_chat_member(self, *_args):
                return SimpleNamespace(status=self.status)

        client = Client()
        self.assertEqual(self.ns["fs_missing"](client, 101, use_cache=False), [self.channel])
        client.status = FakeStatus.MEMBER
        self.assertEqual(self.ns["fs_missing"](client, 101, use_cache=False), [])

    def test_unexpected_gate_error_stops_message_and_throttles_notice(self):
        from test_forced_sub_gate import Message
        clock = SimpleNamespace(value=100.0, time=lambda: clock.value)
        calls = []
        ns = {"_ftm": clock, "FS_LOCK": threading.Lock(), "FS_LAST_WARN": {}}
        load_named_functions(ROOT / "bot/parts/16_forced_sub.py", {"fs_fail_closed"}, ns)
        message = Message("private", text="/start", user_id=909)
        message.reply = lambda *args, **kwargs: calls.append((args, kwargs))
        ns["fs_fail_closed"](message, False)
        ns["fs_fail_closed"](message, False)
        self.assertTrue(message.blocked)
        self.assertEqual(len(calls), 1)


class SpitTextFallbackTests(unittest.TestCase):
    def test_spit_replies_when_no_media_helper_is_configured(self):
        spit = ROOT / "bot/parts/26_ui_bank_enhancements.py"
        sender = SimpleNamespace(id=501, first_name="الفاعل", last_name="", is_bot=False)
        target = SimpleNamespace(id=502, first_name="الهدف", last_name="")
        replies = []
        message = SimpleNamespace(
            from_user=sender,
            reply_to_message=SimpleNamespace(from_user=target),
            reply=lambda text, **kwargs: replies.append((text, kwargs)) or "sent",
        )
        ns = {
            "jk26_fun_reply_target": lambda _client, m: m.reply_to_message.from_user,
            "hmshelp": "999",
            "owner_id": 700,
            "JK_PROG_ID": 800,
            "RUNTIME_CONFIG": {"owner_id": 700},
            "r": SimpleNamespace(get=lambda _key: None),
        }
        load_named_functions(spit, {"jk26_fun_spit"}, ns)
        result = ns["jk26_fun_spit"](object(), message)
        self.assertEqual(result, "sent")
        self.assertEqual(len(replies), 1)
        self.assertIn("الفاعل", replies[0][0])
        self.assertIn("الهدف", replies[0][0])
        self.assertIn("يععع روح اغسل وشك", replies[0][0])
        self.assertTrue(replies[0][1].get("quote"))

    def test_spit_falls_back_to_text_if_optional_media_send_raises(self):
        spit = ROOT / "bot/parts/26_ui_bank_enhancements.py"
        sender = SimpleNamespace(id=501, first_name="الفاعل", last_name="", is_bot=False)
        target = SimpleNamespace(id=502, first_name="الهدف", last_name="")
        replies = []
        message = SimpleNamespace(
            from_user=sender,
            reply_to_message=SimpleNamespace(from_user=target),
            reply=lambda text, **kwargs: replies.append(text) or "text-sent",
        )
        ns = {
            "jk26_fun_reply_target": lambda _client, m: m.reply_to_message.from_user,
            "jk_fun_send_factory_media": lambda *_args: (_ for _ in ()).throw(RuntimeError("no media")),
            "hmshelp": "999",
            "owner_id": 700,
            "JK_PROG_ID": 800,
            "RUNTIME_CONFIG": {"owner_id": 700},
            "r": SimpleNamespace(get=lambda _key: None),
        }
        load_named_functions(spit, {"jk26_fun_spit"}, ns)
        self.assertEqual(ns["jk26_fun_spit"](object(), message), "text-sent")
        self.assertEqual(len(replies), 1)
        self.assertIn("يععع روح اغسل وشك", replies[0])


if __name__ == "__main__":
    unittest.main()
