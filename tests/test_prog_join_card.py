"""كارت مبرمج السورس لازم يظهر في الجروبات العامة (old_chat_member = None) والخاصة، مرة واحدة لكل انضمام."""
import ast, copy, enum, os, threading, time, types, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "bot", "parts", "15_welcome_games.py")
NAMES = {"JK_PROG_CARD", "_JK_PROG_WELCOME_LOCK", "jk_prog_welcome_once", "jk_prog_joined_member_update"}


class S(enum.Enum):
    LEFT = 1; BANNED = 2; MEMBER = 3; RESTRICTED = 4; ADMINISTRATOR = 5; OWNER = 6


class SyncThread:
    def __init__(self, target=None, args=(), daemon=None): self.t, self.a = target, args
    def start(self): self.t(*self.a)


def load():
    sent = []
    ns = {"ChatMemberStatus": S, "JK_PROG_ID": 99, "_th": types.SimpleNamespace(Thread=SyncThread, Lock=threading.Lock),
          "_tm": types.SimpleNamespace(time=time.time), "jk_prog_welcome": lambda c, m, u: sent.append(m.chat.id)}
    with open(SRC, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    body = []
    for n in tree.body:
        name = n.name if isinstance(n, ast.FunctionDef) else (
            n.targets[0].id if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) else None)
        if name in NAMES:
            n = copy.deepcopy(n)
            if isinstance(n, ast.FunctionDef):
                n.decorator_list = []
            body.append(n)
    exec(compile(ast.Module(body=body, type_ignores=[]), SRC, "exec"), ns)
    return ns, sent


def upd(cid, uid, old, new, new_is_member=True, old_is_member=True):
    u = types.SimpleNamespace(id=uid)
    o = None if old is None else types.SimpleNamespace(user=u, status=old, is_member=old_is_member)
    n = types.SimpleNamespace(user=u, status=new, is_member=new_is_member)
    return types.SimpleNamespace(chat=types.SimpleNamespace(id=cid), old_chat_member=o, new_chat_member=n)


class T(unittest.TestCase):
    def test_public_group_join_old_none(self):
        ns, sent = load()
        ns["jk_prog_joined_member_update"](None, upd(-1, 99, None, S.MEMBER))
        self.assertEqual(sent, [-1])

    def test_rejoin_after_left_or_ban(self):
        for old in (S.LEFT, S.BANNED):
            ns, sent = load()
            ns["jk_prog_joined_member_update"](None, upd(-2, 99, old, S.MEMBER))
            self.assertEqual(sent, [-2], old)

    def test_once_per_join(self):
        ns, sent = load()
        ns["jk_prog_joined_member_update"](None, upd(-3, 99, None, S.MEMBER))
        ns["jk_prog_joined_member_update"](None, upd(-3, 99, None, S.MEMBER))
        self.assertEqual(sent, [-3])

    def test_not_a_join(self):
        ns, sent = load()
        ns["jk_prog_joined_member_update"](None, upd(-4, 99, S.MEMBER, S.ADMINISTRATOR))   # ترقية مش انضمام
        ns["jk_prog_joined_member_update"](None, upd(-5, 99, S.ADMINISTRATOR, S.MEMBER))
        ns["jk_prog_joined_member_update"](None, upd(-6, 99, None, S.LEFT))
        ns["jk_prog_joined_member_update"](None, upd(-7, 12345, None, S.MEMBER))           # عضو تاني
        ns["jk_prog_joined_member_update"](None, upd(-8, 99, None, S.RESTRICTED, new_is_member=False))
        self.assertEqual(sent, [])


if __name__ == "__main__":
    unittest.main()
