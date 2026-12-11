import json
import unittest
from pathlib import Path
from types import SimpleNamespace as NS


class _F:
    def __init__(self):
        self.group = self.text = self
    def __and__(self, o): return self
    __or__ = __and__


class _App:
    def on_message(self, *a, **k): return lambda f: f


class _R:
    def __init__(self): self.v = {}
    def get(self, k): return self.v.get(k)
    def set(self, k, val, ex=None): self.v[k] = val
    def delete(self, k): self.v.pop(k, None)
    def srem(self, *a): pass


class Msg:
    def __init__(self, text, uid=1, reply_to=None):
        self.text = text
        self.from_user = NS(id=uid, is_bot=False)
        self.chat = NS(id=-100)
        self.reply_to_message = NS(from_user=NS(id=reply_to, first_name="T")) if reply_to else None
        self.out = []
    def reply(self, t, **k): self.out.append((t, k))
    def stop_propagation(self): self.stopped = True


class Client:
    def __init__(self, issuer_priv=True, reject_emoji=False, target_admin=False):
        self.me = NS(id=555)
        self.calls = []
        self.issuer_priv = issuer_priv
        self.reject_emoji = reject_emoji
        self.target_admin = target_admin
        self.titles = {}
    def get_chat_member(self, cid, ident):
        ident = 2 if ident in ("@bob", 2) else ident
        if ident == 1:
            priv = NS(can_promote_members=self.issuer_priv)
            return NS(status="ADMIN", privileges=priv, user=NS(id=1, first_name="I"), custom_title=None)
        st = "ADMIN" if self.target_admin else "MEMBER"
        return NS(status=st, privileges=None, user=NS(id=2, first_name="Bob"),
                  custom_title=self.titles.get(2), can_be_edited=True)
    def set_administrator_title(self, cid, tid, title):
        if self.reject_emoji and any(ord(ch) > 0x1F000 and ord(ch) < 0x1FB00 for ch in title):
            raise Exception("ADMIN_RANK_EMOJI_NOT_ALLOWED")
        self.calls.append(("title", tid, title)); self.titles[tid] = title


class AdminTitleTests(unittest.TestCase):
    def setUp(self):
        src = Path(__file__).resolve().parents[1] / "bot" / "parts" / "34_admin_title.py"
        self.applied = []
        self.begun = []
        ns = {
            "app": _App(), "filters": _F(), "r": _R(), "hmshelp": "x", "JK_PROG_ID": 9, "JK_HTML": "html",
            "ChatMemberStatus": NS(OWNER="OWNER", ADMINISTRATOR="ADMIN"),
            "_jjson": json, "JK_P_ORDER": ("can_promote_members",),
            "jk_dev_safe": lambda u, c: False, "owner_pls": lambda u, c: False, "mod_pls": lambda u, c: True,
            "get_bot_name": lambda: "جوكر", "get_rank": lambda u, c: "x" if u == 1 else "y",
            "jk_sync_admin": lambda *a: None, "jk_p_esc": lambda s: str(s),
            "jk_p_mention": lambda u: f"@{u.first_name}", "jk_p_default": lambda d=False: {"can_promote_members": True},
            "jk_p_state_for": lambda s, b: s, "jk_p_state_key": lambda *a: "k", "jk_p_edit_kb": lambda *a: "KB",
            "jk_p_bot_privs": lambda c, cid: {"can_promote_members": True},
        }
        def apply(c, cid, tid, state, bot):
            self.applied.append(tid); c.titles.pop(tid, None)   # promote resets the title like Telegram
            c.target_admin = True
            return state, []
        ns["jk_p_apply"] = apply
        exec(compile(src.read_text(encoding="utf-8"), str(src), "exec"), ns)
        ns["JK34_TITLE_DELAY"] = 0
        self.ns = ns

    def test_parse(self):
        p = self.ns["jk34_parse"]
        self.assertEqual(p("رفع ادمن جوكر"), ("ادمن", None, "جوكر"))
        self.assertEqual(p("رفع ادمن 𝑱𝑶𝑲𝑬𝑹 ★ ✿"), ("ادمن", None, "𝑱𝑶𝑲𝑬𝑹 ★ ✿"))
        self.assertEqual(p("رفع ادمن @bob الزعيم"), ("ادمن", "@bob", "الزعيم"))
        self.assertEqual(p("رفع ادمن 123456789 ملك الجروب")[1:], ("123456789", "ملك الجروب"))
        self.assertIsNone(p("رفع ادمن"))
        self.assertIsNone(p("رفع ادمن @bob"))
        self.assertIsNone(p("رفع ادمن 12345678"))
        self.assertIsNone(p("تنزيل ادمن جوكر"))

    def test_reply_promotes_then_sets_title(self):
        c, m = Client(), Msg("رفع ادمن جوكر", reply_to=2)
        self.assertTrue(self.ns["jk34_flow"](c, m))
        self.assertEqual(self.applied, [2])                # old system: promoted at once
        self.assertEqual(c.titles.get(2), "جوكر")          # title set after the promotion

    def test_username_arg_and_decorated(self):
        c, m = Client(), Msg("رفع ادمن @bob 𝑱𝑶𝑲𝑬𝑹")
        self.ns["jk34_flow"](c, m)
        self.assertEqual(len(self.applied), 1)
        self.assertIn("𝑱𝑶𝑲𝑬𝑹", c.titles.values())

    def test_requires_add_admins_permission(self):
        c, m = Client(issuer_priv=False), Msg("رفع ادمن جوكر", reply_to=2)
        self.assertTrue(self.ns["jk34_flow"](c, m))
        self.assertEqual(self.applied, [])
        self.assertIn("اضافة مشرفين", m.out[-1][0])

    def test_emoji_rejected_is_stripped(self):
        c = Client(reject_emoji=True)
        title, note = self.ns["jk34_set_title"](c, -100, 2, "جوكر 😎")      # runs at confirm time
        self.assertEqual(title, "جوكر")
        self.assertIn("ايموجي", note)

    def test_long_title_truncated(self):
        c, m = Client(), Msg("رفع ادمن " + "ا" * 30, reply_to=2)
        self.ns["jk34_flow"](c, m)
        self.assertEqual(len(c.titles[2]), 16)

    def test_title_retried_when_telegram_not_ready_right_after_promote(self):
        c = Client()
        calls = {"n": 0}
        real = c.set_administrator_title
        def flaky(cid, tid, title):
            calls["n"] += 1
            if calls["n"] < 3:
                raise ValueError("User is not an administrator")
            return real(cid, tid, title)
        c.set_administrator_title = flaky
        title, note = self.ns["jk34_set_title"](c, -100, 2, "حمو")
        self.assertEqual(title, "حمو")
        self.assertEqual(calls["n"], 3)

    def test_title_survives_permission_edit(self):
        c = Client(target_admin=True); c.titles[2] = "جوكر"
        ns = self.ns
        # simulate wrapper around orig apply (which clears the title)
        ns["jk_p_apply"](c, -100, 2, {}, {})
        self.assertEqual(c.titles[2], "جوكر")

    def test_self_promotion_blocked(self):
        c, m = Client(), Msg("رفع ادمن 1234567 جوكر")
        c2 = Client()
        c2.get_chat_member = lambda cid, i: NS(status="MEMBER", privileges=None, user=NS(id=1, first_name="I"), can_be_edited=True) if i == 1234567 else Client.get_chat_member(c2, cid, i)
        m = Msg("رفع ادمن جوكر", uid=1, reply_to=1)
        self.ns["jk34_flow"](c, m)
        self.assertEqual(self.applied, [])


if __name__ == "__main__":
    unittest.main()
