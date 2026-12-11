import time
import unittest
from pathlib import Path
from types import SimpleNamespace as NS


class FastAdmin(unittest.TestCase):
    def setUp(self):
        src = Path(__file__).resolve().parents[1] / "bot" / "parts" / "43_admin_fast_check.py"
        self.calls = []
        deco = lambda *a, **k: (lambda f: f)
        self.enabled = {-1, -2}
        ns = {
            "app": NS(on_message=deco, on_callback_query=deco), "filters": NS(group=1),
            "ChatType": NS(PRIVATE="private"), "_tm": time, "_th": NS(Thread=None),
            "r": NS(get=lambda k: 1 if any(k.startswith(f"{c}:enable:") for c in self.enabled) else None),
            "hmshelp": "1", "JK_ADM_TTL": 15, "JK_ADM_VER_TTL": 4, "JK43_NO_THREAD": True,
            "jk_admin_refresh": lambda c, cid, force=False: self.calls.append(cid),
        }
        exec(compile(src.read_text(encoding="utf-8"), str(src), "exec"), ns)
        self.ns = ns

    def test_ttls_are_three_seconds(self):
        self.assertEqual(self.ns["JK_ADM_TTL"], self.ns["JK_FAST_ADMIN_SEC"])
        self.assertEqual(self.ns["JK_ADM_VER_TTL"], self.ns["JK_FAST_ADMIN_SEC"])

    def test_only_active_enabled_chats_are_polled(self):
        self.ns["jk43_mark"](-1); self.ns["jk43_mark"](-2); self.ns["jk43_mark"](-3)
        self.ns["JK43_ACTIVE"][-2] -= 10_000          # went idle long ago
        self.ns["_tm"] = NS(time=time.time, sleep=lambda s: None)
        n = self.ns["jk43_cycle"](object())
        self.assertEqual(sorted(self.calls), [-1])    # -2 idle, -3 not enabled
        self.assertEqual(n, 1)

    def test_cap_per_cycle(self):
        for i in range(1, 200):
            self.ns["jk43_mark"](-i)
        self.assertEqual(len(self.ns["jk43_active_chats"]()), self.ns["JK_FAST_MAX_CHATS"])


if __name__ == "__main__":
    unittest.main()
