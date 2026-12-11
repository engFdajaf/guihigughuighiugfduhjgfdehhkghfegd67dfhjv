import unittest
from pathlib import Path
from types import SimpleNamespace as NS


class M:
    def __init__(self): self.out = []; self.chat = NS(id=1)
    def reply(self, t, **k): self.out.append(t)


class PlainFun(unittest.TestCase):
    def setUp(self):
        src = Path(__file__).resolve().parents[1] / "bot" / "parts" / "35_plain_fun.py"
        self.games = []
        ns = {
            "JK_ENT": {}, "_enums": NS(ParseMode=NS(MARKDOWN="md")),
            "jk_pick_nr": lambda cid, k, pool: pool[0],
            "JK_TWEET_POOL": ["◂ تويت"], "JK_SARAHA_POOL": ["صراحه؟"], "JK_RELIGIOUS": ["معلومه"],
            "JK_QA": ["سؤال"], "JK_PROVERBS": [("مثل", "معنى")], "JK_JOKES": ["نكته"],
            "JK_RIDDLES": ["شيء له عين ولا يرى؟"], "JK_PUNISH": ["اعمل كذا"], "JK_CHALLENGE": ["تحدي"],
            "JK_WYR_POOL": ["لو خيروك"],
            "_jk_qa_unpack": lambda x: (x, "بحر", []), "_jk_wr": lambda m: True,
            "jk_game_set": lambda cid, a, s, wrong_reply=False: self.games.append((a, s, wrong_reply)),
        }
        exec(compile(src.read_text(encoding="utf-8"), str(src), "exec"), ns)
        self.ns = ns

    def test_riddle_plain_and_game_armed(self):
        m = M(); self.ns["JK_ENT"]["فزوره"](None, m)
        self.assertEqual(m.out, ["شيء له عين ولا يرى؟"])
        self.assertEqual(self.games, [(["بحر"], "بحر", True)])

    def test_no_prefixes(self):
        for k in ("تويت", "صراحه", "معلومات دينيه", "اسئله", "نكته", "عقاب", "تحدي", "لو خيروك", "امثله"):
            m = M(); self.ns["JK_ENT"][k](None, m)
            self.assertNotIn("◂", m.out[0]); self.assertNotIn(":", m.out[0].split("\n")[0])
        m = M(); self.ns["JK_ENT"]["تويت"](None, m)
        self.assertEqual(m.out[0], "تويت")


if __name__ == "__main__":
    unittest.main()
