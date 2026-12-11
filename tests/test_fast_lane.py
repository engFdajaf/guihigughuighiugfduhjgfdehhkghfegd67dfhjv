# -*- coding: utf-8 -*-
import asyncio, os, time, unittest
from types import SimpleNamespace as NS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class StopProp(Exception):
    pass


class MessageHandler:
    def __init__(self, cb): self.callback = cb


def load(**over):
    calls = []
    def slow_refresh(c, cid, force=False):
        time.sleep(0.3); calls.append(("refresh", cid, force))
    def slow_verify(c, cid, uid):
        time.sleep(0.3); calls.append(("verify", cid, uid))
    def pure(c, m):
        m.text = "x"
        raise StopProp()
    def impure(c, m): pass
    pure.__name__ = "jk65_alias"; impure.__name__ = "some_other_handler"
    groups = {0: [MessageHandler(pure)], 1: [MessageHandler(impure)]}
    ns = {"jk_admin_refresh": slow_refresh, "jk_admin_verify": slow_verify, "JK_ADM_SNAP": {}, "JK_ADM_VER": {},
          "JK_ADM_TTL": 15, "JK_ADM_VER_TTL": 15, "r": NS(get=lambda k: 1), "hmshelp": "b",
          "jk78_measure": lambda c, tries=3: over.get("ms", 120.0), "JK102_NO_THREAD": True,
          "app": NS(dispatcher=NS(groups=groups)), "_calls": calls, "_pure": pure, "_impure": impure}
    ns.update(over.get("ns", {}))
    exec(compile(open(os.path.join(ROOT, "bot", "parts", "102_fast_lane.py"), encoding="utf-8").read(), "102", "exec"), ns)
    return ns


def wait_for(cond, timeout=5.0):
    end = time.time() + timeout
    while time.time() < end and not cond():
        time.sleep(0.02)
    return cond()


class T(unittest.TestCase):
    def test_verify_and_refresh_do_not_block_the_command(self):
        ns = load()
        t0 = time.perf_counter()
        ns["jk_admin_verify"](None, -1, 5)
        ns["jk_admin_refresh"](None, -1)
        self.assertLess(time.perf_counter() - t0, 0.25)          # رجعوا فورا (الاصلي كان هيستنى 0.3 + 0.3)
        wait_for(lambda: len(ns["_calls"]) >= 2)
        self.assertEqual(sorted(ns["_calls"]), [("refresh", -1, False), ("verify", -1, 5)])   # واتنفذوا فعلا في الخلفية

    def test_duplicates_collapse_and_fresh_cache_skips(self):
        ns = load()
        for _ in range(5):
            ns["jk_admin_verify"](None, -1, 5)
        wait_for(lambda: len(ns["_calls"]) >= 1); time.sleep(0.3)
        self.assertEqual(len(ns["_calls"]), 1)
        ns2 = load()
        ns2["JK_ADM_SNAP"][-1] = time.time()
        ns2["JK_ADM_VER"][(-1, 5)] = time.time()
        ns2["jk_admin_refresh"](None, -1); ns2["jk_admin_verify"](None, -1, 5)
        time.sleep(0.5)
        self.assertEqual(ns2["_calls"], [])

    def test_forced_refresh_and_non_admin(self):
        ns = load()
        ns["jk_admin_refresh"](None, -1, True)                   # force = متزامن زي زمان
        self.assertEqual(ns["_calls"], [("refresh", -1, True)])
        ns = load(ns={"r": NS(get=lambda k: None)})
        ns["jk_admin_verify"](None, -1, 9); time.sleep(0.5)
        self.assertEqual(ns["_calls"], [])                       # مش ادمن مخزّن: مفيش تحقق

    def test_kill_switch(self):
        os.environ["JK_FAST_LANE"] = "0"
        try:
            ns = load()
            ns["jk_admin_verify"](None, -1, 5)
            self.assertEqual(ns["_calls"], [("verify", -1, 5)])  # متزامن زي القديم
        finally:
            os.environ.pop("JK_FAST_LANE")

    def test_ping_uses_recent_sample(self):
        ns = load(ms=123.456)
        ns["JK102_PING"].update(ms=77.0, t=time.time())
        self.assertEqual(ns["jk78_measure"](None, 1), 77.0)
        ns["JK102_PING"].update(ms=77.0, t=time.time() - 999)    # قديم: يقيس حي
        self.assertEqual(ns["jk78_measure"](None, 1), 123.456)
        self.assertEqual(ns["JK102_PING"]["ms"], 123.456)

    def test_inline_handlers(self):
        ns = load()
        self.assertEqual(ns["jk102_install_inline"](ns["app"]), 1)
        groups = ns["app"].dispatcher.groups
        cb = groups[0][0].callback
        self.assertTrue(asyncio.iscoroutinefunction(cb))
        self.assertFalse(asyncio.iscoroutinefunction(groups[1][0].callback))   # مش في القايمة: زي ما هو
        m = NS(text="a")
        with self.assertRaises(StopProp):                         # StopPropagation بتعدّي عادي
            asyncio.run(cb(None, m))
        self.assertEqual(m.text, "x")
        self.assertEqual(ns["jk102_install_inline"](ns["app"]), 0)             # idempotent


if __name__ == "__main__":
    unittest.main()
