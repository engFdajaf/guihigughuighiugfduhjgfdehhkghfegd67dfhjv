import asyncio, os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Msg:
    def __init__(self, text="", uid=5, reply_to=None, chat=1, fail=False):
        self.text, self.caption = text, None
        self.from_user = types.SimpleNamespace(id=uid)
        self.reply_to_message = reply_to
        self.chat = types.SimpleNamespace(id=chat)
        self.out, self.fwd, self.fail, self.id = [], [], fail, 7

    async def reply(self, t, quote=None, **kw): self.out.append((t, quote))
    async def forward(self, to):
        self.fwd.append(to); return types.SimpleNamespace(id=100 + len(self.fwd))
    async def copy(self, to):
        if self.fail: raise RuntimeError("blocked " + "x" * 200)
        self.fwd.append(to)


def load():
    store = {}
    db = types.SimpleNamespace(get=lambda k, d=None: store.get(k, d), put=lambda k, v: store.__setitem__(k, v),
                               admin_ids=lambda: [1, 2])
    ns = {"db": db}
    src = open(os.path.join(ROOT, "factory/handlers/contact.py"), encoding="utf-8").read().replace("from .. import db\n", "")
    exec(compile(src, "contact", "exec"), ns)
    return ns, store


class Contact(unittest.TestCase):
    def test_relay_forward_only_and_skip_commands(self):
        ns, _ = load()
        m = Msg("مرحبا"); asyncio.run(ns["relay"](None, m))
        self.assertEqual(m.fwd, [1, 2]); self.assertEqual(m.out, [])        # تحويل بس ومفيش رد للمستخدم
        m = Msg("/foo"); asyncio.run(ns["relay"](None, m)); self.assertEqual(m.fwd, [])

    def test_admin_reply_messages(self):
        ns, store = load()
        store["cmap:1:50"] = "42"
        rep = Msg("شكرا", reply_to=types.SimpleNamespace(id=50), chat=1)
        self.assertTrue(asyncio.run(ns["admin_reply"](None, rep)))
        self.assertEqual(rep.out, [("✅ تم ارسال ردك للمستخدم", True)])
        bad = Msg("x", reply_to=types.SimpleNamespace(id=50), chat=1, fail=True)
        asyncio.run(ns["admin_reply"](None, bad))
        self.assertTrue(bad.out[0][0].startswith("❌ ما قدرت اوصل الرد: blocked"))
        self.assertLessEqual(len(bad.out[0][0]), len("❌ ما قدرت اوصل الرد: ") + 100)

    def test_toggle_texts(self):
        ns, _ = load()
        self.assertEqual((ns["ON_MSG"], ns["OFF_MSG"]), ("✅ تم تفعيل التواصل", "✅ تم تعطيل التواصل"))


if __name__ == "__main__":
    unittest.main()
