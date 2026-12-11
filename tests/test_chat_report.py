# -*- coding: utf-8 -*-
"""تقرير محادثات البوت: القنوات (عامة/خاصة) ثم المجموعات (عامة/خاصة) ثم المستخدمين، بالاسم واللينك المباشر."""
import ast, copy, os, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load():
    path = os.path.join(ROOT, "factory", "handlers", "admin2.py")
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    body = [copy.deepcopy(n) for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_chat_report"]
    ns = {}
    exec(compile(ast.Module(body=body, type_ignores=[]), path, "exec"), ns)
    return ns["_chat_report"]


def chat(i, title, kind, link=None, public=False):
    return {"id": i, "type": kind, "title": title, "link": link, "public": public}


class ChatReport(unittest.TestCase):
    def setUp(self):
        self.report = load()
        self.stats = {
            "users": 120,
            "channels": [chat(-1001, "زد قناة", "channel", "https://t.me/zed", True),
                         chat(-1002, "ألف قناة", "channel", "https://t.me/alef", True),
                         chat(-1003, "قناة خاصة", "channel", "https://t.me/+AbC", False)],
            "groups": [chat(-2001, "جروب عام", "supergroup", "https://t.me/pubg", True),
                       chat(-2002, "جروب خاص بدون رابط", "group", None, False)],
            "unknown": [chat(-3001, "-3001", "unknown")],
        }
        self.text = "\n\n".join(self.report("mybot", self.stats))

    def test_order_channels_then_groups_then_users(self):
        marks = ["القنوات العامة", "القنوات الخاصة", "المجموعات العامة", "المجموعات الخاصة",
                 "المستخدمون (الخاص)</b>\n- العدد", "محادثات غير معروفة"]
        pos = [self.text.index(m) for m in marks]
        self.assertEqual(pos, sorted(pos))

    def test_public_and_private_are_not_mixed(self):
        pub = self.text[self.text.index("القنوات العامة"):self.text.index("القنوات الخاصة")]
        self.assertIn("zed", pub); self.assertIn("alef", pub); self.assertNotIn("+AbC", pub)
        priv = self.text[self.text.index("القنوات الخاصة"):self.text.index("المجموعات العامة")]
        self.assertIn("+AbC", priv); self.assertNotIn("zed", priv)
        self.assertNotIn("pubg", priv)

    def test_sorted_by_name_inside_section(self):
        pub = self.text[self.text.index("القنوات العامة"):self.text.index("القنوات الخاصة")]
        self.assertLess(pub.index("ألف قناة"), pub.index("زد قناة"))
        self.assertIn('1. <a href="https://t.me/alef">ألف قناة</a>', pub)
        self.assertNotIn('</a>\n    https://', self.text)   # اللينك على الاسم بس، مش تحته

    def test_chat_without_link_shows_id_not_fake_link(self):
        self.assertIn("جروب خاص بدون رابط\n    ID: <code>-2002</code> • لا يوجد رابط متاح", self.text)

    def test_summary_counts(self):
        self.assertIn("• القنوات : 3 (عامة 2 • خاصة 1)", self.text)
        self.assertIn("• المجموعات : 2 (عامة 1 • خاصة 1)", self.text)
        self.assertIn("• المستخدمون (الخاص) : 120", self.text)

    def test_html_is_escaped(self):
        s = {"users": 0, "channels": [chat(-1, "<b>x</b> & y", "channel", "https://t.me/a?b=1&c=2", True)],
             "groups": [], "unknown": []}
        out = "\n".join(self.report("b", s))
        self.assertIn("&lt;b&gt;x&lt;/b&gt; &amp; y", out)
        self.assertIn("https://t.me/a?b=1&amp;c=2", out)
        self.assertNotIn("<b>x</b>", out)

    def test_long_report_is_split_without_orphan_heading(self):
        s = {"users": 5, "groups": [], "unknown": [],
             "channels": [chat(-i, f"قناة {i:04d}", "channel", f"https://t.me/c{i}", True) for i in range(1, 121)]}
        chunks = self.report("b", s, limit=1200)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(c) <= 1300 for c in chunks))
        for c in chunks:
            self.assertFalse(c.rstrip().endswith("</b>"))      # مفيش عنوان لوحده في آخر رسالة


if __name__ == "__main__":
    unittest.main()
