import os, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class T(unittest.TestCase):
    def test_source_guards(self):
        s = open(os.path.join(ROOT, "bot/parts/15_welcome_games.py"), encoding="utf-8").read()
        self.assertIn("jk_welcome_is_setter(cid, uid)", s)
        self.assertEqual(s.count("jk_welcome_owner_key(cid), uid, ex=600"), 1)
        # الميديا كمان لازم تتحقق من اللي كتب الامر
        media = s[s.index("def jk_welcome_media"):]
        self.assertIn("not jk_welcome_is_setter(cid, uid)", media[:400])


if __name__ == "__main__":
    unittest.main()
