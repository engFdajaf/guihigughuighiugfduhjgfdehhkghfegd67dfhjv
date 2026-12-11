# -*- coding: utf-8 -*-
"""اختبارات: ضياع البنك/اللايكات عند مسح data/، وحماية كاتب Postgres (retry / flush / preload ناقص / incr)."""
import os, sqlite3, sys, tempfile, threading, time, types, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
_sleep = time.sleep


# ------------------------------------------------------------ Postgres مزيف (dict في الذاكرة) بنفس واجهة PostgresRedisClient._execute
class OperationalError(Exception):
    pass


class DataError(Exception):
    pass


class FakeRaw:
    def __init__(self):
        import queue
        self._lock = threading.Lock()
        self._kv_cache, self._sets_cache, self._hashes_cache, self._zsets_cache = {}, {}, {}, {}
        self._writer_queue = queue.Queue()
        self.kv, self.sets, self.hashes, self.zsets = {}, set(), {}, {}      # "الداتابيز"
        self.down = False
        self.bad_values = set()
        self.log = []
        self._writer_thread = threading.Thread(target=self._old_loop, daemon=True)
        self._writer_thread.start()

    def _old_loop(self):                                  # الكاتب القديم: يبلع الاخطاء
        while True:
            t = self._writer_queue.get()
            if t is None:
                break
            try:
                self._write(t)
            except Exception:
                pass
            self._writer_queue.task_done()

    def _write(self, t):
        if self.down:
            raise OperationalError("db down")
        if t[0] == "set":
            if t[2] in self.bad_values:
                raise DataError("bad value")
            self.kv[t[1]] = (t[2], t[3])
        self.log.append(t)

    def _execute(self, sql, params=(), fetch=None):
        if self.down:
            raise OperationalError("db down")
        s = " ".join(sql.split())
        if s.startswith("SELECT COUNT(*) FROM redis_kv"):
            return (len(self.kv),)
        if s.startswith("SELECT COUNT(*) FROM redis_sets"):
            return (len(self.sets),)
        if s.startswith("SELECT COUNT(*) FROM redis_hashes"):
            return (sum(len(v) for v in self.hashes.values()),)
        if s.startswith("SELECT COUNT(*) FROM redis_zsets"):
            return (sum(len(v) for v in self.zsets.values()),)
        if s.startswith("SELECT key, value, expires_at FROM redis_kv"):
            return [(k, v, e) for k, (v, e) in self.kv.items()]
        if s.startswith("SELECT key, member FROM redis_sets"):
            return list(self.sets)
        if s.startswith("SELECT key, field, value FROM redis_hashes"):
            return [(k, f, v) for k, d in self.hashes.items() for f, v in d.items()]
        if s.startswith("SELECT key, member, score FROM redis_zsets"):
            return [(k, m, sc) for k, d in self.zsets.items() for m, sc in d.items()]
        if s.startswith("SELECT value FROM redis_kv WHERE key"):
            v = self.kv.get(params[0])
            return (v[0],) if v else None
        if s.startswith("INSERT INTO redis_kv"):
            if params[1] in self.bad_values:
                raise DataError("bad value")
            self.kv[params[0]] = (params[1], params[2])
            self.log.append(("set", params[0], params[1], params[2]))
            return None
        raise AssertionError("unexpected sql: " + s)

    # نفس incr الاصلية
    def incr(self, key, amount=1):
        k = str(key)
        with self._lock:
            val_str, exp = self._kv_cache.get(k, ("0", None))
            val = int(val_str) + int(amount)
            self._kv_cache[k] = (str(val), None)
        self._writer_queue.put(("set", k, str(val), None))
        return val

    def set(self, key, value):
        with self._lock:
            self._kv_cache[str(key)] = (str(value), None)
        self._writer_queue.put(("set", str(key), str(value), None))


def load_guard(raw, **env):
    for k, v in env.items():
        os.environ[k] = v
    ns = {"_raw_redis": raw, "jk_dev_alert": lambda *a, **k: ns.setdefault("_alerts", []).append(a)}
    # بدون تسجيل atexit/signal حقيقيين اثناء الاختبار
    import atexit, signal
    real_reg, real_sig = atexit.register, signal.signal
    atexit.register = lambda f, *a, **k: f
    signal.signal = lambda *a, **k: None
    try:
        exec(compile(open(os.path.join(ROOT, "bot", "parts", "117_persist_guard.py"), encoding="utf-8").read(), "117", "exec"), ns)
    finally:
        atexit.register, signal.signal = real_reg, real_sig
        for k in env:
            os.environ.pop(k, None)
    return ns


def wait_for(cond, t=5.0):
    end = time.time() + t
    while time.time() < end and not cond():
        _sleep(0.02)
    return cond()


class Guard(unittest.TestCase):
    def test_incr_survives_incomplete_preload(self):
        """التحميل ناقص (الكاش فاضي والداتابيز فيها 500 نقطة): incr لازم يكمل من 500 مش يكتب 1"""
        raw = FakeRaw()
        raw.kv["bot:1:7:jkpoints:T"] = ("500", None)
        raw.kv["other"] = ("x", None)
        ns = load_guard(raw)                       # التحقق بيكمّل التحميل
        self.assertTrue(ns["JK117_STATE"]["verified"])
        self.assertEqual(raw.incr("bot:1:7:jkpoints:T"), 501)
        self.assertTrue(wait_for(lambda: raw.kv["bot:1:7:jkpoints:T"][0] == "501"))

    def test_unverified_mode_reads_through_for_incr(self):
        raw = FakeRaw()
        raw.kv["pts"] = ("40", None)
        orig_exec = raw._execute
        state = {"n": 0}
        def flaky(sql, params=(), fetch=None):
            if "COUNT(*)" in sql or sql.strip().startswith("SELECT key"):
                raise OperationalError("timeout")        # التحقق نفسه بيفشل
            return orig_exec(sql, params, fetch)
        raw._execute = flaky
        ns = load_guard(raw, JK_VERIFY_TRIES="1")
        self.assertFalse(ns["JK117_STATE"]["verified"])
        self.assertEqual(raw.incr("pts"), 41)            # read-through مش 1
        self.assertTrue(ns.get("_alerts"))               # المطور اتبلّغ
        ns["JK117_STATE"]["stop"] = True

    def test_writer_retries_instead_of_dropping(self):
        raw = FakeRaw()
        ns = load_guard(raw)
        raw.down = True
        raw.set("a", "1"); raw.set("b", "2")
        _sleep(1.0)
        self.assertEqual(raw.kv.get("a"), None)          # لسه مش متاح، بس الكتابة لسه في الطابور
        raw.down = False
        self.assertTrue(wait_for(lambda: "a" in raw.kv and "b" in raw.kv, 15))
        self.assertGreaterEqual(ns["JK117_STATE"]["writer_retries"], 1)

    def test_order_preserved_during_outage(self):
        raw = FakeRaw()
        load_guard(raw)
        raw.down = True
        for i in range(5):
            raw.set("k", str(i))
        raw.down = False
        self.assertTrue(wait_for(lambda: raw.kv.get("k", ("",))[0] == "4", 15))

    def test_poison_write_is_dropped_not_blocking(self):
        raw = FakeRaw()
        ns = load_guard(raw)
        raw.bad_values.add("BAD")
        raw.set("x", "BAD"); raw.set("y", "ok")
        self.assertTrue(wait_for(lambda: "y" in raw.kv))
        self.assertNotIn("x", raw.kv)
        self.assertEqual(ns["JK117_STATE"]["writer_dropped"], 1)

    def test_flush_waits_for_queue(self):
        raw = FakeRaw()
        ns = load_guard(raw)
        orig = ns["jk117_apply"]
        ns["jk117_apply"] = lambda r, t: (_sleep(0.05), orig(r, t))        # ما بيأثرش (الكاتب ماسك المرجع القديم) بس نتأكد من flush
        for i in range(20):
            raw.set(f"k{i}", "v")
        self.assertTrue(ns["jk117_flush"](raw, 5))
        self.assertEqual(sum(1 for k in raw.kv if k.startswith("k")), 20)

    def test_old_pending_writes_not_lost_when_swapping_writer(self):
        raw = FakeRaw()
        for i in range(50):
            raw.set(f"p{i}", "1")                       # لسه في طابور الكاتب القديم
        load_guard(raw)
        self.assertTrue(wait_for(lambda: sum(1 for k in raw.kv if k.startswith("p")) == 50))

    def test_disabled_flag(self):
        raw = FakeRaw()
        q = raw._writer_queue
        load_guard(raw, JK_PERSIST_GUARD="0")
        self.assertIs(raw._writer_queue, q)


# ------------------------------------------------------------ mirror: البنك واللايكات بترجع بعد مسح data/
class FakePG:
    store = {}

    class Cur:
        def __init__(self): self.row = None
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def execute(self, sql, params=()):
            s = " ".join(sql.split())
            if s.startswith("CREATE TABLE"):
                return
            if s.startswith("SELECT payload"):
                name = s.split("name='")[1].split("'")[0]
                v = FakePG.store.get(name)
                self.row = (v[0],) if v else None
            elif s.startswith("SELECT updated"):
                name = s.split("name='")[1].split("'")[0]
                v = FakePG.store.get(name)
                self.row = (v[1],) if v else None
            elif s.startswith("INSERT INTO jk_factory_mirror"):
                name = s.split("VALUES('")[1].split("'")[0]
                FakePG.store[name] = (params[0], params[1])
            elif s.startswith("DELETE"):
                pass
            else:
                raise AssertionError(s)
        def fetchone(self): return self.row

    class Conn:
        def cursor(self): return FakePG.Cur()
        def commit(self): pass
        def rollback(self): pass
        def close(self): pass


def make_mirror(tmp):
    """يحمّل factory.mirror حقيقي على sqlite مؤقت وPostgres مزيف"""
    import importlib
    import factory
    from factory import config
    config.DB_PATH = os.path.join(tmp, "factory.db")
    for name in ("db", "mirror", "pgconn"):
        sys.modules.pop("factory." + name, None)
        if hasattr(factory, name):
            delattr(factory, name)
    db = importlib.import_module("factory.db")
    pgconn = importlib.import_module("factory.pgconn")
    mirror = importlib.import_module("factory.mirror")
    pgconn.connect = lambda timeout=8: FakePG.Conn()
    mirror._bank_hash = None
    mirror._bank_last = 0.0
    return db, mirror


def bank_con(path):
    con = sqlite3.connect(path)
    for stmt in ("CREATE TABLE IF NOT EXISTS jk_shared_bank_kv (key TEXT PRIMARY KEY, value TEXT NOT NULL, expires_at REAL)",
                 "CREATE TABLE IF NOT EXISTS jk_shared_bank_sets (key TEXT NOT NULL, member TEXT NOT NULL, PRIMARY KEY (key, member))",
                 "CREATE TABLE IF NOT EXISTS jk_shared_bank_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)"):
        con.execute(stmt)
    return con


class BankMirror(unittest.TestCase):
    def setUp(self):
        FakePG.store = {}
        self.tmp = tempfile.mkdtemp()

    def test_bank_and_likes_survive_data_wipe(self):
        db, mirror = make_mirror(self.tmp)
        con = bank_con(mirror.config_db_path())
        con.execute("INSERT INTO jk_shared_bank_kv VALUES('123:Floos','5000',NULL)")
        con.execute("INSERT INTO jk_shared_bank_kv VALUES('jk_idlike:555','42',NULL)")
        con.execute("INSERT INTO jk_shared_bank_kv VALUES('jk_idlike_v:555:9','1',NULL)")
        con.execute("INSERT INTO jk_shared_bank_sets VALUES('BankList','123')")
        con.execute("INSERT INTO jk_shared_bank_meta VALUES('legacy_v1','1')")
        con.commit(); con.close()
        self.assertTrue(mirror.save_bank())
        self.assertFalse(mirror.save_bank())                 # ما اتغيرش = من غير كتابة

        # "السيرفر اتبدل": فولدر data جديد فاضي
        tmp2 = tempfile.mkdtemp()
        db2, mirror2 = make_mirror(tmp2)
        self.assertEqual(mirror2.restore_bank(), 4)
        con = bank_con(mirror2.config_db_path())
        self.assertEqual(con.execute("SELECT value FROM jk_shared_bank_kv WHERE key='123:Floos'").fetchone()[0], "5000")
        self.assertEqual(con.execute("SELECT value FROM jk_shared_bank_kv WHERE key='jk_idlike:555'").fetchone()[0], "42")
        self.assertEqual(con.execute("SELECT COUNT(*) FROM jk_shared_bank_sets").fetchone()[0], 1)
        self.assertEqual(con.execute("SELECT COUNT(*) FROM jk_shared_bank_meta").fetchone()[0], 1)

    def test_restore_does_not_overwrite_intact_local(self):
        db, mirror = make_mirror(self.tmp)
        con = bank_con(mirror.config_db_path())
        con.execute("INSERT INTO jk_shared_bank_kv VALUES('1:Floos','100',NULL)")
        con.commit(); con.close()
        mirror.save_bank()
        con = bank_con(mirror.config_db_path())
        con.execute("UPDATE jk_shared_bank_kv SET value='900' WHERE key='1:Floos'")
        con.commit(); con.close()
        self.assertIsNone(mirror.restore_bank())              # المحلي سليم: ما يتلمسش
        con = bank_con(mirror.config_db_path())
        self.assertEqual(con.execute("SELECT value FROM jk_shared_bank_kv").fetchone()[0], "900")

    def test_guard_refuses_to_overwrite_big_backup_with_tiny_local(self):
        db, mirror = make_mirror(self.tmp)
        con = bank_con(mirror.config_db_path())
        for i in range(40):
            con.execute("INSERT INTO jk_shared_bank_kv VALUES(?,?,NULL)", (f"{i}:Floos", "10"))
        con.commit(); con.close()
        mirror.save_bank()
        # الداتا المحلية اتمسحت واتكتب فيها حساب واحد جديد قبل اي استرجاع
        tmp2 = tempfile.mkdtemp()
        db2, mirror2 = make_mirror(tmp2)
        con = bank_con(mirror2.config_db_path())
        con.execute("INSERT INTO jk_shared_bank_kv VALUES('new:Floos','1',NULL)")
        con.commit(); con.close()
        self.assertFalse(mirror2.save_bank())                 # رفض يكتب فوق النسخة الكبيرة
        con = bank_con(mirror2.config_db_path())
        n = con.execute("SELECT COUNT(*) FROM jk_shared_bank_kv").fetchone()[0]
        self.assertEqual(n, 41)                               # كمّل الناقص + احتفظ بالجديد
        self.assertEqual(mirror2._bank_n(mirror2._unpack(FakePG.store["bank"][0])), 40)

    def test_expired_rows_not_saved_and_prev_backup(self):
        db, mirror = make_mirror(self.tmp)
        con = bank_con(mirror.config_db_path())
        con.execute("INSERT INTO jk_shared_bank_kv VALUES('old','1',1.0)")
        con.execute("INSERT INTO jk_shared_bank_kv VALUES('keep','1',NULL)")
        con.commit(); con.close()
        mirror.save_bank()
        self.assertEqual(mirror._bank_n(mirror._unpack(FakePG.store["bank"][0])), 1)
        con = bank_con(mirror.config_db_path()); con.execute("INSERT INTO jk_shared_bank_kv VALUES('k2','1',NULL)"); con.commit(); con.close()
        mirror.save_bank()
        self.assertIn("bank_prev", FakePG.store)


if __name__ == "__main__":
    unittest.main()
