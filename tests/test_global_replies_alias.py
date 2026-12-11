import os, unittest
from types import SimpleNamespace as NS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ns = {"get_bot_name": lambda: "جوكر", "app": NS(on_message=lambda *a, **k: (lambda f: f)), "filters": NS(text=1)}
exec(compile(open(os.path.join(ROOT, "bot/parts/65_global_replies_alias.py"), encoding="utf-8").read(), "65", "exec"), ns)
f = ns["jk65_canonical"]


class T(unittest.TestCase):
    def test_variants(self):
        self.assertEqual(f("الردود العام"), "الردود العامه")
        self.assertEqual(f("الردود العامة"), "الردود العامه")
        self.assertEqual(f("مسح الردود العام"), "مسح الردود العامه")
        self.assertEqual(f("مسح الردود العامة"), "مسح الردود العامه")
        self.assertEqual(f("جوكر الردود العام"), "جوكر الردود العامه")

    def test_original_and_others_untouched(self):
        for t in ("الردود العامه", "الردود", "اضف رد عام", "الردود العامه جدا", ""):
            self.assertIsNone(f(t), t)

    def test_handler_rewrites(self):
        m = NS(text="الردود العام")
        ns["jk65_alias"](None, m)
        self.assertEqual(m.text, "الردود العامه")


if __name__ == "__main__":
    unittest.main()
