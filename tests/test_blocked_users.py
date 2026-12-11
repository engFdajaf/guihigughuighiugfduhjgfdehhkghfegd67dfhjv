import os, sys, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Errs:
    class UserIsBlocked(Exception): pass
    class InputUserDeactivated(Exception): pass


def load(users, admins=()):
    log = []
    db = types.SimpleNamespace(
        admin_ids=lambda: list(admins), _SEEN_USERS={u: 1 for u in users}, _cache_clear=lambda: log.append("clear"),
        one=lambda sql, a=(): ({"banned": users[a[0]]} if a[0] in users else None),
        x=lambda sql, a=(): users.pop(a[0], None))
    ns = {"config": types.SimpleNamespace(PROGRAMMER_ID=99), "db": db, "app": types.SimpleNamespace(
        on_chat_member_updated=lambda *a, **k: (lambda f: f)), "filters": types.SimpleNamespace(private=1),
        "ChatMemberStatus": types.SimpleNamespace(BANNED="b", LEFT="l", MEMBER="m"), "_err": Errs}
    src = open(os.path.join(ROOT, "factory/handlers/blocked_users.py"), encoding="utf-8").read()
    for line in ("from pyrogram import filters\n", "from pyrogram.enums import ChatMemberStatus\n",
                 "from pyrogram import errors as _err\n", "from .. import config, db\n", "from ..app import app\n"):
        src = src.replace(line, "")
    exec(compile(src, "bu", "exec"), ns)
    return ns, db


class Blocked(unittest.TestCase):
    def test_forget(self):
        users = {1: 0, 2: 1, 3: 0, 99: 0}
        ns, db = load(users, admins=[3])
        self.assertTrue(ns["forget_user"](1)); self.assertNotIn(1, users); self.assertNotIn(1, db._SEEN_USERS)
        self.assertFalse(ns["forget_user"](2)); self.assertIn(2, users)     # محظور من الادارة: يفضل
        self.assertFalse(ns["forget_user"](3)); self.assertFalse(ns["forget_user"](99))
        self.assertFalse(ns["forget_user"](12345))

    def test_by_error_type(self):
        users = {1: 0, 2: 0}
        ns, _ = load(users)
        self.assertTrue(ns["forget_if_blocked"](1, Errs.UserIsBlocked()))
        self.assertFalse(ns["forget_if_blocked"](2, ValueError("flood")))     # اي خطأ تاني ما يمسحش
        self.assertIn(2, users)


if __name__ == "__main__":
    unittest.main()
