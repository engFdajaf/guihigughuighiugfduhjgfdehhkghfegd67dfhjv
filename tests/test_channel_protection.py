import os, sys, time, types, unittest, threading
from enum import Enum

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "bot", "parts", "38_channel_protection.py")


class St(Enum):
    OWNER = 1
    ADMINISTRATOR = 2


class Store:
    def __init__(self): self.d = {}
    def get(self, k): return self.d.get(k)
    def set(self, k, v, *a, **kw): self.d[k] = v
    def delete(self, *ks):
        for k in ks: self.d.pop(k, None)


class Stop(Exception):
    pass


class Msg:
    def __init__(self, cid=-100, text=None, photo=False, fwd=False, sig=None, mid=1):
        self.chat = types.SimpleNamespace(id=cid)
        self.text, self.photo, self.sticker, self.video, self.animation = text, photo, None, None, None
        self.forward_date = 1 if fwd else None
        self.forward_origin = None
        self.author_signature = sig
        self.id, self.edit_date = mid, None
        self.entities = self.caption_entities = None
        self.caption = None
        self.stopped = False
    def stop_propagation(self): self.stopped = True


class Client:
    def __init__(self, fail_delete=False):
        self.deleted, self.sent, self.fail_delete = [], [], fail_delete
        self.owner = types.SimpleNamespace(id=7, first_name="Ahmed", last_name="Ali")
    def delete_messages(self, cid, mid):
        if self.fail_delete: raise RuntimeError("no rights")
        self.deleted.append((cid, mid))
    def send_message(self, cid, text, **kw):
        self.sent.append((cid, text)); return types.SimpleNamespace(id=900 + len(self.sent))
    def get_chat_members(self, cid, filter=None):
        return [types.SimpleNamespace(status=St.OWNER, user=self.owner)]
    def get_chat_member(self, cid, uid):
        return types.SimpleNamespace(status=St.OWNER if uid == 7 else St.ADMINISTRATOR)
    def get_chat(self, cid): return types.SimpleNamespace(title="T")


def load(store, locks=None):
    def deco(*a, **k): return lambda f: f
    ns = {
        "app": types.SimpleNamespace(on_message=deco, on_edited_message=deco, on_callback_query=deco),
        "filters": types.SimpleNamespace(channel=1, regex=lambda p: 1),
        "r": store, "hmshelp": "55", "_tm": time, "_th": threading, "_os": os,
        "_enums": types.SimpleNamespace(), "ChatMemberStatus": St,
        "ChatMembersFilter": types.SimpleNamespace(ADMINISTRATORS=1),
        "get_bot_name": lambda: "جوكر", "jk_k": lambda: ">", "JK_LOCKS": {
            "السب": ("sb", "", "", "", "mod", "lockSHTM"), "التوجيه": ("fwd", "", "", "", "mod", "lockForward"),
            "الاباحي": ("nsfw", "", "", "", "owner", "lockNSFW")},
        "jk_lock_key": lambda cid, kind: f"{cid}:jklock:{kind}:55",
        "jk_lock_cfg": lambda cid, kind: store.get(f"{cid}:jklock:{kind}:55"),
        "jk_lock_violation": lambda m, kind: bool(kind == "fwd" and m.forward_date) or (kind == "sb" and "سبة" in (m.text or "")),
        "jk_ch_later_delete": lambda *a: None, "InlineKeyboardMarkup": lambda x: x,
        "InlineKeyboardButton": lambda t, callback_data=None: (t, callback_data),
        "JK_PROG_ID": 1, "RUN": None, "jk_nsfw_scan": None,
    }
    ns["JK_LOCK_BY_KIND"] = {v[0]: v for v in ns["JK_LOCKS"].values()}
    exec(compile(open(SRC, encoding="utf-8").read(), SRC, "exec"), ns, ns)
    return ns


class ChannelProtection(unittest.TestCase):
    def setUp(self):
        self.s = Store(); self.ns = load(self.s); self.c = Client()

    def run_enforce(self, m, c=None):
        self.ns["jk_chp_enforce"](c or self.c, m)

    def test_no_locks_nothing_deleted(self):
        m = Msg(text="hi"); self.run_enforce(m)
        self.assertEqual(self.c.deleted, []); self.assertFalse(m.stopped)

    def test_forward_lock_deletes_only(self):
        self.s.set("-100:jklock:fwd:55", "all|del")
        m = Msg(fwd=True); self.run_enforce(m)
        self.assertEqual(self.c.deleted, [(-100, 1)]); self.assertTrue(m.stopped)
        m2 = Msg(text="normal", mid=2); self.run_enforce(m2)
        self.assertEqual(len(self.c.deleted), 1)

    def test_photo_lock_and_owner_exempt_by_signature(self):
        self.s.set("-100:chp:photo:55", 1)
        self.run_enforce(Msg(photo=True, sig="Other Admin", mid=3))
        self.run_enforce(Msg(photo=True, sig="ahmed  ali", mid=4))     # المالك: ما يتحذفش
        self.run_enforce(Msg(text="no photo", mid=5))
        self.assertEqual(self.c.deleted, [(-100, 3)])

    def test_chat_lock_deletes_everything_except_owner(self):
        self.s.set("-100:chp:chat:55", 1)
        self.run_enforce(Msg(text="x", mid=1)); self.run_enforce(Msg(photo=True, mid=2))
        self.run_enforce(Msg(text="mine", sig="Ahmed Ali", mid=3))
        self.assertEqual(self.c.deleted, [(-100, 1), (-100, 2)])

    def test_other_channel_unaffected(self):
        self.s.set("-100:chp:chat:55", 1)
        self.run_enforce(Msg(cid=-200, text="x"))
        self.assertEqual(self.c.deleted, [])

    def test_missing_delete_right_warns_owner_once(self):
        self.s.set("-100:chp:chat:55", 1)
        c = Client(fail_delete=True)
        self.run_enforce(Msg(text="a"), c); self.run_enforce(Msg(text="b"), c)
        self.assertEqual(len([x for x in c.sent if x[0] == 7]), 1)

    def test_parse(self):
        p = self.ns["jk_chp_parse"]
        self.assertEqual(p("قفل الشات"), ("قفل", "chat", "الشات"))
        self.assertEqual(p("جوكر فتح الصور"), ("فتح", "photo", "الصور"))
        self.assertEqual(p("منع التوجيه"), ("قفل", "fwd", "التوجيه"))
        self.assertIsNone(p("قفل شيء"))
        self.assertIsNone(p("مرحبا"))


if __name__ == "__main__":
    unittest.main()
