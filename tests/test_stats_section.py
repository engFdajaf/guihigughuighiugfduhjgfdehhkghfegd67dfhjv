import os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class FakeR:
    def __init__(self, sets): self.sets = sets
    def smembers(self, k): return set(self.sets.get(k, []))


class Msg:
    def __init__(self): self.out = []
    def reply(self, text, quote=None, reply_markup=None, **kw): self.out.append((text, reply_markup))


def load(users=(), groups=(), chans=()):
    r = FakeR({"H:UsersList": users, "enablelist:H": list(groups) + list(chans), "jk_channels:H": chans})
    calls = []
    info = {-100: {"title": "قناة1", "username": "ch1"}, -200: {"title": "قناة2", "invite_link": "https://t.me/+abc"},
            -1: {"title": "جروب1"}}
    ns = {
        "r": r, "hmshelp": "H", "jk_k": lambda: "•",
        "FP_OWNER_ROWS": [["السورس"], ["الاحصائيات"], ["المجموعات", "المستخدمين"], ["قسم الاذاعه"]],
        "FP_LABELS": set(), "FS_OWNER_ONLY": set(), "FS_ALL_BTNS": set(), "_DV_CMDS": {},
        "_dv_norm": lambda t: t, "BTN_BACK": "رجوع للوحة التحكم",
        "_FpBlue": lambda rows, resize_keyboard=True: rows,
        "jk_stats_text": lambda k: "STATS",
        "jk_channels_set": lambda: {int(x) for x in chans},
        "jk_promo_api": lambda method, payload, tries=3: (info.get(payload["chat_id"]), None if info.get(payload["chat_id"]) else "x"),
        "_dv_send_long": lambda m, text, fname: m.reply(text),
        "_dv_run_command": lambda c, m, uid, cmd: calls.append(cmd),
    }
    exec(compile(open(os.path.join(ROOT, "bot/parts/56_stats_section.py"), encoding="utf-8").read(), "56", "exec"), ns)
    return ns, calls


class StatsSection(unittest.TestCase):
    def test_main_panel_rows(self):
        ns, _ = load()
        self.assertEqual(ns["FP_OWNER_ROWS"], [["السورس"], ["قسم الاحصائيات"], ["قسم الاذاعه"]])
        self.assertIn("قسم الاحصائيات", ns["FP_LABELS"])
        self.assertEqual(ns["_DV_CMDS"]["قسم الاحصائيات"], "stsec")
        self.assertEqual(ns["_DV_CMDS"]["القنوات"], "chans")

    def test_section_keyboard_and_summary(self):
        ns, _ = load(); m = Msg()
        ns["_dv_run_command"](None, m, 1, "stsec")
        text, kb = m.out[0]
        self.assertTrue(text.startswith("STATS"))
        self.assertEqual(kb, [["المجموعات", "المستخدمين"], ["القنوات"], ["رجوع للوحة التحكم"]])

    def test_channels_list(self):
        ns, _ = load(chans=(-100, -200)); m = Msg()
        ns["_dv_run_command"](None, m, 1, "chans")
        text = m.out[0][0]
        self.assertIn("قائمة قنوات البوت (2)", text)
        self.assertIn('1- <a href="https://t.me/ch1">قناة1</a> | -100', text)
        self.assertIn('2- <a href="https://t.me/+abc">قناة2</a> | -200', text)
        self.assertNotIn("| https://", text)   # اللينك بس على الاسم، مش تحته

    def test_groups_exclude_channels(self):
        ns, _ = load(groups=(-1,), chans=(-100,)); m = Msg()
        ns["_dv_groups"](None, m)
        text = m.out[0][0]
        self.assertIn("(1)", text); self.assertIn("جروب1", text); self.assertNotIn("قناة1", text)

    def test_users_name_is_link(self):
        ns, _ = load(users=(5, 6)); m = Msg()
        U = lambda i, f, un: types.SimpleNamespace(id=i, first_name=f, last_name=None, username=un)
        cli = types.SimpleNamespace(get_users=lambda ids: [U(5, "علي", "ali"), U(6, "<سارة>", None)])
        ns["_dv_users"](cli, m)
        text = m.out[0][0]
        self.assertIn('1- <a href="https://t.me/ali">علي</a> | 5 | @ali', text)
        self.assertIn('2- <a href="tg://user?id=6">&lt;سارة&gt;</a> | 6', text)

    def test_long_list_split(self):
        ns, _ = load(groups=tuple(range(-1000, -1000 + 0)))
        m = Msg(); ns["jk56_send_lines"](m, "H", ["x" * 400] * 20)
        self.assertGreater(len(m.out), 1)
        self.assertTrue(all(len(o[0]) <= 4000 for o in m.out))

    def test_empty_and_passthrough(self):
        ns, calls = load(); m = Msg()
        ns["_dv_run_command"](None, m, 1, "chans")
        self.assertIn("مفيش قنوات", m.out[0][0])
        ns["_dv_run_command"](None, m, 1, "users")
        self.assertEqual(calls, ["users"])


if __name__ == "__main__":
    unittest.main()
