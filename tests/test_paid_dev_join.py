# -*- coding: utf-8 -*-
"""Paid-bot developer: programmer-style welcome card + automatic admin in groups/channels; free bots untouched."""
import os, threading, time, types, unittest
from types import SimpleNamespace as NS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROG, DEV, FDEV = 11111, 22222, 33333


class St:
    OWNER, ADMINISTRATOR, MEMBER, RESTRICTED, LEFT, BANNED = "owner", "admin", "member", "restricted", "left", "banned"


class SyncThread:
    def __init__(self, target=None, args=(), daemon=None): self.t, self.a = target, args
    def start(self): self.t(*self.a)


class Priv:
    def __init__(self, **kw): self.__dict__.update(kw)


class Client:
    def __init__(self, status=St.MEMBER, bot_promote=True, bot_status=St.ADMINISTRATOR, photo="p.jpg"):
        self.status, self.bot_promote, self.bot_status = status, bot_promote, bot_status
        self.promoted, self.sent, self.titles = [], [], []
        self.me = NS(id=5)

    def get_chat_member(self, cid, uid):
        if uid == self.me.id:
            pv = Priv(can_promote_members=self.bot_promote, can_post_messages=True, can_change_info=True,
                      can_delete_messages=True, can_invite_users=True)
            return NS(status=self.bot_status, privileges=pv)
        return NS(status=self.status, user=NS(id=uid))

    def promote_chat_member(self, cid, uid, privileges=None):
        self.promoted.append((cid, uid, privileges)); self.status = St.ADMINISTRATOR

    def set_administrator_title(self, cid, uid, t): self.titles.append(t)
    def send_photo(self, cid, p, caption=None, reply_markup=None): self.sent.append(("photo", cid, caption))
    def send_message(self, cid, t, reply_markup=None): self.sent.append(("msg", cid, t))


def make_ns(plan="paid", owner=DEV, fdevs=()):
    welcome_calls = []
    ns = dict(
        RUNTIME_CONFIG={"plan": plan}, JK_PROG_ID=PROG, FACTORY_DEVELOPER_IDS=set(fdevs),
        jk_owner_id=lambda: owner, ChatMemberStatus=St, hmshelp="H",
        _th=NS(Thread=SyncThread, Lock=threading.Lock), _tm=NS(time=time.time, sleep=lambda s: None),
        r=NS(set=lambda *a, **k: None), JK_P_ORDER=("can_change_info", "can_pin_messages", "can_promote_members"),
        jk_sync_admin=lambda *a: None, jk_user_photo=lambda c, u: "me.jpg",
        ChatPrivileges=lambda **kw: NS(**kw), InlineKeyboardMarkup=lambda rows: rows,
        InlineKeyboardButton=lambda t, url=None: (t, url),
        jk_welcome_member=lambda c, chat, me, reply_to=None: welcome_calls.append(me.id) or True,
        jk45_trusted_target=lambda tid: int(tid) == PROG,
        filters=NS(new_chat_members=1, group=1),
    )
    ns["jk_p_bot_privs"] = lambda c, cid: ({"can_change_info": True, "can_pin_messages": True, "can_promote_members": True}
                                           if c.bot_status == St.ADMINISTRATOR and c.bot_promote else None)
    ns["jk_p_apply"] = lambda c, cid, tid, state, bot: c.promote_chat_member(cid, tid, privileges=NS(**state))
    handlers = []
    ns["app"] = NS(on_message=lambda *a, **k: (lambda f: (handlers.append(f), f)[1]),
                   on_chat_member_updated=lambda *a, **k: (lambda f: (handlers.append(f), f)[1]))
    src = open(os.path.join(ROOT, "bot", "parts", "63_paid_dev_join.py"), encoding="utf-8").read()
    exec(compile(src, "63", "exec"), ns, ns)
    ns["_welcome_calls"] = welcome_calls
    return ns


def chat(kind="SUPERGROUP", cid=-100):
    return NS(id=cid, type=NS(name=kind))


def user(uid): return NS(id=uid, first_name="Dev", last_name=None, username="dev")


class T(unittest.TestCase):
    def test_group_join_welcomes_and_promotes(self):
        ns, c = make_ns(), Client()
        ns["jk63_on_join"](c, chat(), user(DEV))
        self.assertEqual(len(c.sent), 1)
        self.assertIn("مطور البوت", c.sent[0][2])
        self.assertEqual([p[1] for p in c.promoted], [DEV])
        self.assertEqual(c.titles, ["مطور البوت"])

    def test_channel_join_promotes_without_message(self):
        ns, c = make_ns(), Client()
        ns["jk63_on_join"](c, chat("CHANNEL"), user(DEV))
        self.assertEqual(c.sent, [])
        self.assertEqual(len(c.promoted), 1)
        self.assertFalse(c.promoted[0][2].can_promote_members)

    def test_free_bot_does_nothing(self):
        ns = make_ns(plan="free")
        self.assertIsNone(ns["jk63_dev_id"]())
        self.assertFalse(ns["jk63_is_dev"](DEV))

    def test_programmer_and_factory_dev_excluded(self):
        self.assertIsNone(make_ns(owner=PROG)["jk63_dev_id"]())
        self.assertIsNone(make_ns(owner=FDEV, fdevs=(FDEV,))["jk63_dev_id"]())

    def test_no_double_welcome_for_same_join(self):
        ns, c = make_ns(), Client()
        ns["jk63_on_join"](c, chat(), user(DEV))
        ns["jk63_on_join"](c, chat(), user(DEV))
        self.assertEqual(len(c.sent), 1)

    def test_bot_without_add_admins_does_not_promote(self):
        ns, c = make_ns(), Client(bot_promote=False)
        ns["jk63_on_join"](c, chat(), user(DEV))
        self.assertEqual(c.promoted, [])
        self.assertEqual(len(c.sent), 1)   # the card is still posted

    def test_already_admin_not_repromoted(self):
        ns, c = make_ns(), Client(status=St.ADMINISTRATOR)
        ns["jk63_on_join"](c, chat(), user(DEV))
        self.assertEqual(c.promoted, [])

    def test_ordinary_welcome_suppressed_only_for_dev(self):
        ns, c = make_ns(), Client()
        self.assertFalse(ns["jk_welcome_member"](c, chat(), user(DEV)))
        self.assertTrue(ns["jk_welcome_member"](c, chat(), user(77)))
        self.assertEqual(ns["_welcome_calls"], [77])

    def test_free_bot_keeps_ordinary_welcome_for_owner(self):
        ns, c = make_ns(plan="free"), Client()
        self.assertTrue(ns["jk_welcome_member"](c, chat(), user(DEV)))

    def test_trusted_target_includes_dev_and_programmer_only(self):
        ns = make_ns()
        self.assertTrue(ns["jk45_trusted_target"](DEV))
        self.assertTrue(ns["jk45_trusted_target"](PROG))
        self.assertFalse(ns["jk45_trusted_target"](99))

    def test_member_update_join_and_bot_admin_events(self):
        ns, c = make_ns(), Client()
        h = ns["jk63_member_event"]
        h(c, NS(chat=chat(), old_chat_member=NS(status=St.LEFT), new_chat_member=NS(user=user(DEV), status=St.MEMBER)))
        self.assertEqual(len(c.promoted), 1)
        c2 = Client()   # dev already inside; bot becomes admin afterwards
        h(c2, NS(chat=chat(), old_chat_member=NS(status=St.MEMBER),
                 new_chat_member=NS(user=NS(id=c2.me.id), status=St.ADMINISTRATOR)))
        self.assertEqual(len(c2.promoted), 1)
        c3 = Client()   # a stranger joining does nothing
        h(c3, NS(chat=chat(), old_chat_member=NS(status=St.LEFT), new_chat_member=NS(user=user(99), status=St.MEMBER)))
        self.assertEqual(c3.promoted, [])


if __name__ == "__main__":
    unittest.main()
