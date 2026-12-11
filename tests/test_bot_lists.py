# -*- coding: utf-8 -*-
"""زرّين بس للبوتات المصنوعة: المدفوعة والمجانية (بدل أزرار الاحصائيات المتفرقة)."""
import ast, copy, os, re, time, types, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {"BOTS_PAGE", "BOT_KINDS", "_paid_owners", "_bot_kind", "_bot_button_text", "_bots_page"}


def load_logic(bots, subs):
    path = os.path.join(ROOT, "factory", "handlers", "admin2.py")
    tree = ast.parse(open(path, encoding="utf-8").read())
    body = []
    for node in tree.body:
        name = node.name if isinstance(node, ast.FunctionDef) else (
            node.targets[0].id if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) else None)
        if name in NAMES:
            body.append(copy.deepcopy(node))
    fake_db = types.SimpleNamespace(q=lambda sql, args=(): (
        [dict(r) for r in subs if r["plan"] == "paid"] if "FROM subs" in sql else [dict(b) for b in bots]))
    ns = {
        "db": fake_db, "time": time, "days_left": lambda ts: max(0, int((ts - time.time()) / 86400)),
        "runner": types.SimpleNamespace(running_count=lambda: 2),
        "config": types.SimpleNamespace(MAX_RUNNING_BOTS=50),
        "ikb": lambda rows: ("INLINE", rows),
        "_state": lambda b: "شغال",
    }
    exec(compile(ast.Module(body=body, type_ignores=[]), path, "exec"), ns)
    return ns


def bot(i, owner, force=0):
    return {"bot_id": i, "owner_id": owner, "username": f"b{i}", "status": "active", "force_paid": force, "created": i}


class BotLists(unittest.TestCase):
    def setUp(self):
        now = time.time()
        self.bots = [bot(1, 10), bot(2, 20), bot(3, 30, force=1), bot(4, 40), bot(5, 50)]
        self.subs = [{"user_id": 20, "plan": "paid", "expires_at": now + 5 * 86400},
                     {"user_id": 40, "plan": "paid", "expires_at": now - 86400},       # منتهي: لسه مدفوع
                     {"user_id": 10, "plan": "free", "expires_at": now + 86400}]
        self.ns = load_logic(self.bots, self.subs)

    def ids(self, kind):
        _text, markup = self.ns["_bots_page"](kind)
        return [int(row[0][1].split(":")[1]) for row in markup[1] if row[0][1].startswith("ab2o:")]

    def test_paid_and_free_split_covers_every_bot_once(self):
        paid, free = self.ids("paid"), self.ids("free")
        self.assertEqual(sorted(paid), [2, 3, 4])      # اشتراك فعال + دائم + اشتراك منتهي
        self.assertEqual(sorted(free), [1, 5])
        self.assertEqual(sorted(paid + free), [1, 2, 3, 4, 5])

    def test_header_has_count_and_running(self):
        text, _ = self.ns["_bots_page"]("paid")
        self.assertIn("البوتات المدفوعة: 3", text)
        self.assertIn("2 / 50", text)

    def test_button_text_shows_days_or_permanent(self):
        _text, markup = self.ns["_bots_page"]("paid")
        labels = {int(r[0][1].split(":")[1]): r[0][0] for r in markup[1]}
        self.assertIn("دائم", labels[3])
        self.assertIn("4 يوم", labels[2])
        self.assertNotIn("يوم", labels[4])             # المنتهي بدون عدّاد

    def test_empty_list_has_no_keyboard(self):
        ns = load_logic([], [])
        text, markup = ns["_bots_page"]("free")
        self.assertIsNone(markup)
        self.assertIn("مفيش بوتات", text)

    def test_pagination(self):
        bots = [bot(i, 1000 + i) for i in range(1, 46)]
        ns = load_logic(bots, [])
        text, markup = ns["_bots_page"]("free", 0)
        rows = markup[1]
        self.assertEqual(len(rows), 21)                # 20 بوت + صف التنقل
        self.assertEqual(rows[-1], [("التالي ▶", "ab2:list:free:1")])
        _t, m2 = ns["_bots_page"]("free", 2)
        self.assertEqual(len(m2[1]), 6)                # 5 بوتات + السابق
        self.assertEqual(m2[1][-1], [("◀ السابق", "ab2:list:free:1")])
        self.assertIn("صفحة 1 / 3", text)

    def test_panel_has_two_buttons_instead_of_stats_buttons(self):
        src = open(os.path.join(ROOT, "factory", "app.py"), encoding="utf-8").read()
        panel = src[src.index("def admin_panel"):src.index("SEC_IMAGES =")]
        for gone in ("احصائيات البوتات المصنوعة", "الاحصائيات", "البوتات المصنوعة", "معلومات التنصيب"):
            self.assertNotIn(f'"{gone}"', panel)
        self.assertIn('["البوتات المدفوعة", "البوتات المجانية"]', panel)
        handlers = open(os.path.join(ROOT, "factory", "handlers", "admin2.py"), encoding="utf-8").read()
        for gone in ("احصائيات البوتات المصنوعة", "معلومات التنصيب", '"الاحصائيات"', '"البوتات المصنوعة"'):
            self.assertNotIn(f"@route({gone}" if gone.startswith('"') else f'@route("{gone}"', handlers)


if __name__ == "__main__":
    unittest.main()
