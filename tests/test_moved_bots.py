import ast
import copy
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parents[1]


def load(names, ns):
    src = (ROOT / "factory" / "handlers" / "moved_bots.py").read_text(encoding="utf-8")
    body = []
    for node in ast.parse(src).body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            node = copy.deepcopy(node); node.decorator_list = []; body.append(node)
    exec(compile(ast.Module(body=body, type_ignores=[]), "moved_bots", "exec"), ns)
    return ns


class MovedBots(unittest.TestCase):
    def ns(self, answers, plan=None):
        calls = iter(answers)
        ns = {"_tg": lambda token, method: next(calls),
              "db": NS(effective_plan=lambda uid: plan)}
        return load({"check_bot", "_protected", "_is_paid", "_split"}, ns)

    def test_states(self):
        ns = self.ns([(False, None, 401)])
        self.assertEqual(ns["check_bot"]("1:a")[0], "revoked")
        ns = self.ns([(True, {}, 200), (True, {"result": {"url": "https://x.y/hook"}}, 200)])
        self.assertEqual(ns["check_bot"]("1:a")[0], "webhook")
        ns = self.ns([(True, {}, 200), (True, {"result": {"url": ""}}, 200)])
        self.assertEqual(ns["check_bot"]("1:a")[0], "ok")
        ns = self.ns([(False, None, None)])
        self.assertEqual(ns["check_bot"]("1:a")[0], "unknown")          # network problem is never a candidate
        self.assertEqual(self.ns([])["check_bot"]("")[0], "unknown")

    def test_split_protects_paid_and_unknown(self):
        ns = self.ns([], plan={"id": "free"})
        free = {"bot_id": 1, "owner_id": 9}
        forever = {"bot_id": 2, "owner_id": 9, "force_paid": 1}
        res = [(free, "revoked", "d"), (forever, "revoked", "d"), ({"bot_id": 3, "owner_id": 9}, "unknown", "d"),
               ({"bot_id": 4, "owner_id": 9}, "ok", "")]
        deletable, review, unknown = ns["_split"](res)
        self.assertEqual([b["bot_id"] for b, _, _ in deletable], [1])
        self.assertEqual([b["bot_id"] for b, _, _ in review], [2])
        self.assertEqual(unknown, 1)
        ns = self.ns([], plan={"id": "paid"})
        deletable, review, _ = ns["_split"]([(free, "webhook", "d")])
        self.assertEqual((len(deletable), len(review)), (0, 1))


if __name__ == "__main__":
    unittest.main()
