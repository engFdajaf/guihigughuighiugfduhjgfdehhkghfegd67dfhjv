import os, re, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def src(name):
    with open(os.path.join(ROOT, "bot/parts", name), encoding="utf-8") as f:
        return f.read()


class T(unittest.TestCase):
    def test_lock_allowed_is_admin_level(self):
        g = {"admin_pls": lambda u, c: u == 1, "owner_pls": lambda u, c: False, "mod_pls": lambda u, c: False}
        code = src("14_safety_controls.py")
        a = code.index("def jk_lock_allowed"); b = code.index("def jk_lock_action_kb")
        exec(code[a:b], g)
        for perm in ("mod", "owner"):
            self.assertTrue(g["jk_lock_allowed"](1, 5, perm))
            self.assertFalse(g["jk_lock_allowed"](2, 5, perm))
        self.assertIn("الادمن وفوق", g["jk_lock_perm_msg"]("owner"))

    def test_moderation_lock_blocks_use_admin(self):
        code = src("03_moderation.py")
        a, b = code.index("# >>> ban_pls"), code.index("# <<< ban_pls")
        lines = (code[:a] + code[b:]).split("\n")   # ban_pls نفسها بتستخدم mod_pls عن قصد
        cur = None
        for i, l in enumerate(lines, 1):
            self.assertNotIn("mod_pls", l, i)
            self.assertNotIn("المدير وفوق", l, i)

    def test_protection_commands_removed(self):
        code = src("03_moderation.py")
        for w in ("تفعيل الحماية", "تعطيل الحماية", "تفعيل الحمايه", "تعطيل الحمايه"):
            self.assertNotIn(w, code)

    def test_help_text_fix(self):
        code = src("88_admin_locks_panel.py")
        a = code.index("def jk88_fix_help_text"); b = code.index("def jk88_fix_help_labels")
        g = {}
        exec(code[a:b], g)
        page = "⌯ تفعيل ↣ ↢ تعطيل اطردني\n⌯ تفعيل ↣ ↢ تعطيل الحماية\n⌯ تفعيل ↣ ↢ تعطيل المنشن\n⌯ تفعيل ↣ ↢ تعطيل الموسيقى ( المدير وفوق )\n"
        out = g["jk88_fix_help_text"](page)
        self.assertNotIn("الحماية", out)
        self.assertIn("المنشن", out)
        self.assertIn("( الادمن وفوق )", out)

    def test_denial_map_all_admin(self):
        code = src("67_member_denial.py")
        a = code.index("JK67_COMMANDS = {"); b = code.index("}", a)
        self.assertNotIn('"mod"', code[a:b])

    def test_welcome_and_replies_are_admin_level(self):
        self.assertNotIn("mod_pls", src("15_welcome_games.py"))
        self.assertNotIn("المدير وفوق", src("15_welcome_games.py"))
        lines = src("05_custom_commands.py").split("\n")
        heads = ("تعطيل الردود", "تفعيل الردود", "تعطيل ردود الاعضاء", "تفعيل ردود الاعضاء", "ردود الاعضاء",
                 "مسح ردود الاعضاء", "الردود", "مسح الردود", "مسح رد", "الردود المميزه", "مسح الردود المميزه", "مسح رد مميز")
        found = 0
        for i, l in enumerate(lines):
            if any(l.strip().startswith(f"if text =='{h}'") for h in heads):
                found += 1
                blk = "\n".join(lines[i:i + 6])
                self.assertIn("admin_pls", blk, l)
                self.assertNotIn("المدير وفوق", blk, l)
        self.assertGreaterEqual(found, 12)


if __name__ == "__main__":
    unittest.main()
