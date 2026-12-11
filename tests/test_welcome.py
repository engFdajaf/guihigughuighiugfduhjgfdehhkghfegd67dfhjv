"""Welcome message must work in private AND public/large groups, exactly once per join."""
import ast, copy, enum, os, threading, time, types, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "bot", "parts", "15_welcome_games.py")
NAMES = {"JK_WELCOME_SEEN", "_JK_WELCOME_SEEN_LOCK", "jk_welcome_claim", "jk_welcome_send", "jk_welcome_member",
         "jk_welcome_join", "JK_JOIN_OLD", "JK_JOIN_NEW", "jk_welcome_member_update"}


def load(ns):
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


class S(enum.Enum):
    LEFT = 1; BANNED = 2; MEMBER = 3; RESTRICTED = 4; ADMINISTRATOR = 5; OWNER = 6


class SyncThread:                      # run the "background" work immediately so tests stay deterministic
    def __init__(self, target=None, args=(), daemon=None): self.t, self.a = target, args
    def start(self): self.t(*self.a)


class Client:
    def __init__(self): self.sent = []
    def send_message(self, cid, text, **kw): self.sent.append(("msg", cid, text))
    def send_photo(self, cid, fid, caption=None): self.sent.append(("photo", cid, fid))


class Msg:
    def __init__(self, chat, members):
        self.chat, self.new_chat_members, self.replies = chat, members, []
    def reply(self, text, **kw): self.replies.append(text)
    def reply_photo(self, fid, caption=None): self.replies.append(("photo", fid))


def user(uid, bot=False): return types.SimpleNamespace(id=uid, is_bot=bot, first_name="U%d" % uid, username=None)
def member(u, status, is_member=True): return types.SimpleNamespace(user=u, status=status, is_member=is_member)


class WelcomeTests(unittest.TestCase):
    def setUp(self):
        self.store = {}
        class R(dict):
            def get(s, k, d=None): return dict.get(s, k, d)
            def set(s, k, v, ex=None): s[k] = v
        self.r = R()
        self.ns = {"r": self.r, "hmshelp": "1", "_th": types.SimpleNamespace(Thread=SyncThread, Lock=threading.Lock),
                   "_tm": types.SimpleNamespace(time=time.time, sleep=lambda s: None), "ChatMemberStatus": S,
                   "JK_PROG_ID": 99, "jk_bot_id": lambda: 5, "pre_pls": lambda u, c: False,
                   "JK_WELCOME_DEFAULT": "hello {الاسم}", "jk_factory_dev_welcome": lambda *a: None,
                   "jk_welcome_build": lambda text, me, title, cid: text.replace("{الاسم}", me.first_name)}
        load(self.ns)
        self.c = Client()
        self.chat = types.SimpleNamespace(id=-100, title="G")

    def update(self, old, new, u=None):
        u = u or user(10)
        return types.SimpleNamespace(chat=self.chat, old_chat_member=old and member(u, old), new_chat_member=member(u, new))

    def test_service_message_path(self):
        m = Msg(self.chat, [user(10)])
        self.ns["jk_welcome_join"](self.c, m)
        self.assertEqual(m.replies, ["hello U10"])

    def test_public_or_large_group_join_arrives_only_as_member_update(self):
        self.ns["jk_welcome_member_update"](self.c, self.update(None, S.MEMBER))
        self.assertEqual(self.c.sent, [("msg", -100, "hello U10")])
        self.ns["JK_WELCOME_SEEN"].clear()
        self.c.sent.clear()
        self.ns["jk_welcome_member_update"](self.c, self.update(S.LEFT, S.MEMBER))   # re-join
        self.assertEqual(len(self.c.sent), 1)

    def test_both_events_for_one_join_send_one_welcome(self):
        m = Msg(self.chat, [user(10)])
        self.ns["jk_welcome_join"](self.c, m)
        self.ns["jk_welcome_member_update"](self.c, self.update(None, S.MEMBER))
        self.assertEqual(len(m.replies) + len(self.c.sent), 1)

    def test_custom_text_and_media_are_used(self):
        self.r["-100:CustomWelcome:1"] = "welcome {الاسم}!"
        self.ns["jk_welcome_member_update"](self.c, self.update(None, S.MEMBER))
        self.assertEqual(self.c.sent, [("msg", -100, "welcome U10!")])
        self.ns["JK_WELCOME_SEEN"].clear(); self.c.sent.clear()
        self.r["-100:CustomWelcomeMedia:1"] = "photo:FILE"
        self.ns["jk_welcome_member_update"](self.c, self.update(None, S.MEMBER))
        self.assertEqual(self.c.sent, [("photo", -100, "FILE")])

    def test_disabled_welcome_sends_nothing(self):
        self.r["-100:disableWelcome:1"] = 1
        self.ns["jk_welcome_member_update"](self.c, self.update(None, S.MEMBER))
        m = Msg(self.chat, [user(11)]); self.ns["jk_welcome_join"](self.c, m)
        self.assertEqual((self.c.sent, m.replies), ([], []))

    def test_only_real_joins_are_welcomed(self):
        up = self.ns["jk_welcome_member_update"]
        up(self.c, self.update(S.MEMBER, S.ADMINISTRATOR))                        # promotion
        up(self.c, self.update(S.MEMBER, S.RESTRICTED))                           # mute
        up(self.c, self.update(S.MEMBER, S.LEFT))                                 # leaving
        up(self.c, self.update(None, S.MEMBER, u=user(20, bot=True)))             # bots
        up(self.c, self.update(None, S.MEMBER, u=user(99)))                       # source programmer has own card
        up(self.c, self.update(None, S.MEMBER, u=user(5)))                        # this bot
        self.assertEqual(self.c.sent, [])

    def test_verification_mode_still_withholds_welcome(self):
        self.r["-100:enableVerify:1"] = 1
        self.ns["jk_welcome_member_update"](self.c, self.update(None, S.MEMBER))
        self.assertEqual(self.c.sent, [])


if __name__ == "__main__":
    unittest.main()
