import enum, os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class St(enum.Enum):
    OWNER = 1; ADMINISTRATOR = 2; MEMBER = 3; LEFT = 4; BANNED = 5

class NotParticipant(Exception): pass
UserNotParticipant = NotParticipant
UserNotParticipant.__name__ = "UserNotParticipant"

class FakeR:
    def __init__(self): self.kv = {}
    def get(self, k): return self.kv.get(k)
    def set(self, k, v, ex=None): self.kv[k] = v
    def delete(self, k): self.kv.pop(k, None)

def deco(*a, **k): return lambda f: f
APP = types.SimpleNamespace(on_message=deco, on_edited_message=deco, on_callback_query=deco, on_chat_member_updated=deco)
FILTERS = types.SimpleNamespace(channel=1, text=1, regex=lambda p: 1)
HTML = types.SimpleNamespace(ParseMode=types.SimpleNamespace(HTML="HTML"))

def base_ns(r, members, owner=(10, "owner name")):
    class C:
        me = types.SimpleNamespace(id=999)
        sent = []
        def get_chat_member(self, cid, uid):
            if uid not in members: raise NotParticipant()
            return types.SimpleNamespace(status=members[uid], user=types.SimpleNamespace(id=uid))
        def send_message(self, cid, text, **k): C.sent.append((cid, text))
    ns = {"app": APP, "filters": FILTERS, "r": r, "hmshelp": "H", "ChatMemberStatus": St, "_tm": __import__("time"),
          "PROGRAMMER_ID": 1, "_enums": HTML, "ChatMembersFilter": None}
    return ns, C()

def load38(r, members):
    ns, c = base_ns(r, members)
    src = open(os.path.join(ROOT, "bot/parts/38_channel_protection.py"), encoding="utf-8").read()
    exec(compile(src, "38", "exec"), ns)
    ns["jk_chp_owner"] = lambda c_, cid: (10, "owner name")
    return ns, c

def load53(r, members, ns38):
    ns, c = base_ns(r, members)
    for k in ("jk_chp_ctl_key", "JK_CHP_CTL_CACHE", "jk_chp_norm_name"):
        ns[k] = ns38[k]
    src = open(os.path.join(ROOT, "bot/parts/53_channel_adder.py"), encoding="utf-8").read()
    src = src.replace("_ca_tm.sleep(delay)", "pass")
    exec(compile(src, "53", "exec"), ns)
    return ns, c

def upd(cid, new_status, old_status=None, actor=None, bot=999):
    mk = lambda s: types.SimpleNamespace(status=s, user=types.SimpleNamespace(id=bot)) if s else None
    return types.SimpleNamespace(chat=types.SimpleNamespace(id=cid), new_chat_member=mk(new_status), old_chat_member=mk(old_status),
                                 from_user=actor)

CID = -1001
ADDER = types.SimpleNamespace(id=55, is_bot=False, first_name="Adder", last_name="Admin")

class ChannelAdder(unittest.TestCase):
    def test_adder_recorded_and_controls(self):
        r = FakeR(); ns38, _ = load38(r, {55: St.ADMINISTRATOR, 10: St.OWNER})
        ns, c = load53(r, {55: St.ADMINISTRATOR, 10: St.OWNER}, ns38)
        ns["jk53_bot_membership"](c, upd(CID, St.ADMINISTRATOR, St.LEFT, ADDER))
        self.assertEqual(r.get(f"{CID}:chpCtl:H"), "55|adder admin")
        self.assertEqual(ns38["jk_chp_controller"](c, CID), (55, "adder admin"))   # not the owner (10)

    def test_demoted_adder_falls_back_to_owner(self):
        r = FakeR(); r.set(f"{CID}:chpCtl:H", "55|adder admin")
        ns38, c = load38(r, {55: St.MEMBER, 10: St.OWNER})
        self.assertEqual(ns38["jk_chp_controller"](c, CID), (10, "owner name"))
        r2 = FakeR(); r2.set(f"{CID}:chpCtl:H", "55|adder admin")
        ns38, c = load38(r2, {})                                                     # adder left the channel
        self.assertEqual(ns38["jk_chp_controller"](c, CID), (10, "owner name"))

    def test_unknown_adder_uses_owner(self):
        ns38, c = load38(FakeR(), {})
        self.assertEqual(ns38["jk_chp_controller"](c, CID), (10, "owner name"))

    def test_adder_posts_exempt(self):
        r = FakeR(); r.set(f"{CID}:chpCtl:H", "55|adder admin")
        ns38, c = load38(r, {55: St.ADMINISTRATOR})
        post = lambda sig: types.SimpleNamespace(author_signature=sig, chat=types.SimpleNamespace(id=CID))
        self.assertTrue(ns38["jk_chp_is_owner_post"](c, post("Adder Admin")))
        self.assertTrue(ns38["jk_chp_is_owner_post"](c, post("Owner Name")))
        self.assertFalse(ns38["jk_chp_is_owner_post"](c, post("Someone Else")))

    def test_prayer_on_add_only_once_and_cleanup(self):
        r = FakeR(); ns38, _ = load38(r, {})
        ns, c = load53(r, {}, ns38)
        import threading, time
        ns["jk53_bot_membership"](c, upd(CID, St.ADMINISTRATOR, None, ADDER)); time.sleep(0.2)
        self.assertEqual(c.sent, [(CID, "<b>صلي على النبي وتبسم ♥️✨</b>")])
        ns["jk53_bot_membership"](c, upd(CID, St.ADMINISTRATOR, St.ADMINISTRATOR, ADDER)); time.sleep(0.1)
        self.assertEqual(len(c.sent), 1)                                             # rights edit: no new message
        ns["jk53_bot_membership"](c, upd(CID, St.LEFT, St.ADMINISTRATOR, None)); self.assertIsNone(r.get(f"{CID}:chpCtl:H"))
        ns["jk53_bot_membership"](c, upd(CID, St.ADMINISTRATOR, None, ADDER, bot=123)); time.sleep(0.1)
        self.assertEqual(len(c.sent), 1)                                             # another bot's update is ignored

    def test_dot_in_channel(self):
        ns38, _ = load38(FakeR(), {}); ns, c = load53(FakeR(), {}, ns38)
        replies, stops = [], []
        mk = lambda t: types.SimpleNamespace(text=t, chat=types.SimpleNamespace(id=CID), edit_date=None,
                                             reply=lambda text, **k: replies.append(text), stop_propagation=lambda: stops.append(1))
        ns["jk53_channel_dot"](c, mk("hello")); self.assertEqual(replies, [])
        ns["jk53_channel_dot"](c, mk(" . ")); self.assertEqual(replies, ["<b>صلي على النبي وتبسم ♥️✨</b>"]); self.assertTrue(stops)
        ns["jk53_channel_dot"](c, mk(".")); self.assertEqual(len(replies), 1)       # 2-second flood guard

if __name__ == "__main__":
    unittest.main()
