import os, types, tempfile, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load():
    ns = {}
    src = open(os.path.join(ROOT, "bot/parts/59_instant_photo.py"), encoding="utf-8").read()
    exec(compile(src, "59", "exec"), ns)
    ns["JK59_TTL"] = 0     # الاختبار بيتأكد من منطق المقارنة نفسه، فبنقفل كاش الفحص
    return ns

class Client:
    def __init__(self): self.photo = None; self.downloads = 0; self.fail = False; self.dir = tempfile.mkdtemp()
    def get_chat(self, uid):
        if self.fail: raise RuntimeError("down")
        return types.SimpleNamespace(photo=self.photo)
    def download_media(self, fid, file_name=None):
        self.downloads += 1
        p = os.path.join(self.dir, file_name); open(p, "w").write(fid); return p

def ph(u): return types.SimpleNamespace(big_file_id="id_" + u, big_file_unique_id=u)

class Instant(unittest.TestCase):
    def test_same_photo_reused_changed_photo_instant(self):
        ns, c = load(), Client(); c.photo = ph("a")
        p1 = ns["jk_user_photo"](c, 5); p2 = ns["jk_user_photo"](c, 5)
        self.assertEqual(p1, p2); self.assertEqual(c.downloads, 1)
        c.photo = ph("b"); p3 = ns["jk_user_photo"](c, 5)
        self.assertNotEqual(p3, p1); self.assertEqual(c.downloads, 2); self.assertFalse(os.path.exists(p1))

    def test_removed_photo_returns_none_so_chain_continues(self):
        ns, c = load(), Client(); c.photo = ph("a"); ns["jk_user_photo"](c, 5)
        c.photo = None; self.assertIsNone(ns["jk_user_photo"](c, 5))

    def test_telegram_down_uses_last_copy(self):
        ns, c = load(), Client(); c.photo = ph("a"); p = ns["jk_user_photo"](c, 5)
        c.fail = True; self.assertEqual(ns["jk_user_photo"](c, 5), p)
        self.assertIsNone(ns["jk_user_photo"](c, 9))

if __name__ == "__main__":
    unittest.main()
