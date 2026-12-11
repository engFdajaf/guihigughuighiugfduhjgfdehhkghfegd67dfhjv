import os, sys, threading, time, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


class Guard(unittest.TestCase):
    def setUp(self):
        from factory import install_guard, db, runner
        self.g, self.db, self.runner = install_guard, db, runner

    def test_single_claim(self):
        g = self.g
        self.assertTrue(g.claim(1)); self.assertFalse(g.claim(1)); g.release(1); self.assertTrue(g.claim(1)); g.release(1)
        self.assertTrue(g.claim_user(9)); self.assertFalse(g.claim_user(9)); g.release_user(9)

    def test_installed_only_when_running_same_token(self):
        g = self.g
        orig_bot, orig_run = self.db.bot, self.runner.is_running
        try:
            self.db.bot = lambda i: {"bot_id": i, "token": "T", "status": "active", "banned": 0}
            self.runner.is_running = lambda i: True
            self.assertIsNotNone(g.installed(5, "T"))
            self.assertIsNone(g.installed(5, "OTHER"))      # token changed -> normal refresh
            self.runner.is_running = lambda i: False
            self.assertIsNone(g.installed(5, "T"))          # not running -> normal start
            self.db.bot = lambda i: {"bot_id": i, "token": "T", "status": "deleted", "banned": 0}
            self.runner.is_running = lambda i: True
            self.assertIsNone(g.installed(5, "T"))
        finally:
            self.db.bot, self.runner.is_running = orig_bot, orig_run

    def test_start_lock_serializes(self):
        lk = self.g.start_lock(77); self.assertIs(lk, self.g.start_lock(77))
        order = []
        def worker(n):
            with self.g.start_lock(77):
                order.append(("in", n)); time.sleep(0.05); order.append(("out", n))
        ts = [threading.Thread(target=worker, args=(i,)) for i in range(3)]
        [t.start() for t in ts]; [t.join() for t in ts]
        for i in range(0, 6, 2):
            self.assertEqual(order[i][0], "in"); self.assertEqual(order[i + 1][0], "out"); self.assertEqual(order[i][1], order[i + 1][1])


if __name__ == "__main__":
    unittest.main()
