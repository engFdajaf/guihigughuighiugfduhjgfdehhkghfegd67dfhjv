import asyncio, os, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = types.SimpleNamespace
class St: MEMBER="member"; RESTRICTED="restricted"; BANNED="banned"; ADMINISTRATOR="admin"; OWNER="owner"
class CT: CHANNEL="channel"; SUPERGROUP="sg"

def load(count=3, safe=(), owner_promoted=False, me_promoted=False, promoter_status="admin"):
    log = {"bans": [], "msgs": [], "alerts": []}
    class Client:
        me = S(id=1)
        async def get_chat_member(self, cid, uid):
            if uid == 50: return S(status=St.ADMINISTRATOR, promoted_by=S(id=1 if me_promoted else (60)))
            if uid == 60: return S(status=St.OWNER if owner_promoted else promoter_status, promoted_by=S(id=1))
            return S(status=St.MEMBER)
        async def ban_chat_member(self, cid, uid): log["bans"].append(uid)
        async def promote_chat_member(self, *a, **k): pass
        async def send_message(self, cid, t, **k): log["msgs"].append(t)
    kv = {}
    class R:
        def get(self, k): return kv.get(k)
        def delete(self, k): kv.pop(k, None)
    ns = {"app": S(on_chat_member_updated=lambda *a, **k: (lambda f: f)), "ChatMemberStatus": St, "ChatType": CT,
          "PROGRAMMER_ID": 999, "hmshelp": "H", "r": R(), "jk_dev_safe": lambda u, c: u in safe, "JK_KICK_LIMIT": 3,
          "jk_kick_inc": lambda c, u: count, "jk_kick_reset": lambda c, u: None, "jk_kick_notice": lambda u, n: "notice",
          "jk_no_priv": lambda: None, "jk_sync_admin": lambda *a: None, "jk_p_mention": lambda u: f"u{u.id}",
          "jk_owner_ids": lambda c, i: set(), "jk_p_esc": str, "JK_HTML": "html"}
    with open(os.path.join(ROOT, "bot/parts/61_bot_purge_guard.py"), encoding="utf-8") as f:
        exec(compile(f.read(), "61", "exec"), ns)
    ns["_jk61_alert"] = lambda *a: log["alerts"].append(a)
    return ns, Client(), log

def upd(actor_id=50, is_bot=True, victim=7, chat_type=CT.SUPERGROUP):
    return S(old_chat_member=S(status=St.MEMBER), new_chat_member=S(status=St.BANNED, user=S(id=victim)),
             from_user=S(id=actor_id, is_bot=is_bot), chat=S(id=-100, type=chat_type, title="g"))

def run(ns, c, u): asyncio.run(ns["jk61_bot_purge_guard"](c, u))

class Guard(unittest.TestCase):
    def test_limit_bans_bot_and_promoter(self):
        ns, c, log = load(count=3); run(ns, c, upd()); self.assertEqual(log["bans"], [50, 60])

    def test_below_limit_only_counts(self):
        ns, c, log = load(count=2); run(ns, c, upd()); self.assertEqual(log["bans"], []); self.assertEqual(log["msgs"], ["notice"])

    def test_owner_promoted_bot_untouched(self):
        ns, c, log = load(owner_promoted=True); run(ns, c, upd()); self.assertEqual(log["bans"], []); self.assertEqual(log["msgs"], [])

    def test_bot_promoted_by_our_bot_untouched(self):
        ns, c, log = load(me_promoted=True); run(ns, c, upd()); self.assertEqual(log["bans"], [])

    def test_protected_promoter_not_banned_but_bot_is(self):
        ns, c, log = load(safe=(60,)); run(ns, c, upd()); self.assertEqual(log["bans"], [50])

    def test_ignores_humans_channels_own_bot_and_safe_bots(self):
        for kw in ({"is_bot": False}, {"chat_type": CT.CHANNEL}, {"actor_id": 1}):
            ns, c, log = load(); run(ns, c, upd(**kw)); self.assertEqual(log["bans"], [])
        ns, c, log = load(safe=(50,)); run(ns, c, upd()); self.assertEqual(log["bans"], [])

    def test_targets_pure(self):
        ns, _, _ = load(); f = ns["jk61_targets"]
        self.assertEqual(f(5, 6, lambda u: False), [5, 6]); self.assertEqual(f(5, None, lambda u: False), [5])
        self.assertEqual(f(5, 6, lambda u: u == 6), [5])

if __name__ == "__main__":
    unittest.main()
