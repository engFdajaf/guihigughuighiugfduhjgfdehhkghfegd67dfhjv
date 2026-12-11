import ast
import copy
import threading
import time
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

SRC = Path(__file__).resolve().parents[1] / "bot" / "parts" / "16_forced_sub.py"


class Flood(Exception):
    def __init__(self, value):
        self.value = value


def load():
    tree = ast.parse(SRC.read_text(encoding="utf-8"))
    names = {"FS_PURGE_WORKERS", "FS_PURGE_BAN_SECONDS", "FS_PURGE_MAX_PASSES", "fs_purge_run"}
    body = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            body.append(copy.deepcopy(node))
        elif isinstance(node, ast.Assign) and any(getattr(t, "id", "") in names for t in node.targets):
            body.append(copy.deepcopy(node))
    status = NS(OWNER="owner", ADMINISTRATOR="admin", MEMBER="member")
    ns = {"_fth": threading, "_ftm": time, "_FFlood": Flood, "JK_PROG_ID": 1,
          "_fen": NS(ChatMemberStatus=status)}
    exec(compile(ast.Module(body=body, type_ignores=[]), "purge", "exec"), ns)
    return ns


class FakeChat:
    """Telegram-like: the listing only returns `cap` members per pass; bans remove them from the chat."""

    def __init__(self, n, cap=None, delay=0.0, flood_at=None):
        self.members = {i: ("member", False) for i in range(100, 100 + n)}
        self.members[5] = ("admin", False)
        self.members[6] = ("member", True)          # bot
        self.cap, self.delay, self.flood_at = cap, delay, flood_at
        self.banned, self.calls, self.active, self.peak = [], 0, 0, 0
        self.lock = threading.Lock()

    def get_chat_members(self, cid, limit=0):
        for uid, (st, is_bot) in list(self.members.items())[: self.cap]:
            yield NS(status=st, user=NS(id=uid, is_bot=is_bot))

    def ban_chat_member(self, cid, uid, until_date=None):
        with self.lock:
            self.calls += 1
            self.active += 1
            self.peak = max(self.peak, self.active)
            flood = self.flood_at is not None and self.calls == self.flood_at
        try:
            if flood:
                raise Flood(1)
            threading.Event().wait(self.delay)      # مش time.sleep: اختبارات تانية بتعدّل time
            with self.lock:
                self.members.pop(uid, None)
                self.banned.append(uid)
        finally:
            with self.lock:
                self.active -= 1


class FastPurge(unittest.TestCase):
    def test_removes_everyone_but_admins_and_bots_in_parallel(self):
        ns, chat = load(), FakeChat(1200, delay=0.01)
        t0 = time.perf_counter()
        removed, failed = ns["fs_purge_run"](chat, -1, threading.Event())
        self.assertEqual((removed, failed), (1200, 0))
        self.assertEqual(set(chat.members), {5, 6})
        self.assertGreater(chat.peak, 8)                       # فعلا بتتنفذ بالتوازي
        self.assertLess(time.perf_counter() - t0, 1200 * 0.01 / 4)     # اسرع بكتير من الطرد المتتالي

    def test_repeats_passes_when_telegram_lists_only_part_of_the_members(self):
        ns, chat = load(), FakeChat(2500, cap=400)
        removed, _ = ns["fs_purge_run"](chat, -1, threading.Event())
        self.assertEqual(removed, 2500)
        self.assertEqual(set(chat.members), {5, 6})

    def test_flood_wait_pauses_and_retries_without_losing_members(self):
        ns, chat = load(), FakeChat(200, flood_at=20)
        removed, failed = ns["fs_purge_run"](chat, -1, threading.Event())
        self.assertEqual((removed, failed), (200, 0))

    def test_stop_event_ends_the_purge_early(self):
        ns, chat = load(), FakeChat(5000, delay=0.01)
        stop = threading.Event()
        threading.Timer(0.3, stop.set).start()
        removed, _ = ns["fs_purge_run"](chat, -1, stop)
        self.assertLess(removed, 5000)
        self.assertGreater(len(chat.members), 2)

    def test_stops_when_nothing_can_be_removed(self):
        ns, chat = load(), FakeChat(50)
        chat.ban_chat_member = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("no rights"))
        removed, failed = ns["fs_purge_run"](chat, -1, threading.Event())
        self.assertEqual((removed, failed), (0, 50))


if __name__ == "__main__":
    unittest.main()
