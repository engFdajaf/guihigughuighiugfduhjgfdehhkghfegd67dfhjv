# -*- coding: utf-8 -*-
"""التخزين المحلي (SQLite) لفحص المحادثات/الاذاعة/المسح، رسائل خطأ الحساب المساعد، وقناة السورس T4_4C."""
import ast, copy, os, sqlite3, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import importlib.util

from factory import config, pgconn


def _load_real(name):
    """نسخة سليمة من ملف في factory: اختبارات تانية بتبدّل دوال جواها بشكل دائم، فبنحمّله من الملف."""
    spec = importlib.util.spec_from_file_location(f"factory._{name}_real", os.path.join(ROOT, "factory", name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _real_pgconn():
    return _load_real("pgconn")


def _make_storage(path):
    con = sqlite3.connect(path)
    con.executescript("""
        CREATE TABLE redis_kv (key TEXT PRIMARY KEY, value TEXT NOT NULL, expires_at BIGINT NULL);
        CREATE TABLE redis_sets (key TEXT NOT NULL, member TEXT NOT NULL, PRIMARY KEY (key, member));
        CREATE TABLE redis_hashes (key TEXT NOT NULL, field TEXT NOT NULL, value TEXT NOT NULL, PRIMARY KEY (key, field));
        CREATE TABLE redis_zsets (key TEXT NOT NULL, member TEXT NOT NULL, score DOUBLE PRECISION NOT NULL, PRIMARY KEY (key, member));
    """)
    con.executemany("INSERT INTO redis_sets VALUES (?,?)", [
        ("bot:12:12:UsersList", "111"), ("bot:12:12:UsersList", "222"),
        ("bot:12:enablelist:12", "-100333"), ("bot:123:x", "5")])
    con.executemany("INSERT INTO redis_kv VALUES (?,?,NULL)", [("bot:12:a", "1"), ("bot:123:a", "1")])
    con.commit()
    con.close()


class SqliteStorage(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "bot_storage.sqlite3")
        _make_storage(self.path)
        # اختبارات تانية بتعيد تحميل/تبدّل factory.pgconn، فبنجيب النسخة الحالية وقت التشغيل
        self.cfg = importlib.import_module("factory.config")
        self.pg = importlib.import_module("factory.pgconn")
        self.old = self.cfg.DATABASE_URL
        self.old_connect = self.pg.connect
        self.cfg.DATABASE_URL = "sqlite://" + self.path
        self.pg.connect = _real_pgconn().connect

    def tearDown(self):
        self.cfg.DATABASE_URL = self.old
        self.pg.connect = self.old_connect

    def test_any_query_reads_child_sets(self):
        conn = self.pg.connect(timeout=6)
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT key, member FROM redis_sets WHERE key = ANY(%s)",
                            (["bot:12:12:UsersList", "bot:12:enablelist:12"],))
                rows = sorted(cur.fetchall())
        finally:
            conn.close()
        self.assertEqual(rows, [("bot:12:12:UsersList", "111"), ("bot:12:12:UsersList", "222"),
                                ("bot:12:enablelist:12", "-100333")])

    def test_empty_any_list_returns_nothing(self):
        conn = self.pg.connect()
        with conn.cursor() as cur:
            cur.execute("SELECT key, member FROM redis_sets WHERE key = ANY(%s)", ([],))
            self.assertEqual(cur.fetchall(), [])
        conn.close()

    def test_broadcast_connect_uses_sqlite(self):
        src = open(os.path.join(ROOT, "factory", "handlers", "broadcast.py"), encoding="utf-8").read()
        tree = ast.parse(src)
        fn = [copy.deepcopy(n) for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_connect"]
        ns = {"__package__": "factory.handlers"}
        exec(compile(ast.Module(body=fn, type_ignores=[]), "broadcast.py", "exec"), ns)
        conn = ns["_connect"]()
        with conn.cursor() as cur:
            cur.execute("SELECT member FROM redis_sets WHERE key = ANY(%s)", (["bot:12:enablelist:12"],))
            self.assertEqual(cur.fetchall(), [("-100333",)])
        conn.close()

    def test_wipe_removes_only_that_bot(self):
        cleanup = _load_real("cleanup")
        self.assertEqual(cleanup.wipe_postgres(12), 4)
        con = sqlite3.connect(self.path)
        self.assertEqual([r[0] for r in con.execute("SELECT key FROM redis_sets")], ["bot:123:x"])
        self.assertEqual([r[0] for r in con.execute("SELECT key FROM redis_kv")], ["bot:123:a"])
        con.close()


class AssistantErrorText(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = os.path.join(ROOT, "bot", "parts", "13_assistant_player.py")
        tree = ast.parse(open(path, encoding="utf-8").read())
        fn = [copy.deepcopy(n) for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "jk_friendly_assist_err"]
        ns = {}
        exec(compile(ast.Module(body=fn, type_ignores=[]), path, "exec"), ns)
        cls.f = staticmethod(ns["jk_friendly_assist_err"])

    def test_missing_library_is_explained(self):
        out = self.f("مكتبة ناقصة: No module named 'pytgcalls'")
        self.assertIn("py-tgcalls", out); self.assertIn("requirements.txt", out)

    def test_tgcalls_start_failure_is_explained(self):
        self.assertIn("py-tgcalls", self.f("py-tgcalls start: RuntimeError: boom"))

    def test_expired_session_unchanged(self):
        self.assertIn("انتهت", self.f("start: AuthKeyUnregistered: [401 AUTH_KEY_UNREGISTERED]"))

    def test_unknown_error_keeps_generic_text_plus_reason(self):
        out = self.f("start: ValueError: weird")
        self.assertIn("تعذر تشغيل الحساب المساعد حاليًا", out); self.assertIn("weird", out)


class SourceChannel(unittest.TestCase):
    def test_no_old_channel_left(self):
        for base, _dirs, files in os.walk(ROOT):
            if any(x in base for x in (".codecache", "__pycache__", os.sep + "data")):
                continue
            for name in files:
                if not name.endswith((".py", ".md", ".json", ".txt", ".lock")) or name == os.path.basename(__file__):
                    continue
                if name == "db.py":          # بيذكر القناة القديمة عمدا عشان يرحّل قيمها المخزنة
                    continue
                text = open(os.path.join(base, name), encoding="utf-8", errors="ignore").read()
                self.assertNotIn("VIP_C20", text, os.path.join(base, name))

    def test_rights_channel_is_new(self):
        from bot import rights_guard
        self.assertEqual(rights_guard.SOURCE_CHANNEL_URL, "https://t.me/T4_4C")
        self.assertTrue(rights_guard.verify(fatal=False))


if __name__ == "__main__":
    unittest.main()
