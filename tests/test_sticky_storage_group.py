import asyncio
import unittest
from pathlib import Path
from types import SimpleNamespace


class FakeRedis:
    def __init__(self):
        self.data = {}

    def get(self, key):
        return self.data.get(key)

    def set(self, key, value):
        self.data[key] = value

    def delete(self, *keys):
        for key in keys:
            self.data.pop(key, None)


class StickyStorageGroupTests(unittest.TestCase):
    def _runtime(self, initial_group=None, initial_account=None):
        redis = FakeRedis()
        group_key = "bot-test:AssistDevGroup"
        account_key = "bot-test:AssistDevGroupAccount"
        if initial_group is not None:
            redis.set(group_key, initial_group)
        if initial_account is not None:
            redis.set(account_key, initial_account)

        async def legacy_setup(client, assistant_id):
            saved = redis.get(group_key)
            account = redis.get(account_key)
            if saved and int(account or 0) == int(assistant_id):
                await client.get_chat(int(saved))
                return int(saved)
            client.created += 1
            new_id = 900 + client.created
            redis.set(group_key, new_id)
            redis.set(account_key, assistant_id)
            return new_id

        namespace = {
            "hmshelp": "bot-test",
            "r": redis,
            "JK_ASSIST_GROUP_NOTICE": "",
            "JK_ASSIST_OWNER_INVITE": {"link": "old", "group": 654},
            "jk_ensure_assist_dev_group": legacy_setup,
        }
        root = Path(__file__).resolve().parents[1]
        source = root / "bot" / "parts" / "28_permission_sync.py"
        exec(compile(source.read_text(encoding="utf-8"), str(source), "exec"), namespace)
        namespace["_PS_LOOKUP_DELAY"] = 0
        return namespace, redis, group_key, account_key

    def test_existing_group_is_reused_after_assistant_account_change(self):
        namespace, redis, group_key, account_key = self._runtime(321, 100)

        class Client:
            def __init__(self):
                self.calls = 0
                self.created = 0
                self.accessible = True

            async def get_chat(self, chat_id):
                self.calls += 1
                if not self.accessible:
                    raise RuntimeError("not accessible")
                return SimpleNamespace(id=chat_id)

        client = Client()
        result = asyncio.run(namespace["jk_ensure_assist_dev_group"](client, 200))
        self.assertEqual(result, 321)
        self.assertEqual(client.created, 0)
        self.assertEqual(client.calls, 1)  # subsequent legacy lookup uses the pinned result
        self.assertEqual(redis.get(group_key), 321)
        self.assertEqual(redis.get(account_key), 200)

    def test_unavailable_saved_group_gets_replaced_without_error(self):
        namespace, redis, group_key, account_key = self._runtime(654, 100)

        class Client:
            created = 0

            async def get_chat(self, chat_id):
                raise RuntimeError("CHANNEL_INVALID")

        client = Client()
        result = asyncio.run(namespace["jk_ensure_assist_dev_group"](client, 200))
        self.assertEqual(result, 901)                       # جروب جديد اتعمل
        self.assertEqual(client.created, 1)
        self.assertEqual(redis.get(group_key), 901)
        self.assertEqual(redis.get(account_key), 200)
        self.assertEqual(namespace["JK_ASSIST_GROUP_NOTICE"], "")   # من غير رسالة خطأ
        self.assertEqual(namespace["JK_ASSIST_OWNER_INVITE"], {"link": "", "group": 0})

    def test_temporary_telegram_trouble_never_creates_a_group(self):
        namespace, redis, group_key, _ = self._runtime(654, 100)

        class FloodWait(Exception):
            pass

        class Client:
            created = 0

            async def get_chat(self, chat_id):
                raise FloodWait("slow down")

        client = Client()
        result = asyncio.run(namespace["jk_ensure_assist_dev_group"](client, 100))
        self.assertIsNone(result)
        self.assertEqual(client.created, 0)
        self.assertEqual(redis.get(group_key), 654)          # القديم محفوظ
        self.assertEqual(namespace["JK_ASSIST_GROUP_NOTICE"], "")

    def test_lookup_that_recovers_on_retry_keeps_the_group(self):
        namespace, redis, group_key, _ = self._runtime(654, 100)

        class Client:
            created = 0
            n = 0

            async def get_chat(self, chat_id):
                Client.n += 1
                if Client.n == 1:
                    raise RuntimeError("PEER_ID_INVALID")
                return SimpleNamespace(id=chat_id)

        client = Client()
        result = asyncio.run(namespace["jk_ensure_assist_dev_group"](client, 100))
        self.assertEqual(result, 654)
        self.assertEqual(client.created, 0)

    def test_first_time_setup_can_create_the_initial_group(self):
        namespace, _, _, _ = self._runtime()

        class Client:
            created = 0

            async def get_chat(self, chat_id):
                return SimpleNamespace(id=chat_id)

        client = Client()
        result = asyncio.run(namespace["jk_ensure_assist_dev_group"](client, 200))
        self.assertEqual(result, 901)
        self.assertEqual(client.created, 1)


if __name__ == "__main__":
    unittest.main()
