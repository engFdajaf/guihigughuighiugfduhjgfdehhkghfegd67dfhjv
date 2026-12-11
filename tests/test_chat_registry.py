import unittest
from pathlib import Path


class FakeRedis:
    def __init__(self, sets=None, keys=()):
        self.sets = {k: set(v) for k, v in (sets or {}).items()}
        self._keys = list(keys)

    def smembers(self, k):
        return set(self.sets.get(k, set()))

    def sismember(self, k, v):
        return v in self.sets.get(k, set())

    def sadd(self, k, *v):
        self.sets.setdefault(k, set()).update(v)

    def srem(self, k, *v):
        self.sets.setdefault(k, set()).difference_update(v)

    def keys(self, pattern="*"):
        return self._keys


def load(api, redis):
    ns = {"hmshelp": "777", "r": redis, "jk_promo_api": api, "jk_k": lambda: "•",
          "app": type("A", (), {"on_message": staticmethod(lambda *a, **k: (lambda f: f)),
                                "get_me": staticmethod(lambda: None)})(),
          "filters": type("F", (), {"text": 1})(), "dev2_pls": lambda *a: True}
    src = Path(__file__).resolve().parents[1] / "bot" / "parts" / "33_chat_registry.py"
    code = src.read_text(encoding="utf-8").replace("_jk33_th.Thread(target=jk33_boot, daemon=True).start()", "")
    exec(compile(code, str(src), "exec"), ns)
    ns["_jk33_tm"].sleep = lambda s: None
    return ns


class RegistryTests(unittest.TestCase):
    def api_factory(self, chats):
        def api(method, payload, tries=3):
            cid = payload["chat_id"]
            spec = chats[cid]
            if spec.get("chat_err"):
                return None, spec["chat_err"]
            if method == "getChat":
                return {"type": spec["type"]}, None
            if spec.get("member_err"):
                return None, spec["member_err"]
            return {"status": spec["status"]}, None
        return api

    def test_rebuilds_from_setting_keys_and_classifies(self):
        redis = FakeRedis(keys=["bot:777:-1001111111111:lockLinks:777", "bot:777:-1002222222222:enable:777",
                                "bot:777:12345:rankDEV:777"])
        chats = {-1001111111111: {"type": "supergroup", "status": "administrator"},
                 -1002222222222: {"type": "channel", "status": "administrator"}}
        ns = load(self.api_factory(chats), redis)
        out = ns["jk33_sync"]()
        self.assertEqual((out["groups"], out["channels"], out["checked"]), (1, 1, 2))
        self.assertEqual(redis.sets["enablelist:777"], {-1001111111111, -1002222222222})
        self.assertEqual(redis.sets["jk_channels:777"], {-1002222222222})

    def test_only_definitive_answers_remove_a_chat(self):
        redis = FakeRedis({"enablelist:777": {-1003, -1004, -1005}, "jk_channels:777": set()})
        chats = {-1003: {"chat_err": "Bad Request: chat not found"},
                 -1004: {"chat_err": "URLError"},                         # network problem: keep
                 -1005: {"type": "group", "status": "left"}}
        ns = load(self.api_factory(chats), redis)
        out = ns["jk33_sync"]()
        self.assertEqual(redis.sets["enablelist:777"], {-1004})
        self.assertEqual((out["removed"], out["unknown"]), (2, 1))

    def test_channel_without_admin_is_not_counted(self):
        redis = FakeRedis({"enablelist:777": {-1001000000009}, "jk_channels:777": {-1001000000009}})
        chats = {-1001000000009: {"type": "channel", "status": "member"}}
        ns = load(self.api_factory(chats), redis)
        ns["jk33_sync"]()
        self.assertEqual(redis.sets["jk_channels:777"], set())
        self.assertEqual(redis.sets["enablelist:777"], set())

    def test_member_privs_fallback(self):
        calls = []

        def api(method, payload, tries=3):
            calls.append(method)
            return {"status": "administrator", "can_promote_members": True, "can_post_messages": False}, None
        ns = load(api, FakeRedis())
        privs = ns["jk33_member_privs"](-100, ("can_promote_members", "can_post_messages"))
        self.assertEqual(privs, {"can_promote_members": True, "can_post_messages": False})
        ns2 = load(lambda *a, **k: ({"status": "member"}, None), FakeRedis())
        self.assertIsNone(ns2["jk33_member_privs"](-100, ("can_promote_members",)))


if __name__ == "__main__":
    unittest.main()
