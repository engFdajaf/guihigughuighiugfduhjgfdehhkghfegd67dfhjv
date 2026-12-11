import os, sqlite3, sys, tempfile, types, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from factory import sessionguard as sg


class Guard(unittest.TestCase):
    def mk(self):
        d = tempfile.mkdtemp(); p = os.path.join(d, "factory_session.session")
        c = sqlite3.connect(p); c.execute("CREATE TABLE version(number INTEGER)"); c.execute("INSERT INTO version VALUES(1)"); c.commit()
        return d, p, c

    def test_free_and_missing(self):
        d, p, c = self.mk(); c.close()
        self.assertFalse(sg.is_locked(p)); self.assertFalse(sg.is_locked(p + "x"))

    def test_locked_by_other_connection(self):
        d, p, c = self.mk()
        c.execute("BEGIN IMMEDIATE")                       # نسخة تانية ماسكة الملف
        self.assertTrue(sg.is_locked(p))
        t = [0]
        self.assertFalse(sg.wait_free(p, wait=6, sleep=lambda s: t.__setitem__(0, t[0] + s), now=lambda: t[0], log=lambda s: None))
        c.rollback(); c.close()
        self.assertTrue(sg.wait_free(p, wait=6, log=lambda s: None))

    def test_released_during_wait(self):
        d, p, c = self.mk(); c.execute("BEGIN IMMEDIATE"); t = [0]
        def sleep(s):
            t[0] += s
            if t[0] >= 4 and c.in_transaction: c.rollback()
        self.assertTrue(sg.wait_free(p, wait=30, sleep=sleep, now=lambda: t[0], log=lambda s: None))

    def test_protect_falls_back_to_memory(self):
        d, p, c = self.mk(); c.execute("BEGIN IMMEDIATE")
        sg.WAIT = 0
        class MS:
            def __init__(self, name): self.name = name
        sys.modules["pyrogram"] = types.SimpleNamespace(storage=types.SimpleNamespace(MemoryStorage=MS))
        sys.modules["pyrogram.storage"] = sys.modules["pyrogram"].storage
        app = types.SimpleNamespace(name="factory_session", in_memory=False, storage=None)
        orig = sg.wait_free; sg.wait_free = lambda path, wait=0, **k: orig(path, wait=0, sleep=lambda s: None, **k)
        try:
            self.assertEqual(sg.protect(app, types.SimpleNamespace(DATA_DIR=d), log=lambda s: None), "memory")
        finally:
            sg.wait_free = orig
        self.assertTrue(app.in_memory); self.assertEqual(app.storage.name, "factory_session")


if __name__ == "__main__":
    unittest.main()
