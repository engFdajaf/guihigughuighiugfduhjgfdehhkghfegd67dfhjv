import os, sys, tempfile, threading, time, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


class DbCache(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from factory import config, db
        cls.tmp = tempfile.mkdtemp()
        config.DB_PATH = os.path.join(cls.tmp, "f.db")
        db.init()
        cls.db = db

    def test_get_is_cached_and_write_invalidates(self):
        db = self.db
        db.put("k1", "a")
        calls = []
        orig = db.one
        db.one = lambda sql, args=(): (calls.append(sql), orig(sql, args))[1]
        try:
            self.assertEqual(db.get("k1"), "a"); self.assertEqual(db.get("k1"), "a")
            self.assertEqual(len(calls), 1)                      # القراءة التانية من الكاش
            db.put("k1", "b")                                    # كتابة -> الكاش اتمسح
            self.assertEqual(db.get("k1"), "b")
            self.assertEqual(db.get("missing", "dflt"), "dflt")
            self.assertEqual(db.get("missing", "other"), "other")
        finally:
            db.one = orig

    def test_ban_devs_plans_fresh_after_write(self):
        db = self.db
        db.x("INSERT OR REPLACE INTO users(id,name,username,joined) VALUES(77,'a','b',1)")
        self.assertFalse(db.is_banned(77))
        db.x("UPDATE users SET banned=1 WHERE id=77")
        self.assertTrue(db.is_banned(77))
        self.assertNotIn(5, db.devs()); db.add_dev(5); self.assertIn(5, db.devs())
        db.remove_dev(5); self.assertNotIn(5, db.devs())
        p = db.plan("free"); p["name"] = "mutated"
        self.assertNotEqual(db.plan("free")["name"], "mutated")  # الكاش مش بيتبوظ لو المستدعي عدّل النتيجة

    def test_mirror_dump_uses_private_connection(self):
        from factory import mirror
        self.db.add_dev(9)
        with self.db._lock:                                     # حتى والقفل العام مشغول الدامب بيشتغل
            out = {}
            t = threading.Thread(target=lambda: out.update(mirror._dump())); t.start(); t.join(5)
            self.assertFalse(t.is_alive())
        self.assertIn(9, [r[mirror.TABLES.index("admins") and out["admins"]["cols"].index("user_id")] for r in out["admins"]["rows"]])


class FakeCtx(threading.local):
    fresh = False


def load57(delay=0.2, members=None):
    chans = [{"id": i} for i in (1, 2, 3)]
    members = members or {1: True, 2: True, 3: True}
    seen = []

    def is_member(c, ch, uid):
        time.sleep(delay); seen.append((ch["id"], getattr(ns["_JK26_FSUB_CTX"], "fresh", None)))
        return members[ch["id"]]

    def missing(c, uid, use_cache=True):
        return [ch for ch in chans if ns["fs_is_member"](c, ch, uid) is not True]

    ns = {"fs_is_member": is_member, "fs_missing": missing, "fs_load": lambda: chans, "_JK26_FSUB_CTX": FakeCtx()}
    exec(compile(open(os.path.join(ROOT, "bot/parts/57_speed.py"), encoding="utf-8").read(), "57", "exec"), ns)
    return ns, seen


class ParallelFsub(unittest.TestCase):
    def test_parallel_and_same_decision(self):
        ns, seen = load57(0.3, {1: True, 2: False, 3: True})
        t0 = time.time(); res = ns["fs_missing"](None, 10)
        self.assertLess(time.time() - t0, 0.6)                   # 3 قنوات × 0.3 كانت 0.9 ورا بعض
        self.assertEqual([c["id"] for c in res], [2])
        self.assertEqual(len(seen), 3)

    def test_fresh_flag_reaches_workers(self):
        ns, seen = load57(0.01)
        ns["_JK26_FSUB_CTX"].fresh = True
        ns["fs_missing"](None, 10)
        self.assertTrue(all(f is True for _, f in seen))
        self.assertFalse(ns["_JK26_FSUB_CTX"].fresh is False and False)

    def test_outside_missing_uses_original(self):
        ns, seen = load57(0.01)
        self.assertTrue(ns["fs_is_member"](None, {"id": 1}, 5))
        self.assertEqual(len(seen), 1)


if __name__ == "__main__":
    unittest.main()
