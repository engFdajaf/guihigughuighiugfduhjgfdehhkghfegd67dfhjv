# -*- coding: utf-8 -*-
"""تثبيت ntgcalls/py-tgcalls التلقائي: مرة واحدة بس، وبيرجّع سبب pip لو فشل."""
import os, sys, types, unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from bot import deps


class AutoInstall(unittest.TestCase):
    def setUp(self):
        deps._STATE.update(tried=0.0, ok=None, err="")
        import tempfile
        self._old_log = deps.LOG
        deps.LOG = os.path.join(tempfile.mkdtemp(), "auto_install.log")

    def tearDown(self):
        deps.LOG = self._old_log

    def test_nothing_to_do_when_present(self):
        with mock.patch.object(deps, "missing", return_value=[]), mock.patch("subprocess.run") as run:
            self.assertTrue(deps.ensure())
            run.assert_not_called()

    def test_installs_and_succeeds(self):
        state = {"miss": ["ntgcalls"]}
        def fake_run(cmd, **kw):
            state["miss"] = []
            return types.SimpleNamespace(returncode=0, stdout="", stderr="")
        with mock.patch.object(deps, "missing", side_effect=lambda: list(state["miss"])), \
             mock.patch("subprocess.run", side_effect=fake_run) as run:
            self.assertTrue(deps.ensure())
            self.assertTrue(any("ntgcalls" in c[0][0] for c in run.call_args_list))

    def test_failure_is_reported_and_not_retried(self):
        bad = types.SimpleNamespace(returncode=1, stdout="", stderr="ERROR: no matching distribution for ntgcalls")
        with mock.patch.object(deps, "missing", return_value=["ntgcalls"]), \
             mock.patch("subprocess.run", return_value=bad) as run:
            self.assertFalse(deps.ensure())
            calls = run.call_count
            self.assertIn("no matching distribution", deps.last_error())
            self.assertFalse(deps.ensure())
            self.assertEqual(run.call_count, calls)

    def test_can_be_disabled(self):
        with mock.patch.object(deps, "missing", return_value=["ntgcalls"]), \
             mock.patch.dict(os.environ, {"JK_AUTO_PIP": "0"}), mock.patch("subprocess.run") as run:
            self.assertFalse(deps.ensure())
            run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
