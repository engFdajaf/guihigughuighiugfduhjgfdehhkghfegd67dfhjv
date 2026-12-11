import time
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parents[1]


class Unp(Exception):
    pass


class Flood(Exception):
    pass


class FSubStrong(unittest.TestCase):
    def setUp(self):
        src = ROOT / "bot" / "parts" / "44_fsub_strong.py"
        self.answers = []                      # scripted verifier answers: True / False / Exception
        self.asked = 0
        def verifier(ch, uid):
            self.asked += 1
            a = self.answers.pop(0) if self.answers else True
            if isinstance(a, Exception):
                raise a
            return a
        ns = {
            "_ftm": NS(time=time.time, sleep=lambda s: None),
            "FS_MEMBER_ST": {"member", "administrator", "creator"},
            "_fen": NS(ChatMemberStatus=NS(RESTRICTED="restricted")),
            "_FUnp": Unp, "_FFlood": Flood,
            "fs_factory_verify_member": verifier,
        }
        exec(compile(src.read_text(encoding="utf-8"), str(src), "exec"), ns)
        self.ns = ns
        self.ch = {"id": "@T4_4C", "factory": True}
        self.check = lambda uid=7: ns["fs_is_member"](None, self.ch, uid)

    def test_ttl_lowered(self):
        self.assertEqual(self.ns["FS_MISSING_TTL"], 2)

    def test_member_passes(self):
        self.answers = [True]
        self.assertTrue(self.check())

    def test_transient_error_is_retried_and_passes(self):
        self.answers = [RuntimeError("busy"), True]
        self.assertTrue(self.check())
        self.assertEqual(self.asked, 2)

    def test_stranger_with_unverifiable_error_stays_blocked(self):
        self.answers = [RuntimeError("x"), RuntimeError("x")]
        self.assertFalse(self.check())

    def test_confirmed_member_survives_outage(self):
        self.answers = [True]; self.assertTrue(self.check())
        self.answers = [RuntimeError("x"), RuntimeError("x")]
        self.assertTrue(self.check())

    def test_grace_expires(self):
        self.answers = [True]; self.assertTrue(self.check())
        key = self.ns["_fs44_key"](self.ch, 7)
        self.ns["FS_KNOWN_OK"][key] -= self.ns["FS_GRACE_SEC"] + 5
        self.answers = [RuntimeError("x"), RuntimeError("x")]
        self.assertFalse(self.check())

    def test_confirmed_left_blocks_even_for_known_member(self):
        self.answers = [True]; self.assertTrue(self.check())
        self.answers = [False, False]               # double check confirms he left
        self.assertFalse(self.check())
        self.answers = [RuntimeError("x"), RuntimeError("x")]
        self.assertFalse(self.check())              # grace was removed

    def test_single_stale_negative_is_corrected_by_double_check(self):
        self.answers = [True]; self.assertTrue(self.check())
        self.answers = [False, True]
        self.assertTrue(self.check())

    def test_new_user_negative_is_not_asked_twice(self):
        self.answers = [False]
        self.assertFalse(self.check())
        self.assertEqual(self.asked, 1)


if __name__ == "__main__":
    unittest.main()
