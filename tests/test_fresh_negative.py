import os, time, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class FreshNegative(unittest.TestCase):
    def _ns(self, fn):
        src = open(os.path.join(ROOT, "bot/parts/110_fresh_one_second.py"), encoding="utf-8").read()
        ns = {"jk49_live": fn, "jk48_level": lambda c, u: "", "jk_user_photo": lambda c, u: None}
        exec(compile(src, "110", "exec"), ns)
        return ns

    def test_stale_value_returns_instantly_no_blocking(self):
        calls = {"n": 0}
        def slow(cid, uid):
            calls["n"] += 1
            time.sleep(0.3)
            return ("member", False)
        ns = self._ns(slow)
        live = ns["jk49_live"]
        live(-100, 1)
        time.sleep(1.1)
        t = time.time()
        live(-100, 1)                       # stale negative: must not block the worker
        self.assertLess(time.time() - t, 0.1)

    def test_tag_accepts_any_admin(self):
        s = open(os.path.join(ROOT, "bot/parts/20_bank_top.py"), encoding="utf-8").read()
        self.assertGreaterEqual(s.count("_jk_tag_can(cid, m.from_user.id)"), 2)


if __name__ == "__main__":
    unittest.main()
