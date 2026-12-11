import os, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load():
    with open(os.path.join(ROOT, "bot/parts/14_safety_controls.py"), encoding="utf-8") as f:
        src = f.read()
    a = src.index("# اوامر الاذى بس"); b = src.index("def jk_targets_programmer")
    ns = {}; exec(compile(src[a:b], "14slice", "exec"), ns); return ns

class ProgrammerPlay(unittest.TestCase):
    def test_games_bank_and_promotion_are_not_blocked(self):
        f = load()["jk_prog_command_is_harmful"]
        for t in ("رفع ادمن", "رفع ادمن @V_SA0", "ارفع ادمن", "رفع كيكه", "تزوج", "زواج", "فلوسه", "فلوسي", "رشق",
                  "بيع فلوسي 100", "روليت", "اعلام", "تنزيل كيكه", "تنزيل عسل", "رفع القيود", "هلا", "تحويل 100"):
            self.assertFalse(f(t), t)

    def test_harmful_commands_still_blocked(self):
        f = load()["jk_prog_command_is_harmful"]
        for t in ("كتم", "حظر", "طرد", "تقييد", "تحذير", "تنزيل ادمن", "تنزيل", "اطرد @V_SA0", "احظر", "/حظر", "الحظر"):
            self.assertTrue(f(t), t)

    def test_universal_guard_skips_programmer_himself(self):
        with open(os.path.join(ROOT, "bot/parts/14_safety_controls.py"), encoding="utf-8") as fh:
            src = fh.read()
        a = src.index("def jk_prog_universal_guard")
        self.assertIn("m.from_user.id == JK_PROG_ID", src[a:a + 300])

if __name__ == "__main__":
    unittest.main()
