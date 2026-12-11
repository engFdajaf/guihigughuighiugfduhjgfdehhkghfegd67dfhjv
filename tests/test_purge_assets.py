import json, os, sys, tempfile, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.modules.setdefault("psycopg2", types.SimpleNamespace(Binary=bytes, OperationalError=Exception))


def fresh_env():
    from factory import config, db
    tmp = tempfile.mkdtemp()
    config.DATA_DIR = tmp
    config.DB_PATH = os.path.join(tmp, "f.db")
    config.FACTORY_ASSETS_DIR = os.path.join(tmp, "factory_assets")
    config.INSTANCES_DIR = os.path.join(tmp, "instances")
    os.makedirs(config.FACTORY_ASSETS_DIR); os.makedirs(config.INSTANCES_DIR)
    from factory import mirror
    mirror.restore_if_fresh = lambda: None
    from factory import assets_sync
    assets_sync.restore = lambda: 0
    db.init()
    return db, config, tmp


class Purge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db, cls.config, cls.tmp = fresh_env()
        from factory import runner, cleanup, lifecycle
        cls.runner = runner
        cleanup.wipe_postgres = lambda bid: 3          # بدون Postgres
        cls.db.x("INSERT INTO users(id,name,username,joined) VALUES(10,'Ali','ali',1)")

    def add_bot(self, bid, owner=10, status="active"):
        self.db.x("INSERT OR REPLACE INTO bots(bot_id,owner_id,token,username,name,status,created,note,assist_session) "
                  "VALUES(?,?,?,?,?,?,1,'n','sess')", (bid, owner, f"{bid}:tok", f"b{bid}_bot", "Name", status))
        os.makedirs(os.path.join(self.config.INSTANCES_DIR, str(bid)), exist_ok=True)

    def test_delete_removes_row_and_dir(self):
        self.add_bot(1)
        self.runner.delete(1)
        self.assertIsNone(self.db.bot(1))
        self.assertFalse(os.path.exists(os.path.join(self.config.INSTANCES_DIR, "1")))

    def test_ban_bot_keeps_only_tombstone(self):
        self.add_bot(2)
        self.runner.purge_banned(2)
        b = self.db.bot(2)
        self.assertEqual((b["token"], b["name"], b["note"], b["assist_session"], b["banned"], b["status"]), ("", "", "", "", 1, "banned"))
        ok, why = self.runner.start(2)
        self.assertFalse(ok)
        self.assertFalse(os.path.exists(os.path.join(self.config.INSTANCES_DIR, "2")))

    def test_ban_user_deletes_bots_and_name(self):
        self.db.x("INSERT INTO users(id,name,username,joined) VALUES(12,'Z','z',1)")
        self.add_bot(3, owner=12); self.add_bot(4, owner=12)
        n = self.runner.purge_user(12)
        self.assertEqual(n, 2)
        self.assertIsNone(self.db.bot(3)); self.assertIsNone(self.db.bot(4))
        u = self.db.one("SELECT * FROM users WHERE id=12")
        self.assertEqual((u["name"], u["username"], u["banned"]), ("", "", 1))
        # محظور: مفيش تسجيل تاني للاسم
        self.db.touch_user(types.SimpleNamespace(id=12, first_name="New", username="new"))
        self.assertEqual(self.db.one("SELECT name FROM users WHERE id=12")["name"], "")

    def test_banned_owner_cannot_start_bot(self):
        self.db.x("INSERT OR REPLACE INTO users(id,name,username,banned,joined) VALUES(11,'','',1,1)")
        self.add_bot(5, owner=11)
        ok, why = self.runner.start(5)
        self.assertFalse(ok); self.assertIn("محظور", why)

    def test_mirror_never_saves_deleted_or_banned_data(self):
        from factory import mirror
        self.add_bot(6, status="deleted"); self.add_bot(7, status="banned")
        self.db.x("UPDATE bots SET banned=1 WHERE bot_id=7")
        data = mirror._dump()
        cols = data["bots"]["cols"]; rows = {r[cols.index("bot_id")]: r for r in data["bots"]["rows"]}
        self.assertNotIn(6, rows)
        self.assertEqual(rows[7][cols.index("token")], "")
        self.assertEqual(rows[7][cols.index("assist_session")], "")

    def test_mirror_restore_filters_old_snapshot(self):
        from factory import mirror
        snap = {"bots": {"cols": ["bot_id", "owner_id", "token", "username", "name", "status", "banned", "created"],
                         "rows": [[91, 10, "91:t", "gone_bot", "x", "deleted", 0, 1],
                                  [92, 10, "92:t", "ban_bot", "x", "banned", 1, 1]]}}
        mirror._apply(snap)
        self.assertIsNone(self.db.bot(91))
        self.assertEqual(self.db.bot(92)["token"], "")

    def test_path_settings_roundtrip_relative(self):
        from factory import mirror
        vid = os.path.join(self.config.FACTORY_ASSETS_DIR, "v.mp4")
        self.db.put("source_video_path", vid)
        data = mirror._dump()
        ks = data["settings"]["cols"]
        row = [r for r in data["settings"]["rows"] if r[ks.index("k")] == "source_video_path"][0]
        self.assertTrue(row[ks.index("v")].startswith("@DATA/"))
        self.db.x("DELETE FROM settings WHERE k='source_video_path'")
        mirror._apply(data)
        self.assertEqual(os.path.realpath(self.db.get("source_video_path")), os.path.realpath(vid))


class Notify(unittest.TestCase):
    def test_transient_alerts_suppressed_real_ones_pass(self):
        fresh_env()
        from factory import runner, lifecycle
        sent = []
        runner.notify = lambda uid, text: sent.append((uid, text))        # زي ما run_factory بيعمل
        runner.notify(1, "بوتك @x وقف.\nالسبب: خطأ غير معروف: OperationalError - database is locked")
        runner.notify(1, "بوتك @x وقف.\nالسبب: التوكن انتهى")
        self.assertEqual([t for _, t in sent], ["بوتك @x وقف.\nالسبب: التوكن انتهى"])


class Legacy(unittest.TestCase):
    def test_cleanup_legacy_and_kill_stale(self):
        import subprocess
        db, config, tmp = fresh_env()
        from factory import runner, cleanup, lifecycle
        cleanup.wipe_postgres = lambda bid: 0
        db.x("INSERT INTO bots(bot_id,owner_id,token,username,status,created) VALUES(1,1,'1:t','old_bot','deleted',1)")
        db.x("INSERT INTO bots(bot_id,owner_id,token,username,status,created) VALUES(2,1,'2:t','live_bot','active',1)")
        for bid in (1, 2, 3):
            os.makedirs(os.path.join(config.INSTANCES_DIR, str(bid)))
        rows, dirs = lifecycle.cleanup_legacy()
        self.assertEqual((rows, dirs), (1, 1))                       # 1 محذوف قديم + 3 يتيم
        self.assertIsNone(db.bot(1)); self.assertIsNotNone(db.bot(2))
        self.assertTrue(os.path.isdir(os.path.join(config.INSTANCES_DIR, "2")))
        self.assertFalse(os.path.isdir(os.path.join(config.INSTANCES_DIR, "3")))
        d = os.path.abspath(runner.inst_dir(2))
        p = subprocess.Popen([sys.executable, "-c", "import time;time.sleep(60)", "run_bot.py", d])
        try:
            import time; time.sleep(0.5)
            self.assertEqual(lifecycle.kill_stale(2), 1)
            p.wait(5)
            self.assertIsNotNone(p.poll())
        finally:
            if p.poll() is None: p.kill()


class FakePg:
    store = {}
    def __init__(self): self.rows = []
    def cursor(self): return self
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def commit(self): pass
    def close(self): pass
    def execute(self, sql, p=()):
        s = " ".join(sql.split())
        if s.startswith("CREATE"): return
        if s.startswith("SELECT path, size"): self.rows = [(k, len(v)) for k, v in self.store.items()]
        elif s.startswith("SELECT data"): self.rows = [(self.store[p[0]],)] if p[0] in self.store else []
        elif s.startswith("INSERT"): self.store[p[0]] = bytes(p[1])
        elif s.startswith("DELETE"): self.store.pop(p[0], None)
    def fetchall(self): return self.rows
    def fetchone(self): return self.rows[0] if self.rows else None


class Assets(unittest.TestCase):
    def setUp(self):
        from factory import config, assets_sync
        import importlib
        importlib.reload(assets_sync)
        self.a = assets_sync
        self.tmp = tempfile.mkdtemp()
        config.FACTORY_ASSETS_DIR = os.path.join(self.tmp, "fa"); os.makedirs(config.FACTORY_ASSETS_DIR)
        self.dir = config.FACTORY_ASSETS_DIR
        FakePg.store = {}
        self.a.pgconn = types.SimpleNamespace(connect=lambda: FakePg())
        self.a.SETTLE_SECONDS = 0

    def put(self, rel, data=b"x"):
        p = os.path.join(self.dir, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(data)

    def test_upload_wipe_restore_and_deletion_sticks(self):
        self.a.restore()
        self.put("fun_media/index.json", b"{}"); self.put("fun_media/dog/1.webp", b"stk"); self.put("adhan/a.mp3", b"mp3")
        up, rm = self.a.sync()
        self.assertEqual((up, rm), (3, 0))
        self.assertEqual(self.a.sync(), (0, 0))                           # مفيش تغيير = مفيش رفع
        import shutil; shutil.rmtree(self.dir); os.makedirs(self.dir)     # السيرفر اتمسح
        self.a._restored = False; self.a._state.clear()
        self.assertEqual(self.a.restore(), 3)
        self.assertEqual(open(os.path.join(self.dir, "fun_media/dog/1.webp"), "rb").read(), b"stk")
        os.remove(os.path.join(self.dir, "adhan/a.mp3"))                  # المطور مسح ملف
        self.assertEqual(self.a.sync(), (0, 1))
        self.assertNotIn("adhan/a.mp3", FakePg.store)

    def test_empty_local_dir_never_wipes_cloud(self):
        FakePg.store = {"a.bin": b"1"}
        self.a._restored = True
        self.assertEqual(self.a.sync(), (0, 0))
        self.assertIn("a.bin", FakePg.store)

    def test_changed_file_is_reuploaded(self):
        self.a.restore(); self.put("v.mp4", b"1"); self.a.sync()
        self.put("v.mp4", b"22"); self.a.sync()
        self.assertEqual(FakePg.store["v.mp4"], b"22")


if __name__ == "__main__":
    unittest.main()
