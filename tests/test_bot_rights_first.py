import os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Stop(Exception): pass
StopPropagation = type("StopPropagation", (Exception,), {})


def load(status="ADMIN", can_restrict=False, admin=True, fail=False):
    class App:
        def on_message(self, *a, **k): return lambda f: f
    calls = []
    class C:
        me = types.SimpleNamespace(id=9)
        def get_chat_member(self, cid, uid):
            calls.append(uid)
            if fail: raise RuntimeError("x")
            return types.SimpleNamespace(status=status, privileges=types.SimpleNamespace(can_restrict_members=can_restrict))
    g = {"app": App(), "filters": types.SimpleNamespace(group=1, text=1), "ChatMemberStatus": types.SimpleNamespace(OWNER="OWNER", ADMINISTRATOR="ADMIN"),
         "admin_pls": lambda u, c: admin, "get_bot_name": lambda: "لولا"}
    exec(compile(open(os.path.join(ROOT, "bot/parts/97_bot_rights_first.py"), encoding="utf-8").read(), "97", "exec"), g)
    return g, C(), calls


class M:
    def __init__(self, text, reply=True, bot=False):
        self.text = text; self.reply_to_message = object() if reply else None
        self.from_user = types.SimpleNamespace(id=1, is_bot=bot); self.chat = types.SimpleNamespace(id=-5)
        self.out = []; self.stopped = False
    def reply(self, t, **kw): self.out.append(t)
    def stop_propagation(self): self.stopped = True; raise StopPropagation()


def run(g, c, m):
    try: g["jk97_gate"](c, m)
    except StopPropagation: pass


class T(unittest.TestCase):
    def test_bot_without_right_replies_first(self):
        for txt in ("حظر", "تقييد", "طرد", "حظر @x", "الغاء الحظر", "رفع القيود", "لولا حظر"):
            g, c, _ = load(can_restrict=False); m = M(txt); run(g, c, m)
            self.assertEqual(m.out, ["لا املك الصلاحيه لفعل هذا ✨"], txt); self.assertTrue(m.stopped)
        g, c, _ = load(can_restrict=False); m = M("مسح المحظورين", reply=False); run(g, c, m)
        self.assertEqual(m.out, ["لا املك الصلاحيه لفعل هذا ✨"])

    def test_bot_not_admin(self):
        g, c, _ = load(status="MEMBER"); m = M("حظر"); run(g, c, m)
        self.assertEqual(len(m.out), 1)

    def test_pass_through(self):
        g, c, _ = load(can_restrict=True); m = M("حظر"); run(g, c, m); self.assertEqual(m.out, [])
        g, c, _ = load(status="OWNER", can_restrict=False); m = M("حظر"); run(g, c, m); self.assertEqual(m.out, [])
        g, c, _ = load(fail=True); m = M("حظر"); run(g, c, m); self.assertEqual(m.out, [])   # تيليجرام ما ردش
        g, c, calls = load(admin=False); m = M("حظر"); run(g, c, m); self.assertEqual((m.out, calls), ([], []))  # عضو عادي
        for txt, rep in (("حظر", False), ("حظر كتير جدا", True), ("مرحبا", True), ("حظرني", True), ("طرد البوتات x", True)):
            g, c, _ = load(); m = M(txt, reply=rep); run(g, c, m); self.assertEqual(m.out, [], txt)
        g, c, _ = load(); m = M("حظر", bot=True); run(g, c, m); self.assertEqual(m.out, [])


if __name__ == "__main__":
    unittest.main()
