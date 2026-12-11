import asyncio
import inspect
import os
import sys
import time
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bot import slowprobe  # noqa: E402


class SlowProbeTests(unittest.TestCase):

    def test_client_kwargs_env(self):
        os.environ["JK_WORKERS"] = "77"
        self.assertEqual(slowprobe.client_kwargs(96)["workers"], 77)
        del os.environ["JK_WORKERS"]
        self.assertEqual(slowprobe.client_kwargs(96)["workers"], 96)


if __name__ == "__main__":
    unittest.main()
