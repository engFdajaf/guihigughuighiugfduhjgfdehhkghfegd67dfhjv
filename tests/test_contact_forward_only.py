import os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class R:
    def __init__(self): self.d = {"hbotowner": "77"}
    def get(self, k): return self.d.get(k)
    def set(self, k, v, **kw): self.d[k] = v


def load(on=True, skip=False):
    r = R()
    g = {"hmshelp": "h", "r": r, "_dv_val": lambda k: on if k.endswith("ContactOn") else None,
         "wsdb": types.SimpleNamespace(get=lambda k: skip)}
    exec(compile(open(os.path.join(ROOT, "bot/parts/83_contact_forward_only.py"), encoding="utf-8").read(), "83", "exec"), g)
    return g, r


class Msg:
    def __init__(self, bot=False, text='x'):
        self.text = text
        self.from_user = types.SimpleNamespace(is_bot=bot, id=1); self.fwd, self.replies = [], []
    def forward(self, to): self.fwd.append(to); return types.SimpleNamespace(id=5)
    def reply(self, *a, **k): self.replies.append(a)


class Client:
    def __init__(self): self.sent = []
    def send_message(self, *a, **k): self.sent.append(a)


class T(unittest.TestCase):
    def test_forward_only(self):
        g, r = load(); m, c = Msg(), Client()
        g["_dv_user_contact"](c, m, 42)
        self.assertEqual((m.fwd, m.replies, c.sent), ([77], [], []))
        self.assertEqual(r.get("h:dvc:77:5"), 42)

    def test_off_bot_or_skipped(self):
        for kw, bot in (({"on": False}, False), ({}, True), ({"skip": True}, False)):
            g, r = load(**kw); m = Msg(bot)
            g["_dv_user_contact"](Client(), m, 1)
            self.assertEqual(m.fwd, [])

    def test_buttons_forwarded_but_slash_not(self):
        g, r = load()
        for txt, n in (("• السورس •", 1), ("السورس", 1), ("• صراحه •", 1), ("/start", 0)):
            m = Msg(text=txt); g["_dv_user_contact"](Client(), m, 1)
            self.assertEqual(len(m.fwd), n, txt)


if __name__ == "__main__":
    unittest.main()
