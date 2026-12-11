import os, types, unittest, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Order(unittest.TestCase):
    def test_source_order_in_hooks(self):
        src = open(os.path.join(ROOT, "bot/hooks.py"), encoding="utf-8").read()
        a = src.index("def fallback_photo(client):")
        body = src[a:src.index("def factory_bot_photo", a)]
        i_own = body.index("own_profile_photo(client)")
        i_owner = body.index('ns.get("owner_id")')
        i_prog = body.index("programmer_id")
        self.assertTrue(i_own < i_owner < i_prog)
        self.assertIn("programmer_photo_file", body[i_prog:])   # saved programmer file is the very last resort

if __name__ == "__main__":
    unittest.main()
