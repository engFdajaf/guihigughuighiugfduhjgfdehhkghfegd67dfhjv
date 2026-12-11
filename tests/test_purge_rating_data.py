# -*- coding: utf-8 -*-
import fnmatch
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class _Backend:
    def __init__(self, data):
        self.data = dict(data)

    def keys(self, pattern="*"):
        return [k for k in self.data if fnmatch.fnmatch(k, pattern)]

    def delete(self, *keys):
        for k in keys:
            self.data.pop(k, None)


class _Client:
    prefix = "bot:1:"

    def __init__(self, backend):
        self._backend = backend

    def _k(self, k):
        return k if k.startswith(self.prefix) else self.prefix + k

    def get(self, k):
        return self._backend.data.get(self._k(k))

    def set(self, k, v):
        self._backend.data[self._k(k)] = v

    def keys(self, p="*"):
        return self._backend.keys(self._k(p))

    def delete(self, *ks):
        self._backend.delete(*[self._k(k) for k in ks])


def _load(client):
    path = os.path.join(ROOT, "bot", "parts", "105_purge_rating_data.py")
    ns = {"r": client}
    with open(path, encoding="utf-8") as f:
        exec(compile(f.read(), "105", "exec"), ns)
    return ns


class PurgeRatingDataTest(unittest.TestCase):
    def test_removes_only_rating_keys_once(self):
        b = _Backend({
            "bot:1:user:5:likes": "3", "bot:1:user:5:dislikes": "1",
            "bot:1:user:5:voter:9": "1", "bot:1:daily_top_rated_users": "x",
            "user:7:likes": "2",                      # legacy unscoped
            "bot:1:77:Floos": "500", "bot:1:jk_idlike:5": "4",
        })
        ns = _load(_Client(b))
        self.assertEqual(sorted(b.data), ["bot:1:77:Floos", "bot:1:jk_idlike:5", "bot:1:migration:purge-rating:v1"])
        b.data["bot:1:user:8:likes"] = "1"
        self.assertEqual(ns["jk105_purge_rating_data"](_Client(b)), 0)   # second run is a no-op
        self.assertIn("bot:1:user:8:likes", b.data)


if __name__ == "__main__":
    unittest.main()
