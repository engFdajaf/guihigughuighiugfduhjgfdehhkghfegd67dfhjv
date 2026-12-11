import glob, os, re, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEALED = ("07_games.py", "11_ranks_welcome.py", "06_fun.py", "00_core.py", "12_source_identity.py",
          "13_assistant_player.py", "18_moderator_addons.py", "21_source_programmer.py", "22_factory_panel.py")
OLD = re.compile(r"(معطل|معطله|مفعل|مفعله|مفتوح|مقفول) (هنا )?من قبل")


def load90():
    g = {}
    exec(compile(open(os.path.join(ROOT, "bot/parts/90_toggle_wording.py"), encoding="utf-8").read(), "90", "exec"), g)
    return g["jk90_rewrite"]


class T(unittest.TestCase):
    def test_no_old_wording_in_unsealed_sources(self):
        bad = []
        for f in glob.glob(os.path.join(ROOT, "bot/parts/*.py")):
            name = os.path.basename(f)
            if name in SEALED or name == "90_toggle_wording.py":
                continue
            for i, ln in enumerate(open(f, encoding="utf-8"), 1):
                if OLD.search(ln) and not ln.lstrip().startswith("#"):
                    bad.append(f"{name}:{i}")
        self.assertEqual(bad, [])

    def test_no_by_header_toggle(self):
        for f in glob.glob(os.path.join(ROOT, "bot/parts/*.py")):
            self.assertNotIn("بواسطة ↤ {m .from_user .mention }", open(f, encoding="utf-8").read(), f)

    def test_runtime_rewrite_for_sealed_files(self):
        rw = load90()
        h = "« من「 [A](tg://user?id=1) 」\n« "
        self.assertEqual(rw(h + "الايموجي مفعل من قبل\n"), "تم فتح الايموجي")
        self.assertEqual(rw(h + "الايموجي معطل من قبل\n"), "تم تعطيل الايموجي")
        self.assertEqual(rw(h + "ردود المطور معطله من قبل\n"), "تم تعطيل ردود المطور")
        self.assertEqual(rw("الرفع معطل من قبل ⚠️"), "تم تعطيل الرفع")
        self.assertEqual(rw("الرفع مفعل من قبل ⚠️"), "تم فتح الرفع")
        self.assertEqual(rw("X مقفول من قبل"), "تم قفل X")
        # مش تبديل: رسايل مش تفعيل/تعطيل
        for t in ("المستخدم محظور من قبل", "العضو ادمن من قبل", "العضو مميز من قبل ⚠️", "الصورة موجودة من قبل"):
            self.assertIsNone(rw(t))


if __name__ == "__main__":
    unittest.main()
