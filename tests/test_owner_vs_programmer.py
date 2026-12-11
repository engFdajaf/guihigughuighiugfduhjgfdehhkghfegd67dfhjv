import os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Chat:
    def __init__(self, username): self.username = username

def load(username="ownerx", owner=77, mute=None):
    cards, calls = [], []
    kv = dict(mute or {})
    app = types.SimpleNamespace(
        get_chat=lambda i: Chat(username) if username else (_ for _ in ()).throw(RuntimeError("x")),
        on_callback_query=lambda *a, **k: (lambda f: f), on_message=lambda *a, **k: (lambda f: f))
    class R:
        def get(self, k): return kv.get(k)
    ns = {"app": app, "r": R(), "hmshelp": "H", "owner_id": owner, "jk_owner_id": lambda: owner,
          "filters": types.SimpleNamespace(regex=lambda p: None, text=1, group=1),
          "JK_I18N": {"ar": {k: k for k in ("cmds_btn", "group_btn", "chan_btn", "add_btn", "dev_btn", "lang_btn", "pick")}},
          "jk_lang": lambda u: "ar", "jk_oper_group_url": lambda: "G", "jk_oper_channel_url": lambda: "C",
          "jk_add_url": lambda: "A", "JK_DEV_BTN": "dev",
          "jk_ent_resolve": lambda t: {"مطور": "المطور", "المطور": "المطور"}.get(t),
          "admin_pls": lambda u, c: False,
          "jk_dev_card": lambda c, m, uid=None, source_programmer=None: cards.append((uid, source_programmer))}
    src = open(os.path.join(ROOT, "bot/parts/52_owner_vs_programmer.py"), encoding="utf-8").read()
    exec(compile(src, "52", "exec"), ns)
    return ns, cards

def msg(text, uid=1, cid=-100):
    stopped = []
    m = types.SimpleNamespace(text=text, from_user=types.SimpleNamespace(id=uid), chat=types.SimpleNamespace(id=cid),
                              stop_propagation=lambda: stopped.append(1))
    return m, stopped

class OwnerVsProgrammer(unittest.TestCase):
    def test_url(self):
        ns, _ = load("ownerx"); self.assertEqual(ns["jk_owner_url"](), "tg://user?id=77")
        ns, _ = load(None, owner=5); self.assertEqual(ns["jk_owner_url"](), "tg://user?id=5")

    def test_start_button_is_owner(self):
        ns, _ = load("ownerx")
        rows = ns["jk_start_rows"](1)
        self.assertEqual(rows[3], [("dev_btn", "url", "tg://user?id=77", "primary")])

    def test_group_word_shows_owner_for_everyone(self):
        for text in ("المطور", "مطور"):
            ns, cards = load()
            m, stopped = msg(text, uid=999)
            ns["jk52_group_owner_card"](None, m)
            self.assertEqual(cards, [(77, False)]); self.assertTrue(stopped)

    def test_other_text_ignored_and_muted_skipped(self):
        ns, cards = load(); m, stopped = msg("مبرمج السورس")
        ns["jk52_group_owner_card"](None, m); self.assertEqual((cards, stopped), ([], []))
        ns, cards = load(mute={"1:mute:-100H": 1}); m, stopped = msg("مطور")
        ns["jk52_group_owner_card"](None, m); self.assertEqual(cards, []); self.assertTrue(stopped)

    def test_programmer_sender_still_gets_owner_card(self):
        ns, cards = load(owner=77); m, stopped = msg("المطور", uid=8545203357)
        ns["jk52_group_owner_card"](None, m); self.assertEqual(cards, [(77, False)])

    def test_group_is_not_shared_with_another_handler(self):
        """Pyrogram runs ONE handler per group: -403 must belong to 52 alone (-400 is 13_assistant_player's)."""
        import glob, re
        users = []
        for p in glob.glob(os.path.join(ROOT, "bot", "parts", "*.py")) + [os.path.join(ROOT, "bot", "hooks.py")]:
            src = open(p, encoding="utf-8").read()
            if re.search(r"group\s*=\s*-403\b", src): users.append(os.path.basename(p))
        self.assertEqual(users, ["52_owner_vs_programmer.py"])

if __name__ == "__main__":
    unittest.main()
