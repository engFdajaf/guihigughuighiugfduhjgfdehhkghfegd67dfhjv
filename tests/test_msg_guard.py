import asyncio, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bot import msg_guard

class NotModified(Exception): pass
class Other(Exception): pass

class Fake:
    def edit_message_text(self, text):            # sync style (thread caller)
        if text == "same": raise NotModified()
        if text == "bad": raise Other()
        return text
    def edit_message_caption(self, text):         # async style (returns a coroutine)
        async def go():
            if text == "same": raise NotModified()
            if text == "bad": raise Other()
            return text
        return go()

class Guard(unittest.TestCase):
    def test_sync_and_async(self):
        self.assertEqual(msg_guard.install(Fake, NotModified), 2)
        self.assertEqual(msg_guard.install(Fake, NotModified), 0)      # idempotent
        f = Fake()
        self.assertIsNone(f.edit_message_text("same")); self.assertEqual(f.edit_message_text("ok"), "ok")
        with self.assertRaises(Other): f.edit_message_text("bad")
        run = asyncio.new_event_loop().run_until_complete
        self.assertIsNone(run(f.edit_message_caption("same"))); self.assertEqual(run(f.edit_message_caption("ok")), "ok")
        with self.assertRaises(Other): run(f.edit_message_caption("bad"))

if __name__ == "__main__":
    unittest.main()
