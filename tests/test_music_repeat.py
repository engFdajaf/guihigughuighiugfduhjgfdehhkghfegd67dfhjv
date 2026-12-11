import asyncio, os, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class ReplyText(unittest.TestCase):
    def test_reply_is_plain_like_cobra(self):
        src = open(os.path.join(ROOT, "bot/parts/119_music_repeat.py"), encoding="utf-8").read()
        self.assertIn('JK119_TXT = {True: "تم تفعيل التكرار", False: "تم ايقاف التكرار"}', src)
        self.assertIn('f"{JK119_TXT[on]} بواسطة {who}"', src)     # no <b>, no emoji
        self.assertIn("group=-49", src)


class Repeat(unittest.TestCase):
    def setUp(self):
        self.played, self.nexted, self.stopped = [], [], []
        async def _next(cid):
            self.nexted.append(cid)
            return "next"
        async def _stop_chat(cid):
            self.stopped.append(cid)
        async def _play_item(cid, item):
            self.played.append((cid, item["id"]))
        self.ns = {"_aio": asyncio, "JK_NOW": {1: {"id": "a", "local": True}}, "JK_ACT_TXT": {"replay": "x"},
                   "jk_control": lambda cid, act: act, "_next": _next, "_stop_chat": _stop_chat,
                   "_play_item": _play_item, "jk_resolve": None,
                   "app": type("A", (), {"on_callback_query": staticmethod(lambda *a, **k: (lambda f: f))})(),
                   "filters": type("F", (), {"regex": staticmethod(lambda *a, **k: None)})()}
        src = open(os.path.join(ROOT, "bot/parts/119_music_repeat.py"), encoding="utf-8").read()
        exec(compile(src, "119", "exec"), self.ns)

    def run_(self, coro):
        return asyncio.new_event_loop().run_until_complete(coro)

    def test_toggle_and_texts(self):
        ctl, txt = self.ns["jk_control"], self.ns["JK_ACT_TXT"]
        ctl(1, "replay"); self.assertIn(1, self.ns["JK119_REPEAT"]); self.assertIn("تفعيل التكرار", txt["replay"])
        ctl(1, "replay"); self.assertNotIn(1, self.ns["JK119_REPEAT"]); self.assertIn("ايقاف التكرار", txt["replay"])

    def test_track_end_repeats_same_track(self):
        self.ns["jk_control"](1, "replay")
        self.run_(self.ns["_next"](1))
        self.assertEqual(self.played, [(1, "a")]); self.assertEqual(self.nexted, [])

    def test_without_loop_goes_next_and_skip_cancels_loop(self):
        self.run_(self.ns["_next"](1)); self.assertEqual(self.nexted, [1])
        self.ns["jk_control"](1, "replay"); self.ns["jk_control"](1, "skip")
        self.assertNotIn(1, self.ns["JK119_REPEAT"])


if __name__ == "__main__":
    unittest.main()
