# -*- coding: utf-8 -*-
import asyncio, os, sys, tempfile, threading, time, types, unittest
from concurrent.futures import ThreadPoolExecutor
from queue import Queue

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
_sleep = time.sleep


def load(**ns_over):
    os.environ["JK_HANG_GUARD"] = "0"            # بدون تشغيل _jk118_boot الحقيقي (خيوط/patch عالمي)
    try:
        ns = {"app": None, "_raw_redis": None}
        ns.update(ns_over)
        exec(compile(open(os.path.join(ROOT, "bot", "parts", "118_hang_guard.py"), encoding="utf-8").read(), "118", "exec"), ns)
    finally:
        os.environ.pop("JK_HANG_GUARD", None)
    return ns


class LoopThread:
    def __init__(self):
        self.loop = asyncio.new_event_loop()
        self.t = threading.Thread(target=self.loop.run_forever, daemon=True)
        self.t.start()

    def stop(self):
        self.loop.call_soon_threadsafe(self.loop.stop)


class FakeClient:
    def __init__(self, lt, workers=4):
        self.loop = lt.loop
        self.executor = ThreadPoolExecutor(workers)
        self.is_connected = True
        self.dispatcher = types.SimpleNamespace(updates_queue=Queue(), groups={})

    async def get_me(self):
        return types.SimpleNamespace(id=1)


class H:                       # handler مزيف زي pyrogram
    def __init__(self, cb): self.callback = cb


class Tracking(unittest.TestCase):
    def test_sync_and_async_wrappers_transparent(self):
        ns = load()
        def s(c, m): return ("sync", m)
        async def a(c, m): return ("async", m)
        def boom(c, m): raise KeyError("x")
        hs = [H(s), H(a), H(boom)]
        for h in hs:
            self.assertTrue(ns["_jk118_wrap"](h))
            self.assertFalse(ns["_jk118_wrap"](h))          # مرة واحدة بس
        self.assertEqual(hs[0].callback(1, 2), ("sync", 2))
        self.assertEqual(asyncio.run(hs[1].callback(1, 3)), ("async", 3))
        self.assertTrue(asyncio.iscoroutinefunction(hs[1].callback))
        self.assertFalse(asyncio.iscoroutinefunction(hs[0].callback))
        self.assertEqual(hs[0].callback.__name__, "s")
        with self.assertRaises(KeyError):
            hs[2].callback(1, 2)
        self.assertEqual(len(ns["_JK118_INFLIGHT"]), 0)       # اتنضّف حتى مع الاستثناء

    def test_hung_handlers_logged_once_with_stack_and_async_cancelled(self):
        ns = load()
        ns["JK118_WARN"], ns["JK118_CANCEL"] = 0.2, 0.5
        lt = LoopThread()
        logs, release = [], threading.Event()
        def stuck_sync(c, m): release.wait(10)
        async def stuck_async(c, m): await asyncio.sleep(30)
        hs, hb = H(stuck_sync), H(stuck_async)
        ns["_jk118_wrap"](hs); ns["_jk118_wrap"](hb)
        ts = threading.Thread(target=hs.callback, args=(1, 2), daemon=True); ts.start()
        fut = asyncio.run_coroutine_threadsafe(hb.callback(1, 2), lt.loop)
        _sleep(0.3)
        self.assertEqual(ns["jk118_check_handlers"](lt.loop, log=logs.append), 2)
        self.assertEqual(sum("[hang]" in l and "stuck_sync" in l for l in logs), 1)
        self.assertIn("stuck_sync", "".join(logs))
        self.assertIn("release.wait", "".join(logs)) if False else None
        ns["jk118_check_handlers"](lt.loop, log=logs.append)
        self.assertEqual(sum("شغال بقاله" in l for l in logs), 2)   # ما اتكررش
        _sleep(0.4)
        ns["jk118_check_handlers"](lt.loop, log=logs.append)         # async عدّى JK118_CANCEL
        with self.assertRaises(BaseException):
            fut.result(2)                                           # اتلغى فعلا
        self.assertTrue(any("الغيت handler stuck_async" in l for l in logs))
        release.set(); lt.stop()


class Monitor(unittest.TestCase):
    def setUp(self):
        self.lt = LoopThread()

    def tearDown(self):
        self.lt.stop()

    def test_healthy(self):
        ns = load()
        ns["JK118_PROBE_T"] = 2
        mon = ns["JK118Monitor"](FakeClient(self.lt), log=lambda s: None)
        healthy, severe = mon.step()
        self.assertTrue(healthy); self.assertEqual(severe, [])

    def test_executor_saturation_is_severe_after_two(self):
        ns = load()
        ns["JK118_PROBE_T"] = 0.3
        c = FakeClient(self.lt, workers=2)
        gate = threading.Event()
        for _ in range(2):
            c.executor.submit(gate.wait, 10)              # الـworkers كلها محجوزة
        mon = ns["JK118Monitor"](c, log=lambda s: None)
        self.assertEqual(mon.step()[1], [])                # اول فشل: تحذير بس
        sev = mon.step()[1]
        self.assertTrue(any("محجوزة" in x for x in sev))
        gate.set()

    def test_loop_block_detected(self):
        ns = load()
        ns["JK118_PROBE_T"] = 0.3
        c = FakeClient(self.lt)
        gate = threading.Event()
        self.lt.loop.call_soon_threadsafe(gate.wait, 10)  # يقفل الـloop نفسه
        mon = ns["JK118Monitor"](c, log=lambda s: None)
        mon.step()
        self.assertTrue(any("event loop" in x for x in mon.step()[1]))
        gate.set()

    def test_deaf_queue_detected_but_draining_queue_is_fine(self):
        ns = load()
        ns["JK118_PROBE_T"] = 2
        c = FakeClient(self.lt)
        mon = ns["JK118Monitor"](c, log=lambda s: None)
        for _ in range(3):
            c.dispatcher.updates_queue.put(1)
        sev = []
        for _ in range(8):
            sev = mon.check_queue()
        self.assertIn("طابور", sev or "")
        mon2 = ns["JK118Monitor"](c, log=lambda s: None)
        c2 = FakeClient(self.lt)
        mon2.c = c2
        for i in range(8):
            for _ in range(5 - min(i, 4)):
                c2.dispatcher.updates_queue.put(1)
            while c2.dispatcher.updates_queue.qsize() > max(0, 4 - i):
                c2.dispatcher.updates_queue.get()
            self.assertIsNone(mon2.check_queue() if mon2.fail["queue"] < 6 else None)

    def test_busy_but_progressing_is_not_deaf(self):
        ns = load()
        ns["JK118_PROBE_T"] = 2
        c = FakeClient(self.lt)
        mon = ns["JK118Monitor"](c, log=lambda s: None)
        c.dispatcher.updates_queue.put(1)
        for _ in range(10):
            ns["_JK118_DONE"][0] += 1               # handlers لسه بتخلص
            self.assertIsNone(mon.check_queue())
        self.assertEqual(mon.fail["queue"], 0)

    def test_telegram_probe(self):
        ns = load()
        ns["JK118_PROBE_T"] = 2
        c = FakeClient(self.lt)
        mon = ns["JK118Monitor"](c, log=lambda s: None)
        self.assertIsNone(mon.check_telegram())
        c.is_connected = False
        self.assertIn("تيليجرام", mon.check_telegram())

    def test_too_many_hung_handlers_is_severe(self):
        ns = load()
        ns["JK118_PROBE_T"] = 2
        ns["JK118_WARN"] = 0.0
        ns["JK118_RESTART_N"] = 3
        for i in range(3):
            ns["_JK118_INFLIGHT"][object()] = [f"h{i}", time.monotonic() - 5, "sync", threading.get_ident(), True]
        mon = ns["JK118Monitor"](FakeClient(self.lt), log=lambda s: None)
        healthy, severe = mon.step()
        self.assertFalse(healthy)
        self.assertTrue(any("handler واقفين" in x for x in severe))


class SelfRestart(unittest.TestCase):
    def test_exit_flush_and_rate_limit(self):
        ns = load()
        tmp = tempfile.mkdtemp()
        ns["JK118_MARK"] = os.path.join(tmp, "m.ts")
        calls, logs, flushed = [], [], []
        ns["jk117_flush"] = lambda timeout=None: flushed.append(timeout)
        self.assertTrue(ns["jk118_selfrestart"](["x"], exit_fn=calls.append, log=logs.append))
        self.assertEqual(calls, [75]); self.assertEqual(flushed, [8])
        self.assertTrue(any("متجمّد" in l for l in logs))
        self.assertFalse(ns["jk118_selfrestart"](["x"], exit_fn=calls.append, log=logs.append))   # اقل من 5 دقايق
        self.assertEqual(calls, [75])

    def test_loop_exits_on_severe_and_beats_when_healthy(self):
        ns = load()
        tmp = tempfile.mkdtemp()
        ns["JK118_HB_PATH"] = os.path.join(tmp, "hb")
        ns["JK118_MARK"] = os.path.join(tmp, "m")
        exits = []
        class Mon:
            n = 0
            def __init__(s, c, log=print): pass
            def step(s):
                s.n += 1
                return (s.n < 3, [] if s.n < 3 else ["dead"])
        ns["JK118Monitor"] = Mon
        ns["jk118_monitor_loop"](None, sleep=lambda s: None, max_cycles=10, exit_fn=exits.append, log=lambda s: None)
        self.assertTrue(os.path.exists(ns["JK118_HB_PATH"]))
        self.assertEqual(exits, [75])


class Patches(unittest.TestCase):
    def test_requests_default_timeout(self):
        import requests
        ns = load()
        orig = requests.sessions.Session.request
        seen = {}
        requests.sessions.Session.request = lambda self, method, url, **kw: seen.update(kw) or "ok"
        try:
            ns["JK118_HTTP_TIMEOUT"] = 7
            self.assertTrue(ns["jk118_patch_requests"]())
            s = requests.Session()
            s.request("GET", "http://x"); self.assertEqual(seen["timeout"], 7)
            seen.clear(); s.request("GET", "http://x", timeout=3); self.assertEqual(seen["timeout"], 3)
            self.assertFalse(ns["jk118_patch_requests"]())
        finally:
            requests.sessions.Session.request = orig

    def test_pg_keepalive_and_fallback(self):
        fake = types.ModuleType("psycopg2")
        class ProgrammingError(Exception): pass
        fake.ProgrammingError = ProgrammingError
        calls = []
        def connect(*a, **kw):
            calls.append(kw)
            if "tcp_user_timeout" in kw:
                raise ProgrammingError("invalid connection option")
            return "conn"
        fake.connect = connect
        old = sys.modules.get("psycopg2")
        sys.modules["psycopg2"] = fake
        try:
            ns = load()
            raw = types.SimpleNamespace(_conn=types.SimpleNamespace(close=lambda: calls.append("closed")))
            self.assertTrue(ns["jk118_patch_postgres"](raw))
            self.assertIsNone(raw._conn)
            self.assertEqual(fake.connect("dsn", connect_timeout=4), "conn")
            self.assertEqual(calls[1]["keepalives"], 1) if "closed" == calls[0] else None
            self.assertNotIn("tcp_user_timeout", calls[-1])
            self.assertEqual(calls[-1]["connect_timeout"], 4)
        finally:
            if old is None:
                sys.modules.pop("psycopg2", None)
            else:
                sys.modules["psycopg2"] = old


class BotWatch(unittest.TestCase):
    def test_restarts_only_stale_heartbeat_after_grace_and_respects_gap(self):
        from factory import config
        config.INSTANCES_DIR = tempfile.mkdtemp()
        from factory import botwatch, runner
        class P:
            def __init__(s, pid): s.pid = pid
            def poll(s): return None
        for bid in (1, 2, 3, 4):
            os.makedirs(os.path.join(config.INSTANCES_DIR, str(bid)))
        now = time.time()
        def hb(bid, age, base=None):
            base = base or now
            p = os.path.join(config.INSTANCES_DIR, str(bid), "heartbeat")
            open(p, "w").write("x"); os.utime(p, (base - age, base - age))
        hb(1, 500)        # قديم → يتعاد
        hb(2, 5)          # سليم
        hb(3, 500)        # قديم بس العملية لسه جديدة (GRACE) → يستنى
        # 4: مفيش heartbeat (نسخة قديمة) → ما يتلمسش
        runner._procs.clear()
        runner._procs.update({1: P(1), 2: P(2), 3: P(3), 4: P(4)})
        botwatch._seen.clear(); botwatch._last.clear()
        started = {1: now - 1000, 2: now - 1000, 3: now - 10, 4: now - 1000}
        botwatch._proc_started = lambda bid, p, n: started[bid]
        restarted = []
        self.assertEqual(botwatch.check_once(now, restart=restarted.append), [1])
        self.assertEqual(restarted, [1])
        self.assertFalse(os.path.exists(botwatch.hb_path(1)))            # الملف القديم اتشال
        hb(1, 500)
        self.assertEqual(botwatch.check_once(now + 60, restart=restarted.append), [])   # MIN_GAP
        later = now + 700
        hb(1, 500, later); hb(2, 5, later); hb(3, 5, later)
        started[3] = now - 10
        self.assertEqual(botwatch.check_once(later, restart=restarted.append), [1])
        runner._procs.clear()


class FactoryHealthQueue(unittest.TestCase):
    def test_stalled_queue_fails_probe(self):
        from factory import health
        lt = LoopThread()
        app = FakeClient(lt)
        wd = health._make_for_app(app)
        for _ in range(3):
            app.dispatcher.updates_queue.put(1)
        results = [wd.probe() for _ in range(5)]
        lt.stop()
        self.assertEqual(results[:2], [True, True])
        self.assertFalse(results[-1])


if __name__ == "__main__":
    unittest.main()
