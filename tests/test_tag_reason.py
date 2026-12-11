import ast
import re
import unittest
from pathlib import Path


def load():
    src = (Path(__file__).resolve().parents[1] / "bot" / "parts" / "20_bank_top.py").read_text(encoding="utf-8")
    node = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "_jk_tag_reason")
    ns = {"_re": re}
    exec(compile(ast.Module([node], []), "tag", "exec"), ns)
    return ns["_jk_tag_reason"]


class TagReasonTests(unittest.TestCase):
    def test_keeps_lines_and_dots(self):
        f = load()
        self.assertEqual(f("تاك بحبك ياض\n.\n.\n.\n."), "بحبك ياض\n.\n.\n.\n.")

    def test_plain_and_empty(self):
        f = load()
        self.assertEqual(f("تاك"), "")
        self.assertEqual(f("@all  صباح الخير"), "صباح الخير")
        self.assertEqual(f("تاك\nسطر اول\n\nسطر تالت"), "سطر اول\n\nسطر تالت")


if __name__ == "__main__":
    unittest.main()
