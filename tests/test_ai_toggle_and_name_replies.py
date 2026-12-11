# -*- coding: utf-8 -*-
import ast
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = os.path.join(ROOT, "bot", "parts")


def _src(name):
    with open(os.path.join(PARTS, name), encoding="utf-8") as f:
        return f.read()


class _R:
    def __init__(self):
        self.d = {}

    def get(self, k):
        return self.d.get(k)

    def set(self, k, v):
        self.d[k] = v

    def delete(self, k):
        self.d.pop(k, None)


class _Msg:
    def __init__(self, text, uid=1):
        self.text, self.sent, self.stopped = text, [], False
        self.from_user = type("U", (), {"id": uid})()
        self.chat = type("C", (), {"id": 9})()

    def reply(self, text, **kw):
        self.sent.append(text)

    def stop_propagation(self):
        self.stopped = True


def _toggle(admin=True, ai_on=True):
    tree = ast.parse(_src("14_safety_controls.py"))
    words = next(n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "JK_AI_TOGGLE_WORDS")
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "jk_src_replies_toggle")
    fn.decorator_list = []
    ns = {"hmshelp": "h", "r": _R(), "jk_k": lambda: "«", "admin_pls": lambda u, c: admin, "jk_ai_on": lambda: ai_on}
    exec(compile(ast.Module(body=[words, fn], type_ignores=[]), "14", "exec"), ns)
    return ns


class AiToggleTest(unittest.TestCase):
    def test_new_name_toggles_and_old_name_still_works(self):
        ns = _toggle()
        for text, off in (("تعطيل الذكاء الاصطناعي", True), ("تفعيل الذكاء الاصطناعي", False),
                          ("تعطيل ردود السورس", True), ("تفعيل ردود السورس", False)):
            m = _Msg(text)
            ns["jk_src_replies_toggle"](None, m)
            self.assertEqual(bool(ns["r"].get("9:srcRepliesOff:h")), off, text)
            self.assertIn("الذكاء الاصطناعي", m.sent[0])
            self.assertNotIn("السورس", m.sent[0])
            self.assertTrue(m.stopped)

    def test_non_admin_cannot_toggle(self):
        ns = _toggle(admin=False)
        m = _Msg("تعطيل الذكاء الاصطناعي")
        ns["jk_src_replies_toggle"](None, m)
        self.assertIsNone(ns["r"].get("9:srcRepliesOff:h"))
        self.assertEqual(len(m.sent), 1)

    def test_enable_menu_label_renamed(self):
        ns = {"JK_ENABLES": [("الرابط", "disableLINK", "dis"), ("ردود السورس", "srcRepliesOff", "dis")]}
        exec(compile(_src("107_ai_toggle_wording.py"), "107", "exec"), ns)
        self.assertEqual(ns["JK_ENABLES"][1], ("الذكاء الاصطناعي", "srcRepliesOff", "dis"))
        self.assertEqual(ns["JK_ENABLES"][0][0], "الرابط")


class NameRepliesTest(unittest.TestCase):
    def test_pool_replaced_in_place_and_clean(self):
        ns = {"JK_NAME_REPLIES": ["قديم"]}
        pool = ns["JK_NAME_REPLIES"]
        exec(compile(_src("108_egyptian_name_replies.py"), "108", "exec"), ns)
        self.assertIs(ns["JK_NAME_REPLIES"], pool)
        self.assertGreaterEqual(len(pool), 30)
        self.assertEqual(len(pool), len(set(pool)))
        self.assertTrue(any("{الاسم}" in x for x in pool))
        for x in pool:
            self.assertTrue(x.strip())
            self.assertFalse(re.search("[\U0001F000-\U0001FAFF]", x))


if __name__ == "__main__":
    unittest.main()
