import os, sys, tempfile, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class FakeR:
    def __init__(self): self.d = {}
    def get(self, k): return self.d.get(k)
    def set(self, k, v, **kw): self.d[k] = v
    def delete(self, k): self.d.pop(k, None)


class Msg:
    def __init__(self, video=None, animation=None):
        self.id, self.chat, self.from_user = 7, type("C", (), {"id": 5})(), type("U", (), {"id": 5})()
        self.video, self.animation = video, animation


def load(video_path, api):
    g = {"r": FakeR(), "hmshelp": "1", "botUsername": "bot", "SOURCE_GROUP_URL": "g", "SOURCE_CHANNEL_URL": "c",
         "SOURCE_DEV_NAME": "dev", "SOURCE_DEV_URL": "u", "SOURCE_CAPTION": "cap",
         "jk_live_source_video": lambda: video_path, "jk_api": api,
         "jk_kb": lambda rows, style=None: {"inline_keyboard": rows}}
    calls = g["old_calls"] = []
    def old(c, m):
        calls.append(1)
        return Msg(video=type("V", (), {"file_id": "FID1"})())
    g["send_source_menu"] = old
    g["jk_send_start"] = lambda c, m: None
    g["jk_send_ent_kb"] = lambda *a, **k: None
    g["jk_bot_photo"] = lambda c: None
    g["jk_start_caption"] = lambda u: "cap"
    g["jk_start_rows"] = lambda u: []
    g["jk_send"] = lambda *a, **k: {}
    src = open(os.path.join(ROOT, "bot/parts/76_fast_buttons.py"), encoding="utf-8").read()
    exec(compile(src, "76_fast_buttons.py", "exec"), g)
    return g


class FastSource(unittest.TestCase):
    def test_upload_once_then_file_id(self):
        sent = []
        def api(method, payload):
            sent.append((method, payload)); return {"ok": True, "result": {"message_id": 1}}
        f = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False); f.write(b"x" * 10); f.close()
        g = load(f.name, api)
        g["send_source_menu"](None, Msg())          # اول مرة: رفع عادي + حفظ file_id
        self.assertEqual(len(g["old_calls"]), 1); self.assertEqual(sent, [])
        g["send_source_menu"](None, Msg())          # بعدها: طلب واحد بالـfile_id والازرار جاهزة
        self.assertEqual(len(g["old_calls"]), 1)
        self.assertEqual(sent[0][0], "sendVideo"); self.assertEqual(sent[0][1]["video"], "FID1")
        self.assertIn("inline_keyboard", sent[0][1]["reply_markup"])

    def test_failed_fast_send_falls_back_and_drops_cache(self):
        def api(method, payload): return {"ok": False, "description": "bad file_id"}
        f = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False); f.write(b"x" * 10); f.close()
        g = load(f.name, api)
        g["send_source_menu"](None, Msg()); g["send_source_menu"](None, Msg())
        self.assertEqual(len(g["old_calls"]), 2)

    def test_changed_file_reuploads(self):
        def api(method, payload): return {"ok": True, "result": {}}
        f = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False); f.write(b"x" * 10); f.close()
        g = load(f.name, api)
        g["send_source_menu"](None, Msg())
        with open(f.name, "ab") as fh: fh.write(b"yy")
        g["send_source_menu"](None, Msg())
        self.assertEqual(len(g["old_calls"]), 2)

    def test_telegram_file_id_setting_is_used_directly(self):
        sent = []
        def api(method, payload): sent.append(method); return {"ok": True, "result": {}}
        g = load("animation:AAA", api)
        g["send_source_menu"](None, Msg())
        self.assertEqual(sent, ["sendAnimation"]); self.assertEqual(g["old_calls"], [])


class FastStart(unittest.TestCase):
    def test_start_photo_cached(self):
        f = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False); f.write(b"x"); f.close()
        g = load(None, lambda *a: {})
        sent = []
        g["jk_bot_photo"] = lambda c: f.name
        g["jk_send"] = lambda uid, cap, rows=None, style=None, photo=None: (sent.append(photo) or {"photo": [{"file_id": "PH1"}]})
        m = Msg()
        g["jk_send_start"](None, m); g["jk_send_start"](None, m)
        self.assertEqual(sent, [f.name, "PH1"])


if __name__ == "__main__":
    unittest.main()
