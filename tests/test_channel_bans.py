import os, unittest
from enum import Enum
from types import SimpleNamespace as NS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "bot", "parts", "66_channel_bans.py")


class St(Enum):
    OWNER = 1
    ADMINISTRATOR = 2
    MEMBER = 3
    BANNED = 4
    LEFT = 5


class Flood(Exception):
    value = 0


class Kb:
    def __init__(self, *a, **k): self.a, self.k = a, k


class Cb:
    def __init__(self, text, callback_data=None): self.text, self.callback_data = text, callback_data


class FakeClient:
    """members: id -> (status, privileges dict|None). banned ids are BANNED."""
    me = NS(id=1)

    def __init__(self, members, users=None):
        self.members = dict(members)
        self.users = users or {}
        self.deleted, self.banned, self.unbanned = [], [], []

    def get_chat_member(self, cid, uid):
        if uid not in self.members:
            raise Exception("USER_NOT_PARTICIPANT")
        st, pv = self.members[uid]
        return NS(user=NS(id=uid, first_name=f"u{uid}", last_name=None, is_bot=False, is_deleted=False),
                  status=st, privileges=NS(**pv) if pv else None, chat=None)

    def get_chat_members(self, cid, filter=None):
        out = []
        for uid, (st, pv) in self.members.items():
            if filter == "BANNED" and st == St.BANNED:
                out.append(self.get_chat_member(cid, uid))
            if filter == "ADMINISTRATORS" and st in (St.ADMINISTRATOR, St.OWNER):
                out.append(self.get_chat_member(cid, uid))
        return out

    def get_users(self, ref):
        if isinstance(ref, str):
            uid = self.users[ref]
        else:
            uid = ref
            if uid not in self.users.values() and uid not in self.members:
                raise Exception("PEER_ID_INVALID")
        return NS(id=uid, first_name=f"u{uid}", last_name=None, is_bot=False)

    def ban_chat_member(self, cid, uid):
        self.banned.append(uid)
        self.members[uid] = (St.BANNED, None)

    def unban_chat_member(self, cid, uid):
        self.unbanned.append(uid)
        self.members.pop(uid, None)

    def delete_messages(self, cid, mid):
        self.deleted.append(mid)


def load(entitled=True, bot_can_restrict=True):
    said = []
    ns = {
        "ChatMemberStatus": St, "FloodWait": Flood,
        "_enums": NS(ChatMembersFilter=NS(BANNED="BANNED", ADMINISTRATORS="ADMINISTRATORS"), ParseMode=NS(HTML="HTML")),
        "InlineKeyboardMarkup": Kb, "InlineKeyboardButton": Cb, "JK_HTML": "HTML",
        "JK_PROG_ID": 999, "devp_pls": lambda a, b: a == 777, "get_bot_name": lambda: "جوكر",
        "jk_k": lambda: "«", "jk_p_esc": lambda s: str(s),
        "jk_p_mention": lambda u: f"<{u.id}>",
        "jk_ch_bot_privs": lambda c, cid: ({"can_restrict_members": True} if bot_can_restrict else {"can_restrict_members": False}),
        "jk_ch_chan_say": lambda c, cid, text, kb=None, ttl=25: said.append((text, kb)),
        "jk_ch_later_delete": lambda *a: None,
        "app": NS(on_message=lambda *a, **k: (lambda f: f), on_callback_query=lambda *a, **k: (lambda f: f)),
        "filters": NS(channel=1, text=1, regex=lambda p: 1),
    }
    with open(SRC, encoding="utf-8") as fh:
        exec(compile(fh.read(), SRC, "exec"), ns)
    if entitled is not None:
        ns["jk66_posters_entitled"] = lambda c, cid: entitled
    return ns, said


def post(text):
    return NS(text=text, id=5, chat=NS(id=-100))


class ParseTests(unittest.TestCase):
    def setUp(self):
        self.ns, _ = load()

    def test_commands(self):
        p = self.ns["jk66_parse"]
        self.assertEqual(p("حظر 123"), ("b", "123"))
        self.assertEqual(p("حظر @abcde"), ("b", "@abcde"))
        self.assertEqual(p("الغاء حظر 123"), ("u", "123"))
        self.assertEqual(p("الغاء الحظر @abcde"), ("u", "@abcde"))
        self.assertEqual(p("رفع الحظر 123"), ("u", "123"))
        self.assertEqual(p("المحظورين"), ("l", None))
        self.assertEqual(p("مسح المحظورين"), ("c", None))
        self.assertEqual(p("جوكر حظر 123"), ("b", "123"))

    def test_not_commands(self):
        p = self.ns["jk66_parse"]
        for t in ("حظر", "حظر عام 123", "المحظورين عام", "مسح المحظورين عام", "كلام عادي", ""):
            self.assertIsNone(p(t), t)

    def test_ref(self):
        f = self.ns["jk66_ref"]
        self.assertEqual(f("123456"), 123456)
        self.assertEqual(f("@abcde"), "@abcde")
        self.assertEqual(f("https://t.me/abcde"), "@abcde")
        self.assertIsNone(f("abc"))
        self.assertIsNone(f("@ab"))


class FlowTests(unittest.TestCase):
    def test_ban_by_id(self):
        ns, said = load()
        c = FakeClient({50: (St.MEMBER, None)})
        self.assertTrue(ns["jk66_post_flow"](c, post("حظر 50")))
        self.assertEqual(c.banned, [50])
        self.assertEqual(c.deleted, [5])
        self.assertIn("تم حظر المشترك", said[0][0])
        self.assertEqual(said[0][1].a[0][0][0].callback_data, "jkchb:x:-100:50")

    def test_ban_by_username_non_member(self):
        ns, said = load()
        c = FakeClient({}, users={"@abcde": 60})
        ns["jk66_post_flow"](c, post("حظر @abcde"))
        self.assertEqual(c.banned, [60])

    def test_ban_unknown_id(self):
        ns, said = load()
        c = FakeClient({})
        ns["jk66_post_flow"](c, post("حظر 4242"))
        self.assertEqual(c.banned, [])
        self.assertIn("ما قدرت اتعرف", said[0][0])

    def test_protected_targets(self):
        for tid, st in ((1, St.MEMBER), (999, St.MEMBER), (777, St.MEMBER), (70, St.OWNER), (71, St.ADMINISTRATOR)):
            ns, said = load()
            c = FakeClient({tid: (st, None)})
            ns["jk66_post_flow"](c, post(f"حظر {tid}"))
            self.assertEqual(c.banned, [], tid)

    def test_already_banned_and_unban(self):
        ns, said = load()
        c = FakeClient({80: (St.BANNED, None)})
        ns["jk66_post_flow"](c, post("حظر 80"))
        self.assertIn("محظور من قبل", said[0][0])
        ns["jk66_post_flow"](c, post("الغاء حظر 80"))
        self.assertEqual(c.unbanned, [80])

    def test_unban_not_banned(self):
        ns, said = load()
        c = FakeClient({81: (St.MEMBER, None)})
        ns["jk66_post_flow"](c, post("الغاء حظر 81"))
        self.assertEqual(c.unbanned, [])
        self.assertIn("مو محظور", said[0][0])

    def test_list_and_clear(self):
        ns, said = load()
        c = FakeClient({90: (St.BANNED, None), 91: (St.BANNED, None), 92: (St.MEMBER, None)})
        ns["jk66_post_flow"](c, post("المحظورين"))
        self.assertIn("1- <90>", said[0][0])
        self.assertIn("2- <91>", said[0][0])
        self.assertNotIn("<92>", said[0][0])
        ns["jk66_post_flow"](c, post("مسح المحظورين"))
        self.assertEqual(sorted(c.unbanned), [90, 91])
        self.assertIn("( 2 )", said[-1][0])
        ns["jk66_post_flow"](c, post("مسح المحظورين"))
        self.assertIn("لا يوجد محظورين", said[-1][0])

    def test_bot_without_permission(self):
        ns, said = load(bot_can_restrict=False)
        c = FakeClient({50: (St.MEMBER, None)})
        ns["jk66_post_flow"](c, post("حظر 50"))
        self.assertEqual(c.banned, [])
        self.assertIn("صلاحية ( حظر المشتركين )", said[0][0])

    def test_not_entitled_needs_confirm(self):
        ns, said = load(entitled=False)
        c = FakeClient({50: (St.MEMBER, None)})
        ns["jk66_post_flow"](c, post("حظر 50"))
        self.assertEqual(c.banned, [])
        row = said[0][1].a[0][0]
        self.assertEqual([b.callback_data for b in row], ["jkchb:y:b:-100:50", "jkchb:n:b:-100:50"])

    def test_non_command_ignored(self):
        ns, said = load()
        c = FakeClient({})
        self.assertFalse(ns["jk66_post_flow"](c, post("صباح الخير")))
        self.assertEqual(c.deleted, [])


class GateTests(unittest.TestCase):
    def test_can_restrict(self):
        ns, _ = load()
        c = FakeClient({1: (St.OWNER, None), 2: (St.ADMINISTRATOR, {"can_restrict_members": True}),
                        3: (St.ADMINISTRATOR, {"can_restrict_members": False}), 4: (St.MEMBER, None)})
        f = ns["jk66_can_restrict"]
        self.assertTrue(f(c, -100, 1))
        self.assertTrue(f(c, -100, 2))
        self.assertFalse(f(c, -100, 3))
        self.assertFalse(f(c, -100, 4))
        self.assertTrue(f(c, -100, 777))
        self.assertFalse(f(c, -100, 12345))

    def test_posters_entitled(self):
        ns, _ = load(entitled=None)
        f = ns["jk66_posters_entitled"]
        ok = {1: (St.OWNER, None), 2: (St.ADMINISTRATOR, {"can_post_messages": True, "can_restrict_members": True})}
        bad = {**ok, 3: (St.ADMINISTRATOR, {"can_post_messages": True, "can_restrict_members": False})}
        no_post = {**ok, 3: (St.ADMINISTRATOR, {"can_post_messages": False, "can_restrict_members": False})}
        self.assertTrue(f(FakeClient(ok), -100))
        self.assertFalse(f(FakeClient(bad), -100))
        self.assertTrue(f(FakeClient(no_post), -100))


if __name__ == "__main__":
    unittest.main()
