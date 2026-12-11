import os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load():
    class App:
        def on_message(self, *a, **k): return lambda f: f
    g = {"app": App(), "filters": types.SimpleNamespace(text=1), "ParseMode": types.SimpleNamespace(HTML="html")}
    exec(compile(open(os.path.join(ROOT, "bot/parts/91_decorate.py"), encoding="utf-8").read(), "91", "exec"), g)
    return g


class Msg:
    def __init__(self, text, reply=None):
        self.text, self.reply_to_message, self.out, self.stopped = text, reply, [], False
    def reply(self, t, quote=False, parse_mode=None): self.out.append((t, parse_mode))
    def stop_propagation(self): self.stopped = True


class DecorateTests(unittest.TestCase):
    def test_every_line_is_copyable_and_no_missing_letters(self):
        g = load(); m = Msg("زخرفه Broken spectrum")
        g["jk91_decorate"](None, m)
        text, pm = m.out[0]
        self.assertEqual(pm, "html"); self.assertTrue(m.stopped)
        lines = text.split("\n")
        self.assertGreater(len(lines), 15)
        for ln in lines:
            self.assertTrue(ln.startswith("<code>") and ln.endswith("</code>"), ln)
        for s in g["JK91_ORDER"]:
            mp = g["JK91_STYLES"][s]
            for ch in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ":
                self.assertIn(ch, mp, (s, ch))

    def test_arabic_and_reply(self):
        g = load()
        m = Msg("زخرفه", reply=types.SimpleNamespace(text="محمد"))
        g["jk91_decorate"](None, m)
        self.assertIn("<code>مـحـمـد</code>", m.out[0][0])

    def test_html_escaped_and_ignored_text(self):
        g = load()
        self.assertEqual(g["jk91_render"]("<b>"), "\n".join(f"<code>{x.replace('<','&lt;').replace('>','&gt;')}</code>" for x in g["jk91_variants"]("<b>")))
        m = Msg("مرحبا"); g["jk91_decorate"](None, m)
        self.assertEqual(m.out, []); self.assertFalse(m.stopped)


if __name__ == "__main__":
    unittest.main()


class UsageHint(unittest.TestCase):
    def test_bare_command_shows_joker_example(self):
        g = load(); m = Msg("زخرفه")
        g["jk91_decorate"](None, m)
        self.assertEqual(m.out[0][0], "قم بكتابة ما تريد زخرفته هكذا:\nزخرفه Joker")


class ButtonIsolation(unittest.TestCase):
    DOTS = "•·●▪∙◦‧・"

    def test_no_variant_looks_like_a_button(self):
        import re
        g = load(); rx = re.compile(r"[•·●▪]\s*(.+?)\s*[•·●▪]")
        for src in ("Joker", "جوكر", "Joker جوكر"):
            for v in g["jk91_variants"](src):
                self.assertNotIn(v[0], self.DOTS, v)
                self.assertNotIn(v[-1], self.DOTS, v)
                self.assertIsNone(rx.fullmatch(v), v)

    def test_button_presses_are_ignored(self):
        g = load()
        for t in ("• السورس •", "• رجوع •", "• ربط الحساب عبر جلسة •", "• قسم الترويج •", "· الغاء ·"):
            m = Msg(t); g["jk91_decorate"](None, m)
            self.assertEqual(m.out, [], t); self.assertFalse(m.stopped, t)

    def test_command_with_dots_or_bot_name(self):
        g = load()
        for t in ("• زخرفه Joker •", "زخرفه Joker"):
            m = Msg(t); g["jk91_decorate"](None, m)
            self.assertTrue(m.stopped, t); self.assertIn("<code>𝐉𝐨𝐤𝐞𝐫</code>", m.out[0][0])
        g["get_bot_name"] = lambda: "جوكر"
        m = Msg("جوكر زخرفه Joker"); g["jk91_decorate"](None, m)
        self.assertTrue(m.stopped); self.assertIn("𝐉𝐨𝐤𝐞𝐫", m.out[0][0])

    def test_failure_never_raises(self):
        g = load()
        class Boom(Msg):
            def reply(self, *a, **k): raise RuntimeError("tg down")
        m = Boom("زخرفه Joker"); g["jk91_decorate"](None, m)   # لازم ما يرميش
        self.assertTrue(m.stopped)
