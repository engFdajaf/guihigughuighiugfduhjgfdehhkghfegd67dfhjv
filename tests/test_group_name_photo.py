# -*- coding: utf-8 -*-
import os, unittest
from types import SimpleNamespace as NS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class StopPropagation(Exception):
    pass


class Redis:
    def __init__(self): self.v = {}
    def get(self, k): return self.v.get(k)
    def set(self, k, val, ex=None): self.v[k] = val
    def delete(self, k): self.v.pop(k, None)


class App:
    def on_message(self, *a, **k):
        return lambda fn: fn


class F:
    def __and__(self, o): return self
    def __getattr__(self, n): return self


ADMINS = {1}


def load():
    ns = {"app": App(), "filters": F(), "r": Redis(), "hmshelp": "bot", "botUsername": "LolaBot",
          "get_bot_name": lambda: "لولا", "_enums": NS(ParseMode=NS(HTML="HTML")),
          "admin_pls": lambda uid, cid: uid in ADMINS,
          "ChatMemberStatus": NS(OWNER="owner", ADMINISTRATOR="admin")}
    exec(compile(open(os.path.join(ROOT, "bot", "parts", "101_group_name_photo.py"), encoding="utf-8").read(), "101", "exec"), ns)
    return ns


class Msg:
    def __init__(self, text, uid=1, photo_reply=False, mid=10):
        self.text, self.id = text, mid
        self.from_user = NS(id=uid, is_bot=False)
        self.chat = NS(id=-100)
        self.reply_to_message = NS(photo=NS(file_id="F")) if photo_reply else None
        self.out = []
    def reply(self, text, **kw): self.out.append((text, kw))
    def stop_propagation(self): raise StopPropagation()


class Client:
    me = NS(id=7)
    def __init__(self, can_change=True, boom=False):
        self.can_change, self.boom, self.title, self.photo, self.removed = can_change, boom, None, None, None
    def get_chat_member(self, cid, uid):
        return NS(status="admin", privileges=NS(can_change_info=self.can_change))
    def set_chat_title(self, cid, t):
        if self.boom: raise RuntimeError("x")
        self.title = t
    def download_media(self, fid, file_name=None):
        return file_name
    def set_chat_photo(self, cid, photo=None):
        if self.boom: raise RuntimeError("x")
        self.photo = photo


def run(ns, c, m):
    try:
        ns["jk101_group"](c, m)
    except StopPropagation:
        return True
    return False


class T(unittest.TestCase):
    def test_kind(self):
        ns = load()
        for t, k in (("تعيين اسم", "name"), ("لولا تعين اسم", "name"), ("تعيين صوره", "photo"), ("تعيين صورة", "photo"),
                     ("تعيين اسم البوت", None), ("كلام", None)):
            self.assertEqual(ns["jk101_kind"](t), k, t)

    def test_name_flow(self):
        ns, c = load(), Client()
        m = Msg("تعيين اسم")
        self.assertTrue(run(ns, c, m)); self.assertEqual(m.out[0][0], "ارسل الاسم الجديد")
        m2 = Msg("جوكر مثلا")
        self.assertTrue(run(ns, c, m2))
        self.assertEqual(c.title, "جوكر مثلا"); self.assertEqual(m2.out[0][0], "تم تعيين الاسم بنجاح ✨")
        m3 = Msg("جوكر مثلا")                              # الحالة اتمسحت: رسالة عادية
        self.assertFalse(run(ns, c, m3)); self.assertEqual(m3.out, [])

    def test_rights_cached_second_command_makes_no_telegram_call(self):
        ns, c = load(), Client()
        calls = []
        orig = c.get_chat_member
        c.get_chat_member = lambda cid, uid: (calls.append(1), orig(cid, uid))[1]
        run(ns, c, Msg("تعيين اسم")); self.assertEqual(len(calls), 1)
        run(ns, c, Msg("جوكر")); run(ns, c, Msg("تعيين اسم"))
        self.assertEqual(len(calls), 1)                      # التاني والتالت من المخزّن

    def test_no_rights_is_rechecked_live_after_admin_fixes_it(self):
        ns, c = load(), Client(can_change=False)
        m = Msg("تعيين اسم"); run(ns, c, m)
        self.assertIn("لا امتلك", m.out[0][0])
        c.can_change = True                                  # الادمن رفع البوت وجرب تاني على طول
        m2 = Msg("تعيين اسم"); run(ns, c, m2)
        self.assertEqual(m2.out[0][0], "ارسل الاسم الجديد")

    def test_registered_admin_skips_live_telegram_check(self):
        ns, c = load(), Client()
        live = []
        ns["_jk49_orig_admin_pls"] = lambda uid, cid: uid == 1
        ns["admin_pls"] = lambda uid, cid: (live.append(uid), False)[1]
        m = Msg("تعيين اسم"); run(ns, c, m)
        self.assertEqual((m.out[0][0], live), ("ارسل الاسم الجديد", []))
        m2 = Msg("تعيين اسم", uid=5); run(ns, c, m2)       # مش مسجّل: بنسأل الحي ويترفض
        self.assertEqual(live, [5]); self.assertIn("لا تملك", m2.out[0][0])

    def test_name_other_user_not_captured_and_cancel(self):
        ns, c = load(), Client()
        run(ns, c, Msg("تعيين اسم"))
        other = Msg("اسم", uid=2)
        self.assertFalse(run(ns, c, other)); self.assertIsNone(c.title)
        cancel = Msg("الغاء")
        self.assertTrue(run(ns, c, cancel)); self.assertEqual(cancel.out[0][0], "تم الالغاء"); self.assertIsNone(c.title)

    def test_long_name_rejected(self):
        ns, c = load(), Client()
        run(ns, c, Msg("تعيين اسم"))
        m = Msg("ا" * 200)
        run(ns, c, m)
        self.assertIsNone(c.title); self.assertIn("اقل من 128", m.out[0][0])

    def test_photo_flow(self):
        ns, c = load(), Client()
        m = Msg("تعيين صوره")
        self.assertTrue(run(ns, c, m)); self.assertEqual(m.out[0][0], "قم بالرد علي صورة"); self.assertIsNone(c.photo)
        m = Msg("تعيين صوره", photo_reply=True)
        self.assertTrue(run(ns, c, m))
        self.assertIsNotNone(c.photo); self.assertEqual(m.out[0][0], "تم تعيين الصورة بنجاح ✨")
        self.assertFalse(os.path.exists(c.photo))              # الملف المؤقت اتمسح

    def test_member_gets_user_denial(self):
        ns, c = load(), Client()
        for t in ("تعيين اسم", "تعيين صوره"):
            m = Msg(t, uid=5, photo_reply=True)
            self.assertTrue(run(ns, c, m)); self.assertEqual(m.out[0][0], "انت لا تملك الصلاحيه لفعل هذا ✨")
        self.assertIsNone(ns["r"].get("-100:setTitle:5:bot"))

    def test_bot_without_change_info_answers_for_itself(self):
        ns, c = load(), Client(can_change=False)
        for t in ("تعيين اسم", "تعيين صوره"):
            m = Msg(t, photo_reply=True)
            self.assertTrue(run(ns, c, m))
            self.assertEqual(m.out[0][0], '<a href="https://t.me/LolaBot">انا لا امتلك الصلاحيات الكافيه للقيام بذلك ✨</a>')
        self.assertIsNone(ns["r"].get("-100:setTitle:1:bot"))   # مفيش انتظار اسم لو البوت مش قادر

    def _title_with_error(self, exc, api=None):
        ns = load()
        if api:
            ns["jk_promo_api"] = api
        c = Client()
        def boom(cid, t): raise exc
        c.set_chat_title = boom
        run(ns, c, Msg("تعيين اسم"))
        m = Msg("اسم جديد")
        run(ns, c, m)
        return m.out[0][0]

    def test_permission_error_becomes_bot_denial(self):
        class ChatAdminRequired(Exception): pass
        self.assertIn("انا لا امتلك الصلاحيات الكافيه للقيام بذلك", self._title_with_error(ChatAdminRequired("CHAT_ADMIN_REQUIRED")))

    def test_not_modified_counts_as_success(self):          # بوت تاني غيّر الاسم في نفس اللحظة
        class ChatNotModified(Exception): pass
        self.assertEqual(self._title_with_error(ChatNotModified("CHAT_NOT_MODIFIED")), "تم تعيين الاسم بنجاح ✨")

    def test_unknown_error_is_not_reported_as_missing_permission(self):
        out = self._title_with_error(RuntimeError("x"), api=lambda *a, **k: (None, "Bad Request: something odd"))
        self.assertNotIn("انا لا امتلك الصلاحيات الكافيه للقيام بذلك", out)
        self.assertIn("خطأ مؤقت", out)

    def test_unknown_error_recovers_through_bot_api(self):
        out = self._title_with_error(RuntimeError("peer"), api=lambda *a, **k: ({}, None))
        self.assertEqual(out, "تم تعيين الاسم بنجاح ✨")


if __name__ == "__main__":
    unittest.main()
