import unittest
from pathlib import Path


class GroupcallInvalid(Exception):
    pass


class Other(Exception):
    pass


def _ns(play_effects):
    state = {"calls": 0, "resets": 0, "alerts": []}
    effects = list(play_effects)

    def orig_play(cid, item, un):
        state["calls"] += 1
        eff = effects.pop(0)
        if isinstance(eff, Exception):
            raise eff
        return eff

    class Calls:
        def __init__(self):
            self._cache = {}
            self._app = type("A", (), {})()
            self._app._full_chat_cache = {-1001: "stale"}

    calls = Calls()

    async def stop_chat(cid):
        state["resets"] += 1

    ns = {
        "JK_ASSIST": {"calls": calls},
        "jk_run": lambda coro, t=0: __import__("asyncio").run(coro),
        "_stop_chat": stop_chat,
        "jk_play_safe": orig_play,
        "jk_clean_err": lambda e: str(e),
        "jk_support_text": lambda extra="": "حدث خطأ" + ("\n" + extra if extra else ""),
        "jk_dev_alert": lambda key, title, details, every=900: state["alerts"].append(key) or True,
    }
    src = Path(__file__).resolve().parents[1] / "bot" / "parts" / "47_groupcall_invalid_fix.py"
    exec(compile(src.read_text(encoding="utf-8"), str(src), "exec"), ns)
    ns["_GC_RETRY_DELAY"] = 0
    return ns, state, calls


class GroupcallInvalidTests(unittest.TestCase):
    def test_retry_succeeds_after_reset(self):
        ns, st, calls = _ns([GroupcallInvalid("GROUPCALL_INVALID"), "ok"])
        self.assertEqual(ns["jk_play_safe"](-1001, {}, None), "ok")
        self.assertEqual(st["resets"], 1)
        self.assertNotIn(-1001, calls._app._full_chat_cache)

    def test_persistent_failure_becomes_no_active_call(self):
        ns, st, _ = _ns([GroupcallInvalid("x")] * 3)
        with self.assertRaises(Exception) as cm:
            ns["jk_play_safe"](-1001, {}, None)
        self.assertEqual(type(cm.exception).__name__, "NoActiveGroupCall")

    def test_other_errors_pass_through(self):
        ns, st, _ = _ns([Other("boom")])
        with self.assertRaises(Other):
            ns["jk_play_safe"](-1001, {}, None)
        self.assertEqual(st["resets"], 0)

    def test_no_english_error_text_or_dev_alert(self):
        ns, st, _ = _ns([])
        raw = Other('Telegram says: [400 Bad Request] - [400 GROUPCALL_INVALID] (caused by "phone.JoinGroupCall")')
        self.assertNotRegex(ns["jk_clean_err"](raw), "[A-Za-z]{3}")
        self.assertNotRegex(ns["jk_support_text"]("Telegram says: [400 X]"), "[A-Za-z]{3}")
        ns["jk_dev_alert"]("assist-play:GroupcallInvalid", "t", "d")
        ns["jk_dev_alert"]("assist-join:1", "t", "d")
        self.assertEqual(st["alerts"], [])
        ns["jk_dev_alert"]("assist-boot", "t", "d")
        self.assertEqual(st["alerts"], ["assist-boot"])


if __name__ == "__main__":
    unittest.main()
