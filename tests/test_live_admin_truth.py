import enum, os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class St(enum.Enum):
    OWNER = 1; ADMINISTRATOR = 2; MEMBER = 3

class Filt:
    ADMINISTRATORS = "adm"

class FakeR:
    def __init__(self): self.kv = {}; self.sets = {}
    def get(self, k): return self.kv.get(k)
    def set(self, k, v): self.kv[k] = v
    def delete(self, k): self.kv.pop(k, None)
    def srem(self, k, v): self.sets.get(k, set()).discard(v)

def member(status, promote=False, uid=0):
    return types.SimpleNamespace(status=status, user=types.SimpleNamespace(id=uid),
                                 privileges=types.SimpleNamespace(can_promote_members=promote))

def load(state, admin_list=None, fail_member=False):
    r = FakeR()
    def get_chat_member(c, u):
        if fail_member:
            raise RuntimeError("CHAT_ADMIN_REQUIRED")
        return state[u]
    app = types.SimpleNamespace(
        get_chat_member=get_chat_member,
        get_chat_members=lambda c, filter=None: iter(admin_list or []),
        on_chat_member_updated=lambda *a, **k: (lambda f: f))
    synced = []
    ns = {"ChatMemberStatus": St, "ChatMembersFilter": Filt, "PROGRAMMER_ID": 1, "hmshelp": "H",
          "RUNTIME_CONFIG": {"owner_id": 7}, "r": r, "app": app,
          "admin_pls": lambda i, c: bool(r.get(f"{c}:rankADMIN:{i}H")),
          "mod_pls": lambda i, c: bool(r.get(f"{c}:rankMOD:{i}H")),
          "owner_pls": lambda i, c: False,
          "jk_sync_admin": lambda c, u, s: (synced.append((c, u, s)),
                                           s not in (St.OWNER, St.ADMINISTRATOR) and r.delete(f"{c}:rankADMIN:{u}H"))}
    src = open(os.path.join(ROOT, "bot/parts/49_live_admin_truth.py"), encoding="utf-8").read()
    exec(compile(src, "49", "exec"), ns)
    ns["JK49_TTL"] = 0
    return ns, r

C = -1001

class LiveTruth(unittest.TestCase):
    def test_owner_and_admin_pass(self):
        ns, _ = load({1: member(St.OWNER), 2: member(St.ADMINISTRATOR, True), 3: member(St.ADMINISTRATOR, False),
                      4: member(St.MEMBER)})
        self.assertTrue(ns["admin_pls"](1, C) and ns["mod_pls"](1, C) and ns["owner_pls"](1, C))
        self.assertTrue(ns["admin_pls"](2, C) and ns["mod_pls"](2, C)); self.assertFalse(ns["owner_pls"](2, C))
        self.assertTrue(ns["admin_pls"](3, C)); self.assertFalse(ns["mod_pls"](3, C))
        self.assertFalse(ns["admin_pls"](4, C))

    def test_demotion_revokes_all_chat_ranks(self):
        state = {5: member(St.ADMINISTRATOR, True)}
        ns, r = load(state)
        r.set(f"{C}:rankADMIN:5H", 1); r.set(f"{C}:rankMOD:5H", 1)
        self.assertTrue(ns["admin_pls"](5, C))
        state[5] = member(St.MEMBER)                      # demoted inside Telegram
        self.assertFalse(ns["admin_pls"](5, C))
        self.assertFalse(ns["mod_pls"](5, C))
        self.assertIsNone(r.get(f"{C}:rankMOD:5H"))

    def test_stale_mirror_dropped(self):
        ns, r = load({6: member(St.MEMBER)})
        r.set(f"{C}:rankADMIN:6H", 1)
        self.assertFalse(ns["admin_pls"](6, C))

    def test_fallback_to_admin_list(self):
        ns, _ = load({}, admin_list=[member(St.OWNER, uid=8)], fail_member=True)
        self.assertTrue(ns["owner_pls"](8, C))
        self.assertFalse(ns["mod_pls"](9, C))

    def test_unreachable_keeps_stored(self):
        ns, r = load({}, fail_member=True)
        r.set(f"{C}:rankMOD:9H", 1)
        self.assertTrue(ns["mod_pls"](9, C))

    def test_bot_owner_ranks_never_revoked(self):
        ns, r = load({7: member(St.MEMBER)})
        r.set(f"{C}:rankMOD:7H", 1)
        ns["JK49_LAST"][(C, 7)] = "admin"
        ns["mod_pls"](7, C)
        self.assertTrue(r.get(f"{C}:rankMOD:7H"))

    def test_private_untouched(self):
        ns, _ = load({})
        self.assertIsNone(ns["jk49_live"](5, 5))

if __name__ == "__main__":
    unittest.main()
