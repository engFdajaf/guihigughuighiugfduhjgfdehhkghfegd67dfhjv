import json
import os
import tempfile
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace


class StopPropagation(Exception):
    pass


class _FakeFilters:
    def __getattr__(self, name):
        return self

    def __and__(self, other):
        return self

    def __or__(self, other):
        return self

    def __call__(self, *a, **k):
        return self


class _FakeApp:
    def on_message(self, *a, **k):
        return lambda fn: fn

    def on_callback_query(self, *a, **k):
        return lambda fn: fn


class _FakeRedis:
    def __init__(self):
        self.kv = {}

    def get(self, k):
        return self.kv.get(k)

    def set(self, k, v, **kw):
        self.kv[k] = v

    def delete(self, k):
        self.kv.pop(k, None)


class _Sent:
    chat = SimpleNamespace(id=5)
    id = 77


class _Msg:
    def __init__(self, uid, text):
        self.text = text
        self.from_user = SimpleNamespace(id=uid, is_bot=False)
        self.replies, self.audio, self.video = [], [], []
        self.edits, self.deleted = [], False

    def reply(self, text, **kw):
        self.replies.append(text)
        outer = self

        class _Wait:
            def edit_text(self, t, **k):
                outer.edits.append(t)

            def delete(self):
                outer.deleted = True
        return _Wait()

    def reply_audio(self, path, **kw):
        self.audio.append((path, kw))
        return _Sent()

    def reply_video(self, path, **kw):
        self.video.append((path, kw))
        return _Sent()

    def stop_propagation(self):
        raise StopPropagation()


class PrivateDownloadTests(unittest.TestCase):
    def setUp(self):
        src = Path(__file__).resolve().parents[1] / "bot" / "parts" / "40_private_downloads.py"
        self.api_calls = []
        self.downloads = []
        tmp = tempfile.mkdtemp()

        def fake_download(q, fmts, extra=None):
            self.downloads.append((q, extra))
            path = os.path.join(tmp, "f.mp4")
            Path(path).write_bytes(b"x")
            return {"title": "اغنية <test>", "duration": 155, "webpage_url": "https://youtu.be/abc",
                    "uploader": "singer"}, path

        self.ns = {
            "app": _FakeApp(), "filters": _FakeFilters(), "r": _FakeRedis(), "hmshelp": "7",
            "Thread": threading.Thread, "_json": json,
            "_enums": SimpleNamespace(ParseMode=SimpleNamespace(HTML="html")),
            "InlineKeyboardMarkup": lambda rows: rows,
            "InlineKeyboardButton": lambda text, callback_data=None: (text, callback_data),
            "jk_k": lambda: "«", "jk_bot_username": lambda c=None: "MyBot",
            "jk_is_nsfw": lambda t: "sex" in str(t or "").lower(), "JK_NSFW_MSG": "NSFW",
            "jk_clean_err": str, "jk_ydl_download": fake_download,
            "jk_api": lambda method, data=None, **kw: self.api_calls.append((method, data)) or {"ok": True},
            "jk_kb": lambda rows, style=None: {"rows": rows},
        }
        exec(compile(src.read_text(encoding="utf-8"), str(src), "exec"), self.ns)
        self.ns["JKDL_THREADED"] = False

    def _send(self, uid, text):
        m = _Msg(uid, text)
        try:
            self.ns["jkdl_private"](object(), m)
            stopped = False
        except StopPropagation:
            stopped = True
        return m, stopped

    def test_parse_and_format(self):
        p, d, cap = self.ns["jkdl_parse"], self.ns["jkdl_dur"], self.ns["jkdl_caption"]
        self.assertEqual(p("/song"), ("song", ""))
        self.assertEqual(p("/video@MyBot https://youtu.be/x"), ("video", "https://youtu.be/x"))
        self.assertEqual(p("/start"), (None, ""))
        self.assertEqual(d(155), "02:35")
        self.assertEqual(d(3725), "1:02:05")
        text = cap(None, {"title": "a<b", "duration": 155})
        self.assertIn("- music by : @MyBot", text)
        self.assertIn("- info : a&lt;b", text)
        self.assertIn("- duration : 02:35", text)
        self.assertTrue(text.startswith("<blockquote>"))

    def test_song_flow_ask_then_download(self):
        m, stopped = self._send(1, "/song")
        self.assertTrue(stopped)
        self.assertIn("اسم الاغنية", m.replies[0])
        self.assertEqual(self.ns["r"].get("1:dlask:7"), "song")
        m, stopped = self._send(1, "عمرو دياب")
        self.assertTrue(stopped)
        self.assertEqual(self.downloads[0][0], "عمرو دياب")
        self.assertEqual(len(m.audio), 1)
        self.assertIn("- duration : 02:35", m.audio[0][1]["caption"])
        self.assertIsNone(self.ns["r"].get("1:dlask:7"))

    def test_video_has_convert_button_and_callback_downloads_audio(self):
        self._send(1, "/video")
        m, _ = self._send(1, "https://youtu.be/abc")
        self.assertEqual(len(m.video), 1)
        self.assertEqual(m.video[0][1]["reply_markup"], [[("تحويل إلى صوت", "jkdl:a")]])
        self.assertEqual(self.ns["JKDL_SRC"][(5, 77)], "https://youtu.be/abc")
        self.assertEqual(self.api_calls[-1][0], "editMessageReplyMarkup")

        answers = []
        bot_msg = _Msg(0, "")
        bot_msg.chat, bot_msg.id = SimpleNamespace(id=5), 77
        cq = SimpleNamespace(message=bot_msg, answer=lambda *a, **k: answers.append(a),
                             stop_propagation=lambda: (_ for _ in ()).throw(StopPropagation()))
        with self.assertRaises(StopPropagation):
            self.ns["jkdl_to_audio_cb"](object(), cq)
        self.assertEqual(len(bot_msg.audio), 1)
        self.assertEqual(self.downloads[-1][0], "https://youtu.be/abc")

    def test_cancel_and_other_commands(self):
        self._send(2, "/song")
        m, stopped = self._send(2, "الغاء")
        self.assertTrue(stopped)
        self.assertEqual(m.replies, ["تم الالغاء ✅"])
        self.assertEqual(self.downloads, [])
        self._send(2, "/video")
        m, stopped = self._send(2, "/cancel")
        self.assertTrue(stopped)
        self.assertIsNone(self.ns["r"].get("2:dlask:7"))
        # /start وسط الطلب: يلغيه ويكمل لباقي البوت
        self._send(2, "/song")
        m, stopped = self._send(2, "/start")
        self.assertFalse(stopped)
        self.assertIsNone(self.ns["r"].get("2:dlask:7"))
        # بدون طلب: النص العادي و/cancel ما يتلمسوش
        for t in ("اهلا", "/cancel"):
            m, stopped = self._send(3, t)
            self.assertFalse(stopped)

    def test_direct_query_nsfw_and_dev_state(self):
        m, stopped = self._send(4, "/song اغنية حلوة")
        self.assertTrue(stopped)
        self.assertEqual(self.downloads[-1][0], "اغنية حلوة")
        n = len(self.downloads)
        m, stopped = self._send(4, "/video sex video")
        self.assertTrue(stopped)
        self.assertEqual(len(self.downloads), n)
        self.assertIn("NSFW", m.replies[0])
        # مطور في نص ادخال داخل اللوحة: الطلب المعلق ما ياخدش رسالته
        self.ns["_dv_state_key"] = lambda uid: f"{uid}:dvstate:7"
        self._send(5, "/song")
        self.ns["r"].set("5:dvstate:7", "x")
        m, stopped = self._send(5, "نص ادخال")
        self.assertFalse(stopped)

    def test_command_menu_registration(self):
        self.assertTrue(self.ns["jkdl_register_commands"]())
        method, data = self.api_calls[-1]
        self.assertEqual(method, "setMyCommands")
        cmds = json.loads(data["commands"])
        self.assertEqual([c["command"] for c in cmds], ["start", "song", "video"])
        self.assertEqual(json.loads(data["scope"]), {"type": "all_private_chats"})


if __name__ == "__main__":
    unittest.main()
