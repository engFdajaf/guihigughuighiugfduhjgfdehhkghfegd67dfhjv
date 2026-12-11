import asyncio, os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OLD = ("« من「 [Joker](tg://user?id=1) 」\n« يوزره : @j\n« ايديه : `1`\n\n« تم تفعيل البوت بمجموعة جديدة :\n\n"
       "« اسم المجموعة : Black Berry\n« يوزر المجموعة : مافيه\n« ايدي المجموعة : `-1004408754585`\n« عدد المجموعات الآن : 21\n\n")


class Redis:
    def __init__(self): self.d = {}
    def get(self, k): return self.d.get(k)
    def set(self, k, v, **kw): self.d[k] = v


class Client:
    def __init__(self): self.sent = []
    def send_message(self, chat, text, **kw): self.sent.append((chat, text, kw.get('reply_markup')))


def load(dest=None):
    r = Redis()
    if dest: r.d["h:NotifyDest"] = dest
    group_calls = []
    def orig(c, text, **kw):
        c.send_message(-100, text, **kw); return True
    async def orig_async(c, text, **kw):
        c.send_message(-100, text, **kw); return True
    class App:
        def on_message(self, *a, **k): return lambda f: f
    g = {"hmshelp": "h", "r": r, "app": App(), "filters": types.SimpleNamespace(text=1),
         "jk_dev_notify": orig, "jk_dev_notify_async": orig_async,
         "jk_owner_id": lambda: 555, "devp_pls": lambda i, c: i == 1}
    exec(compile(open(os.path.join(ROOT, "bot/parts/82_notify_routing.py"), encoding="utf-8").read(), "82", "exec"), g)
    return g, r


class T(unittest.TestCase):
    def test_new_format(self):
        g, _ = load()
        out = g["jk82_format"](OLD)
        self.assertEqual(out, "تم تفعيل محادثة جديدة تلقائياً واصبحت 21 محادثة\nNew Group : Black Berry\n"
                              "Id : `-1004408754585`\nBy : [Joker](tg://user?id=1)")
        btn = types.SimpleNamespace(inline_keyboard=[[types.SimpleNamespace(url="https://t.me/+abc")]])
        self.assertIn("New Group : [Black Berry](https://t.me/+abc)\n", g["jk82_format"](OLD, btn))
        pub = OLD.replace("يوزر المجموعة : مافيه", "يوزر المجموعة : @hfhdhsyehc")
        self.assertIn("[Black Berry](https://t.me/hfhdhsyehc)", g["jk82_format"](pub))
        self.assertEqual(g["jk82_format"]("شخص جديد دخل للبوت"), "شخص جديد دخل للبوت")

    def test_default_both(self):
        g, _ = load(); c = Client()
        self.assertTrue(g["jk_dev_notify"](c, OLD))
        self.assertEqual([x[0] for x in c.sent], [-100, 555])
        self.assertEqual(c.sent[0][1], OLD)
        self.assertTrue(c.sent[1][1].startswith("تم تفعيل محادثة"))
        c2 = Client(); g["jk_dev_notify"](c2, OLD, reply_markup="BTN")
        self.assertEqual([x[2] for x in c2.sent], ["BTN", None])
        self.assertIn("New Group : Black Berry\n", c2.sent[1][1])

    def test_private_only_and_group_only(self):
        g, _ = load("private"); c = Client(); g["jk_dev_notify"](c, "x")
        self.assertEqual([x[0] for x in c.sent], [555])
        g, _ = load("group"); c = Client(); g["jk_dev_notify"](c, "x")
        self.assertEqual([x[0] for x in c.sent], [-100])

    def test_async_both(self):
        g, _ = load(); c = Client()
        c.send_message = lambda chat, text, **kw: c.sent.append((chat, text))
        async def send(chat, text, **kw): c.sent.append((chat, text))
        class AC(Client):
            async def send_message(self, chat, text, **kw): self.sent.append((chat, text))
        ac = AC()
        g["jk_dev_notify_async"].__globals__["_JK82_orig_notify_async"] = lambda c_, t, **k: asyncio.sleep(0, True)
        self.assertTrue(asyncio.run(g["jk_dev_notify_async"](ac, OLD)))
        self.assertEqual([x[0] for x in ac.sent], [555])

    def test_command_sets_dest_for_dev_only(self):
        g, r = load()
        class M:
            def __init__(s, uid, t): s.text, s.from_user, s.chat, s.rep, s.stop = t, types.SimpleNamespace(id=uid), types.SimpleNamespace(id=9), [], False
            def reply(s, t, quote=False): s.rep.append(t)
            def stop_propagation(s): s.stop = True
        m = M(2, "اشعارات الخاص"); g["jk82_set_dest"](None, m)
        self.assertEqual((r.get("h:NotifyDest"), m.rep), (None, []))
        m = M(1, "اشعارات الخاص"); g["jk82_set_dest"](None, m)
        self.assertEqual(r.get("h:NotifyDest"), "private"); self.assertTrue(m.stop)


if __name__ == "__main__":
    unittest.main()
