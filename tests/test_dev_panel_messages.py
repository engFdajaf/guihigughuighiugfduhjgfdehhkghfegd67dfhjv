"""رسائل لوحة المطور: التواصل، الاشتراك الاجباري، تفعيل البوت في الجروب (صلي على النبي)."""
import os, re, types, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


class Store(dict):
    def set(self, k, v, ex=None): self[k] = v
    def delete(self, k, *a): self.pop(k, None)


class Msg:
    def __init__(self): self.out = []
    def reply(self, t, quote=None, **kw): self.out.append(t)


class ContactMessages(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        ns = {"hmshelp": "7", "r": self.store, "_dv_val": lambda k: self.store.get(k),
              "_dv_run_command": lambda *a: "orig"}
        exec(compile(read("bot/parts/80_dev_contact_messages.py"), "80", "exec"), ns)
        self.run_cmd = ns["_dv_run_command"]

    def test_flow(self):
        m = Msg()
        self.run_cmd(None, m, 1, "ct0"); self.assertEqual(m.out[-1], "✅ تم تعطيل التواصل")
        self.run_cmd(None, m, 1, "ct1"); self.assertEqual(m.out[-1], "✅ تم تفعيل التواصل")
        self.assertTrue(self.store.get("7:ContactOn"))
        self.run_cmd(None, m, 1, "ct1"); self.assertEqual(m.out[-1], "✅ تم تفعيل التواصل")
        self.run_cmd(None, m, 1, "ct0"); self.assertEqual(m.out[-1], "✅ تم تعطيل التواصل")
        self.assertFalse(self.store.get("7:ContactOn"))

    def test_other_commands_pass_through(self):
        self.assertEqual(self.run_cmd(None, Msg(), 1, "users"), "orig")


class StaticTexts(unittest.TestCase):
    def test_forced_sub_texts(self):
        s = read("bot/parts/17_developer_panel.py")
        self.assertIn("تم تفعيل الاشتراك الإجباري بنجاح -🖱️", s)
        self.assertIn("تم تعطيل الاشتراك الإجباري بنجاح -🖱️", s)
        self.assertNotIn("تم تفعيل الاشتراك الاجباري ✅", s)
        self.assertNotIn("تم تعطيل الاشتراك الاجباري ✅", s)

    def test_group_activation_texts(self):
        s = read("bot/parts/08_menus.py")
        self.assertIn("تم تفعيل البوت بنجاح", s)
        self.assertIn("صلي على النبي وتبسم ♥️✨", s)
        self.assertNotIn("تم تفعيل المجموعة ورفعت كل الادمن", s)
        self.assertNotIn("المجموعة مفعلة من قبل", s)
        self.assertIn("- تم تفعيل البوت بنجاح .", s)
        # رسالة النجاح لازم تيجي قبل رسالة الصلاة
        self.assertLess(s.index("تم تفعيل البوت بنجاح"), s.index("صلي على النبي وتبسم ♥️✨"))


if __name__ == "__main__":
    unittest.main()


class IdDefaultOff(unittest.TestCase):
    def test_menu_uses_enable_key(self):
        enables = [("الرابط", "disableLINK", "dis"), ("الايدي", "disableID", "dis")]
        exec(compile(read("bot/parts/81_id_default_off.py"), "81", "exec"), {"JK_ENABLES": enables})
        self.assertEqual(enables[1], ("الايدي", "enableID", "en"))
        self.assertEqual(enables[0][1], "disableLINK")

    def test_gate_and_toggles(self):
        s = read("bot/parts/08_menus.py")
        self.assertIn("الايدي تم تعطيله ، اطلب من الادمن تفعيله 😊♥️", s)
        self.assertNotIn("disableID:", s)
        self.assertIn("if not r .get (f'{m .chat .id }:enableID:{hmshelp }'):\n        return m .reply ('الايدي تم تعطيله", s)


class SessionMenu(unittest.TestCase):
    def test_two_session_buttons_and_site_message(self):
        s = read("factory/handlers/admin2.py")
        self.assertIn('kb([[SESS_ACC], [SESS_SITE], [CANCEL]])', s)
        self.assertIn('SESS_SITE = "جلسه حساب—عبر الموقع"', s)
        self.assertIn('f"يمكنك استخراج جلسه من هذا الموقع\\n\\n{SESS_SITE_URL}"', s)
        self.assertNotIn("استخراج جلسة من الموقع", s)   # زرار الانلاين القديم اتشال
        self.assertIn('SESS_SITE_URL = "https://elnqyb.shop/telegram/session"', s)
