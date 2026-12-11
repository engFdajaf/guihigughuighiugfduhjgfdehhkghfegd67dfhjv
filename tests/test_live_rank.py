import enum, os, sys, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class St(enum.Enum):
    OWNER = 1; ADMINISTRATOR = 2; MEMBER = 3

class Member:
    def __init__(self, status, promote=False):
        self.status = status
        self.privileges = types.SimpleNamespace(can_promote_members=promote)

def load(members):
    ns = {"ChatMemberStatus": St, "mod_pls": lambda i, c: False, "owner_pls": lambda i, c: False,
          "app": types.SimpleNamespace(get_chat_member=lambda c, u: members[u])}
    src = open(os.path.join(ROOT, "bot/parts/48_live_telegram_rank.py"), encoding="utf-8").read()
    exec(compile(src, "48", "exec"), ns)
    return ns

class LiveRank(unittest.TestCase):
    def test_levels(self):
        ns = load({1: Member(St.OWNER), 2: Member(St.ADMINISTRATOR, True),
                   3: Member(St.ADMINISTRATOR, False), 4: Member(St.MEMBER)})
        c = -1001
        self.assertTrue(ns["mod_pls"](1, c) and ns["owner_pls"](1, c))       # group owner: both
        self.assertTrue(ns["mod_pls"](2, c)); self.assertFalse(ns["owner_pls"](2, c))  # full-rights admin: manager only
        self.assertFalse(ns["mod_pls"](3, c)); self.assertFalse(ns["mod_pls"](4, c))   # plain admin / member: no
    def test_private_and_errors_keep_original(self):
        ns = load({})
        self.assertFalse(ns["mod_pls"](9, 5))            # private chat id: untouched
        self.assertFalse(ns["mod_pls"](9, -1001))        # lookup error: original answer
    def test_original_true_wins(self):
        ns = load({})
        ns["_jk48_orig_mod_pls"] = lambda i, c: True
        self.assertTrue(ns["mod_pls"](9, -1001))

if __name__ == "__main__":
    unittest.main()
