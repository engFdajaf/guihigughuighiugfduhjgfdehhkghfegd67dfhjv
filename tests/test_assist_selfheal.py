import os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(sess=True, boots=None):
    store = {"HELM:AssistSession": "s"} if sess else {}
    state = {"ready": False, "n": 0}
    results = list(boots or [])

    def boot():
        state["n"] += 1
        ok, msg = results.pop(0) if results else (False, "x")
        state["ready"] = ok
        return ok, msg
    ns = {"hmshelp": "HELM", "r": types.SimpleNamespace(get=lambda k: store.get(k)),
          "jk_assist_ready": lambda: state["ready"], "jk_assist_boot": boot,
          "jk_cmd_play": lambda *a, **k: "played"}
    src = open(os.path.join(ROOT, "bot/parts/114_assist_selfheal.py"), encoding="utf-8").read()
    src = src.replace("_t114.Thread(target=_jk114_watch, daemon=True).start()", "pass")
    exec(compile(src, "114", "exec"), ns)
    return ns, state


class Heal(unittest.TestCase):
    def test_retries_and_recovers(self):
        ns, st = load(boots=[(True, "")])
        self.assertTrue(ns["jk114_heal"](force=True)); self.assertEqual(st["n"], 1)

    def test_play_triggers_heal(self):
        ns, st = load(boots=[(True, "")])
        self.assertEqual(ns["jk_cmd_play"](None, None, "q", False), "played"); self.assertEqual(st["n"], 1)

    def test_no_session_no_boot(self):
        ns, st = load(sess=False)
        self.assertFalse(ns["jk114_heal"](force=True)); self.assertEqual(st["n"], 0)

    def test_dead_session_not_retried(self):
        ns, st = load(boots=[(False, "AUTH_KEY_UNREGISTERED")])
        ns["jk114_heal"](force=True); ns["_JK114_STATE"]["last"] = 0
        ns["jk114_heal"](force=True); self.assertEqual(st["n"], 1)


if __name__ == "__main__":
    unittest.main()
