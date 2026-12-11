# -*- coding: utf-8 -*-
import os, unittest
from types import SimpleNamespace as NS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load():
    ns = {"JK_PAGES": {"D": "x\n✽ جمل\n✽ كلمات\n✽ كت تويت\n"}, "JK_NP_PAGES": {"ex4": "bank body"},
          "jk_np_markup": lambda uid, key: "KB",
          "InlineKeyboardMarkup": lambda rows: rows,
          "InlineKeyboardButton": lambda t, callback_data=None: (t, callback_data)}
    exec(compile(open(os.path.join(ROOT, "bot", "parts", "121_text_menus.py"), encoding="utf-8").read(), "121", "exec"), ns)
    return ns


class T(unittest.TestCase):
    def test_extra_page_is_a_flat_list_with_games_hint_only(self):
        ns = load()
        page = ns["JK_NP_PAGES"]["ex"]
        self.assertIn("• صراحه »", page)
        self.assertIn("اكتب : ( العاب ) او ( الالعاب ) عشان تشوف باقي الالعاب", page)
        self.assertNotIn("الالعاب :", page); self.assertNotIn("جمل - كلمات", page)

    def test_extra_page_has_only_back_button(self):
        ns = load()
        self.assertEqual(ns["jk_np_markup"](5, "ex"), [[("العوده", "jkm:prev:main:5")]])
        self.assertEqual(ns["jk_np_markup"](5, "pl"), "KB")


if __name__ == "__main__":
    unittest.main()
