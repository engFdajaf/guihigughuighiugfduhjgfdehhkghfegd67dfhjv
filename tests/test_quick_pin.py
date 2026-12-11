import unittest
from pathlib import Path
from types import SimpleNamespace as NS


class Msg:
    def __init__(self, text, uid=5, reply=True):
        self.text = text; self.out = []; self.chat = NS(id=-100)
        self.from_user = NS(id=uid, is_bot=False)
        self.reply_to_message = NS(id=77) if reply else None
    def reply(self, t, **k): self.out.append(t)


class Client:
    def __init__(self, fail=None): self.pinned = []; self.fail = fail
    def pin_chat_message(self, cid, mid, disable_notification=False):
        if self.fail: raise Exception(self.fail)
        self.pinned.append((cid, mid))
    def get_chat_member(self, cid, uid):
        return NS(status="MEMBER", privileges=None)


class QuickPin(unittest.TestCase):
    def setUp(self):
        src = Path(__file__).resolve().parents[1] / "bot" / "parts" / "36_quick_pin.py"
        self.admins = {5}
        ns = {
            "app": NS(on_message=lambda *a, **k: (lambda f: f)), "filters": NS(text=1, group=1),
            "get_bot_name": lambda: "جوكر", "admin_pls": lambda uid, cid: uid in self.admins,
            "ChatMemberStatus": NS(OWNER="OWNER", ADMINISTRATOR="ADMINISTRATOR"),
            "r": NS(get=lambda k: None), "hmshelp": "1",
        }
        exec(compile(src.read_text(encoding="utf-8"), str(src), "exec"), ns)
        self.ns = ns

    def run_flow(self, m, c=None):
        c = c or Client(); return self.ns["jk36_flow"](c, m), c

    def test_admin_pins_with_both_words(self):
        for w in ("ث", "ثبت", "  ثبت ", "جوكر ث"):
            m = Msg(w); handled, c = self.run_flow(m)
            self.assertTrue(handled); self.assertEqual(c.pinned, [(-100, 77)]); self.assertEqual(len(m.out), 1)

    def test_non_admin_gets_message(self):
        for w in ("ث", "ثبت"):
            m = Msg(w, uid=9); handled, c = self.run_flow(m)
            self.assertTrue(handled); self.assertEqual(c.pinned, [])
            self.assertEqual(len(m.out), 1); self.assertIn("يجب انت تكون ادمن للقيام بذلك", m.out[0])

    def test_no_reply_silent(self):
        for uid in (5, 9):
            m = Msg("ثبت", uid=uid, reply=False); handled, c = self.run_flow(m)
            self.assertFalse(handled); self.assertEqual(c.pinned, []); self.assertEqual(m.out, [])

    def test_other_text_ignored(self):
        for w in ("ثابت", "ث ث", "ثبتي"):
            handled, c = self.run_flow(Msg(w)); self.assertFalse(handled)

    def test_bot_without_right(self):
        m = Msg("ث"); handled, c = self.run_flow(m, Client(fail="CHAT_ADMIN_REQUIRED"))
        self.assertTrue(handled); self.assertIn("تثبيت الرسائل", m.out[0])


if __name__ == "__main__":
    unittest.main()
