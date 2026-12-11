# -*- coding: utf-8 -*-
import html, os, re, time, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load():
    from PIL import Image
    src = open(os.path.join(ROOT, "bot", "parts", "13_assistant_player.py"), encoding="utf-8").read().split("\n")
    a = next(i for i, l in enumerate(src) if l.startswith("JK_CARD_NAME ="))
    b = next(i for i, l in enumerate(src) if l.startswith("def jk_make_card"))
    ns = {"_re": re, "_html": html, "_tm": time, "r": types.SimpleNamespace(get=lambda k: None), "hmshelp": "x",
          "JK_DEV_ID": 1, "JK_DEV_BTN_PLAYER": "d", "app": types.SimpleNamespace(me=types.SimpleNamespace(first_name="Bot Lola"))}
    exec("\n".join(src[a:b]), ns)
    ns["jk_make_card"] = lambda *x: None
    exec(compile(open(os.path.join(ROOT, "bot", "parts", "104_card_style.py"), encoding="utf-8").read(), "104", "exec"), ns)
    return ns, Image


class T(unittest.TestCase):
    def test_background_is_lightly_blurred_not_smeared(self):
        ns, Image = load()
        self.assertLessEqual(ns["JK104_BLUR"], 10)                 # كان 28 (مطموسة)
        thumb = Image.new("RGB", (640, 360), (0, 0, 0))
        for x in range(640):                                         # خطوط رأسية واضحة: لازم تفضل مفهومة بعد التغبيش
            for y in range(360):
                if (x // 20) % 2 == 0:
                    thumb.putpixel((x, y), (255, 255, 255))
        out = ns["jk104_render"]({"title": "t", "uploader": "u", "views": 5, "dur": "3:17"}, thumb, thumb)
        row = [out.getpixel((x, 650))[0] for x in range(700, 1200)]
        self.assertGreater(max(row) - min(row), 40)

    def test_size_text_fits_and_arabic_does_not_crash(self):
        ns, Image = load()
        im = Image.new("RGB", (400, 400), (50, 90, 150))
        for title in ("A" * 300, "عيال جديره لانج " * 20, ""):
            out = ns["jk104_render"]({"title": title, "uploader": "Karizma " * 20, "views": 18542697, "dur": "3:17"}, im, im)
            self.assertEqual(out.size, (1280, 720))

    def test_fit_cuts_by_pixels(self):
        ns, _ = load()
        f = ns["jk104_font"](36, "x")
        s = ns["jk104_fit"]("Very long title " * 10, f, 400)
        self.assertTrue(s.endswith("…") and f.getlength(s) <= 400 + 40)


if __name__ == "__main__":
    unittest.main()
