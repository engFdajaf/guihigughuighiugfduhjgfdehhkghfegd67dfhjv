import os, tempfile, time, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(tmp, bots):
    inst = os.path.join(tmp, "instances"); os.makedirs(inst, exist_ok=True)
    config = types.SimpleNamespace(ROOT=tmp, DATA_DIR=tmp, INSTANCES_DIR=inst)
    deleted_rows = []
    db = types.SimpleNamespace(q=lambda sql, a=(): bots, x=lambda sql, a=(): deleted_rows.append(a))
    src = open(os.path.join(ROOT, "factory/janitor.py"), encoding="utf-8").read()
    src = src.replace("from . import config, db\n", "")
    ns = {"__name__": "j", "config": config, "db": db}
    exec(compile(src, "janitor", "exec"), ns)
    ns["_kill_bot_procs"] = lambda bid: 0
    return ns, inst, deleted_rows


def mk(path, size=10, age=0):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"x" * size)
    t = time.time() - age
    os.utime(path, (t, t))


class Janitor(unittest.TestCase):
    def test_instances_and_sessions(self):
        with tempfile.TemporaryDirectory() as tmp:
            bots = [{"bot_id": 1, "status": "active", "banned": 0}, {"bot_id": 2, "status": "banned", "banned": 1},
                    {"bot_id": 3, "status": "active", "banned": 0}]
            ns, inst, _ = load(tmp, bots)
            for b in (1, 2, 4):
                mk(f"{inst}/{b}/bot.log", age=999)
                os.utime(f"{inst}/{b}", (time.time() - 999,) * 2)
            mk(f"{inst}/5/bot.log", age=5)          # يتيم بس لسه جديد (تنصيب جاري)
            for b in (1, 2, 4):
                mk(f"{tmp}/{b}r3d.session", age=999)
            ns["sweep_sessions"](reg=ns["registry"]())
            dirs, rows = ns["sweep_instances"](uptime=9999)
            self.assertEqual(dirs, 2)
            self.assertTrue(os.path.isdir(f"{inst}/1")); self.assertTrue(os.path.isdir(f"{inst}/5"))
            self.assertFalse(os.path.exists(f"{inst}/2")); self.assertFalse(os.path.exists(f"{inst}/4"))
            self.assertTrue(os.path.exists(f"{tmp}/1r3d.session"))
            self.assertFalse(os.path.exists(f"{tmp}/2r3d.session")); self.assertFalse(os.path.exists(f"{tmp}/4r3d.session"))

    def test_empty_registry_right_after_boot_is_safe(self):
        with tempfile.TemporaryDirectory() as tmp:
            ns, inst, _ = load(tmp, [])
            mk(f"{inst}/9/bot.log", age=999); os.utime(f"{inst}/9", (time.time() - 999,) * 2)
            self.assertEqual(ns["sweep_instances"](uptime=30)[0], 0)
            self.assertEqual(ns["sweep_instances"](uptime=9999)[0], 1)

    def test_logs_and_tmp(self):
        with tempfile.TemporaryDirectory() as tmp:
            ns, inst, _ = load(tmp, [{"bot_id": 1, "status": "active", "banned": 0}])
            mk(f"{inst}/1/bot.log", size=6 * 1024 * 1024)
            mk(f"{inst}/1/jk_tmp/old.mp4", age=7 * 3600); mk(f"{inst}/1/jk_tmp/new.mp4", age=60)
            mk(f"{inst}/1/zaid1.wav", age=7 * 3600); mk(f"{inst}/1/clip.part", age=7 * 3600)
            mk(f"{inst}/1/instance.json", age=7 * 3600)          # لازم يفضل
            self.assertEqual(ns["sweep_logs"](), 1)
            self.assertEqual(os.path.getsize(f"{inst}/1/bot.log"), ns["LOG_KEEP"])
            self.assertEqual(ns["sweep_tmp"](age=6 * 3600), 3)
            self.assertTrue(os.path.exists(f"{inst}/1/jk_tmp/new.mp4"))
            self.assertTrue(os.path.exists(f"{inst}/1/instance.json"))
            self.assertFalse(os.path.exists(f"{inst}/1/jk_tmp/old.mp4"))


if __name__ == "__main__":
    unittest.main()
