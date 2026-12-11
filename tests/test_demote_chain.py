import os, types, unittest, re, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load():
    ns = {"app": types.SimpleNamespace(on_callback_query=lambda *a, **k: (lambda f: f)), "filters": types.SimpleNamespace(regex=lambda p: None)}
    with open(os.path.join(ROOT, "bot/parts/60_demote_chain.py"), encoding="utf-8") as f:
        exec(compile(f.read(), "60", "exec"), ns)
    return ns

def U(i, bot=False): return types.SimpleNamespace(id=i, is_bot=bot)

class Chain(unittest.TestCase):
    def test_bot_promoted_by_x_goes_before_x(self):
        ns = load(); ME = 1
        x, purge, other = U(10), U(20, True), U(30)
        members = [(x, ME), (purge, 10), (other, ME)]       # bot رفع X وother ؛ X رفع بوت التصفية
        order = [u.id for u in ns["jk60_order"](members, ME, 99, lambda u, pb: False)]
        self.assertEqual(order[0], 20)                      # البوت الاعمق الاول
        self.assertLess(order.index(20), order.index(10))   # وX بعده
        self.assertEqual(set(order), {10, 20, 30})

    def test_deep_chain_and_exclusions(self):
        ns = load(); ME = 1
        a, b, c3, issuer, me = U(2), U(3), U(4, True), U(99), U(1, True)
        members = [(a, ME), (b, 2), (c3, 3), (issuer, ME), (me, None)]
        order = [u.id for u in ns["jk60_order"](members, ME, 99, lambda u, pb: False)]
        self.assertEqual(order, [4, 3, 2])                  # الاعمق للاقل، من غير البوت نفسه وصاحب الامر

    def test_skip_bots_issuer_promoted(self):
        ns = load(); ME = 1
        keepbot, purge = U(5, True), U(6, True)
        members = [(keepbot, 99), (purge, 10), (U(10), ME)]
        skip = lambda u, pb: u.is_bot and pb == 99
        order = [u.id for u in ns["jk60_order"](members, ME, 99, skip)]
        self.assertNotIn(5, order); self.assertIn(6, order)

    def test_button_only_demotes_never_bans(self):
        with open(os.path.join(ROOT, "bot/parts/60_demote_chain.py"), encoding="utf-8") as f: src = f.read()
        self.assertIn("jk_demote_admin(c, cid, u.id)", src)
        self.assertNotIn("ban_chat_member", src); self.assertNotIn("jk_ap_flow", src)

    def test_handler_group_is_unique(self):
        users = []
        for p in glob.glob(os.path.join(ROOT, "bot", "parts", "*.py")) + [os.path.join(ROOT, "bot", "hooks.py")]:
            with open(p, encoding="utf-8") as f:
                if re.search(r"group\s*=\s*-1667\b", f.read()): users.append(os.path.basename(p))
        self.assertEqual(users, ["60_demote_chain.py"])

if __name__ == "__main__":
    unittest.main()
