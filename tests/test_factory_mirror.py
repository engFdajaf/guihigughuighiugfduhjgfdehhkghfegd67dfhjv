import os
import sys
import tempfile
import unittest

_TMP = tempfile.mkdtemp(prefix="jk_mirror_")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from factory import config  # noqa: E402
config.DB_PATH = os.path.join(_TMP, "factory.db")     # keep the test away from the real factory database
from factory import db, mirror  # noqa: E402


class FakePG:
    """Tiny stand-in for the four statements mirror.py runs against Postgres."""
    store = {}

    class Cur:
        def __init__(self):
            self.row = None

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def execute(self, sql, params=()):
            s = " ".join(sql.split())
            st = FakePG.store
            if s.startswith("CREATE TABLE"):
                return
            if s.startswith("SELECT 1 FROM jk_factory_mirror"):
                self.row = (1,) if "main" in st else None
            elif s.startswith("SELECT payload FROM jk_factory_mirror"):
                self.row = (st["main"][0],) if "main" in st else None
            elif s.startswith("DELETE FROM jk_factory_mirror WHERE name='prev'"):
                st.pop("prev", None)       # مفيش نسخة prev: بتحتفظ ببيانات بوتات اتحذفت
            elif s.startswith("INSERT INTO jk_factory_mirror(name,payload,updated) VALUES('main'"):
                st["main"] = (params[0], params[1])
            else:
                raise AssertionError(s)

        def fetchone(self):
            return self.row

    def cursor(self):
        return FakePG.Cur()

    def commit(self):
        pass

    def rollback(self):
        pass

    def close(self):
        pass


class MirrorTests(unittest.TestCase):
    def setUp(self):
        FakePG.store = {}
        mirror.pgconn.connect = lambda timeout=8: FakePG()
        mirror._last_hash = None
        db.init()
        for t in ("users", "bots", "subs", "admins", "codes"):
            db.x(f"DELETE FROM {t}")

    def test_empty_local_never_overwrites_cloud(self):
        db.x("INSERT INTO users(id,name,username,joined) VALUES(1,'a','a',1)")
        db.x("INSERT INTO bots(bot_id,owner_id,token,username,name) VALUES(5,1,'5:tok','b','b')")
        self.assertTrue(mirror.save())
        db.x("DELETE FROM users")
        db.x("DELETE FROM bots")
        mirror._last_hash = None
        self.assertFalse(mirror.save())            # fresh empty DB must not clobber the cloud copy
        self.assertIn("main", FakePG.store)

    def test_restore_skipped_when_local_has_data(self):
        db.x("INSERT INTO users(id,name,username,joined) VALUES(1,'a','a',1)")
        self.assertTrue(mirror.save())
        db.x("INSERT INTO users(id,name,username,joined) VALUES(3,'c','c',1)")
        self.assertIsNone(mirror.restore_if_fresh())
        self.assertEqual(_n("users"), 2)

    def test_unchanged_data_not_rewritten(self):
        db.x("INSERT INTO users(id,name,username,joined) VALUES(1,'a','a',1)")
        self.assertTrue(mirror.save())
        self.assertFalse(mirror.save())


def _n(t):
    return db.one(f"SELECT COUNT(*) n FROM {t}")["n"]


if __name__ == "__main__":
    unittest.main()
