# -*- coding: utf-8 -*-
import json, os, unittest
from types import SimpleNamespace as NS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(store=None):
    store = store if store is not None else {"1:enable:h": 1}
    msgh, cbh, calls = [], {}, {"send": [], "api": []}

    class App:
        def on_message(self, *a, **k):
            return lambda fn: (msgh.append(fn), fn)[1]

        def on_callback_query(self, flt, group=0):
            return lambda fn: (cbh.__setitem__(group, fn), fn)[1]

    ns = {"app": App(), "filters": NS(text=1, group=1, regex=lambda x: x), "hmshelp": "h",
          "r": NS(get=lambda k: store.get(k)), "_json": json, "jk_menu_photo": lambda: "p.jpg",
          "jk_kb": lambda rows, style=None: {"rows": rows, "style": style},
          "jk_send": lambda *a, **k: calls["send"].append((a, k)) or {"message_id": 9},
          "jk_api": lambda method, p, files=None: calls["api"].append((method, p)) or {"ok": True},
          "_jk29_safe_rows": lambda rows: rows}
    exec(compile(open(os.path.join(ROOT, "bot", "parts", "123_games_menu.py"), encoding="utf-8").read(), "123", "exec"), ns)
    return ns, msgh[0], cbh[-62], calls


def msg(text):
    m = NS(from_user=NS(id=5), text=text, chat=NS(id=1), id=77)
    m.stop_propagation = lambda: m.__dict__.setdefault("stopped", True)
    return m


def query(data):
    q = NS(data=data, message=NS(chat=NS(id=1), id=50, photo=True))
    q.answer = lambda *a, **k: None
    q.stop_propagation = lambda: None
    return q


class T(unittest.TestCase):
    def test_commands_open_main_menu(self):
        for word in ("العاب", "الالعاب", "الألعاب"):
            ns, h, _, calls = load(); m = msg(word); h(None, m)
            (a, k), = calls["send"]
            self.assertEqual(k["photo"], "p.jpg"); self.assertIn("أوامر الالعاب", a[1])
            self.assertEqual([[b[0] for b in row] for row in k["rows"]], [["الزواج", "البنك"], ["الالعاب"]])
            self.assertEqual(k["rows"][0][1], ("البنك", "cb", "jkbk:home:5"))
            self.assertTrue(getattr(m, "stopped", False))

    def test_other_text_and_disabled_group_are_silent(self):
        ns, h, _, calls = load(); h(None, msg("مرحبا")); self.assertEqual(calls["send"], [])
        ns, h, _, calls = load(store={}); h(None, msg("العاب")); self.assertEqual(calls["send"], [])

    def test_games_menu_groups_and_back(self):
        ns, h, cb, calls = load()
        cb(None, query("jkgm:ga:6"))
        rows = json.loads(calls["api"][0][1]["reply_markup"])["rows"]
        self.assertEqual(len(rows), 6)
        self.assertEqual(rows[-1], [["رجوع", "cb", "jkgm:home:6", "danger"]])

    def test_every_group_has_explanations_and_back_to_games(self):
        ns, h, cb, calls = load()
        for key in list(ns["JK123_GROUPS"]) + ["mr"]:
            self.assertIn("↜ (", ns["jk123_text"](key))
        cb(None, query("jkgm:sp:6"))
        p = calls["api"][0][1]
        self.assertIn("↜ ( جمل )", p["caption"])
        self.assertEqual(json.loads(p["reply_markup"])["rows"], [[["رجوع", "cb", "jkgm:ga:6", "danger"]]])
        cb(None, query("jkgm:mr:6"))
        self.assertEqual(json.loads(calls["api"][1][1]["reply_markup"])["rows"], [[["رجوع", "cb", "jkgm:home:6", "danger"]]])

    def test_all_games_listed_once_per_group(self):
        ns, *_ = load()
        names = [c for sec in ns["JK123_GROUPS"].values() for c, _ in sec[2]]
        for g in ("جمل", "كلمات", "دين", "عربي", "اكمل", "اعلام", "معاني", "احكام", "ارقام", "احسب", "خواتم", "انقليزي",
                  "ترتيب", "انمي", "تركيب", "تفكيك", "عواصم", "روليت", "سيارات", "ايموجي", "حجره", "تشفير", "لاعب", "ديمون"):
            self.assertIn(g, names)


if __name__ == "__main__":
    unittest.main()
