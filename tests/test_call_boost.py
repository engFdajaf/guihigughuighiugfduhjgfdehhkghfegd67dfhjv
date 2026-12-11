import asyncio, os, threading, time, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class JKNeedAdmin(Exception):
    pass


class Boost(unittest.TestCase):
    def build(self, start_after=None):
        """start_after: ثواني قبل ما played_time يرجع >0 (None = ما يبدأش ابدا)"""
        self.log, self.sent = [], []
        loop = asyncio.new_event_loop()
        threading.Thread(target=loop.run_forever, daemon=True).start()
        t0 = time.time()
        me = self

        class Calls:
            async def played_time(s, cid):
                cur = me.ns["JK_NOW"].get(cid) or {}
                if cur.get("local"):
                    return 3
                return 3 if (start_after is not None and time.time() - t0 >= start_after) else 0

        async def _play_item(cid, item):
            self.log.append(("play", item["stream"]))
            self.ns["JK_NOW"][cid] = item

        async def _ensure(cid, un):
            self.log.append(("join", cid))
            return None

        async def _stop_chat(cid):
            self.ns["JK_NOW"].pop(cid, None)
            self.log.append(("stop", cid))

        async def _next(cid):
            self.log.append(("next", cid))

        ns = {
            "JK_ASSIST": {"calls": Calls()}, "JK_NOW": {}, "JK_Q": {}, "JK_LOOP": loop,
            "jk_run": lambda coro, t=0: asyncio.run_coroutine_threadsafe(coro, loop).result(t or 30),
            "_play_item": _play_item, "_ensure_in_chat": _ensure, "_stop_chat": _stop_chat, "_next": _next,
            "jk_control": lambda cid, a: True, "jk_play_safe": lambda cid, it, un: None,
            "jk_cmd_play": lambda c, m, q, v, tgt=None: self.log.append(("cmd", q)),
            "jk_assist_ready": lambda: True, "jk_is_nsfw": lambda t: False,
            "jk_cleanup_item": lambda it: None, "JKNeedAdmin": JKNeedAdmin,
            "_jk120_played": None, "_jk120_verify_bg": None, "_jk120_start": None,
            "_jk120_play_file": lambda cid, item, un: (item.update(stream="/f.m4a", local=True), self.ns["JK_NOW"].__setitem__(cid, item), self.log.append(("play", "/f.m4a"))),
            "app": type("A", (), {"send_message": staticmethod(lambda cid, t, **k: self.sent.append(cid))})(),
            "_enums": type("E", (), {"ParseMode": type("P", (), {"HTML": "html"})})(),
        }
        self.ns = ns
        exec(compile(open(os.path.join(ROOT, "bot/parts/124_call_boost.py"), encoding="utf-8").read(), "124", "exec"), ns)
        ns["JK120_VERIFY_FOR"] = 1.2
        ns["JK124_VERIFY_FILE"] = 1.2
        return ns

    def item(self):
        return {"stream": "yt", "query": "q", "video": False, "local": False}

    def play(self, ns, it, cid=1):
        ns["JK_NOW"][cid] = it
        ns["_jk120_verify_bg"](cid, it, None)

    def test_slow_stream_is_not_replaced(self):          # الصوت بدأ بعد 0.6ث: ما ننزلش ملف
        ns = self.build(start_after=0.6)
        self.play(ns, self.item())
        self.assertNotIn(("play", "/f.m4a"), self.log)

    def test_silent_stream_falls_back_once(self):
        ns = self.build(start_after=None)
        it = self.item()
        self.play(ns, it)
        self.assertEqual(self.log.count(("play", "/f.m4a")), 1)
        self.assertEqual(self.sent, [])                     # الملف اشتغل: مفيش رسالة فشل

    def test_user_stop_cancels_fallback(self):
        ns = self.build(start_after=None)
        it = self.item()
        ns["JK_NOW"][1] = it
        threading.Timer(0.3, lambda: ns["jk_control"](1, "stop")).start()
        ns["_jk120_verify_bg"](1, it, None)
        self.assertNotIn(("play", "/f.m4a"), self.log)

    def test_join_is_cached_and_prewarmed(self):
        ns = self.build(start_after=0)
        asyncio.run_coroutine_threadsafe(ns["_ensure_in_chat"](5, None), ns["JK_LOOP"]).result(5)
        asyncio.run_coroutine_threadsafe(ns["_ensure_in_chat"](5, None), ns["JK_LOOP"]).result(5)
        self.assertEqual(self.log.count(("join", 5)), 1)

    def test_stale_now_playing_is_cleared(self):
        ns = self.build(start_after=0)
        class NotInCallError(Exception): pass
        async def pt(cid): raise NotInCallError()
        ns["JK_ASSIST"]["calls"].played_time = pt
        ns["JK_NOW"][9] = {"_t124": time.time() - 100}
        self.assertTrue(ns["jk124_sanitize"](9))
        self.assertNotIn(9, ns["JK_NOW"])

    def test_fresh_now_playing_is_kept(self):
        ns = self.build(start_after=0)
        ns["JK_NOW"][9] = {"_t124": time.time()}
        self.assertFalse(ns["jk124_sanitize"](9))
        self.assertIn(9, ns["JK_NOW"])


if __name__ == "__main__":
    unittest.main()
