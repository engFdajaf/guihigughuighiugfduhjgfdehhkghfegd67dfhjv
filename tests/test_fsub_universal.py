import ast
import copy
import re
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "bot" / "parts"


def load_funcs(path, names, ns):
    tree = ast.parse((PARTS / path).read_text(encoding="utf-8"))
    body = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            node = copy.deepcopy(node)
            node.decorator_list = []
            body.append(node)
        elif isinstance(node, ast.Assign) and any(getattr(t, "id", "") in names for t in node.targets):
            body.append(copy.deepcopy(node))
    exec(compile(ast.Module(body=body, type_ignores=[]), path, "exec"), ns)


class FakeRedis(dict):
    def get(self, key, default=None):
        return dict.get(self, key, default)


class FakeApp:
    def __init__(self):
        self.handlers = []

    def _dec(self, kind):
        def factory(*args, **kwargs):
            def deco(fn):
                self.handlers.append((kind, kwargs.get("group"), fn))
                return fn
            return deco
        return factory

    def __getattr__(self, name):
        if name.startswith("on_"):
            return self._dec(name)
        raise AttributeError(name)


def build(enabled=True, missing=None):
    ns = {
        "_fs_re": re, "get_bot_name": lambda: "جوكر", "botUsername": "my_bot", "hmshelp": "H",
        "JK_CMD_STARTERS": {"حظ", "كنز"},
        "JK_ENT": {"تويت": 1, "لو خيروك": 1, "اعلام": 1, "فزوره": 1},
        "JK_ALIAS_EXTRA": {"كت": "تويت", "كت تويت": "تويت", "علم": "اعلام", "لغز": "فزوره"},
        "JK_GAME_CMD_WORDS": {"كت تويت", "كت", "ديمون", "عواصم", "انا", "تم", "ايموجي"},
        "JK_GROUP_GAMES": ("فزوره", "اعلام"), "JK_GROUP_FUN": ("تويت",),
        "r": FakeRedis(),
        "jk_ent_resolve": lambda t: None,
        "_fen": NS(ChatType=NS(PRIVATE="private")),
        "app": FakeApp(),
        "fs_enabled": lambda: enabled,
        "fs_missing": lambda c, uid: list(missing or []),
        "fs_fast_ok": lambda c, uid: False,
        "fs_fresh_missing": lambda c, uid: list(missing or []),
        "warned": [],
    }
    ns["fs_warn"] = lambda c, m, miss, grp: ns["warned"].append((m.chat.id, m.from_user.id, grp))
    load_funcs("16_forced_sub.py", {
        "FS_CMD_ARGS", "FS_CMD_SHORT", "FS_CMD_MAX_WORDS", "FS_CMD_SHORT_WORDS", "_FS_NORM_DROP", "_FS_NORM_MAP",
        "fs_norm_cmd", "fs_is_group_command", "FS_PLAYBACK_VERBS", "FS_MEDIA_VERBS", "FS_MEDIA_SHORT_VERBS",
        "FS_REPLY_VERBS", "FS_OBJECTS", "FS_OBJECTS_N", "fs_obj_token", "fs_obj_rule", "fs_reply_kind",
        "fs_prompt_wanted"}, ns)
    src = (PARTS / "70_fsub_universal.py").read_text(encoding="utf-8")
    exec(compile(src, "70_fsub_universal.py", "exec"), ns)
    return ns


def msg(text, chat_id=-100, reply=None, caption=None):
    who = None if reply is None else NS(is_self=(reply == "bot"), username="x")
    return NS(text=text, caption=caption, chat=NS(id=chat_id), message_thread_id=None,
              reply_to_message=(NS(from_user=who, id=5) if who else None))


class UniversalTextUsage(unittest.TestCase):
    def setUp(self):
        self.ns = build()

    def uses(self, text, **kw):
        m = msg(text, **kw)
        return self.ns["fs_is_group_command"](text, m)

    def test_cut_and_games_that_used_to_slip_through(self):
        for t in ("كت", "كت تويت", "كت تويت؟", "ديمون", "عواصم", "ايموجي", "علم", "لغز", "اعلام", "تويت", "الكت"):
            self.assertTrue(self.uses(t), t)

    def test_bot_name_prefix_still_counts(self):
        for t in ("جوكر كت", "@my_bot كت تويت", "جوكر عواصم"):
            self.assertTrue(self.uses(t), t)

    def test_command_with_mention_or_number(self):
        self.assertTrue(self.uses("كت تويت 5"))
        self.assertTrue(self.uses("اعلام @user"))

    def test_ambiguous_single_words_stay_chat(self):
        for t in ("انا", "تم", "صباح الخير", "هههههه", "ازيكم يا شباب", "انا رايح الشغل دلوقتي والله يا جماعة"):
            self.assertFalse(self.uses(t), t)

    def test_chat_between_members_is_never_gated(self):
        for t in ("كت", "ديمون", "عواصم"):
            self.assertFalse(self.uses(t, reply="human"), t)

    def test_custom_commands_and_replies(self):
        r = self.ns["r"]
        r["-100:Custom:-100H&text=امري"] = "x"
        r["Custom:H&text=امر عام"] = "x"
        r["كلمه:filter:H-100"] = "type=text"
        r["هلا:filter:H"] = "type=text"
        r["عشوائي:randomFilter:-100H"] = "1"
        for t in ("امري", "امر عام", "كلمه", "هلا", "عشوائي"):
            self.assertTrue(self.uses(t), t)
        self.assertFalse(self.uses("كلمه تانيه خالص"))

    def test_running_game_answers_and_reply_to_bot(self):
        self.assertFalse(self.uses("مصر"))
        self.ns["r"]["-100:jkgame:H"] = "{}"
        self.assertTrue(self.uses("مصر"))
        self.assertFalse(self.uses("مصر", chat_id=-200))
        self.ns["r"].clear()
        self.assertTrue(self.uses("اي حاجه", reply="bot"))

    def test_original_commands_still_work(self):
        for t in ("كتم", "ايقاف", "/start", "شغل عمرو دياب", "قفل الصور"):
            self.assertTrue(self.uses(t), t)
        self.assertFalse(self.uses("/start@other_bot"))

    def test_resolver_aliases(self):
        self.ns["jk_ent_resolve"] = lambda t: "مطور السورس" if t == "مبرمج" else None
        self.assertTrue(self.uses("مبرمج"))


class CallbackAndInlineGate(unittest.TestCase):
    def callback(self, **kw):
        answers = []
        q = NS(from_user=NS(id=7, is_bot=False),
               message=NS(id=9, chat=NS(id=-100, type="supergroup")),
               answer=lambda *a, **k: answers.append((a, k)),
               stopped=False)
        q.stop_propagation = lambda: setattr(q, "stopped", True)
        return q, answers

    def test_subscriber_press_passes(self):
        ns = build(missing=[])
        q, answers = self.callback()
        ns["fs70_callback_guard"](None, q)
        self.assertFalse(q.stopped)
        self.assertEqual(answers, [])

    def test_gate_disabled_passes(self):
        ns = build(enabled=False, missing=[{"id": "@c"}])
        q, _ = self.callback()
        ns["fs70_callback_guard"](None, q)
        self.assertFalse(q.stopped)

    def test_verification_error_fails_closed(self):
        ns = build()
        ns["fs_missing"] = lambda c, uid: (_ for _ in ()).throw(RuntimeError("boom"))
        q, answers = self.callback()
        ns["fs70_callback_guard"](None, q)
        self.assertTrue(q.stopped)
        self.assertTrue(answers)

    def test_guards_registered_before_every_other_handler(self):
        ns = build()
        kinds = {(k, g) for k, g, _ in ns["app"].handlers}
        self.assertIn(("on_callback_query", -1000000000000000002), kinds)
        self.assertIn(("on_inline_query", -1000000000000000002), kinds)

    def test_inline_query_blocked_for_non_subscriber(self):
        ns = build(missing=[{"id": "@c"}])
        calls = []
        iq = NS(from_user=NS(id=7, is_bot=False), stopped=False,
                answer=lambda *a, **k: calls.append((a, k)))
        iq.stop_propagation = lambda: setattr(iq, "stopped", True)
        ns["fs70_inline_guard"](None, iq)
        self.assertTrue(iq.stopped)
        self.assertEqual(calls[0][0][0], [])
        self.assertTrue(calls[0][1]["switch_pm_text"])

    def test_inline_query_passes_for_subscriber(self):
        ns = build(missing=[])
        iq = NS(from_user=NS(id=7, is_bot=False), stopped=False, answer=lambda *a, **k: None)
        iq.stop_propagation = lambda: setattr(iq, "stopped", True)
        ns["fs70_inline_guard"](None, iq)
        self.assertFalse(iq.stopped)


if __name__ == "__main__":
    unittest.main()
