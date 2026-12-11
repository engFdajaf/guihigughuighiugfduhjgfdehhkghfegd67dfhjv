import os, sys, types, unittest
from unittest import mock
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


class InstantDeadBot(unittest.TestCase):
    def setUp(self):
        from factory import tokenwatch
        self.tw = tokenwatch

    def bot(self, status="active"):
        return {"bot_id": 7, "token": "7:abc", "status": status, "username": "x", "owner_id": 1}

    def test_dead_token_wiped_immediately(self):
        tw = self.tw
        with mock.patch.object(tw.db, "bot", return_value=self.bot()), \
             mock.patch.object(tw, "token_state", return_value="bad"), \
             mock.patch.object(tw.time, "sleep"), \
             mock.patch.object(tw.runner, "delete") as dele, \
             mock.patch.object(tw.db, "admin_ids", return_value=set()), \
             mock.patch.object(tw.runner, "notify", create=True) as notify:
            self.assertTrue(tw.on_exit(7))
            dele.assert_called_once_with(7)
            notify.assert_called()

    def test_network_error_or_ok_token_is_left_alone(self):
        tw = self.tw
        for state in ("ok", "unknown"):
            with mock.patch.object(tw.db, "bot", return_value=self.bot()), \
                 mock.patch.object(tw, "token_state", return_value=state), \
                 mock.patch.object(tw.time, "sleep"), \
                 mock.patch.object(tw.runner, "delete") as dele:
                self.assertFalse(tw.on_exit(7))
                dele.assert_not_called()

    def test_wipe_can_be_disabled(self):
        tw = self.tw
        with mock.patch.object(tw, "WIPE_DEAD", False), \
             mock.patch.object(tw, "mark_invalid") as mi, mock.patch.object(tw.runner, "delete") as dele:
            tw.retire(self.bot())
            mi.assert_called_once(); dele.assert_not_called()


if __name__ == "__main__":
    unittest.main()
