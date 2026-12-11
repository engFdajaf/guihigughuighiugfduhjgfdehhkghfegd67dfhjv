import ast, asyncio, os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Redis:
    def __init__(self): self.d = {}; self.s = {}
    def get(self, k): return self.d.get(k)
    def set(self, k, v, **kw): self.d[k] = v
    def delete(self, *ks):
        for k in ks: self.d.pop(k, None)
    def srem(self, k, v): self.s.get(k, set()).discard(v)
    def sadd(self, k, v): self.s.setdefault(k, set()).add(v)
    def smembers(self, k): return set(self.s.get(k, set()))


class Client:
    me = types.SimpleNamespace(id=99)
    def __init__(self): self.sent = []
    def send_message(self, chat, text, **kw): self.sent.append((chat, text)); return "sent"
    def get_chat(self, cid): return "chat"


class Status:
    MEMBER = "member"; ADMINISTRATOR = "admin"


def real_get_bot_status():
    """get_bot_status الحقيقية من 07 (من غير ما نشغّل الملف كله)."""
    src = open(os.path.join(ROOT, "bot/parts/07_games.py"), encoding="utf-8").read()
    for node in ast.parse(src).body:
        if isinstance(node, ast.FunctionDef) and node.name == "get_bot_status":
            return ast.get_source_segment(src, node)
    raise AssertionError("get_bot_status not found in 07")


def load():
    r = Redis()
    dev = []
    def orig_notify(c, text, **kw): dev.append(text); return True
    async def orig_notify_async(c, text, **kw): dev.append(text); return True
    g = {"r": r, "hmshelp": "h", "ChatMemberStatus": Status, "jk_dev_notify": orig_notify,
         "jk_dev_notify_async": orig_notify_async, "jk_activation": lambda c, m: None,
         "InlineKeyboardMarkup": lambda x: x, "InlineKeyboardButton": lambda *a, **k: None,
         "ChatMembersFilter": types.SimpleNamespace(ADMINISTRATORS=1)}
    exec(real_get_bot_status(), g)
    exec(compile(open(os.path.join(ROOT, "bot/parts/95_silence_perm_notices.py"), encoding="utf-8").read(), "95", "exec"), g)
    return g, r, dev


def event(status, **priv):
    base = dict(can_manage_chat=True, can_delete_messages=True, can_restrict_members=True,
                can_pin_messages=True, can_invite_users=True)
    base.update(priv)
    new = types.SimpleNamespace(status=status, user=types.SimpleNamespace(id=99),
                                privileges=types.SimpleNamespace(**base))
    return types.SimpleNamespace(
        new_chat_member=new,
        chat=types.SimpleNamespace(id=-100, title="G", username=None),
        from_user=types.SimpleNamespace(id=1, mention="U", username="u"))


class T(unittest.TestCase):
    def test_permission_cut_is_silent_but_still_disables(self):
        g, r, dev = load(); c = Client()
        r.set("-100:enable:h", 1); r.sadd("enablelist:h", -100)
        g["get_bot_status"](c, event(Status.ADMINISTRATOR, can_pin_messages=False), "«")
        self.assertEqual(c.sent, [])                      # مفيش رسالة في المجموعة
        self.assertEqual(dev, [])                         # ومفيش اشعار للمطور
        self.assertIsNone(r.get("-100:enable:h"))         # والتعطيل اتعمل فعلا

    def test_demoted_to_member_group_message_silent_dev_notice_kept(self):
        g, r, dev = load(); c = Client()
        r.set("-100:enable:h", 1)
        g["get_bot_status"](c, event(Status.MEMBER), "«")
        self.assertEqual(c.sent, [])
        self.assertEqual(len(dev), 1)
        self.assertIn("قام بتنزيل البوت من الأدمن", dev[0])
        self.assertIsNone(r.get("-100:enable:h"))

    def test_activation_notice_unchanged(self):
        g, r, dev = load(); c = Client()
        c.get_chat = lambda cid: types.SimpleNamespace(invite_link=None)
        ev = event(Status.ADMINISTRATOR)
        ev.chat.get_members = lambda **kw: []
        g["get_bot_status"](c, ev, "«")
        self.assertEqual(len(dev), 1)
        self.assertIn("تم تفعيل البوت بمجموعة جديدة", dev[0])
        self.assertEqual(r.get("-100:enable:h"), 1)

    def test_other_dev_notices_pass_and_async(self):
        g, _, dev = load(); c = Client()
        self.assertTrue(g["jk_dev_notify"](c, "« قام بطرد البوت من المجموعة"))
        self.assertEqual(len(dev), 1)
        self.assertTrue(g["jk_dev_notify"](c, "x قام بتعديل صلاحية البوت بمجموعة : y"))
        self.assertTrue(asyncio.run(g["jk_dev_notify_async"](c, "قام بتعديل صلاحية البوت بمجموعة")))
        self.assertEqual(len(dev), 1)
        asyncio.run(g["jk_dev_notify_async"](c, "رسالة عادية"))
        self.assertEqual(len(dev), 2)

    def test_quiet_client_passes_everything_else(self):
        g, _, _ = load(); c = Client()
        q = g["_JK95QuietClient"](c)
        self.assertEqual(q.me.id, 99)
        self.assertEqual(q.send_message(1, "اهلا"), "sent")
        self.assertIsNone(q.send_message(1, "« تم تعطيل المجموعة تلقائياً\n"))
        self.assertEqual(c.sent, [(1, "اهلا")])


if __name__ == "__main__":
    unittest.main()
