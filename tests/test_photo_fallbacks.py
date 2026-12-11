import os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class FakeR:
    def __init__(self): self.kv = {}
    def get(self, k): return self.kv.get(k)

def load(photos, botphoto=None, video="", dev_url="https://t.me/progdev", chan_url="https://t.me/T4_4C"):
    r = FakeR()
    if botphoto: r.kv["H:BotPhoto"] = botphoto
    asked = []
    def user_photo(c, ident):
        asked.append(ident); return photos.get(ident)
    ns = {"r": r, "hmshelp": "H", "os": os, "jk_user_photo": user_photo, "jk_owner_id": lambda: 77, "PROGRAMMER_ID": 1,
          "SOURCE_DEV_URL": dev_url, "SOURCE_CHANNEL_URL": chan_url, "SOURCE_GROUP_URL": "", "SOURCE_DEV_NAME": "dev",
          "SOURCE_CAPTION": "cap", "botUsername": "bot", "InlineKeyboardButton": lambda *a, **k: ("btn", a, k),
          "InlineKeyboardMarkup": lambda rows: ("kb", rows), "jk_live_source_video": lambda: video}
    src = open(os.path.join(ROOT, "bot/parts/55_photo_fallbacks.py"), encoding="utf-8").read()
    exec(compile(src, "55", "exec"), ns)
    return ns, asked

C = types.SimpleNamespace(me=types.SimpleNamespace(id=5))

class Photos(unittest.TestCase):
    def test_priority_chain(self):
        ns, _ = load({5: "botprofile", 77: "owner", "progdev": "prog"}, botphoto="set")
        self.assertEqual(ns["jk_bot_photo"](C), "set")                      # photo the owner set wins
        ns, _ = load({5: "botprofile", 77: "owner", "progdev": "prog"})
        self.assertEqual(ns["jk_bot_photo"](C), "botprofile")
        ns, _ = load({77: "owner", "progdev": "prog"})
        self.assertEqual(ns["jk_bot_photo"](C), "owner")                    # no bot photo: the owner's own photo
        ns, _ = load({"progdev": "prog"})
        self.assertEqual(ns["jk_bot_photo"](C), "prog")                     # nobody has a photo: source programmer
        ns, _ = load({1: "progbyid"})
        self.assertEqual(ns["jk_bot_photo"](C), "progbyid")                 # username unknown: by id
        ns, _ = load({})
        self.assertIsNone(ns["jk_bot_photo"](C))

    def test_cache_and_instant_botphoto(self):
        import tempfile
        tmp = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False); tmp.close()
        ns, asked = load({77: tmp.name})
        ns["jk_bot_photo"](C); n = len(asked); ns["jk_bot_photo"](C); self.assertEqual(len(asked), n)
        ns["r"].kv["H:BotPhoto"] = "newset"; self.assertEqual(ns["jk_bot_photo"](C), "newset")

    def test_source_menu_channel_photo_when_no_video(self):
        sent = []
        m = types.SimpleNamespace(id=1, reply_photo=lambda p, **k: sent.append(("photo", p)) or "msg",
                                  reply=lambda t, **k: sent.append(("text", t)) or "msg")
        ns, _ = load({"T4_4C": "channelpic", 77: "owner"})
        ns["_send_source_menu_orig"](C, m); self.assertEqual(sent[-1], ("photo", "channelpic"))
        ns, _ = load({77: "owner"})                                         # channel photo unavailable: bot photo
        ns["_send_source_menu_orig"](C, m); self.assertEqual(sent[-1], ("photo", "owner"))
        ns, _ = load({}); ns["_send_source_menu_orig"](C, m); self.assertEqual(sent[-1], ("text", "cap"))

    def test_source_menu_prefers_video(self):
        sent = []
        m = types.SimpleNamespace(id=1, reply_video=lambda **k: sent.append(("video", k["video"])) or "msg",
                                  reply_photo=lambda *a, **k: sent.append(("photo",)), reply=lambda *a, **k: sent.append(("text",)))
        ns, _ = load({"T4_4C": "channelpic"}, video="video:FILEID")
        ns["_send_source_menu_orig"](C, m); self.assertEqual(sent, [("video", "FILEID")])

    def test_username_parsing(self):
        ns, _ = load({})
        f = ns["_jk55_username"]
        self.assertEqual(f("https://t.me/T4_4C"), "T4_4C"); self.assertEqual(f("https://t.me/+AbCd"), "")
        self.assertEqual(f("@name"), "name"); self.assertEqual(f(""), "")

if __name__ == "__main__":
    unittest.main()
