import asyncio, os, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class JKNeedAdmin(Exception):
    pass


class FastPlay(unittest.TestCase):
    def build(self, played=None, play_exc=None, ready=True, bg=False):
        self.log = []
        loop = asyncio.new_event_loop()
        self.loop = loop

        class Calls:
            async def played_time(s, cid):
                return played

        async def _play_item(cid, item):
            self.log.append(("play", item.get("stream")))
            if play_exc and not item.get("local"):
                raise play_exc

        async def _ensure_in_chat(cid, un):
            return None

        ns = {
            "JK_ASSIST": {"calls": Calls() if played is not None else None},
            "jk_run": lambda coro, t=0: loop.run_until_complete(coro),
            "_play_item": _play_item, "_ensure_in_chat": _ensure_in_chat, "JKNeedAdmin": JKNeedAdmin,
            "jk_resolve": lambda q, v=False: {"stream": "url:" + q},
            "jk_ydl_download": lambda q, f, e=None: ({}, "/tmp/file.m4a"),
            "jk_download_local": lambda q: "/tmp/file.mp4",
            "jk_assist_status": lambda: "شغال ✅", "jk_assist_ready": lambda: ready,
            "r": type("R", (), {"get": staticmethod(lambda k: "sess")})(), "hmshelp": "x",
            "jk114_heal": lambda force=False: None,
            "jk114_wait_ready": lambda t=0: False,
            "jk_clean_err": lambda e: "يوتيوب حاجب الطلب" if "yt" in str(e) else "",
            "jk_support_text": lambda extra="": "حدث خطأ اثناء انضمام الحساب المساعد\nتواصل مع الدعم" + (extra and "\n" + extra),
        }
        src = open(os.path.join(ROOT, "bot/parts/120_fast_play.py"), encoding="utf-8").read()
        exec(compile(src, "120", "exec"), ns)
        ns["JK120_VERIFY_FOR"] = 0.6
        ns["JK120_BG_VERIFY"] = bg
        return ns

    def item(self):
        return {"stream": "yt-url", "query": "song", "video": False, "local": False}

    def test_good_stream_plays_once(self):
        ns = self.build(played=3)
        ns["jk_play_safe"](1, self.item(), None)
        self.assertEqual(self.log, [("play", "yt-url")])

    def test_silent_stream_falls_back_to_file(self):
        ns = self.build(played=0)
        it = self.item()
        ns["jk_play_safe"](1, it, None)
        self.assertEqual(self.log, [("play", "yt-url"), ("play", "/tmp/file.m4a")])
        self.assertTrue(it["local"])

    def test_play_error_falls_back_to_file(self):
        ns = self.build(played=3, play_exc=RuntimeError("boom"))
        ns["jk_play_safe"](1, self.item(), None)
        self.assertEqual(self.log[-1], ("play", "/tmp/file.m4a"))

    def test_no_call_error_is_not_masked(self):
        class NoActiveGroupCall(Exception):
            pass
        ns = self.build(played=3, play_exc=NoActiveGroupCall())
        with self.assertRaises(NoActiveGroupCall):
            ns["jk_play_safe"](1, self.item(), None)
        self.assertEqual(len(self.log), 1)

    def test_resolve_cache(self):
        n = {"c": 0}
        ns = self.build(played=3)
        orig = ns["_jk120_orig_resolve"]
        def counting(q, v=False):
            n["c"] += 1
            return orig(q, v)
        ns["_jk120_orig_resolve"] = counting
        ns["jk_resolve"]("a"); ns["jk_resolve"]("A")
        self.assertEqual(n["c"], 1)

    def test_background_verify_replies_fast_then_falls_back(self):
        import time
        ns = self.build(played=0, bg=True)
        it = self.item()
        t0 = time.time()
        ns["jk_play_safe"](1, it, None)
        self.assertLess(time.time() - t0, 0.3)          # الرد مش بيستنى فحص الصوت
        import threading
        ev = threading.Event()
        for _ in range(60):
            if len(self.log) >= 2:
                break
            ev.wait(0.1)
        self.assertEqual(self.log, [("play", "yt-url"), ("play", "/tmp/file.m4a")])

    def test_status_never_shows_laughable_messages(self):
        ns = self.build(played=3, ready=False)
        out = ns["jk_assist_status"]()
        for bad in ("مربوط لكن", "جاري تشغيل", "⏳", "استخدم: ربط", "غير مربوط"):
            self.assertNotIn(bad, out)
        ns2 = self.build(played=3, ready=True)
        self.assertEqual(ns2["jk_assist_status"](), "شغال ✅")

    def test_play_errors_do_not_show_join_support_message(self):
        ns = self.build(played=3)
        out = ns["jk_support_text"](ns["jk_clean_err"](Exception("yt blocked")))
        self.assertEqual(out, "يوتيوب حاجب الطلب")
        self.assertNotIn("انضمام", ns["jk_support_text"](ns["jk_clean_err"](Exception("?"))))
        self.assertIn("انضمام", ns["jk_support_text"]())        # فشل الانضمام الحقيقي لسه بنفس الرسالة

    def test_join_and_play_timeouts_capped(self):
        seen = []
        ns = self.build(played=3)
        ns["_jk120_orig_run"] = lambda coro, t=120: (seen.append(t), coro.close())
        async def _ensure_in_chat(): pass
        async def _play_item(): pass
        ns["jk_run"](_ensure_in_chat(), 60)
        ns["jk_run"](_play_item(), 90)
        self.assertEqual(seen, [ns["JK120_JOIN_TO"], ns["JK120_PLAY_TO"]])


if __name__ == "__main__":
    unittest.main()
