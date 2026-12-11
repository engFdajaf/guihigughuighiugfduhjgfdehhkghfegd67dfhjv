import os, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _src(name):
    return open(os.path.join(ROOT, "bot/parts", name), encoding="utf-8").read()


class SetName(unittest.TestCase):
    def test_messages(self):
        for f in ("10_bot_settings.py", "21_source_programmer.py"):
            self.assertIn("ابعت اسم البوت الجديد", _src(f))
        everything = "".join(_src(f) for f in os.listdir(os.path.join(ROOT, "bot/parts")) if f.endswith(".py"))
        for old in ("ارسل اسمي الجديد", "غيرت اسمي"):
            self.assertNotIn(old, everything)
        self.assertIn("تم تغير اسم البوت بي نجاح ✅", _src("10_bot_settings.py"))


if __name__ == "__main__":
    unittest.main()
