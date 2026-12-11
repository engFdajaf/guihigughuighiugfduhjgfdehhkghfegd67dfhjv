import random
import unittest
from pathlib import Path
from types import SimpleNamespace


class StopPropagation(Exception):
    pass


class _F:
    def __getattr__(self, n):
        return self

    def __and__(self, o):
        return self

    def __or__(self, o):
        return self


class _App:
    def on_message(self, *a, **k):
        return lambda fn: fn


class _R:
    def __init__(self):
        self.kv = {}

    def get(self, k):
        return self.kv.get(k)


class _Post:
    def __init__(self, text, reply_to=None):
        self.text = text
        self.edit_date = None
        self.chat = SimpleNamespace(id=-1001)
        self.id = 9
        self.reply_to_message = reply_to
        self.replies = []

    def reply(self, text, **kw):
        self.replies.append((text, kw))

    def stop_propagation(self):
        raise StopPropagation()


class ChannelRepliesTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1] / "bot" / "parts"
        self.hearts = []

        class _T:
            def __init__(s, target=None, args=(), daemon=None):
                s.target, s.args = target, args

            def start(s):
                s.target(*s.args)

        self.ns = {
            "app": _App(), "filters": _F(), "r": _R(), "hmshelp": "7", "random": random, "Thread": _T,
            "get_bot_name": lambda: "اسبوت", "jk_add_url": lambda: "https://t.me/x?startgroup=1",
            "_enums": SimpleNamespace(ParseMode=SimpleNamespace(HTML="html")),
            "_jk_heart_react": lambda c, m: self.hearts.append(m.id),
            "JK_NAME_REPLIES": ["حبيبي اسمي {الاسم}"],
        }
        # الاجزاء الحقيقية: رد الاسم + رد «شغل» الفاضية
        for name in ("21_source_programmer.py",):
            src = (root / name).read_text(encoding="utf-8")
            start = src.index("def jk_is_name_call")
            end = src.index("JK_QURAN_REPLIES")
            exec(compile(src[start:end], name, "exec"), self.ns)
        src37 = (root / "37_play_ask.py").read_text(encoding="utf-8")
        exec(compile(src37[src37.index("JK37_WORDS"):src37.index("def jk37_should_ask")], "37", "exec"), self.ns)
        src = (root / "41_channel_replies.py").read_text(encoding="utf-8")
        exec(compile(src, "41", "exec"), self.ns)

    def _run(self, text, reply_to=None):
        post = _Post(text, reply_to)
        try:
            self.ns["jkch_channel_replies"](object(), post)
            stopped = False
        except StopPropagation:
            stopped = True
        return post, stopped

    def test_bare_play_asks_for_song(self):
        for text in ("شغل", "تشغيل", "فيديو"):
            post, stopped = self._run(text)
            self.assertTrue(stopped, text)
            self.assertEqual(post.replies[0][0], "الرجاء كتابة اسم الاغنيه لتشغيلها")
        post, stopped = self._run("بحث")
        self.assertTrue(stopped)

    def test_real_commands_and_normal_posts_pass_through(self):
        for text in ("شغل عمرو دياب", "اهلا بكم في القناة", "بوت جديد"):
            post, stopped = self._run(text)
            self.assertFalse(stopped, text)
            self.assertEqual(post.replies, [])
        media = SimpleNamespace(audio=object())
        post, stopped = self._run("شغل", reply_to=media)
        self.assertFalse(stopped)

    def test_music_off_and_edits_are_ignored(self):
        self.ns["r"].kv["-1001:musicOff:7"] = "1"
        post, stopped = self._run("بوت")
        self.assertFalse(stopped)
        self.assertEqual(post.replies, [])
        self.ns["r"].kv.clear()
        post = _Post("بوت")
        post.edit_date = 123
        self.ns["jkch_channel_replies"](object(), post)
        self.assertEqual(post.replies, [])


if __name__ == "__main__":
    unittest.main()
