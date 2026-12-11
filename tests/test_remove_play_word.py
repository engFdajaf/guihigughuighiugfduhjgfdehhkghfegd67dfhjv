import os, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class R:
    def __init__(self): self.d = {"h:PlayWord": "بلاي"}
    def delete(self, k): self.d.pop(k, None)


class T(unittest.TestCase):
    def test_removed(self):
        r = R()
        g = {"hmshelp": "h", "r": r, "_dv_norm": lambda t: t,
             "FP_OWNER_ROWS": [["السورس"], ["تغير اسم التشغيل"], ["قنوات الاشتراك"]],
             "FP_FACTORY_ROWS": [], "FP_PROG_ROWS": [], "FP_DEV2_ROWS": [["تغير اسم التشغيل"]],
             "FP_LABELS": {"تغير اسم التشغيل", "السورس"},
             "FP_CMDS": {"تغير اسم التشغيل": "play_word", "تغيير اسم التشغيل": "play_word", "تفعيل التشغيل": "play1"}}
        exec(compile(open(os.path.join(ROOT, "bot/parts/85_remove_play_word.py"), encoding="utf-8").read(), "85", "exec"), g)
        self.assertEqual(g["FP_OWNER_ROWS"], [["السورس"], ["قنوات الاشتراك"]])
        self.assertEqual(g["FP_DEV2_ROWS"], [])
        self.assertEqual(g["FP_LABELS"], {"السورس"})
        self.assertEqual(g["FP_CMDS"], {"تفعيل التشغيل": "play1"})
        self.assertEqual(r.d, {})


if __name__ == "__main__":
    unittest.main()
