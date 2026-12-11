# -*- coding: utf-8 -*-
import os, tempfile, unittest
from types import SimpleNamespace as NS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(**over):
    sent = []
    pic = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False); pic.write(b"x" * 100); pic.close()
    calls = {"photo": 0}

    def menu_photo():
        calls["photo"] += 1
        return over.get("photo", pic.name)

    class Msg:
        def reply_photo(self, photo, caption=None, **k):
            sent.append(photo)
            return NS(photo=NS(file_id="FID1"))
    ns = {"jk_menu_photo": menu_photo, "JK103_NO_INSTALL": True}
    exec(compile(open(os.path.join(ROOT, "bot", "parts", "103_fast_menu.py"), encoding="utf-8").read(), "103", "exec"), ns)
    Msg.reply_photo = ns["jk103_wrap_photo"](Msg.reply_photo, 0)
    return ns, Msg(), sent, calls, pic.name


class T(unittest.TestCase):
    def test_second_send_uses_file_id_no_upload(self):
        ns, m, sent, calls, path = load()
        m.reply_photo(path, caption="a"); m.reply_photo(path, caption="b"); m.reply_photo(path, caption="c")
        self.assertEqual(sent, [path, "FID1", "FID1"])

    def test_changed_file_is_uploaded_again(self):
        ns, m, sent, calls, path = load()
        m.reply_photo(path)
        with open(path, "ab") as f: f.write(b"more")
        m.reply_photo(path)
        self.assertEqual(sent, [path, path])

    def test_file_id_failure_falls_back_to_file(self):
        ns, m, sent, calls, path = load()
        m.reply_photo(path)
        real = type(m).reply_photo
        n = {"i": 0}
        def flaky(self, photo, **k):
            n["i"] += 1
            if photo == "FID1": raise RuntimeError("FILE_REFERENCE_EXPIRED")
            sent.append(photo); return NS(photo=NS(file_id="FID2"))
        type(m).reply_photo = ns["jk103_wrap_photo"](flaky, 0)
        type(m).reply_photo.__wrapped_for_test__ = True
        ns["JK103_FID"][ns["jk103_key"](path)] = "FID1"
        m.reply_photo(path)
        self.assertEqual(sent[-1], path); self.assertEqual(ns["JK103_FID"][ns["jk103_key"](path)], "FID2")

    def test_menu_photo_served_from_cache_after_first_call(self):
        ns, m, sent, calls, path = load()
        self.assertEqual(ns["jk_menu_photo"](), path)
        self.assertEqual(ns["jk_menu_photo"](), path); self.assertEqual(ns["jk_menu_photo"](), path)
        self.assertEqual(calls["photo"], 1)

    def test_file_id_photo_passes_through(self):
        ns, m, sent, calls, path = load(photo="AgACFILEID")
        self.assertEqual(ns["jk_menu_photo"](), "AgACFILEID"); self.assertEqual(ns["jk_menu_photo"](), "AgACFILEID")
        self.assertEqual(calls["photo"], 1)
        m.reply_photo("AgACFILEID"); self.assertEqual(sent, ["AgACFILEID"])


if __name__ == "__main__":
    unittest.main()
