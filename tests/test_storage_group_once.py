import asyncio
import time
import unittest
from pathlib import Path
from types import SimpleNamespace


class FakeRedis:
    def __init__(self):
        self.data = {}

    def get(self, key):
        item = self.data.get(key)
        if item is None:
            return None
        value, exp = item
        if exp is not None and exp <= time.time():
            self.data.pop(key, None)
            return None
        return value

    def set(self, key, value, ex=None, nx=False, **kw):
        if nx and self.get(key) is not None:
            return False
        self.data[key] = (str(value), time.time() + ex if ex else None)
        return True

    def delete(self, *keys):
        for k in keys:
            self.data.pop(k, None)


class Err(Exception):
    pass


class FloodWait(Exception):
    pass


class FakeClient:
    def __init__(self, visible=(), dialogs=(), joinable=None, fail_all=None):
        self.visible = set(visible)       # ids get_chat can see (before warm-up they are hidden)
        self.warmed = False
        self.dialog_chats = list(dialogs)
        self.joinable = joinable
        self.fail_all = fail_all
        self.created = 0
        self.joined = 0

    async def get_dialogs(self, limit=0):
        self.warmed = True
        for chat in self.dialog_chats:
            self.visible.add(chat.id)
            yield SimpleNamespace(chat=chat)

    async def get_chat(self, chat_id):
        if self.fail_all:
            raise self.fail_all
        if self.warmed and chat_id in self.visible:
            return SimpleNamespace(id=chat_id, title="x")
        raise Err("PEER_ID_INVALID")

    async def join_chat(self, link):
        self.joined += 1
        if self.joinable and link == self.joinable[0]:
            self.visible.add(self.joinable[1])
            return SimpleNamespace(id=self.joinable[1], title="x")
        raise Err("INVITE_HASH_EXPIRED")

    async def get_chat_member(self, chat_id, user):
        return SimpleNamespace(status="member")


def _runtime():
    redis = FakeRedis()
    sent = []
    holder = {}

    async def legacy_setup(client, assistant_id):
        saved = redis.get("b:AssistDevGroup")
        if saved:
            await client.get_chat(int(saved))      # must be reachable, else would be created
            return int(saved)
        client.created += 1
        gid = 9000 + client.created
        redis.set("b:AssistDevGroup", gid)
        redis.set("b:AssistDevGroupAccount", assistant_id)
        redis.set("b:AssistOwnerInviteLink", "https://t.me/+new%d" % gid)
        redis.set("b:AssistOwnerInviteGroup", gid)
        return gid

    class App:
        fail = False

        def send_message(self, chat_id, text, reply_markup=None):
            if self.fail:
                raise Err("403 bot can't initiate")
            sent.append((chat_id, text))

    ns = {
        "hmshelp": "b", "r": redis, "app": App(),
        "JK_ASSIST_GROUP_NOTICE": "",
        "JK_ASSIST_OWNER_INVITE_KEY": "b:AssistOwnerInviteLink",
        "JK_ASSIST_OWNER_INVITE_GROUP_KEY": "b:AssistOwnerInviteGroup",
        "JK_ASSIST_OWNER_INVITE_PENDING_KEY": "b:AssistOwnerInvitePending",
        "JK_ASSIST_OWNER_INVITE_PENDING_GROUP_KEY": "b:AssistOwnerInvitePendingGroup",
        "_PS_ORIGINAL_ASSIST_GROUP_SETUP": legacy_setup,
        "jk_ensure_assist_dev_group": legacy_setup,
        "jk_bot_id": lambda: 111, "jk_owner_id": lambda: 222,
        "InlineKeyboardMarkup": lambda rows: rows,
        "InlineKeyboardButton": lambda text, url=None: (text, url),
    }
    root = Path(__file__).resolve().parents[1]
    src = root / "bot" / "parts" / "46_storage_group_once.py"
    exec(compile(src.read_text(encoding="utf-8"), str(src), "exec"), ns)
    ns["_SG_LOOKUP_DELAY"] = 0
    return ns, redis, sent


def run(ns, client, assistant=200):
    return asyncio.run(ns["jk_ensure_assist_dev_group"](client, assistant))


class StorageGroupOnceTests(unittest.TestCase):
    def test_saved_group_reused_after_cache_warmup(self):
        ns, redis, _ = _runtime()
        redis.set("b:AssistDevGroup", 321)
        client = FakeClient(dialogs=[SimpleNamespace(id=321, title="جروب تخزين ومطور X")])
        self.assertEqual(run(ns, client), 321)
        self.assertEqual(client.created, 0)

    def test_group_found_by_saved_invite_link(self):
        ns, redis, _ = _runtime()
        redis.set("b:AssistDevGroup", 321)
        redis.set("b:AssistOwnerInviteLink", "https://t.me/+old")
        redis.set("b:AssistOwnerInviteGroup", 321)
        client = FakeClient(joinable=("https://t.me/+old", 321))
        self.assertEqual(run(ns, client, 999), 321)
        self.assertEqual(client.created, 0)
        self.assertEqual(client.joined, 1)

    def test_group_found_by_title_when_keys_lost(self):
        ns, redis, _ = _runtime()
        client = FakeClient(dialogs=[SimpleNamespace(id=555, title="Other"),
                                     SimpleNamespace(id=777, title="جروب تخزين ومطور Bot Lola")])
        self.assertEqual(run(ns, client), 777)
        self.assertEqual(client.created, 0)
        self.assertEqual(redis.get("b:AssistDevGroup"), "777")

    def test_temporary_problem_creates_nothing(self):
        ns, redis, _ = _runtime()
        redis.set("b:AssistDevGroup", 321)
        client = FakeClient(fail_all=FloodWait("wait"))
        self.assertIsNone(run(ns, client))
        self.assertEqual(client.created, 0)
        self.assertEqual(redis.get("b:AssistDevGroup"), "321")

    def test_missing_group_creates_exactly_one_even_if_retried(self):
        ns, redis, _ = _runtime()
        client = FakeClient()
        first = run(ns, client)
        redis.delete("b:AssistDevGroup")              # simulate a bad follow-up state
        self.assertIsNone(run(ns, client))            # guard blocks a second group
        self.assertEqual(client.created, 1)
        self.assertEqual(first, 9001)

    def test_setup_notice_never_leaks(self):
        ns, redis, _ = _runtime()
        ns["JK_ASSIST_GROUP_NOTICE"] = "UserPrivacyRestricted"
        redis.set("b:AssistDevGroup", 321)
        client = FakeClient(dialogs=[SimpleNamespace(id=321, title="جروب تخزين ومطور X")])
        run(ns, client)
        self.assertEqual(ns["JK_ASSIST_GROUP_NOTICE"], "")

    def test_invite_sent_once_across_boots(self):
        ns, redis, sent = _runtime()
        redis.set("b:AssistDevGroup", 321)
        redis.set("b:AssistOwnerInviteLink", "https://t.me/+a")
        redis.set("b:AssistOwnerInviteGroup", 321)
        for _ in range(4):
            ns["sg_deliver_owner_invite"]()
        self.assertEqual(len(sent), 1)

    def test_old_24h_flag_also_blocks_resend(self):
        ns, redis, sent = _runtime()
        redis.set("b:AssistDevGroup", 321)
        redis.set("b:AssistOwnerInviteLink", "https://t.me/+a")
        redis.set("b:AssistOwnerInviteGroup", 321)
        redis.set("b:AssistOwnerInviteSent:321", 1, ex=100)
        ns["sg_deliver_owner_invite"]()
        self.assertEqual(sent, [])

    def test_failed_delivery_is_retried_once_via_pending(self):
        ns, redis, sent = _runtime()
        redis.set("b:AssistDevGroup", 321)
        redis.set("b:AssistOwnerInviteLink", "https://t.me/+a")
        redis.set("b:AssistOwnerInviteGroup", 321)
        ns["app"].fail = True
        ns["sg_deliver_owner_invite"]()
        self.assertEqual(redis.get("b:AssistOwnerInvitePending"), "https://t.me/+a")
        ns["app"].fail = False
        self.assertTrue(ns["sg_claim_invite"](321))   # the private-message handler claims it
        self.assertFalse(ns["sg_claim_invite"](321))  # nobody else can send it again


if __name__ == "__main__":
    unittest.main()
