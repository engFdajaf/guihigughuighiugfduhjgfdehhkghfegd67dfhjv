# -*- coding: utf-8 -*-
import os
import tempfile
import threading
import unittest

from bot.shared_bank import install_shared_bank


class FakeBackend:
    def __init__(self):
        self._lock = threading.RLock()
        self._kv_cache = {}
        self._sets_cache = {}


class FakeRedis:
    def __init__(self, backend):
        self._backend = backend
        self._kv = {}
        self._sets = {}

    def get(self, key):
        return self._kv.get(str(key))

    def set(self, key, value, *args, **kwargs):
        self._kv[str(key)] = str(value)
        return True

    def delete(self, *keys):
        for key in keys:
            self._kv.pop(str(key), None)
            self._sets.pop(str(key), None)
        return len(keys)

    def exists(self, *keys):
        return sum(str(key) in self._kv or str(key) in self._sets for key in keys)

    def incr(self, key, amount=1):
        value = int(self.get(key) or 0) + int(amount)
        self.set(key, value)
        return value

    def ttl(self, key):
        return -2

    def expire(self, key, seconds):
        return False

    def keys(self, pattern="*"):
        return list(self._kv)

    def smembers(self, key):
        return set(self._sets.get(str(key), set()))

    def sadd(self, key, *values):
        self._sets.setdefault(str(key), set()).update(map(str, values))
        return len(values)

    def srem(self, key, *values):
        for value in values:
            self._sets.setdefault(str(key), set()).discard(str(value))
        return len(values)

    def sismember(self, key, value):
        return str(value) in self._sets.get(str(key), set())


class SharedBankTests(unittest.TestCase):
    def test_legacy_merge_and_cross_instance_visibility(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "factory.db")
            backend = FakeBackend()
            backend._kv_cache.update({
                "bot:10:123:Floos": ("100", None),
                "bot:20:123:Floos": ("250", None),
                "bot:10:123:bankID": ("7654321", None),
                "bot:10:7654321:getAccBank": ("123", None),
            })
            backend._sets_cache["bot:10:BankList"] = {"123"}
            bot_a = FakeRedis(backend)
            bot_b = FakeRedis(backend)
            install_shared_bank(bot_a, path, log=lambda _msg: None)
            install_shared_bank(bot_b, path, log=lambda _msg: None)

            self.assertEqual(bot_a.get("123:Floos"), "350")
            self.assertEqual(bot_b.get("123:Floos"), "350")
            self.assertTrue(bot_b.sismember("BankList", 123))
            self.assertEqual(bot_b.get("123:bankID"), "7654321")
            self.assertEqual(bot_a.get("7654321:getAccBank"), "123")

            bot_a.set("123:Floos", 925)
            self.assertEqual(bot_b.get("123:Floos"), "925")
            bot_b.sadd("BankList", 456)
            self.assertTrue(bot_a.sismember("BankList", 456))
            self.assertTrue(bot_a.set("7654322:getAccBank", 123, nx=True))
            self.assertFalse(bot_b.set("7654322:getAccBank", 456, nx=True))
            self.assertEqual(bot_b.get("7654322:getAccBank"), "123")

    def test_non_bank_keys_remain_instance_scoped(self):
        with tempfile.TemporaryDirectory() as tmp:
            backend = FakeBackend()
            a, b = FakeRedis(backend), FakeRedis(backend)
            install_shared_bank(a, os.path.join(tmp, "factory.db"), log=lambda _msg: None)
            install_shared_bank(b, os.path.join(tmp, "factory.db"), log=lambda _msg: None)
            a.set("group:welcome:bot-a", "hello")
            self.assertIsNone(b.get("group:welcome:bot-a"))

    def test_id_likes_are_shared_across_bots_and_votes_are_not_repeated(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "factory.db")
            backend = FakeBackend()
            a, b = FakeRedis(backend), FakeRedis(backend)
            install_shared_bank(a, path, log=lambda _msg: None)
            install_shared_bank(b, path, log=lambda _msg: None)
            a.incr("jk_idlike:555")
            a.set("jk_idlike_v:555:9", "1")
            a.incr("jk_idlike:555")
            self.assertEqual(b.get("jk_idlike:555"), "2")
            self.assertEqual(b.get("jk_idlike_v:555:9"), "1")      # voter already counted in the other bot
            b.incr("jk_idlike:555")
            self.assertEqual(a.get("jk_idlike:555"), "3")

    def test_old_private_id_likes_are_merged_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "factory.db")
            backend = FakeBackend()
            backend._kv_cache.update({
                "bot:10:jk_idlike:777": ("4", None),
                "bot:20:jk_idlike:777": ("6", None),
                "bot:10:jk_idlike_v:777:1": ("1", None),
                "bot:20:jk_idlike_v:777:2": ("1", None),
            })
            a, b = FakeRedis(backend), FakeRedis(backend)
            install_shared_bank(a, path, log=lambda _msg: None)
            self.assertEqual(a.get("jk_idlike:777"), "10")
            a.incr("jk_idlike:777")
            install_shared_bank(b, path, log=lambda _msg: None)     # second bot must not re-merge on top
            self.assertEqual(b.get("jk_idlike:777"), "11")
            self.assertEqual(b.get("jk_idlike_v:777:2"), "1")


if __name__ == "__main__":
    unittest.main()
