import os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class RPCError(Exception): pass
class ChatAdminRequired(RPCError): pass
class UserAdminInvalid(RPCError): pass
class BadRequest(RPCError): pass
class FloodWait(RPCError): pass


def load(admin=True):
    g = {"admin_pls": lambda u, c: admin, "get_bot_name": lambda: "لولا"}
    for fn in ("97_bot_rights_first.py", "98_mod_error_replies.py"):
        src = open(os.path.join(ROOT, "bot/parts", fn), encoding="utf-8").read()
        if fn.startswith("97"):  # بنحمّل الدوال بس من غير handler
            g.update({"app": types.SimpleNamespace(on_message=lambda *a, **k: (lambda f: f)),
                      "filters": types.SimpleNamespace(group=1, text=1),
                      "ChatMemberStatus": types.SimpleNamespace(OWNER="O", ADMINISTRATOR="A")})
        exec(compile(src, fn, "exec"), g)
    return g


class M:
    id = 7
    def __init__(self, text, reply=True, bot=False):
        self.text = text; self.reply_to_message = object() if reply else None
        self.from_user = types.SimpleNamespace(id=1, is_bot=bot); self.chat = types.SimpleNamespace(id=-5); self.out = []
    def reply(self, t, **kw): self.out.append(t)


def handler(g, m, exc):
    def restrict(self, *a, **k): raise exc
    w = g["jk98_wrap"](restrict)
    def cmd(c, m):             # نفس شكل handlers البوت: متغير اسمه m
        return w(c, 1, 2)
    return cmd


class T(unittest.TestCase):
    def go(self, text, exc, **kw):
        g = load(kw.pop("admin", True)); m = M(text, **kw)
        with self.assertRaises(type(exc)):
            handler(g, m, exc)(object(), m)     # الخطأ بيتكمل
        return m.out

    def test_texts(self):
        self.assertEqual(self.go("تقييد", ChatAdminRequired()), ["لا املك الصلاحيه لفعل هذا ✨"])
        self.assertEqual(self.go("حظر @x", UserAdminInvalid()), ["لا يمكنني تنفيذ هذا الامر على مشرف ✨"])
        self.assertEqual(self.go("طرد", BadRequest()), ["تعذر تنفيذ الامر ✨"])
        self.assertEqual(self.go("لولا تقييد", ChatAdminRequired()), ["لا املك الصلاحيه لفعل هذا ✨"])

    def test_no_reply_cases(self):
        self.assertEqual(self.go("تقييد", FloodWait()), [])                      # مش بنرد على FloodWait
        self.assertEqual(self.go("تقييد", ChatAdminRequired(), admin=False), [])  # عضو عادي
        self.assertEqual(self.go("مرحبا", ChatAdminRequired()), [])               # مش امر اشراف (حظر/طرد تلقائي)
        self.assertEqual(self.go("تقييد", ChatAdminRequired(), bot=True), [])
        g = load(); m = M("تقييد")
        with self.assertRaises(ValueError):                                       # مش خطأ تيليجرام
            handler(g, m, ValueError())(object(), m)
        self.assertEqual(m.out, [])

    def test_once_per_message_and_success_passthrough(self):
        g = load(); m = M("تقييد"); h = handler(g, m, ChatAdminRequired())
        for _ in range(2):
            with self.assertRaises(ChatAdminRequired): h(object(), m)
        self.assertEqual(len(m.out), 1)
        ok = g["jk98_wrap"](lambda self, *a, **k: "fine")
        self.assertEqual(ok(object(), 1), "fine")


if __name__ == "__main__":
    unittest.main()
