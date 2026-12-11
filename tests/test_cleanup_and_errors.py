import os, re, sys, types, unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from factory import startcheck, cleanup

TOKEN_EXPIRED_LOG = '''  File "/home/container/.local/lib/python3.13/site-packages/pyrogram/session/session.py", line 357, in send
    RPCError.raise_it(result, type(data))
pyrogram.errors.exceptions.bad_request_400.AccessTokenExpired: Telegram says: [400 ACCESS_TOKEN_EXPIRED] - The bot token has expired (caused by "auth.ImportBotAuthorization")'''


class FriendlyErrors(unittest.TestCase):
    def test_token_expired_is_readable(self):
        reason, fix = startcheck.friendly_error(TOKEN_EXPIRED_LOG)
        self.assertIn("التوكن انتهى", reason)
        self.assertIn("BotFather", fix)
        self.assertNotIn("File ", startcheck.friendly_text(TOKEN_EXPIRED_LOG))
        self.assertNotIn("^^^", startcheck.friendly_text(TOKEN_EXPIRED_LOG))

    def test_unknown_error_shows_only_last_exception_line(self):
        log = 'Traceback (most recent call last):\n  File "x.py", line 1, in <module>\n    boom()\nValueError: bad thing happened'
        reason, _ = startcheck.friendly_error(log)
        self.assertIn("ValueError - bad thing happened", reason)
        self.assertNotIn("Traceback", reason)

    def test_empty_log(self):
        reason, _ = startcheck.friendly_error("")
        self.assertTrue(reason)


class FakeCur:
    def __init__(self, log): self.log = log; self.rowcount = 2
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def execute(self, sql, params=()): self.log.append((sql, params))


class FakeConn:
    def __init__(self): self.log = []; self.committed = False; self.closed = False
    def cursor(self): return FakeCur(self.log)
    def commit(self): self.committed = True
    def rollback(self): pass
    def close(self): self.closed = True


class Wipe(unittest.TestCase):
    def test_regex_matches_scoped_and_legacy_keys_but_not_other_ids(self):
        rx = re.compile(cleanup.key_regex(7599650832))
        for k in ("bot:7599650832:Floos", "7599650832:UsersList", "enablelist:7599650832",
                  "-1001:enable:7599650832", "bot:7599650832:7599650832:UsersList"):
            self.assertTrue(rx.search(k), k)
        for k in ("bot:7599650833:Floos", "bot:17599650832:x", "bot:75996508321:x", "abc"):
            self.assertFalse(rx.search(k), k)

    def test_wipe_postgres_deletes_all_four_tables_and_commits(self):
        conn = FakeConn()
        with mock.patch("factory.pgconn.connect", return_value=conn):
            n = cleanup.wipe_postgres(123456789)
        self.assertEqual(n, 8)
        self.assertTrue(conn.committed and conn.closed)
        self.assertEqual([s.split()[2] for s, _ in conn.log], list(cleanup.TABLES))

    def test_wipe_bot_survives_db_failure(self):
        with mock.patch("factory.cleanup.wipe_postgres", side_effect=RuntimeError("down")):
            out = cleanup.wipe_bot(123456789)
        self.assertIn("down", out["error"])


if __name__ == "__main__":
    unittest.main()
