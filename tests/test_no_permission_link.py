# -*- coding: utf-8 -*-
import os, unittest
from types import SimpleNamespace as NS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def make(username="LolaBot"):
    ns = {"botUsername": username, "_enums": NS(ParseMode=NS(HTML="HTML"))}
    exec(compile(open(os.path.join(ROOT, "bot", "parts", "64_no_permission_link.py"), encoding="utf-8").read(), "64", "exec"), ns)

    class Message:
        def __init__(self): self.out = []
        def reply_text(self, text, quote=None, **kw): self.out.append((text, quote, kw)); return "ok"
        reply = reply_text
    ns["jk64_install"](Message)
    ns["jk64_install"](Message)      # idempotent
    return ns, Message()


class T(unittest.TestCase):
    def test_all_denial_variants_become_link(self):
        for t in ("✨ عذراً الامر يخص ↤〖 الادمن 〗فقط .", "« هذا الامر يخص ( المدير وفوق ) بس",
                  "✨ انت لا تملك الصلاحيه لفعل هذا", "عذرا الامر يخص ↤〖 المالك 〗فقط ."):
            ns, m = make()
            m.reply(t, quote=True)
            text, quote, kw = m.out[0]
            self.assertEqual(text, '<a href="https://t.me/LolaBot">انت لا تملك الصلاحيه لفعل هذا ✨</a>')
            self.assertEqual((quote, kw["parse_mode"]), (True, "HTML"))

    def test_keyword_text_and_reply_text(self):
        ns, m = make()
        m.reply_text(text="عذراً الامر يخص ↤〖 الادمن 〗فقط .")
        self.assertIn("t.me/LolaBot", m.out[0][0])

    def test_other_replies_untouched(self):
        ns, m = make()
        m.reply("تم كتم العضو", quote=True)
        self.assertEqual(m.out[0], ("تم كتم العضو", True, {}))
        m.reply("هذا الامر يخص" + "ك" * 300)
        self.assertNotIn("<a", m.out[1][0])

    def test_no_username_plain_text(self):
        ns, m = make(username="")
        m.reply("عذراً الامر يخص ↤〖 الادمن 〗فقط .")
        self.assertEqual(m.out[0][0], "انت لا تملك الصلاحيه لفعل هذا ✨")
        self.assertEqual(m.out[0][2], {})

    def test_control_commands_get_mashrif_message(self):
        for t in ("يجب انت تكون ادمن للقيام بذلك", "يجب ان تكون ادمن لتنفيذ الامر", "يجب ان تكون ادمن لاستخدام الامر"):
            ns, m = make()
            m.reply(t, quote=True)
            self.assertEqual(m.out[0], ("يجب انت تكون مشرف لاستخدام الامر 🖱️", True, {}))

    def test_not_in_admin_list_becomes_blue_link_same_text(self):
        t = "هذا المستخدم غير موجود في قائمه المشرفين ✨"
        ns, m = make()
        m.reply(t, quote=True)
        text, quote, kw = m.out[0]
        self.assertEqual(text, '<a href="https://t.me/LolaBot">' + t + '</a>')
        self.assertEqual((quote, kw["parse_mode"]), (True, "HTML"))
        ns, m = make("")                      # اسم البوت مش معروف: النص زي ما هو
        m.reply(t, quote=True)
        self.assertEqual(m.out[0][0], t)

    def test_group_name_photo_and_no_perm_replies_are_blue_links(self):
        for t in ("تم تعيين الاسم بنجاح ✨", "تم تعيين الصورة بنجاح ✨", "انا لا امتلك الصلاحيات الكافيه للقيام بذلك ✨"):
            ns, m = make()
            m.reply(t, quote=True)
            text, quote, kw = m.out[0]
            self.assertEqual(text, '<a href="https://t.me/LolaBot">' + t + '</a>')
            self.assertEqual((quote, kw["parse_mode"]), (True, "HTML"))
        ns, m = make()                         # «ارسل الاسم الجديد» عادية زي كوبرا
        m.reply("ارسل الاسم الجديد", quote=True)
        self.assertEqual(m.out[0][0], "ارسل الاسم الجديد")

    def test_return_value_kept(self):
        ns, m = make()
        self.assertEqual(m.reply("عذراً الامر يخص ↤〖 الادمن 〗فقط ."), "ok")


if __name__ == "__main__":
    unittest.main()
