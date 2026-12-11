import os, sys, types, unittest, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(rows_users):
    fake_kb = types.SimpleNamespace(keyboard=[["a"], ["b"]])
    appmod = types.SimpleNamespace(admin_panel=lambda programmer=False, lang="ar": types.SimpleNamespace(keyboard=[["a"], ["b"]]))
    calls = []

    def q(sql, args=()):
        return rows_users

    def one(sql, args=()):
        if "banned=1" in sql:
            return {"n": sum(1 for u in rows_users if u["banned"])}
        if "joined>" in sql:
            return {"n": sum(1 for u in rows_users if u["joined"] > args[0])}
        return {"n": len(rows_users)}
    db = types.SimpleNamespace(q=q, one=one)
    ns = {"__name__": "x", "_appmod": appmod, "db": db, "route": lambda *a, **k: (lambda f: f),
          "is_admin": lambda u: True}
    src = open(os.path.join(ROOT, "factory/handlers/user_stats.py"), encoding="utf-8").read()
    src = src.replace("from .. import app as _appmod\n", "").replace("from .. import db\n", "").replace("from ..app import route, is_admin\n", "")
    exec(compile(src, "us", "exec"), ns)
    return ns, appmod


class UserStats(unittest.TestCase):
    def test_counts_and_lines(self):
        now = time.time()
        users = [{"id": 1, "name": "A<b>", "username": "aa", "banned": 0, "joined": now},
                 {"id": 2, "name": "", "username": "", "banned": 1, "joined": now - 999999}]
        ns, appmod = load(users)
        self.assertEqual(ns["user_counts"](), (2, 1, 1))
        lines = ns["user_lines"]()
        self.assertEqual(len(lines), 2)
        self.assertEqual(lines[0], '1- <a href="tg://user?id=2">-</a> | 2 🚫')   # ترتيب بالايدي تنازلي زي البوت
        self.assertEqual(lines[1], '2- <a href="https://t.me/aa">A&lt;b&gt;</a> | 1 | @aa')

    def test_button_added_once_and_chunks(self):
        ns, appmod = load([])
        rows = appmod.admin_panel().keyboard
        self.assertIn(["المستخدمين", "مصنع البوتات"], rows); self.assertNotIn(["الاحصائيات"], rows)
        self.assertEqual(sum(1 for r in rows if r == ["المستخدمين", "مصنع البوتات"]), 1)
        pages = ns["chunks"]([f"{i}. x" for i in range(2000)])
        self.assertTrue(all(len(p) <= 3600 for p in pages)); self.assertGreater(len(pages), 1)
        self.assertEqual(sum(p.count("\n") + 1 for p in pages), 2000)


if __name__ == "__main__":
    unittest.main()
