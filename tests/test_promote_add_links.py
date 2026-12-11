import os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load():
    class PM: HTML = "ParseMode.HTML"
    g = {"_enums": types.SimpleNamespace(ParseMode=PM), "botUsername": "LolaBot",
         "_P75_MAP": {"تم تنزيل العضو من الادمن بنجاح ✅": "تم تنزيل العضو من الادمن بنجاح ✨"}}
    exec(compile(open(os.path.join(ROOT, "bot/parts/96_promote_add_links.py"), encoding="utf-8").read(), "96", "exec"), g)
    return g


class Msg:
    def __init__(self, ctype="GROUP"): self.chat = types.SimpleNamespace(type=ctype); self.calls = []
    def reply(self, text, *a, **kw): self.calls.append((text, kw)); return "ok"


class T(unittest.TestCase):
    def setUp(self):
        self.g = load()
        self.W = self.g["jk96_wrap_msg"]

    def send(self, text, ctype="GROUP", **kw):
        cls = type("M", (Msg,), {}); cls.reply = self.W(Msg.reply)
        m = cls(ctype); m.reply(text, **kw); return m.calls[0]

    def test_group_demote_link_and_75_mapping(self):
        t, kw = self.send("تم تنزيل العضو من الادمن بنجاح ✅", quote=True)
        self.assertTrue(t.startswith('<a href="https://t.me/LolaBot?startgroup=Commands&admin='), t)
        self.assertTrue(t.endswith('>تم تنزيل العضو من الادمن بنجاح ✨</a>'))
        self.assertEqual(kw["parse_mode"], "ParseMode.HTML"); self.assertTrue(kw["quote"])

    def test_channel_uses_startchannel(self):
        t, _ = self.send("تم رفع مميز بنجاح ✅", ctype="ChatType.CHANNEL")
        self.assertIn("startchannel=Commands&admin=", t); self.assertNotIn("startgroup", t)

    def test_html_mode_only_plain_lines(self):
        t, kw = self.send('<a href="tg://user?id=1">X</a>\nتم تنزيله من ادمنية القناة بنجاح ✅', **{"parse_mode": "ParseMode.HTML"})
        l1, l2 = t.split("\n")
        self.assertEqual(l1, '<a href="tg://user?id=1">X</a>'); self.assertTrue(l2.startswith('<a href="https://t.me/LolaBot?start'))

    def test_untouched(self):
        for txt in ("تم رفع نسخة البنك", "تم تنزيل/طرد البوت من قناة :", "العضو مميز من قبل ⚠️", "تم فتح الأيدي",
                    "[x](tg://user?id=1) تم رفع مميز", "<b>✅ تم رفع X ادمن</b>"):
            self.assertEqual(self.send(txt)[0], txt)

    def test_escape_and_no_username(self):
        t, _ = self.send("تم رفع مميز & كده")
        self.assertIn("تم رفع مميز &amp; كده</a>", t)
        g = load()
        self.assertIsNone(g["jk96_rewrite"]("تم رفع مميز", None, ""))


if __name__ == "__main__":
    unittest.main()
