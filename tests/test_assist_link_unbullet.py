import os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class T(unittest.TestCase):
    def test_unbullet(self):
        class App:
            def on_message(self, *a, **k): return lambda f: f
        g = {"app": App(), "filters": types.SimpleNamespace(private=1, text=1)}
        exec(compile(open(os.path.join(ROOT, "bot/parts/92_assist_link_unbullet.py"), encoding="utf-8").read(), "92", "exec"), g)
        for raw, want in [("• ربط الحساب عبر جلسة •", "ربط الحساب عبر جلسة"), ("• ربط الحساب عبر رقم •", "ربط الحساب عبر رقم"),
                          ("• الغاء •", "الغاء"), ("• شي تاني •", "• شي تاني •"), ("/start", "/start")]:
            m = types.SimpleNamespace(text=raw); g["jk92_unbullet"](None, m)
            self.assertEqual(m.text, want)

    def test_flow_source_has_no_silent_swallow(self):
        s = open(os.path.join(ROOT, "bot/parts/14_safety_controls.py"), encoding="utf-8").read()
        self.assertIn('t.startswith("/"):\n        r.delete(skey)', s)
        self.assertIn("اختار طريقة الربط من الازرار", s)


if __name__ == "__main__":
    unittest.main()
