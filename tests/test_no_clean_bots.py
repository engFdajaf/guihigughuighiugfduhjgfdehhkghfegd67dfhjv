# -*- coding: utf-8 -*-
import os, re, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class NoCleanBots(unittest.TestCase):
    def test_button_hidden_and_handler_removed(self):
        src = open(os.path.join(ROOT, "factory/handlers/panel_cleanup.py"), encoding="utf-8").read()
        ns = {}
        body = src.split("from .. import app as _appmod\n", 1)[1].rsplit("\n_install()", 1)[0]
        exec(compile(body.replace("_appmod.admin_panel", "None"), "pc", "exec"), ns) if False else None
        hidden = re.search(r"HIDDEN = \{(.*?)\}", src, re.S).group(1)
        for label in ("تصفية البوتات", "تصفيه البوتات", "Clean bots"):
            self.assertIn(label, hidden)
        admin2 = open(os.path.join(ROOT, "factory/handlers/admin2.py"), encoding="utf-8").read()
        self.assertNotIn('@route("تصفية البوتات"', admin2)
        self.assertNotIn("filter_bots", admin2)
        self.assertNotIn("filter:confirm", admin2)
        self.assertIn('@route("التحقق من البوتات"', admin2)


if __name__ == "__main__":
    unittest.main()
