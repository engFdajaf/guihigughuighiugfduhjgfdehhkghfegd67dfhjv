import unittest
from pathlib import Path
from types import SimpleNamespace


class _FakeFilters:
    def __init__(self):
        self.group = self
        self.text = self
        self.caption = self

    def __and__(self, other):
        return self

    def __or__(self, other):
        return self

    def regex(self, pattern):
        return self


class _FakeApp:
    def on_message(self, *args, **kwargs):
        return lambda fn: fn

    def on_callback_query(self, *args, **kwargs):
        return lambda fn: fn

    def on_chat_member_updated(self, *args, **kwargs):
        return lambda fn: fn


class _FakeRedis:
    def __init__(self):
        self.values = {}

    def get(self, key):
        return self.values.get(key)


class StopPropagation(Exception):
    pass


class RolePolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = Path(__file__).resolve().parents[1] / "bot" / "parts" / "27_role_policy.py"
        cls.ns = {
            "app": _FakeApp(),
            "filters": _FakeFilters(),
            "r": _FakeRedis(),
            "hmshelp": "testbot",
            "botUsername": "botname",
            "get_bot_name": lambda: "BotName",
            "owner_pls": lambda uid, cid: False,
            "PROGRAMMER_ID": 999,
            "RUNTIME_CONFIG": {"plan": "free", "owner_id": 100},
        }
        exec(compile(source.read_text(encoding="utf-8"), str(source), "exec"), cls.ns)

    def test_manager_music_allowlist(self):
        fn = self.ns["_rp_is_music_command"]
        msg = type("Message", (), {"reply_to_message": None})()
        self.assertTrue(fn("شغل عمرو دياب", msg))
        self.assertTrue(fn("ايقاف مؤقت", msg))
        self.assertTrue(fn("قائمة التشغيل", msg))
        self.assertFalse(fn("تفعيل الموسيقى", msg))
        self.assertFalse(fn("بحث عمرو دياب", msg))
        self.assertFalse(fn("تشغيل مخصص", msg))

    def test_manager_mute_allowlist(self):
        fn = self.ns["_rp_is_local_mute"]
        msg = type("Message", (), {"reply_to_message": None})()
        self.assertTrue(fn("كتم", msg))
        self.assertTrue(fn("كتم @username", msg))
        self.assertTrue(fn("كتم 123456789", msg))
        self.assertFalse(fn("كتم عام @username", msg))
        self.assertFalse(fn("الغاء الكتم", msg))

    def test_admin_commands_are_recognized(self):
        fn = self.ns["_rp_is_admin_command"]
        for text in ("رفع مدير @user", "قفل الروابط", "تعطيل الموسيقى", "مسح التحذيرات"):
            with self.subTest(text=text):
                self.assertTrue(fn(text))
        self.assertFalse(fn("مساء الخير يا جماعة"))

    def test_manager_role_is_chat_scoped(self):
        redis = self.ns["r"]
        redis.values["-100:rankMOD:55testbot"] = "1"
        self.assertTrue(self.ns["_rp_manager_only"](55, -100))
        self.assertFalse(self.ns["_rp_manager_only"](55, -200))

    def test_restrict_commands_are_detected(self):
        fn = self.ns["_rp_restrict_action"]
        self.assertEqual(fn("طرد @username"), "طرد")
        self.assertEqual(fn("رفع الحظر 123456"), "رفع الحظر")
        self.assertEqual(fn("/طرد@botname 123456"), "طرد")
        self.assertEqual(fn("@BotName طرد 123456"), "طرد")
        self.assertIsNone(fn("شغل اغنية"))

    def test_self_promotion_is_paid_owner_only(self):
        message = SimpleNamespace(
            from_user=SimpleNamespace(id=100, username="paidowner"),
            reply_to_message=SimpleNamespace(from_user=SimpleNamespace(id=100)),
        )
        attempt = self.ns["_rp_self_promo_attempt"]
        allowed = self.ns["_rp_self_promo_allowed"]
        self.assertTrue(attempt(None, message, "رفع ادمن"))
        self.assertFalse(allowed(100))  # Free plan owner

        self.ns["RUNTIME_CONFIG"] = {"plan": "paid", "owner_id": 100}
        self.assertTrue(allowed(100))
        self.assertFalse(allowed(200))  # Ordinary developer / group admin
        self.ns["RUNTIME_CONFIG"] = {"plan": "paid", "owner_id": 100}
        self.assertTrue(allowed(999))  # Root source programmer

    def test_free_owner_self_promotion_is_stopped_early(self):
        class FakeMessage:
            text = "رفع ادمن"
            caption = None
            chat = SimpleNamespace(id=-100)
            from_user = SimpleNamespace(id=100, username="owner", is_bot=False)
            reply_to_message = SimpleNamespace(from_user=SimpleNamespace(id=100))
            replies = []

            def reply(self, text, **kwargs):
                self.replies.append(text)

            def stop_propagation(self):
                raise StopPropagation()

        self.ns["RUNTIME_CONFIG"] = {"plan": "free", "owner_id": 100}
        message = FakeMessage()
        with self.assertRaises(StopPropagation):
            self.ns["_rp_group_message_guard"](object(), message)
        self.assertIn("مالك البوت المدفوع", message.replies[0])

    def _guard_message(self, sender_id, text, target_id):
        class FakeMessage:
            caption = None
            chat = SimpleNamespace(id=-100)
            reply_to_message = SimpleNamespace(from_user=SimpleNamespace(id=target_id))
            entities = None

            def __init__(self):
                self.text = text
                self.from_user = SimpleNamespace(id=sender_id, username="x", is_bot=False)
                self.replies = []

            def reply(self, text, **kwargs):
                self.replies.append(text)

            def stop_propagation(self):
                raise StopPropagation()

        return FakeMessage()

    def test_protection_messages_and_programmer_bypass(self):
        self.ns["RUNTIME_CONFIG"] = {"plan": "free", "owner_id": 100}
        guard = self.ns["_rp_group_message_guard"]

        # عضو عادي على صاحب البوت
        msg = self._guard_message(55, "تف", 100)
        with self.assertRaises(StopPropagation):
            guard(object(), msg)
        self.assertEqual(msg.replies, ["بسكخ ده مطور البوت روح العب بعيد 😂😂"])

        # عضو عادي على مبرمج السورس
        msg = self._guard_message(55, "حظر", 999)
        with self.assertRaises(StopPropagation):
            guard(object(), msg)
        self.assertEqual(msg.replies, ["خخخخ انت هتهزر ده مبرمج السورس ممكن يركبنا 😭"])

        # صاحب البوت نفسه على مبرمج السورس
        msg = self._guard_message(100, "تف", 999)
        with self.assertRaises(StopPropagation):
            guard(object(), msg)
        self.assertEqual(msg.replies, ["خخخخ انت هتهزر ده مبرمج السورس ممكن يركبنا 😭"])

        # مبرمج السورس على صاحب البوت: ما يتحجبش
        msg = self._guard_message(999, "تف", 100)
        guard(object(), msg)
        self.assertEqual(msg.replies, [])

    def _member(self, status, can_restrict=False):
        priv = type("Privileges", (), {"can_restrict_members": can_restrict})()
        return type("Member", (), {"status": status, "privileges": priv})()

    def _restrict_check(self, sender_id, bot_can_restrict, actor_can_restrict):
        class FakeClient:
            me = SimpleNamespace(id=7)

        members = {7: self._member("administrator", bot_can_restrict),
                   sender_id: self._member("administrator", actor_can_restrict)}
        self.ns["_rp_member"] = lambda c, cid, uid: (members[int(uid)], None)
        self.ns["_RP_NOTICE_AT"].clear()          # حد الـ3 ثواني بين اشعارين متطابقين
        message = self._guard_message(sender_id, "طرد", 55)
        message.chat = SimpleNamespace(id=-100)
        result = self.ns["_rp_check_restrict_command"](FakeClient(), message, "طرد")
        return result, message.replies

    def test_bot_without_ban_right_answers_for_itself_first(self):
        # الادمن مش واخد صلاحية حظر + البوت كمان: البوت هو اللي يرد «لا املك» مش «انت لا تملك»
        denied, replies = self._restrict_check(55, bot_can_restrict=False, actor_can_restrict=False)
        self.assertTrue(denied)
        self.assertEqual(len(replies), 1)
        self.assertIn("لا املك الصلاحيه لفعل هذا", replies[0])
        self.assertNotIn("انت لا تملك", replies[0])

    def test_programmer_never_blocked_by_own_rights(self):
        # مبرمج السورس ادمن عادي من غير صلاحية حظر والبوت واخدها: يتنفذ من غير اي رد
        denied, replies = self._restrict_check(999, bot_can_restrict=True, actor_can_restrict=False)
        self.assertFalse(denied)
        self.assertEqual(replies, [])
        # والبوت لو مش واخد الصلاحية هو اللي يرد على نفسه حتى مع المبرمج
        denied, replies = self._restrict_check(999, bot_can_restrict=False, actor_can_restrict=False)
        self.assertTrue(denied)
        self.assertIn("لا املك الصلاحيه لفعل هذا", replies[0])
        # ادمن عادي من غير صلاحية والبوت واخدها: لسه ممنوع
        denied, replies = self._restrict_check(55, bot_can_restrict=True, actor_can_restrict=False)
        self.assertTrue(denied)
        self.assertIn("انت لا تملك الصلاحيه لفعل هذا", replies[0])

    def test_only_admin_callbacks_are_blocked_for_manager(self):
        fn = self.ns["_rp_is_admin_callback"]
        self.assertTrue(fn("jkm:tg:lockKey:1:55"))
        self.assertTrue(fn("jkp:s:-100:55:99"))
        self.assertTrue(fn("unmute_123"))
        self.assertFalse(fn("jkm:ad:55"))
        self.assertFalse(fn("commands4:55"))

    def test_telegram_admin_rights_are_distinguished(self):
        fn = self.ns["_rp_has_restrict"]
        privileges = type("Privileges", (), {"can_restrict_members": False})()
        no_ban = type("Member", (), {"status": "administrator", "privileges": privileges})()
        privileges = type("Privileges", (), {"can_restrict_members": True})()
        can_ban = type("Member", (), {"status": "administrator", "privileges": privileges})()
        regular = type("Member", (), {"status": "member", "privileges": None})()
        owner = type("Member", (), {"status": "owner", "privileges": None})()
        self.assertIs(fn(no_ban), False)
        self.assertIs(fn(can_ban), True)
        self.assertIsNone(fn(regular))
        self.assertIs(fn(owner), True)

    def test_admin_without_restrict_right_is_blocked_before_handlers(self):
        class FakeClient:
            me = type("Me", (), {"id": 99})()

            def get_chat_member(self, chat_id, user_id):
                right = user_id == self.me.id
                privileges = type("Privileges", (), {"can_restrict_members": right})()
                return type("Member", (), {"status": "administrator", "privileges": privileges})()

        class FakeMessage:
            text = "طرد 123456"
            caption = None
            chat = type("Chat", (), {"id": -100})()
            from_user = type("User", (), {"id": 55, "first_name": "مشرف", "is_bot": False})()
            reply_to_message = None
            replies = []

            def reply(self, text, **kwargs):
                self.replies.append(text)

            def stop_propagation(self):
                raise StopPropagation()

        self.ns["_RP_MEMBER_CACHE"].clear()
        message = FakeMessage()
        with self.assertRaises(StopPropagation):
            self.ns["_rp_group_message_guard"](FakeClient(), message)
        self.assertTrue(message.replies)
        self.assertIn("انت لا تملك الصلاحيه لفعل هذا", message.replies[0])
        self.assertNotIn("تنبيه", message.replies[0])

    def test_mute_needs_no_ban_right_but_ban_kick_restrict_do(self):
        fn = self.ns["_rp_restrict_action"]
        for text in ("كتم", "كتم @user", "الغاء الكتم", "رفع الكتم", "مسح المكتومين"):
            with self.subTest(text=text):
                self.assertIsNone(fn(text))
        for text in ("حظر", "طرد @user", "تقييد", "الغاء الحظر", "الغاء التقييد", "مسح المحظورين"):
            with self.subTest(text=text):
                self.assertIsNotNone(fn(text))

if __name__ == "__main__":
    unittest.main()
