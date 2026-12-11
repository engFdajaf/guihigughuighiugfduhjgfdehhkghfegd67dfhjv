# -*- coding: utf-8 -*-
"""Only the source programmer promotes/demotes himself; nobody else can touch him."""
import os, re, unittest
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROG = 11111


class St:
    OWNER, ADMINISTRATOR, MEMBER, LEFT, BANNED = "owner", "admin", "member", "left", "banned"


class Msg:
    def __init__(self, text, uid, reply_uid=None):
        self.text = text
        self.from_user = SimpleNamespace(id=uid, is_bot=False)
        self.chat = SimpleNamespace(id=-100)
        self.reply_to_message = SimpleNamespace(from_user=SimpleNamespace(id=reply_uid)) if reply_uid else None
        self.out = []

    def reply(self, text, **kw):
        self.out.append(text)


def make_ns(status=St.ADMINISTRATOR, demote_fails=False):
    calls = {"orig": 0, "demoted": [], "g_ensure": 0, "c_ensure": 0}
    store, handlers = {}, []

    class Client:
        unbanned = []

        def unban_chat_member(self, cid, uid):
            if demote_fails:
                raise RuntimeError("no rights")
            self.unbanned.append((cid, uid))

        def get_chat_member(self, cid, ident):
            return SimpleNamespace(status=status, user=SimpleNamespace(id=PROG))

    def orig(c, m):
        calls["orig"] += 1
        return "orig"

    def demote(c, cid, uid):
        if demote_fails:
            raise RuntimeError("no")
        calls["demoted"].append(uid)

    ns = dict(
        JK_PROG_ID=PROG, ChatMemberStatus=St, get_bot_name=lambda: "جوكر",
        JK_PROMO_RE=re.compile(r"^(رفع|تنزيل)\s+(مشرف|ادمن|أدمن)(?:\s+(@[A-Za-z0-9_]{3,}|\d{5,}))?$"),
        jk_p_bot_privs=lambda c, cid: {"can_promote_members": True},
        jk_demote_admin=demote, jk_sync_admin=lambda *a: None,
        jk_p_issuer_key=lambda cid, uid: "k",
        r=SimpleNamespace(delete=lambda k: store.pop(k, None), set=lambda k, v: store.__setitem__(k, v),
                          get=lambda k: store.get(k)),
        jk_promo_flow=orig, hmshelp="H",
        jk_prog_ensure=lambda c, cid, tries=4: (calls.__setitem__("g_ensure", calls["g_ensure"] + 1), (True, ""))[1],
        jk_prog_channel_ensure=lambda c, cid: calls.__setitem__("c_ensure", calls["c_ensure"] + 1),
        app=SimpleNamespace(on_chat_member_updated=lambda **kw: (lambda f: (handlers.append(f), f)[1])),
    )
    src = open(os.path.join(ROOT, "bot", "parts", "62_programmer_self_admin.py"), encoding="utf-8").read()
    exec(compile(src, "62", "exec"), ns, ns)
    calls["store"] = store
    calls["handlers"] = handlers
    return ns, Client(), calls


class T(unittest.TestCase):
    def test_others_cannot_promote_or_demote_programmer(self):
        for verb in ("رفع ادمن", "تنزيل ادمن"):
            ns, c, calls = make_ns()
            m = Msg(verb, 5, reply_uid=PROG)
            self.assertTrue(ns["jk_promo_flow"](c, m))
            self.assertIn("غير نفسه", m.out[0])
            self.assertEqual(calls["orig"], 0)
            self.assertEqual(calls["demoted"], [])

    def test_programmer_demotes_himself(self):
        ns, c, calls = make_ns()
        m = Msg("تنزيل ادمن", PROG, reply_uid=PROG)
        self.assertTrue(ns["jk_promo_flow"](c, m))
        self.assertEqual(calls["demoted"], [PROG])
        self.assertIn("بنجاح", m.out[0])

    def test_programmer_demote_by_id(self):
        ns, c, calls = make_ns()
        m = Msg("تنزيل ادمن 11111", PROG)
        ns["jk_promo_flow"](c, m)
        self.assertEqual(calls["demoted"], [PROG])

    def test_self_demote_failure_is_reported(self):
        ns, c, calls = make_ns(demote_fails=True)
        m = Msg("تنزيل ادمن", PROG, reply_uid=PROG)
        ns["jk_promo_flow"](c, m)
        self.assertIn("ما قدرت", m.out[0])

    def test_programmer_self_promote_goes_to_old_flow(self):
        ns, c, calls = make_ns()
        m = Msg("رفع ادمن", PROG, reply_uid=PROG)
        self.assertEqual(ns["jk_promo_flow"](c, m), "orig")

    def test_regular_member_self_demote_still_goes_to_old_flow(self):
        ns, c, calls = make_ns()
        m = Msg("تنزيل ادمن", 5, reply_uid=5)
        self.assertEqual(ns["jk_promo_flow"](c, m), "orig")
        self.assertEqual(calls["demoted"], [])

    def test_other_targets_untouched(self):
        ns, c, calls = make_ns()
        m = Msg("تنزيل ادمن", 5, reply_uid=7)
        self.assertEqual(ns["jk_promo_flow"](c, m), "orig")

    def test_self_demote_pauses_auto_promote(self):
        ns, c, calls = make_ns()
        ns["jk_promo_flow"](c, Msg("تنزيل ادمن", PROG, reply_uid=PROG))
        self.assertEqual(ns["jk_prog_ensure"](c, -100, None), (True, ""))
        self.assertIsNone(ns["jk_prog_channel_ensure"](c, -100))
        self.assertEqual((calls["g_ensure"], calls["c_ensure"]), (0, 0))

    def test_auto_promote_runs_when_not_paused(self):
        ns, c, calls = make_ns()
        ns["jk_prog_ensure"](c, -100, 2)
        ns["jk_prog_channel_ensure"](c, -100)
        self.assertEqual((calls["g_ensure"], calls["c_ensure"]), (1, 1))

    def test_failed_self_demote_does_not_pause_auto_promote(self):
        ns, c, calls = make_ns(demote_fails=True)
        ns["jk_promo_flow"](c, Msg("تنزيل ادمن", PROG, reply_uid=PROG))
        ns["jk_prog_ensure"](c, -100, 2)
        self.assertEqual(calls["g_ensure"], 1)

    def test_self_promote_resumes_auto_promote(self):
        ns, c, calls = make_ns()
        ns["jk_promo_flow"](c, Msg("تنزيل ادمن", PROG, reply_uid=PROG))
        ns["jk_promo_flow"](c, Msg("رفع ادمن", PROG, reply_uid=PROG))
        ns["jk_prog_ensure"](c, -100, 2)
        self.assertEqual(calls["g_ensure"], 1)

    def test_leaving_resumes_auto_promote(self):
        ns, c, calls = make_ns()
        ns["jk_promo_flow"](c, Msg("تنزيل ادمن", PROG, reply_uid=PROG))
        upd = SimpleNamespace(chat=SimpleNamespace(id=-100),
                              new_chat_member=SimpleNamespace(user=SimpleNamespace(id=PROG), status=St.LEFT))
        calls["handlers"][0](c, upd)
        ns["jk_prog_ensure"](c, -100, 2)
        self.assertEqual(calls["g_ensure"], 1)

    def _ban_upd(self, status, who=PROG, actor=5):
        return SimpleNamespace(chat=SimpleNamespace(id=-100), from_user=SimpleNamespace(id=actor) if actor else None,
                               new_chat_member=SimpleNamespace(user=SimpleNamespace(id=who), status=status))

    def test_programmer_ban_is_lifted(self):
        ns, c, calls = make_ns()
        c.unbanned = []
        calls["handlers"][0](c, self._ban_upd(St.BANNED))
        self.assertEqual(c.unbanned, [(-100, PROG)])

    def test_programmer_ban_lifted_even_when_actor_unknown(self):
        ns, c, calls = make_ns()
        c.unbanned = []
        calls["handlers"][0](c, self._ban_upd(St.BANNED, actor=None))
        self.assertEqual(c.unbanned, [(-100, PROG)])

    def test_self_ban_not_touched(self):
        ns, c, calls = make_ns()
        c.unbanned = []
        calls["handlers"][0](c, self._ban_upd(St.BANNED, actor=PROG))
        self.assertEqual(c.unbanned, [])

    def test_other_member_ban_not_touched(self):
        ns, c, calls = make_ns()
        c.unbanned = []
        calls["handlers"][0](c, self._ban_upd(St.BANNED, who=7))
        self.assertEqual(c.unbanned, [])

    def test_leaving_is_not_unbanned(self):
        ns, c, calls = make_ns()
        c.unbanned = []
        calls["handlers"][0](c, self._ban_upd(St.LEFT))
        self.assertEqual(c.unbanned, [])

    def test_unban_failure_is_swallowed(self):
        ns, c, calls = make_ns(demote_fails=True)
        calls["handlers"][0](c, self._ban_upd(St.BANNED))      # لازم ما يرميش استثناء

    def test_other_user_leaving_keeps_pause(self):
        ns, c, calls = make_ns()
        ns["jk_promo_flow"](c, Msg("تنزيل ادمن", PROG, reply_uid=PROG))
        upd = SimpleNamespace(chat=SimpleNamespace(id=-100),
                              new_chat_member=SimpleNamespace(user=SimpleNamespace(id=5), status=St.LEFT))
        calls["handlers"][0](c, upd)
        ns["jk_prog_ensure"](c, -100, 2)
        self.assertEqual(calls["g_ensure"], 0)


if __name__ == "__main__":
    unittest.main()
