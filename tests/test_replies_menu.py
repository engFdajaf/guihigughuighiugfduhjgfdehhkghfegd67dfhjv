"""The replies commands page keeps the photo (caption <= 1000) and only lists real commands."""
import os, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "bot", "parts", "32_replies_menu.py")
FOOTER = '\n\nDeveloper by « <a href="https://t.me/V_SA0">ᒍ O K ᗴ ᖇ</a> »'


def load():
    ns = {"JK_NP_PAGES": {"rd": "old"},
          "JK_PAGES": {"C": "❨ اوامر الردود ❩\n\n⌯ الردود - old\n-\n\n❨ اوامر القفل والفتح بالمسح ❩\n\n⌯ قفل - فتح الروابط"}}
    ns["jk_np_build"] = lambda: {"rd": "old", "pr": "x"}
    exec(compile(open(SRC, encoding="utf-8").read(), SRC, "exec"), ns)
    return ns


class T(unittest.TestCase):
    def test_page_replaced_and_fits_caption(self):
        ns = load(); body = ns["JK_NP_PAGES"]["rd"]
        self.assertTrue(body.startswith("اوامر الردود ⚡ :"))
        self.assertLessEqual(len(body + FOOTER), 1000)

    def test_every_entry_has_dash_and_bracket_line(self):
        body = load()["JK_NP_PAGES"]["rd"]
        blocks = [b for b in body.split("\n\n")[1:]]
        for b in blocks:
            lines = b.split("\n"); self.assertTrue(lines[0].startswith("- ")); self.assertTrue(lines[1].startswith("( "))

    def test_no_unsupported_features_advertised(self):
        body = load()["JK_NP_PAGES"]["rd"]
        for bad in ("مميز", "دمج", "جملة", "AHMED"): self.assertNotIn(bad, body)

    def test_rebuild_keeps_new_look(self):
        ns = load(); self.assertEqual(ns["jk_np_build"]()["rd"], ns["JK32_RD_BODY"]); self.assertEqual(ns["jk_np_build"]()["pr"], "x")

    def test_legacy_page_only_replies_block_changes(self):
        ns = load(); c = ns["JK_PAGES"]["C"]
        self.assertIn("- اضف رد متعدد عام", c); self.assertIn("❨ اوامر القفل والفتح بالمسح ❩", c); self.assertNotIn("old", c)


if __name__ == "__main__":
    unittest.main()
