import os, threading, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class FakeR:
    def __init__(self): self.sets, self.hashes = {}, {}
    def smembers(self, k): return set(self.sets.get(k, set()))
    def sadd(self, k, *v): self.sets.setdefault(k, set()).update(v)
    def srem(self, k, *v): self.sets.setdefault(k, set()).difference_update(v)
    def sismember(self, k, v): return v in self.sets.get(k, set())
    def keys(self, p="*"): return []
    def hgetall(self, k): return dict(self.hashes.get(k, {}))
    def hset(self, k, field=None, value=None, mapping=None): self.hashes.setdefault(k, {})[field] = value
    def hdel(self, k, *f): [self.hashes.get(k, {}).pop(x, None) for x in f]


def load(world, pool_sets=(), pool_keys=(), assistant=()):
    """world: {chat_id: (type, bot_status)}; chats missing from world => 'chat not found'."""
    r = FakeR()
    calls = []
    block = threading.Event()

    def jk_promo_api(method, payload, tries=1):
        calls.append((method, payload["chat_id"]))
        cid = payload["chat_id"]
        if cid not in world:
            return None, "Bad Request: chat not found"
        typ, status = world[cid]
        if method == "getChat":
            return {"type": typ, "id": cid}, None
        return {"status": status}, None

    def execute(sql, params=(), fetch=None):
        if "redis_sets" in sql:
            return [(m,) for m in pool_sets]
        return [(c,) for c in pool_keys]

    async def _noop(): pass
    class Cli:
        async def get_dialogs(self):
            for c in assistant:
                yield types.SimpleNamespace(chat=types.SimpleNamespace(id=c))
    ns = {"r": r, "hmshelp": "111", "jk_promo_api": jk_promo_api, "_raw_redis": types.SimpleNamespace(_execute=execute),
          "app": types.SimpleNamespace(get_me=lambda: block.wait()), "filters": types.SimpleNamespace(text=1),
          "dev2_pls": lambda *a: True, "jk_k": lambda: "-", "JK_ASSIST": {"cli": Cli() if assistant else None},
          "jk_run": lambda coro, timeout=0: __import__("asyncio").run(coro)}
    ns["__builtins__"] = __builtins__
    for fname in ("33_chat_registry.py", "58_chat_discovery.py"):
        src = open(os.path.join(ROOT, "bot/parts", fname), encoding="utf-8").read()
        src = src.replace("@app.on_message(filters.text, group=-62)", "")        # decorator not needed here
        src = src.replace("_jk33_tm.sleep(0.08)", "pass")
        exec(compile(src, fname, "exec"), ns)
    return ns, r, calls


class Discovery(unittest.TestCase):
    def test_new_bot_finds_existing_chats_from_factory_pool_and_assistant(self):
        world = {-1001: ("supergroup", "administrator"), -1002: ("channel", "administrator"),
                 -1003: ("supergroup", "member"), -1004: ("channel", "member"),      # channel as plain member: not registered
                 -1005: ("supergroup", "left"),                                      # other bots' chat, ours left/kicked
                 -1006: ("supergroup", "administrator")}                              # only the assistant knows it
        ns, r, calls = load(world, pool_sets=["-1001", "-1002", "-1003", "-1004", "-1005", "-1999", "55"],
                            pool_keys=["-1001"], assistant=[-1006])
        out = ns["jk33_sync"]()
        groups = r.smembers("enablelist:111"); chans = r.smembers("jk_channels:111")
        self.assertEqual(groups, {-1001, -1003, -1006, -1002}); self.assertEqual(chans, {-1002})   # channels live in both sets
        self.assertNotIn(-1004, groups); self.assertNotIn(-1005, groups); self.assertNotIn(-1999, groups)
        self.assertEqual(out["groups"], 3); self.assertEqual(out["channels"], 1)
        nope = ns["jk58_nope"]()
        self.assertEqual(set(nope), {-1004, -1005, -1999})                          # remembered, not retried for 24h

    def test_nope_cache_prevents_reprobing_and_expires(self):
        world = {-1005: ("supergroup", "left")}
        ns, r, calls = load(world, pool_sets=["-1005"])
        ns["jk33_sync"](); n1 = len(calls)
        ns["jk33_sync"](); self.assertEqual(len(calls), n1)                          # second pass: no new API calls
        r.hashes["jk58:nope"]["-1005"] = "1"                                         # ancient entry -> retried
        ns["jk33_sync"](); self.assertGreater(len(calls), n1)

    def test_network_errors_are_never_remembered(self):
        ns, r, calls = load({})
        ns["jk_promo_api"] = None
        def flaky(method, payload, tries=1): return None, "ConnectionError"
        ns["jk_promo_api"] = flaky
        ns["_raw_redis"] = types.SimpleNamespace(_execute=lambda s, p=(), fetch=None: [("-1001",)] if "redis_sets" in s else [])
        ns["jk33_sync"]()
        self.assertEqual(ns["jk58_nope"](), {})

    def test_batching_leaves_backlog(self):
        world = {-(1000 + i): ("supergroup", "administrator") for i in range(5)}
        ns, r, calls = load(world, pool_sets=[str(c) for c in world])
        ns["JK58_PER_RUN"] = 2
        ns["jk33_sync"](); self.assertEqual(len(r.smembers("enablelist:111")), 2); self.assertEqual(ns["JK58_STATE"]["backlog"], 3)
        ns["jk33_sync"](); ns["jk33_sync"]()
        self.assertEqual(len(r.smembers("enablelist:111")), 5)


if __name__ == "__main__":
    unittest.main()
