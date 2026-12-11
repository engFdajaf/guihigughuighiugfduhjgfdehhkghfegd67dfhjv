import os, unittest
from types import SimpleNamespace as NS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(status, can_restrict, mods=(), admins=(), fail=False):
    calls = []
    def get_chat_member(cid, uid):
        calls.append(uid)
        if fail:
            raise RuntimeError("no")
        return NS(status=status, privileges=NS(can_restrict_members=can_restrict))
    ns = {"app": NS(get_chat_member=get_chat_member),
          "ChatMemberStatus": NS(OWNER="owner", ADMINISTRATOR="admin"),
          "mod_pls": lambda u, c: u in mods, "admin_pls": lambda u, c: u in admins or u in mods}
    with open(os.path.join(ROOT, "bot/parts/03_moderation.py"), encoding="utf-8") as f:
        code = f.read()
    exec(compile(code[code.index("# >>> ban_pls"):code.index("# <<< ban_pls")], "03-block", "exec"), ns)
    return ns, calls


class T(unittest.TestCase):
    def test_admin_with_right(self):
        ns, _ = load("admin", True, admins=(1,))
        self.assertTrue(ns["ban_pls"](1, -5))

    def test_admin_without_right(self):
        ns, _ = load("admin", False, admins=(1,))
        self.assertFalse(ns["ban_pls"](1, -5))

    def test_group_owner_and_mod_and_member(self):
        ns, _ = load("owner", False, admins=(1,))
        self.assertTrue(ns["ban_pls"](1, -5))
        ns, calls = load("admin", False, mods=(2,))
        self.assertTrue(ns["ban_pls"](2, -5)); self.assertEqual(calls, [])   # المدير مايسألش تليجرام
        self.assertFalse(ns["ban_pls"](3, -5))

    def test_telegram_failure_denies_and_is_not_cached(self):
        ns, calls = load("admin", True, admins=(1,), fail=True)
        self.assertFalse(ns["ban_pls"](1, -5)); self.assertFalse(ns["ban_pls"](1, -5))
        self.assertEqual(len(calls), 2)


if __name__ == "__main__":
    unittest.main()
