import os, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Msg:
    def __init__(self): self.sent = []
    def reply(self, t, *a, **k): self.sent.append(t)


def load(plan):
    def orig_state(c, m, uid, st):
        m.reply("x تم تعيين جروب بطاقة التشغيل ✅\nu\nروابط", quote=True)
        m.reply("y تم تعيين قناة بطاقة التشغيل ✅", quote=True)
        m.reply("other")
    g = {"RUNTIME_CONFIG": {"plan": plan}, "jk_oper_channel_url": lambda: "OC", "jk_oper_group_url": lambda: "OG",
         "jk_chan_url": lambda: "SC", "jk_group_url": lambda: "SG", "jk_dev_label": lambda: "Owner Name",
         "jk_owner_url": lambda: "tg://user?id=5", "SOURCE_DEV_NAME": "JOKER", "PROGRAMMER_ID": 1,
         "jk_add_url": lambda: "ADD", "_fp_state_step": orig_state}
    exec(compile(open(os.path.join(ROOT, "bot/parts/86_paid_play_card.py"), encoding="utf-8").read(), "86", "exec"), g)
    return g


class T(unittest.TestCase):
    def test_paid_rows(self):
        rows = load("paid")["jk_player_rows"](7)
        self.assertEqual(rows[1], [("- SoURCe .", "url", "OC", "danger"), ("- Group .", "url", "OG", "danger")])
        self.assertEqual(rows[2], [("Owner Name", "url", "tg://user?id=5", "primary")])

    def test_free_rows_keep_programmer(self):
        rows = load("free")["jk_player_rows"](7)
        self.assertEqual(rows[1][0][2], "SC"); self.assertEqual(rows[1][1][2], "SG")
        self.assertEqual(rows[2], [("JOKER", "url", "tg://user?id=1", "primary")])

    def test_set_messages(self):
        g = load("paid"); m = Msg()
        g["_fp_state_step"](None, m, 1, "src_grp")
        self.assertEqual(m.sent, [g["JK86_GRP_OK"], g["JK86_CHAN_OK"], "other"])
        self.assertNotIn("reply", m.__dict__)


if __name__ == "__main__":
    unittest.main()
