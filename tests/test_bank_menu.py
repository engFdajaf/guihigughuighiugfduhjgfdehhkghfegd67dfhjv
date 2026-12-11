# -*- coding: utf-8 -*-
import json, os, unittest
from types import SimpleNamespace as NS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(store=None, photo="p.jpg"):
    store = store if store is not None else {"1:enable:h": 1}
    msgh, cbh, calls = [], {}, {"send": [], "api": []}

    class App:
        def on_message(self, *a, **k):
            return lambda fn: (msgh.append(fn), fn)[1]

        def on_callback_query(self, flt, group=0):
            def deco(fn):
                cbh[group] = fn
                return fn
            return deco

    import json
    ns = {"app": App(), "filters": NS(text=1, group=1, regex=lambda x: x), "hmshelp": "h",
          "r": NS(get=lambda k: store.get(k)), "_json": json,
          "jk_menu_photo": lambda: photo, "jk_chan_url": lambda: "https://t.me/src",
          "jk_kb": lambda rows, style=None: {"rows": rows, "style": style},
          "jk_send": lambda *a, **k: calls["send"].append((a, k)) or {"message_id": 9},
          "jk_api": lambda method, p, files=None: calls["api"].append((method, p)) or {"ok": True},
          "_jk29_safe_rows": lambda rows: rows}
    exec(compile(open(os.path.join(ROOT, "bot", "parts", "122_bank_menu.py"), encoding="utf-8").read(), "122", "exec"), ns)
    return ns, msgh[0], cbh, calls


def msg(text):
    m = NS(from_user=NS(id=5), text=text, chat=NS(id=1), id=77)
    m.stop_propagation = lambda: m.__dict__.setdefault("stopped", True)
    return m


def query(data, photo=True):
    q = NS(data=data, from_user=NS(id=6), message=NS(chat=NS(id=1), id=50, photo=photo, reply_to_message_id=7,
                                                     delete=lambda: None))
    q.answered = []
    q.answer = lambda *a, **k: q.answered.append(1)
    q.stop_propagation = lambda: None
    return q


class T(unittest.TestCase):
    def test_commands_open_menu_with_photo_and_source_button(self):
        for word in ("بنك", "البنك", "لعبة البنك"):
            ns, h, _, calls = load()
            m = msg(word); h(None, m)
            (a, k), = calls["send"]
            self.assertEqual(k["photo"], "p.jpg"); self.assertEqual(k["reply_to"], 77); self.assertTrue(k["html_mode"])
            self.assertIn("اختر القسم اللي عايز تعرف أوامره", a[1])
            rows = k["rows"]
            self.assertEqual(rows[-1], [("SOURCE", "url", "https://t.me/src", "danger")])
            labels = [b[0] for row in rows[:-1] for b in row]
            self.assertEqual(labels, ["اوامر الحساب", "ربح فلوس", "القروض والسجن", "الزرف", "التحويل والتوب",
                                      "المتجر والممتلكات", "الاكواد والهدايا", "DEV"])
            self.assertTrue(getattr(m, "stopped", False))

    def test_other_text_and_disabled_group_are_silent(self):
        ns, h, _, calls = load(); h(None, msg("مرحبا")); self.assertEqual(calls["send"], [])
        ns, h, _, calls = load(store={}); h(None, msg("بنك")); self.assertEqual(calls["send"], [])

    def test_section_page_edits_caption_with_red_back_button(self):
        ns, h, cbs, calls = load()
        q = query("jkbk:ea:6"); cbs[-61](None, q)
        (method, p), = calls["api"]
        self.assertEqual(method, "editMessageCaption"); self.assertEqual(p["parse_mode"], "HTML")
        self.assertIn("↜ ( راتب )", p["caption"])
        self.assertEqual(json.loads(p["reply_markup"])["rows"], [[["رجوع", "cb", "jkbk:home:6", "danger"]]])
        self.assertTrue(q.answered)

    def test_back_returns_home_and_every_section_has_text(self):
        ns, h, cbs, calls = load()
        cbs[-61](None, query("jkbk:home:6"))
        self.assertEqual(len(json.loads(calls["api"][0][1]["reply_markup"])["rows"]), 7)
        for key in ns["JK122_SECTIONS"]:
            self.assertIn("↜ (", ns["jk122_page_text"](key))
        self.assertIn("اوامر مطور السورس", ns["jk122_page_text"]("dv"))


if __name__ == "__main__":
    unittest.main()
