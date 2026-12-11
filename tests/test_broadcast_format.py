import asyncio
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import mock

PART = Path(__file__).resolve().parents[1] / "bot" / "parts" / "72_broadcast_format.py"


class FakeApp:
    def __getattr__(self, name):
        return lambda *a, **k: (lambda fn: fn)


def build():
    import pyrogram  # noqa: F401  (الجزء بيستورد pyrogram)
    ns = {"app": FakeApp(), "token": "123:ABC"}
    exec(compile(PART.read_text(encoding="utf-8"), str(PART), "exec"), ns)
    return ns


class Resp:
    def __init__(self, data):
        self._d = data

    def json(self):
        return self._d


class BroadcastCopyTests(unittest.TestCase):
    def setUp(self):
        try:
            self.ns = build()
        except ImportError:
            self.skipTest("pyrogram مش متسطب")

    def run_copy(self, replies):
        calls = []

        def fake_post(url, data=None, timeout=None):
            calls.append((url, data))
            return replies.pop(0)

        copied = []

        async def m_copy(chat_id):
            copied.append(chat_id)

        m = NS(chat=NS(id=7), id=9, text="x", media=None, copy=m_copy)
        with mock.patch("requests.post", fake_post):
            res = asyncio.run(self.ns["jk72_copy"](None, m, 55))
        return res, calls, copied

if __name__ == "__main__":
    unittest.main()


class WelcomeSubstTests(unittest.TestCase):
    def setUp(self):
        try:
            self.ns = build()
        except ImportError:
            self.skipTest("pyrogram مش متسطب")
