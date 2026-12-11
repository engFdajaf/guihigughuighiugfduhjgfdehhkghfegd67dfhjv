import os, sys, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load():
    pg = types.ModuleType("pyrogram"); pg.__path__ = []
    raw = types.ModuleType("pyrogram.raw"); raw.__path__ = []
    fn = types.ModuleType("pyrogram.raw.functions"); fn.Ping = lambda ping_id: ("ping", ping_id)
    sys.modules.update({"pyrogram": pg, "pyrogram.raw": raw, "pyrogram.raw.functions": fn})
    class App:
        def on_message(self, *a, **k): return lambda f: f
    g = {"app": App(), "filters": types.SimpleNamespace(group=1, text=1)}
    exec(compile(open(os.path.join(ROOT, "bot/parts/78_ping.py"), encoding="utf-8").read(), "78", "exec"), g)
    return g


class Client:
    def __init__(self, fail=False): self.calls, self.fail = [], fail
    def invoke(self, x):
        if self.fail: raise RuntimeError("x")
        self.calls.append(x)
    def get_me(self): self.calls.append("me")


class Msg:
    def __init__(self, text):
        self.text, self.replies, self.stopped = text, [], False
    def reply(self, t, quote=False): self.replies.append(t)
    def stop_propagation(self): self.stopped = True


class PingTests(unittest.TestCase):
    def test_format_and_single_ping(self):
        g = load(); c = Client(); m = Msg("بنج")
        g["jk78_ping"](c, m)
        self.assertEqual(len(c.calls), 1)
        self.assertRegex(m.replies[0], r"^🏓 PONG!!\n⚡ \d+\.\d{3} ms$")
        self.assertTrue(m.stopped)

    def test_other_text_ignored(self):
        g = load(); c = Client(); m = Msg("بنجر")
        g["jk78_ping"](c, m)
        self.assertEqual((c.calls, m.replies, m.stopped), ([], [], False))

    def test_falls_back_then_gives_up(self):
        g = load(); c = Client(fail=True); m = Msg("ping")
        g["jk78_ping"](c, m)
        self.assertEqual(c.calls, ["me"]); self.assertEqual(len(m.replies), 1)


if __name__ == "__main__":
    unittest.main()
