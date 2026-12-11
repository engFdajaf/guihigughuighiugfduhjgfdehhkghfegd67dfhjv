import ast
import copy
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "bot" / "parts" / "16_forced_sub.py"
TREE = ast.parse(SOURCE.read_text(encoding="utf-8"))
FUNCTIONS = {
    node.name: node for node in TREE.body
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
}


def load_functions(names, namespace):
    nodes = []
    for name in names:
        node = copy.deepcopy(FUNCTIONS[name])
        node.decorator_list = []
        nodes.append(node)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(SOURCE), "exec"), namespace)
    return namespace


class StopPropagation(StopAsyncIteration):
    """Same base class as pyrogram.StopPropagation (an Exception subclass)."""


def guard(fn, client, message):
    """Run a guard the way Pyrogram does: StopPropagation just ends the dispatch."""
    try:
        return fn(client, message)
    except StopPropagation:
        return None


class Message:
    def __init__(self, chat_type, text=None, user_id=101, **attrs):
        self.chat = SimpleNamespace(id=-100, type=chat_type)
        self.from_user = SimpleNamespace(id=user_id, is_bot=False)
        self.text = text
        self.blocked = False
        self.replies = 0
        self.new_chat_members = None
        self.left_chat_member = None
        for key, value in attrs.items():
            setattr(self, key, value)

    def stop_propagation(self):
        self.blocked = True
        raise StopPropagation   # exactly what pyrogram 2.x does

    def reply(self, *args, **kwargs):
        self.replies += 1
        return SimpleNamespace(chat=self.chat, id=900 + self.replies)


class ForcedSubscriptionGateTests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.missing = [{"id": "@source", "link": "https://t.me/source", "title": "source"}]
        self.ns = {
            "fs_enabled": lambda: True,
            "FS_OK": {}, "_JK26_FSUB_CTX": __import__("threading").local(),
            "fs_missing": lambda client, uid, use_cache=False: self._missing(client, uid, use_cache),
            "fs_warn": lambda client, message, missing, is_group: self.calls.append((message, is_group)),
        }
        self.ns.setdefault("fs_fast_ok", lambda c, uid: False)
        load_functions(("fs_strict_fresh_missing", "fs_fresh_missing", "fs_private_guard", "fs_group_guard"), self.ns)

    def _missing(self, client, uid, use_cache=False):
        self.calls.append((uid, use_cache))
        return list(self.missing)

    def test_group_media_is_blocked_before_bot_replies(self):
        message = Message("supergroup", text=None, photo=object())
        guard(self.ns["fs_group_guard"], object(), message)
        self.assertTrue(message.blocked)
        self.assertTrue(any(item == (message, True) for item in self.calls))
        self.assertTrue(any(item == (101, False) for item in self.calls))

    def test_private_non_text_message_is_blocked(self):
        message = Message("private", text=None, sticker=object())
        guard(self.ns["fs_private_guard"], object(), message)
        self.assertTrue(message.blocked)
        self.assertTrue(any(item == (message, False) for item in self.calls))

    def test_joined_user_passes_the_same_message_to_bot_handlers(self):
        self.missing = []
        message = Message("supergroup", text="أي رسالة")
        guard(self.ns["fs_group_guard"], object(), message)
        self.assertFalse(message.blocked)
        self.assertFalse(any(isinstance(item, tuple) and item and item[0] is message for item in self.calls))

    def test_group_service_join_event_is_not_misread_as_user_message(self):
        message = Message("supergroup", text=None, new_chat_members=[SimpleNamespace(id=202)])
        guard(self.ns["fs_group_guard"], object(), message)
        self.assertFalse(message.blocked)
        self.assertFalse(any(isinstance(item, tuple) and item and item[0] == 101 for item in self.calls))

    def test_any_service_message_is_never_blocked_so_welcome_always_runs(self):
        for extra in ({"service": "NEW_CHAT_MEMBERS"}, {"empty": True}):
            message = Message("supergroup", text=None, **extra)
            guard(self.ns["fs_group_guard"], object(), message)
            self.assertFalse(message.blocked, extra)

    def test_registered_group_filter_is_not_limited_to_text_or_commands(self):
        for name, expected_filter in (("fs_group_guard", "filters.group"),
                                      ("fs_private_guard", "filters.private")):
            fn = FUNCTIONS[name]
            decorator = ast.unparse(fn.decorator_list[0])
            self.assertIn(expected_filter, decorator)
            self.assertNotIn("filters.text", decorator)
            self.assertNotIn("fs_is_group_command", ast.unparse(fn))

    def test_every_blocked_command_gets_a_fresh_prompt_and_old_one_is_removed(self):
        pending = {}
        last_warn = {}
        clock = SimpleNamespace(value=100.0, time=lambda: clock.value)
        namespace = {
            "FS_PENDING": pending,
            "FS_LAST_WARN": last_warn,
            "FS_PROMPT_LOG": {}, "FS_GROUP_PROMPT_MAX": 3, "FS_GROUP_PROMPT_WINDOW": 120, "FS_GROUP_PROMPT_GAP": 5,

            "FS_LOCK": threading.Lock(),
            "_ftm": clock,
            "fs_text": lambda missing=None: "اشترك في قناة السورس",
            "fs_markup": lambda missing: ("join", tuple(item["id"] for item in missing)),
        }
        load_functions(("fs_warn",), namespace)

        class Client:
            def __init__(self):
                self.deleted = []

            def delete_messages(self, chat_id, msg_id):
                self.deleted.append((chat_id, msg_id))

        client = Client()
        message = Message("supergroup", text="أمر", user_id=808)
        namespace["fs_warn"](client, message, self.missing, True)
        clock.value += 1            # inside the 5s flood guard: no second reply
        namespace["fs_warn"](client, message, self.missing, True)
        self.assertEqual(message.replies, 1)
        clock.value += 5            # a later command is answered again at the bottom of the chat
        namespace["fs_warn"](client, message, self.missing, True)
        self.assertEqual(message.replies, 2)
        self.assertEqual(client.deleted, [(-100, 901)])
        self.assertEqual(len(pending), 1)

    def test_a_user_who_keeps_commanding_is_ignored_after_three_prompts(self):
        clock = SimpleNamespace(value=100.0, time=lambda: clock.value)
        namespace = {
            "FS_PENDING": {}, "FS_LAST_WARN": {}, "FS_LOCK": threading.Lock(), "_ftm": clock,
            "FS_PROMPT_LOG": {}, "FS_GROUP_PROMPT_MAX": 3, "FS_GROUP_PROMPT_WINDOW": 120, "FS_GROUP_PROMPT_GAP": 5,
            "fs_text": lambda missing=None: "اشترك", "fs_markup": lambda missing: "join",
        }
        load_functions(("fs_warn",), namespace)

        class Client:
            def delete_messages(self, *a):
                pass

        message = Message("supergroup", text="شغل", user_id=77)
        for _ in range(6):
            namespace["fs_warn"](Client(), message, self.missing, True)
            clock.value += 6
        self.assertEqual(message.replies, 3)          # 4th..6th inside the 120s window are ignored
        clock.value += 200
        namespace["fs_warn"](Client(), message, self.missing, True)
        self.assertEqual(message.replies, 4)          # window passed: answered again

    def test_plain_prompt_is_sent_when_the_button_message_is_rejected(self):
        pending = {}
        namespace = {
            "FS_PENDING": pending, "FS_LAST_WARN": {}, "FS_LOCK": threading.Lock(),
            "FS_PROMPT_LOG": {}, "FS_GROUP_PROMPT_MAX": 3, "FS_GROUP_PROMPT_WINDOW": 120, "FS_GROUP_PROMPT_GAP": 5,

            "_ftm": SimpleNamespace(time=lambda: 100.0),
            "fs_text": lambda missing=None: "اشترك", "fs_markup": lambda missing: "join",
        }
        load_functions(("fs_warn",), namespace)
        sent = []

        class Msg(Message):
            def reply(self, text, **kwargs):
                if kwargs.get("reply_markup") is not None:
                    raise RuntimeError("BUTTON_URL_INVALID")
                sent.append(text)
                return SimpleNamespace(chat=self.chat, id=77)

        namespace["fs_warn"](object(), Msg("supergroup", text="ايقاف"), self.missing, True)
        self.assertEqual(len(sent), 1)
        self.assertIn("https://t.me/source", sent[0])
        self.assertEqual(len(pending), 1)


class PromptIsSentBeforePropagationStops(unittest.TestCase):
    """Regression: stop_propagation() raises, so fs_warn must run BEFORE it (non-subscribers got no answer)."""

    def setUp(self):
        self.warned = []
        self.missing = [{"id": "@source", "link": "https://t.me/source", "title": "source"}]
        self.ns = {
            "fs_enabled": lambda: True,
            "FS_OK": {}, "_JK26_FSUB_CTX": __import__("threading").local(),
            "fs_missing": lambda client, uid, use_cache=False: list(self.missing),
            "fs_warn": lambda client, message, missing, is_group: self.warned.append((message, is_group)),
            "fs_fail_closed": lambda m, g: self.warned.append(("fail_closed", g)),
        }
        self.ns.setdefault("fs_fast_ok", lambda c, uid: False)
        load_functions(("fs_strict_fresh_missing", "fs_fresh_missing", "fs_private_guard", "fs_group_guard"), self.ns)

    def test_group_non_subscriber_gets_the_prompt_and_is_blocked(self):
        m = Message("supergroup", text="ايقاف")
        guard(self.ns["fs_group_guard"], object(), m)
        self.assertEqual(self.warned, [(m, True)])
        self.assertTrue(m.blocked)

    def test_guard_itself_keeps_chat_silent_even_if_no_wrapper_is_installed(self):
        """Regression: the 26 wrapper is patched in at load time and can miss the guard; the guard must decide."""
        self.ns["fs_prompt_wanted"] = lambda m: (m.text or "") == "ايقاف"
        chat = Message("supergroup", text="اخخخخ مال هتنيك في اي")
        guard(self.ns["fs_group_guard"], object(), chat)
        self.assertEqual(self.warned, [])
        self.assertFalse(chat.blocked)              # chat flows on to protection & the rest of the bot
        cmd = Message("supergroup", text="ايقاف")
        guard(self.ns["fs_group_guard"], object(), cmd)
        self.assertEqual(self.warned, [(cmd, True)])

    def test_private_non_subscriber_gets_the_prompt_and_is_blocked(self):
        m = Message("private", text="/start")
        guard(self.ns["fs_private_guard"], object(), m)
        self.assertEqual(self.warned, [(m, False)])
        self.assertTrue(m.blocked)

    def test_ordinary_group_chat_passes_through_untouched(self):
        src = (ROOT / "bot" / "parts" / "26_ui_bank_enhancements.py").read_text(encoding="utf-8")
        tree = ast.parse(src)
        wanted = {"_jk26_fsub_prompt_requested", "_jk26_wrap_fsub_guard"}
        body = [copy.deepcopy(n) for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in wanted]
        calls = []
        ns = {
            "get_bot_name": lambda: "جوكر", "botUsername": "my_bot",
            "fs_enabled": lambda: True,
            "fs_missing": lambda client, uid, use_cache=False: [{"id": "@source"}],
            "fs_fail_closed": lambda m, g: calls.append("fail_closed"),
            "fs_is_group_command": lambda text: text.split()[0] in {"ايقاف"},
            "_JK26_FSUB_CTX": threading.local(),
        }
        exec(compile(ast.Module(body=body, type_ignores=[]), "26", "exec"), ns)
        wrapped = ns["_jk26_wrap_fsub_guard"](lambda c, m: calls.append("original"), private=False)
        chat = Message("supergroup", text="صباح الخير يا شباب")
        guard(wrapped, object(), chat)
        self.assertFalse(chat.blocked)              # protection etc. still see the message
        self.assertEqual(calls, [])                 # no prompt spam, no bogus "could not verify" notice
        cmd = Message("supergroup", text="ايقاف")
        guard(wrapped, object(), cmd)
        self.assertEqual(calls, ["original"])       # commands go to the real guard (which sends the prompt)


if __name__ == "__main__":
    unittest.main()


class FreshCheckTests(unittest.TestCase):
    def test_command_ignores_cached_member_and_asks_fresh(self):
        import threading
        seen = []
        ctx = threading.local()
        ns = {"FS_OK": {7: (0, "sig")}, "_JK26_FSUB_CTX": ctx}
        ns["fs_missing"] = lambda c, uid: seen.append((uid, dict(ns["FS_OK"]), getattr(ctx, "fresh", False))) or []
        ns["fs_fast_ok"] = lambda c, uid: False         # fast path off (JK_FSUB_FAST=0 or no recent confirmation)
        load_functions(("fs_strict_fresh_missing", "fs_fresh_missing"), ns)
        ns["fs_fresh_missing"](object(), 7)
        self.assertEqual(seen, [(7, {}, True)])         # cache dropped, factory asked to re-check
        self.assertFalse(ctx.fresh)                     # flag reset afterwards

    def test_recent_member_is_answered_instantly_without_a_lookup(self):
        seen = []
        ns = {"FS_OK": {7: (0, "sig")}, "fs_missing": lambda c, uid: seen.append(uid) or [["x"]]}
        ns["fs_fast_ok"] = lambda c, uid: True
        load_functions(("fs_strict_fresh_missing", "fs_fresh_missing"), ns)
        self.assertEqual(ns["fs_fresh_missing"](object(), 7), [])
        self.assertEqual(seen, [])                      # no blocking Telegram/factory call
