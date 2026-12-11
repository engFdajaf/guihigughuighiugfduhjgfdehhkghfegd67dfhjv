import os, sys, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


class T(unittest.TestCase):
    def load(self, dev=True):
        class App:
            def on_message(self, *a, **k): return lambda f: f
        g = {"app": App(), "filters": types.SimpleNamespace(text=1), "jk_is_dev": lambda uid: dev}
        exec(compile(open(os.path.join(ROOT, "bot/parts/93_speed_report.py"), encoding="utf-8").read(), "93", "exec"), g)
        return g

    def test_stats_and_report(self):
        from bot import slowprobe as sp
        sp.STATS.clear()
        def slow_cmd(): pass
        sp._report("Message", slow_cmd, 3.5)
        sp._report("Message", slow_cmd, 1.2)
        rows = sp.top(5)
        self.assertEqual(rows[0][0], "slow_cmd"); self.assertEqual(rows[0][1]["n"], 2)
        txt = self.load()["jk93_text"](rows)
        self.assertIn("⚠️ slow_cmd", txt)

    def test_only_devs(self):
        out = []
        m = types.SimpleNamespace(text="تقرير البطء", from_user=types.SimpleNamespace(id=1),
                                  reply=lambda *a, **k: out.append(a), stop_propagation=lambda: out.append("stop"))
        self.load(dev=False)["jk93_report"](None, m)
        self.assertEqual(out, [])
        self.load(dev=True)["jk93_report"](None, m)
        self.assertTrue(out)


if __name__ == "__main__":
    unittest.main()
