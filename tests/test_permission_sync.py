import ast
import unittest
from pathlib import Path
from types import SimpleNamespace


class PermissionSyncTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1]
        source = root / "bot" / "parts" / "28_permission_sync.py"
        cls.group_fields = (
            "can_change_info", "can_delete_messages", "can_restrict_members",
            "can_invite_users", "can_pin_messages", "can_manage_video_chats",
            "can_promote_members",
        )
        cls.channel_fields = (
            "can_change_info", "can_post_messages", "can_edit_messages", "can_delete_messages",
            "can_invite_users", "can_restrict_members", "can_manage_video_chats",
            "can_promote_members",
        )
        cls.members = {}
        cls.bot_group = {field: True for field in cls.group_fields}
        cls.bot_channel = {field: True for field in cls.channel_fields}
        cls.applied = {"group": [], "channel": []}

        def group_apply(client, cid, uid, state, bot):
            cls.applied["group"].append(dict(state))
            cls.members[(cid, uid)].privileges = SimpleNamespace(**state)
            cls.members[(cid, uid)].can_be_edited = True

        def channel_apply(client, cid, uid, state, bot, by):
            cls.applied["channel"].append(dict(state))
            cls.members[(cid, uid)].privileges = SimpleNamespace(**state)
            cls.members[(cid, uid)].can_be_edited = True
            return dict(state), []

        cls.ns = {
            "JK_PROG_ID": 777,
            "JK_P_ORDER": cls.group_fields,
            "JK_CH_ORDER": cls.channel_fields,
            "ChatMemberStatus": SimpleNamespace(
                OWNER="owner", ADMINISTRATOR="administrator", MEMBER="member",
                RESTRICTED="restricted", LEFT="left", BANNED="banned",
            ),
            "jk_prog_ensure": lambda client, cid, tries=4: (True, ""),
            "jk_prog_channel_ensure": lambda client, cid: None,
            "jk_p_bot_privs": lambda client, cid: dict(cls.bot_group),
            "jk_ch_bot_privs": lambda client, cid: dict(cls.bot_channel),
            "jk_p_apply": group_apply,
            "jk_ch_apply": channel_apply,
            "jk_sync_admin": lambda *args: None,
        }
        exec(compile(source.read_text(encoding="utf-8"), str(source), "exec"), cls.ns)

    def setUp(self):
        self.members = self.__class__.members
        self.members.clear()
        self.__class__.applied["group"].clear()
        self.__class__.applied["channel"].clear()
        self.__class__.bot_group = {field: True for field in self.__class__.group_fields}
        self.__class__.bot_channel = {field: True for field in self.__class__.channel_fields}

    def _client(self, chat_id):
        members = self.members

        class Client:
            def get_chat_member(self, cid, uid):
                return members[(cid, uid)]

            def set_administrator_title(self, cid, uid, title):
                self.title = (cid, uid, title)

        return Client()

    def test_group_programmer_rights_match_bot_including_promote(self):
        cid, uid = -100, 777
        self.members[(cid, uid)] = SimpleNamespace(
            status="administrator", privileges=SimpleNamespace(**{f: False for f in self.group_fields}),
            can_be_edited=True,
        )
        client = self._client(cid)
        self.ns["jk_prog_ensure"](client, cid, 1)
        self.assertEqual(self.applied["group"][-1], self.bot_group)
        self.assertEqual(client.title, (cid, uid, "مبرمج السورس"))

    def test_channel_programmer_rights_match_bot_including_promote(self):
        cid, uid = -200, 777
        self.members[(cid, uid)] = SimpleNamespace(
            status="administrator", privileges=SimpleNamespace(**{f: False for f in self.channel_fields}),
            can_be_edited=True,
        )
        client = self._client(cid)
        self.ns["jk_prog_channel_ensure"](client, cid)
        self.assertEqual(self.applied["channel"][-1], self.bot_channel)
        self.assertTrue(self.members[(cid, uid)].privileges.can_promote_members)
        self.assertEqual(client.title, (cid, uid, "مبرمج السورس"))

    def test_no_promotion_when_bot_cannot_promote(self):
        cid, uid = -300, 777
        self.__class__.bot_channel["can_promote_members"] = False
        self.members[(cid, uid)] = SimpleNamespace(
            status="administrator", privileges=SimpleNamespace(**{f: False for f in self.channel_fields}),
            can_be_edited=True,
        )
        self.ns["jk_prog_channel_ensure"](self._client(cid), cid)
        self.assertEqual(self.applied["channel"], [])

    def test_channel_username_is_resolved_to_numeric_id(self):
        root = Path(__file__).resolve().parents[1]
        source = (root / "bot" / "parts" / "23_channel_admins.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        fn = next(node for node in tree.body
                  if isinstance(node, ast.FunctionDef) and node.name == "jk_ch_resolve_user_id")
        module = ast.Module(body=[fn], type_ignores=[])
        ns = {}
        exec(compile(module, "23_channel_admins.py", "exec"), ns)

        class Resolver:
            def get_users(self, username):
                self.seen = username
                return SimpleNamespace(id=123456789)

        resolver = Resolver()
        self.assertEqual(ns["jk_ch_resolve_user_id"](resolver, "@channeluser"), 123456789)
        self.assertEqual(resolver.seen, "@channeluser")
        self.assertEqual(ns["jk_ch_resolve_user_id"](resolver, "123456789"), 123456789)


if __name__ == "__main__":
    unittest.main()
