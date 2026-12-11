import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from factory import health


class Health(unittest.TestCase):
    def make(self, results):
        ev = []
        it = iter(results)
        wd = health.Watchdog(lambda: next(it), lambda: ev.append("soft"), lambda: ev.append("hard"), log=lambda s: None)
        return wd, ev

    def test_healthy_never_acts(self):
        wd, ev = self.make([True] * 5)
        self.assertEqual([wd.step() for _ in range(5)], ["ok"] * 5)
        self.assertEqual(ev, [])

    def test_escalation(self):
        wd, ev = self.make([False] * 4)
        self.assertEqual([wd.step() for _ in range(4)], ["fail", "soft", "fail", "hard"])
        self.assertEqual(ev, ["soft", "hard"])

    def test_recovery_resets(self):
        wd, ev = self.make([False, False, True, False, False, False])
        out = [wd.step() for _ in range(6)]
        self.assertEqual(out, ["fail", "soft", "ok", "fail", "soft", "fail"])
        self.assertEqual(ev, ["soft", "soft"])

    def test_probe_exception_counts_as_failure(self):
        def boom(): raise TimeoutError()
        wd = health.Watchdog(boom, lambda: None, lambda: None, log=lambda s: None)
        self.assertEqual(wd.step(), "fail")

    def test_programming_error_in_probe_is_not_a_failure(self):
        def bug(): raise TypeError("A coroutine object is required")
        wd = health.Watchdog(bug, lambda: self.fail("soft"), lambda: self.fail("hard"), log=lambda s: None)
        self.assertEqual([wd.step() for _ in range(6)], ["ok"] * 6)

    def test_real_probe_with_sync_style_get_me(self):
        """pyrogram.sync: get_me() called from another thread returns the user itself (not a coroutine)."""
        import asyncio, threading, types
        loop = asyncio.new_event_loop()
        threading.Thread(target=loop.run_forever, daemon=True).start()
        calls = []
        async def real_get_me(): return "me"
        def get_me():                      # sync-wrapper behaviour
            calls.append(1)
            return "me"                    # plain value, no coroutine
        app = types.SimpleNamespace(loop=loop, is_connected=True, get_me=get_me,
                                    restart=lambda block=False: "restarted")
        wd = health._make_for_app(app)
        self.assertEqual([wd.step() for _ in range(4)], ["ok"] * 4)
        self.assertEqual(len(calls), 4)
        app.get_me = real_get_me           # async-style also works
        self.assertEqual(wd.step(), "ok")
        loop.call_soon_threadsafe(loop.stop)


if __name__ == "__main__":
    unittest.main()
