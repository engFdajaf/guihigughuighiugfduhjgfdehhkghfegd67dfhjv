import os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Panel(unittest.TestCase):
    def test_strip_rows_and_install(self):
        base = types.SimpleNamespace(admin_panel=lambda programmer=False, lang="ar": types.SimpleNamespace(
            keyboard=[["تفعيل الصانع", "تعطيل الصانع"], ["تفعيل الاشتراك", "تعطيل الاشتراك"], ["Enable subscription"], ["حظر بوت"]]))
        src = open(os.path.join(ROOT, "factory/handlers/panel_cleanup.py"), encoding="utf-8").read()
        src = src.replace("from .. import app as _appmod\n", "")
        ns = {"_appmod": base}
        exec(compile(src, "pc", "exec"), ns)
        self.assertEqual(base.admin_panel().keyboard, [["تفعيل الصانع", "تعطيل الصانع"], ["حظر بوت"]])
        ns["_install"](); self.assertEqual(len(base.admin_panel().keyboard), 2)    # مفيش تغليف مرتين


if __name__ == "__main__":
    unittest.main()
