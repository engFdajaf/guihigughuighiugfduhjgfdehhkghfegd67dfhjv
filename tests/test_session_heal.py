import json, os, sys, tempfile, types, unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import run_bot


class SessionRevoked(Exception):
    pass


class AccessTokenInvalid(Exception):
    pass


class SessionHealTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.inst = os.path.join(self.tmp.name, "inst"); os.makedirs(self.inst)
        with open(os.path.join(self.inst, "instance.json"), "w") as f:
            json.dump({"bot_id": 777, "token": "777:abc"}, f)
        self.files = [os.path.join(self.tmp.name, n) for n in ("777r3d.session", "777r3d.session-journal")]
        self.other = os.path.join(self.tmp.name, "888r3d.session")
        for p in self.files + [self.other]:
            open(p, "w").close()
        self.patches = [mock.patch.object(run_bot, "ROOT", self.tmp.name),
                        mock.patch.object(sys, "argv", ["run_bot.py", self.inst]),
                        mock.patch.dict(os.environ, {}, clear=False)]
        for p in self.patches: p.start()
        os.environ.pop(run_bot.HEAL_ENV, None)

    def tearDown(self):
        for p in self.patches: p.stop()
        self.tmp.cleanup()

    def run_main(self, exc):
        loader = types.ModuleType("bot.loader"); loader.run = mock.Mock(side_effect=exc)
        # the real os.execv never returns, so the fake one stops the flow the same way
        with mock.patch.dict(sys.modules, {"bot.loader": loader}), \
                mock.patch.object(os, "execv", side_effect=SystemExit(0)) as execv:
            try:
                run_bot.main()
                raised = None
            except BaseException as e:
                raised = e
        return raised, execv

    def test_chained_session_error_is_detected(self):
        try:
            try:
                raise SessionRevoked("[401 SESSION_REVOKED]")
            except SessionRevoked:
                raise RuntimeError("Client is already terminated")   # what a failing stop() would raise
        except RuntimeError as e:
            self.assertTrue(run_bot.is_session_error(e))
        self.assertFalse(run_bot.is_session_error(ValueError("other")))

    def test_revoked_session_is_wiped_and_bot_restarts_once(self):
        raised, execv = self.run_main(SessionRevoked("[401 SESSION_REVOKED] - The authorization has been invalidated"))
        self.assertIsInstance(raised, SystemExit)
        execv.assert_called_once()
        self.assertEqual(os.environ.get(run_bot.HEAL_ENV), "1")
        self.assertFalse(any(os.path.exists(p) for p in self.files))
        self.assertTrue(os.path.exists(self.other), "other bots' sessions must stay untouched")

    def test_second_failure_does_not_loop(self):
        os.environ[run_bot.HEAL_ENV] = "1"
        raised, execv = self.run_main(SessionRevoked("SESSION_REVOKED"))
        self.assertIsInstance(raised, SessionRevoked)
        execv.assert_not_called()

    def test_revoked_token_or_other_errors_are_not_masked(self):
        for exc in (AccessTokenInvalid("[401 ACCESS_TOKEN_INVALID]"), ValueError("db down")):
            raised, execv = self.run_main(exc)
            self.assertIs(raised, exc)
            execv.assert_not_called()
            self.assertTrue(all(os.path.exists(p) for p in self.files))


if __name__ == "__main__":
    unittest.main()
