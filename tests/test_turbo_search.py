# -*- coding: utf-8 -*-
import os, threading, time, unittest

_sleep = time.sleep   # نسخة اصلية: بعض الاختبارات التانية بتعدّل time.sleep
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(**over):
    calls = {"prev_resolve": [], "prev_dl": []}

    def prev_resolve(q, video=False):
        calls["prev_resolve"].append(q)
        raise RuntimeError("prev down")

    def prev_dl(q, fmts, extra=None):
        calls["prev_dl"].append(q)
        raise RuntimeError("prev dl down")

    def item(info, q, video, stream, audio, hdrs, is_video):
        return {"title": info.get("title"), "stream": stream, "audio": audio, "headers": hdrs, "query": q,
                "url": info.get("webpage_url") or q, "video": False, "uploader": "", "thumb": None, "views": None,
                "dur": ""}

    ns = {"jk_resolve": prev_resolve, "jk_ydl_download": prev_dl, "jk_cmd_search": lambda m, q: None,
          "JK_PIPED": ["http://p0", "http://p1"], "JK_INVIDIOUS": ["http://i0"], "JK_TMP": "/tmp/jk116_test",
          "_jk_yt_id": lambda s: (__import__("re").search(r"(?:v=|youtu\.be/)([A-Za-z0-9_-]{11})", s or "") or [None, None])[1],
          "_jk_is_url": lambda s: str(s).startswith("http"), "_jk_is_yt": lambda s: "youtube.com" in s or "youtu.be" in s,
          "_jk_is_meta": lambda s: "spotify" in s, "_jk_meta_query": lambda s: "meta name", "_jk_oembed_title": lambda s: "oembed title",
          "jk_ydl_base": lambda: {}, "jk_with_client": lambda o, c: o, "_jk_pick": lambda i, v: (None, None, None, False),
          "_jk_item": item, "_jk_fmt_piped": lambda d, q, v: None, "_jk_http_get": lambda *a, **k: None, "_jk_UA": "x",
          "_jk_ytdlp_generic": lambda t, q, v: {"title": "sc", "stream": "sc://" + t, "query": q},
          "jk_clean_err": lambda e: str(e), "jk_fmt_dur": lambda d: str(d), "_calls": calls}
    ns.update(over)
    exec(compile(open(os.path.join(ROOT, "bot", "parts", "116_turbo_search.py"), encoding="utf-8").read(), "116", "exec"), ns)
    return ns


class Norm(unittest.TestCase):
    def test_arabic_normalisation(self):
        ns = load()
        self.assertEqual(ns["jk116_norm"]("حَمُّو  الطِّيخَا!"), ns["jk116_norm"]("حمو الطيخا"))
        self.assertEqual(ns["jk116_norm"]("أحمد"), ns["jk116_norm"]("احمد"))

    def test_rank_prefers_exact_and_drops_remix(self):
        ns = load()
        c = [{"id": "a", "title": "Hamo El Tikha Remix 8D", "duration": 200, "view_count": 9e9},
             {"id": "b", "title": "حمو الطيخا - مهرجان المحارب", "duration": 380, "view_count": 1e6},
             {"id": "c", "title": "something else", "duration": 200, "view_count": 1e7},
             {"id": "d", "title": "حمو الطيخا", "duration": 20, "view_count": 5}]
        top = ns["jk116_rank"]("حمو الطيخا", c, 2)
        self.assertEqual(top[0]["id"], "b")
        self.assertNotIn("a", [x["id"] for x in top][:1])


class Race(unittest.TestCase):
    def test_fastest_wins_and_failures_skipped(self):
        ns = load()
        def slow(): _sleep(1.0); return "slow"
        def fail(): raise RuntimeError("x")
        def fast(): _sleep(0.05); return "fast"
        t = time.time()
        r, name = ns["jk116_race"]([[("slow", slow), ("fail", fail), ("fast", fast)]])
        self.assertEqual((r, name), ("fast", "fast"))
        self.assertLess(time.time() - t, 0.6)

    def test_hedge_starts_backup_when_primary_hangs(self):
        ns = load(JK_HEDGE="0.2")
        ns["JK116_HEDGE"] = 0.2
        def hang(): _sleep(3); return "late"
        def backup(): return "backup"
        t = time.time()
        r, name = ns["jk116_race"]([[("p", hang)], [("b", backup)]])
        self.assertEqual(name, "b")
        self.assertLess(time.time() - t, 1.0)

    def test_backup_starts_immediately_when_primary_fails(self):
        ns = load()
        ns["JK116_HEDGE"] = 5.0
        def fail(): raise RuntimeError()
        t = time.time()
        r, name = ns["jk116_race"]([[("p", fail)], [("b", lambda: "ok")]])
        self.assertEqual(name, "b")
        self.assertLess(time.time() - t, 1.0)

    def test_all_fail_returns_none(self):
        ns = load()
        r, name = ns["jk116_race"]([[("p", lambda: None)], [("b", lambda: [])]])
        self.assertEqual((r, name), (None, None))

    def test_circuit_breaker_skips_dead_provider(self):
        ns = load()
        for _ in range(3):
            ns["_h_fail"]("dead")
        ran = []
        def dead(): ran.append(1); return "dead"
        r, name = ns["jk116_race"]([[("dead", dead), ("alive", lambda: "alive")]])
        self.assertEqual(name, "alive")
        self.assertEqual(ran, [])
        # لو الكل واقع نجرب بردو
        r, name = ns["jk116_race"]([[("dead", dead)]])
        self.assertEqual(name, "dead")


class Resolve(unittest.TestCase):
    def _ns(self, stream_ok=True, **over):
        ns = load(**over)
        cands = [{"id": "VID_AAAAAAA", "yt": "VID_AAAAAAA", "url": "https://www.youtube.com/watch?v=VID_AAAAAAA",
                  "title": "حمو الطيخا مهرجان", "duration": 300, "view_count": 1000, "src": "yt"}]
        ns["jk116_candidates"] = lambda q, *a: list(cands)
        n = {"streams": 0}
        def stream_for(vid, q, video):
            n["streams"] += 1
            return {"title": "حمو الطيخا", "stream": "http://s/" + vid, "query": q} if stream_ok else None
        ns["jk116_stream_for"] = stream_for
        ns["_n"] = n
        return ns

    def test_resolves_caches_and_dedups(self):
        ns = self._ns()
        a = ns["jk_resolve"]("حمو الطيخا", False)
        b = ns["jk_resolve"]("حمو  الطيخَا", False)      # نفس الاسم بعد التطبيع -> كاش
        self.assertEqual(a["stream"], "http://s/VID_AAAAAAA")
        self.assertEqual(ns["_n"]["streams"], 1)
        b["stream"] = "mutated"
        self.assertEqual(ns["jk_resolve"]("حمو الطيخا", False)["stream"], "http://s/VID_AAAAAAA")   # نسخة مش المرجع
        self.assertEqual(ns["_n"]["streams"], 1)

    def test_concurrent_same_query_single_search(self):
        ns = self._ns()
        orig = ns["jk116_stream_for"]
        def slow(vid, q, video):
            _sleep(0.3); return orig(vid, q, video)
        ns["jk116_stream_for"] = slow
        out = []
        ts = [threading.Thread(target=lambda: out.append(ns["jk_resolve"]("اغنية", False))) for _ in range(6)]
        [t.start() for t in ts]; [t.join() for t in ts]
        self.assertEqual(len(out), 6)
        self.assertEqual(ns["_n"]["streams"], 1)

    def test_falls_back_to_other_platform_when_youtube_fails(self):
        ns = self._ns(stream_ok=False)
        ns["jk116_candidates"] = lambda q, *a: [
            {"id": "VID_AAAAAAA", "yt": "VID_AAAAAAA", "url": "u", "title": "اغنية كذا", "duration": 200, "src": "yt"},
            {"id": "https://soundcloud.com/x", "yt": None, "url": "https://soundcloud.com/x", "title": "اغنية كذا", "duration": 200, "src": "sc"}]
        it = ns["jk_resolve"]("اغنية كذا", False)
        self.assertTrue(it["stream"].startswith("sc://"))

    def test_youtube_link_uses_race_by_id(self):
        ns = self._ns()
        it = ns["jk_resolve"]("https://www.youtube.com/watch?v=abcdefghijk", False)
        self.assertEqual(it["stream"], "http://s/abcdefghijk")

    def test_spotify_link_becomes_name_search(self):
        ns = self._ns()
        seen = []
        ns["jk116_candidates"] = lambda q, *a: (seen.append(q), [{"id": "VID_AAAAAAA", "yt": "VID_AAAAAAA", "url": "u", "title": "meta name", "duration": 200}])[1]
        ns["jk_resolve"]("https://open.spotify.com/track/1", False)
        self.assertEqual(seen, ["meta name"])

    def test_everything_fails_raises_arabic_error(self):
        ns = self._ns(stream_ok=False)
        ns["jk116_candidates"] = lambda q, *a: []
        with self.assertRaises(RuntimeError) as cm:
            ns["jk_resolve"]("xyz", False)
        self.assertIn("مقدرتش", str(cm.exception))
        # failure not cached: next call retries
        with self.assertRaises(RuntimeError):
            ns["jk_resolve"]("xyz", False)

    def test_kill_switch_uses_old_chain(self):
        os.environ["JK_TURBO"] = "0"
        try:
            ns = load()
            with self.assertRaises(RuntimeError):
                ns["jk_resolve"]("x", False)
            self.assertEqual(ns["_calls"]["prev_resolve"], ["x"])
        finally:
            os.environ.pop("JK_TURBO")


class Download(unittest.TestCase):
    def test_classic_wins_when_fast(self):
        p = "/tmp/jk116_dl_ok.mp3"
        open(p, "w").write("x")
        ns = load(jk_ydl_download=lambda q, f, e=None: ({"title": "t"}, p))
        ns["jk116_download_alt"] = lambda *a: (_sleep(2), ({"title": "alt"}, "/nonexistent"))[1]
        info, path = ns["jk_ydl_download"]("q", ["bestaudio/best"], {})
        self.assertEqual((info["title"], path), ("t", p))

    def test_alt_wins_when_classic_hangs(self):
        alt_path = "/tmp/jk116_dl_alt.mp3"
        open(alt_path, "w").write("x")
        def hang(q, f, e=None): _sleep(3); raise RuntimeError("late")
        ns = load(jk_ydl_download=hang)
        ns["JK116_HEDGE"] = 0.1
        ns["jk116_download_alt"] = lambda q, f, e, cancel: ({"title": "alt"}, alt_path)
        t = time.time()
        info, path = ns["jk_ydl_download"]("q", ["bestaudio/best"], {})
        self.assertEqual(info["title"], "alt")
        self.assertLess(time.time() - t, 2.5)

    def test_alt_runs_immediately_when_classic_fails(self):
        alt_path = "/tmp/jk116_dl_alt2.mp3"
        open(alt_path, "w").write("x")
        ns = load()
        ns["JK116_HEDGE"] = 30
        ns["jk116_download_alt"] = lambda q, f, e, cancel: ({"title": "alt"}, alt_path)
        t = time.time()
        info, _ = ns["jk_ydl_download"]("q", ["bestaudio/best"], {})
        self.assertEqual(info["title"], "alt")
        self.assertLess(time.time() - t, 2.0)

    def test_both_fail_raises(self):
        ns = load()
        def boom(*a): raise RuntimeError("alt down")
        ns["jk116_download_alt"] = boom
        with self.assertRaises(RuntimeError):
            ns["jk_ydl_download"]("q", ["bestaudio/best"], {})


class Search(unittest.TestCase):
    def test_search_entries_shape(self):
        ns = load()
        ns["jk116_candidates"] = lambda q, *a: [{"id": "a", "title": "حمو الطيخا", "url": "https://x/a", "duration": 200,
                                             "view_count": 5, "channel": "ch", "src": "yt"}]
        e = ns["jk116_search_entries"]("حمو الطيخا", 5)
        self.assertEqual(e[0]["title"], "حمو الطيخا")
        self.assertEqual(e[0]["channel"], "ch")


class Movies(unittest.TestCase):
    def test_movie_mode_detection(self):
        ns = load()
        self.assertTrue(ns["jk116_is_movie"]("فيلم الفيل الازرق", True))
        self.assertTrue(ns["jk116_is_movie"]("Inception full movie", True))
        self.assertFalse(ns["jk116_is_movie"]("فيلم الفيل الازرق", False))
        self.assertFalse(ns["jk116_is_movie"]("حمو الطيخا", True))

    def test_movie_rank_prefers_long_over_trailer_and_clip(self):
        ns = load()
        c = [{"id": "t", "title": "فيلم الفيل الازرق - تريلر", "duration": 120, "view_count": 9e8},
             {"id": "c", "title": "فيلم الفيل الازرق مشهد", "duration": 300, "view_count": 9e6},
             {"id": "f", "title": "فيلم الفيل الازرق كامل HD", "duration": 7000, "view_count": 1e5}]
        self.assertEqual(ns["jk116_rank"]("فيلم الفيل الازرق", c, 1, movie=True)[0]["id"], "f")

    def test_video_candidates_include_movie_platforms_not_audio_only(self):
        ns = load()
        names = []
        def fake_race(groups, ok=bool, timeout=None):
            names.extend(n for g in groups for n, _ in g)
            return [{"id": "x"}], "n"
        ns["jk116_race"] = fake_race
        ns["jk116_candidates"]("فيلم كذا", True, True)
        self.assertIn("s:dm", names); self.assertIn("s:ia", names); self.assertIn("s:yt-movie", names)
        self.assertNotIn("s:sc", names)
        names.clear()
        ns["jk116_candidates"]("اغنية", False, False)
        self.assertIn("s:sc", names); self.assertNotIn("s:dm", names)

    def test_dailymotion_and_archive_parsing(self):
        class R:
            def __init__(s, d): s.d = d
            def json(s): return s.d
        def http(url, **k):
            if "dailymotion" in url:
                return R({"list": [{"id": "x1", "title": "فيلم كامل", "duration": 6000, "views_total": 5, "owner.screenname": "o"}]})
            return R({"response": {"docs": [{"identifier": "abc", "title": "Old Movie", "downloads": 7}]}})
        ns = load(_jk_http_get=http)
        dm = ns["_s_dm"]("فيلم")[0]
        self.assertEqual((dm["url"], dm["src"], dm["duration"]), ("https://www.dailymotion.com/video/x1", "dm", 6000))
        ia = ns["_s_archive"]("old")[0]
        self.assertEqual(ia["url"], "https://archive.org/details/abc")

    def test_movie_falls_to_dailymotion_when_youtube_fails(self):
        ns = load()
        ns["jk116_stream_for"] = lambda v, q, vd: None
        ns["jk116_candidates"] = lambda q, *a: [
            {"id": "v", "yt": "VID_AAAAAAA", "url": "u", "title": "فيلم كذا كامل", "duration": 7000, "src": "yt"},
            {"id": "dm:1", "yt": None, "url": "https://www.dailymotion.com/video/1", "title": "فيلم كذا كامل", "duration": 7000, "src": "dm"}]
        it = ns["jk_resolve"]("فيلم كذا", True)
        self.assertIn("dailymotion.com/video/1", it["stream"])


if __name__ == "__main__":
    unittest.main()
