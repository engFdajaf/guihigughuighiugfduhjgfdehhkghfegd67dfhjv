import os, re, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class F:
    def __and__(self, o): return self
    def __getattr__(self, n): return F()


class App:
    def __init__(self): self.h = {}
    def on_message(self, *a, **k):
        def d(fn): self.h[fn.__name__] = fn; return fn
        return d


class Stop(Exception): pass


class KB:
    def __init__(self, keyboard, resize_keyboard=True): self.keyboard = keyboard


class Msg:
    def __init__(self, uid, text):
        self.from_user = type("U", (), {"id": uid})(); self.text = text
        self.chat = type("C", (), {"id": 1})(); self.out = []
    def reply(self, text, **kw): self.out.append(text)
    def reply_photo(self, p, caption=None, **kw): self.out.append(caption)
    def stop_propagation(self): raise Stop()


def load(plan):
    app = App()
    g = {"re": re, "app": app, "filters": F(), "RUNTIME_CONFIG": {"plan": plan}, "PROGRAMMER_ID": 99,
         "dev_pls": lambda i, c: i in (1, 99), "InlineKeyboardMarkup": lambda x: x,
         "InlineKeyboardButton": lambda t, url=None: (t, url), "SOURCE_DEV_URL": "u",
         "fs_panel_markup": lambda uid, base=None: KB([["السورس"], ["• اضافة مطور ثانوي •", "حذف مطور ثانوي"],
                                                       ["اضافة مطور", "حذف مطور"], ["عرض المطورين"]])}
    with open(os.path.join(ROOT, "bot/parts/16_forced_sub.py"), encoding="utf-8") as f:
        code = f.read()
    blk = code[code.index("# >>> fs_free_rank"):code.index("# <<< fs_free_rank")]
    exec(compile(blk, "16-block", "exec"), g)
    # الـ wrapper في 26 بيمرّر اللوحة النهائية على fs_free_strip_rank_buttons
    base = g["fs_panel_markup"]
    g["fs_panel_markup"] = lambda uid, base_=None: g["fs_free_strip_rank_buttons"](base(uid, base_), uid)
    return g, app


class T(unittest.TestCase):
    def test_free_hides_buttons(self):
        g, _ = load("free")
        self.assertEqual(g["fs_panel_markup"](1).keyboard, [["السورس"]])   # «عرض المطورين» كمان مخفي في المجاني
        self.assertEqual(len(g["fs_panel_markup"](99).keyboard), 4)  # المبرمج مستثنى

    def test_paid_keeps_buttons(self):
        g, _ = load("paid")
        self.assertEqual(len(g["fs_panel_markup"](1).keyboard), 4)

    def group_cmd(self, plan, uid, text):
        g, app = load(plan)
        import types
        with open(os.path.join(ROOT, "bot/parts/16_forced_sub.py"), encoding="utf-8") as f:
            code = f.read()
        a = code.index("def dv_group_cmd"); b = code.index("\n\n", code.index("m.stop_propagation()", a + 800) + 1)
        fn_src = code[a:code.index("\n@app", a) if "\n@app" in code[a:] else len(code)]
        sp = types.SimpleNamespace(StopPropagation=Stop, ContinuePropagation=KeyError)
        g.update({"FS_RANK_RE": re.compile(r"^(رفع|تنزيل)\s+(مطور\s+ثانوي|مطور\s+ثانوى|ثانوي|مطور)(?:\s+(\S+))?$"),
                  "get_bot_name": lambda: "بوت", "devp_pls": lambda u, c: u == 99, "dev2_pls": lambda u, c: u in (1, 99),
                  "fs_fmt": lambda s: s, "_pyro_sp": sp})
        exec(compile(fn_src, "dv", "exec"), g)
        m = Msg(uid, text); m.reply_to_message = None
        try:
            g["dv_group_cmd"](None, m)
        except Stop:
            pass
        return m.out

    def test_free_group_notice_for_dev_only(self):
        for txt in ("رفع مطور", "رفع مطور ثانوي"):
            out = self.group_cmd("free", 1, txt)
            self.assertIn("المدفوع", out[0])
        out = self.group_cmd("free", 5, "رفع مطور")          # عضو عادي: رفض عادي مش اشعار المدفوع
        self.assertNotIn("المدفوع", out[0])
        out = self.group_cmd("free", 99, "رفع مطور")         # المبرمج مستثنى
        self.assertNotIn("المدفوع", " ".join(out))
        out = self.group_cmd("free", 1, "تنزيل مطور")        # التنزيل شغال
        self.assertNotIn("المدفوع", " ".join(out))

    def test_paid_group_untouched(self):
        out = self.group_cmd("paid", 1, "رفع مطور")
        self.assertNotIn("المدفوع", " ".join(out))

    def test_free_private_button_notice(self):
        g, app = load("free")
        m = Msg(1, "• اضافة مطور •")
        with self.assertRaises(Stop): app.h["fs_free_private_rank_btn"](None, m)
        self.assertIn("المدفوع", m.out[0])
        m = Msg(1, "عرض المطورين")
        with self.assertRaises(Stop): app.h["fs_free_private_rank_btn"](None, m)
        self.assertIn("المدفوع", m.out[0])
        m = Msg(99, "عرض المطورين")                        # المبرمج مستثنى
        app.h["fs_free_private_rank_btn"](None, m); self.assertEqual(m.out, [])


if __name__ == "__main__":
    unittest.main()
