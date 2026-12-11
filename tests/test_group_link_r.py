# -*- coding: utf-8 -*-
import os, unittest
from types import SimpleNamespace as NS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class StopPropagation(Exception):
    pass


class Redis:
    def __init__(self): self.v = {}
    def get(self, k): return self.v.get(k)


class App:
    def on_message(self, *a, **k):
        return lambda fn: fn


class F:
    def __and__(self, o): return self
    def __getattr__(self, n): return self


def load():
    ns = {"app": App(), "filters": F(), "r": Redis(), "hmshelp": "bot", "botUsername": "LolaBot",
          "get_bot_name": lambda: "لولا", "_enums": NS(ParseMode=NS(HTML="HTML"))}
    exec(compile(open(os.path.join(ROOT, "bot", "parts", "100_group_link_r.py"), encoding="utf-8").read(), "100", "exec"), ns)
    return ns


class Msg:
    def __init__(self, text, username=None, invite=None):
        self.text = text
        self.from_user = NS(id=5, is_bot=False)
        self.chat = NS(id=-100, username=username, invite_link=invite)
        self.out = []
    def reply(self, text, **kw): self.out.append((text, kw))
    def stop_propagation(self): raise StopPropagation()


class Client:
    def __init__(self, invite=None, export=None, boom=False):
        self.invite, self.export, self.boom = invite, export, boom
    def get_chat(self, cid): return NS(invite_link=self.invite)
    def export_chat_invite_link(self, cid):
        if self.boom: raise RuntimeError("no right")
        return self.export


class T(unittest.TestCase):
    def run_cmd(self, ns, c, m):
        try:
            ns["jk100_group_link"](c, m)
        except StopPropagation:
            return True
        return False

    def test_command_matching(self):
        ns = load()
        for t in ("ر", " ر ", "لولا ر"):
            self.assertTrue(ns["jk100_is_cmd"](t), t)
        for t in ("رد", "ر ر", "رابط", "كلام ر", ""):
            self.assertFalse(ns["jk100_is_cmd"](t), t)

    def test_public_group_uses_username_plain_text_with_preview(self):
        ns = load(); m = Msg("ر", username="rapgroup")
        self.assertTrue(self.run_cmd(ns, Client(), m))
        text, kw = m.out[0]
        self.assertEqual(text, "https://t.me/rapgroup")
        self.assertTrue(kw["quote"]); self.assertFalse(kw["disable_web_page_preview"]); self.assertNotIn("parse_mode", kw)

    def test_private_group_uses_primary_invite_link(self):
        ns = load(); m = Msg("ر")
        self.run_cmd(ns, Client(invite="https://t.me/+UjMirqb6ETRhMmNk"), m)
        self.assertEqual(m.out[0][0], "https://t.me/+UjMirqb6ETRhMmNk")

    def test_private_group_creates_link_when_none(self):
        ns = load(); m = Msg("ر")
        self.run_cmd(ns, Client(invite=None, export="https://t.me/+new"), m)
        self.assertEqual(m.out[0][0], "https://t.me/+new")

    def test_failure_is_bot_blue_link(self):
        ns = load(); m = Msg("ر")
        self.assertTrue(self.run_cmd(ns, Client(boom=True), m))
        text, kw = m.out[0]
        self.assertEqual(text, '<a href="https://t.me/LolaBot">لا املك الصلاحيه لفعل هذا ✨</a>')
        self.assertEqual(kw["parse_mode"], "HTML")

    def test_disabled_link_and_other_text_ignored(self):
        ns = load(); m = Msg("ر", username="g")
        ns["r"].v["-100:disableLINK:bot"] = 1
        self.assertFalse(self.run_cmd(ns, Client(), m)); self.assertEqual(m.out, [])
        ns = load(); m = Msg("رد", username="g")
        self.assertFalse(self.run_cmd(ns, Client(), m)); self.assertEqual(m.out, [])


if __name__ == "__main__":
    unittest.main()
