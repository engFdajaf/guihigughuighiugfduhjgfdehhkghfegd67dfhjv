import os
import unittest
from types import SimpleNamespace as NS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "bot", "parts", "74_group_fsub.py")

GROUP = -1001000000001
CHANNEL = -1001000000009


class StopPropagation(Exception):
    pass


class Store(dict):
    def get(self, key, default=None):
        return dict.get(self, key, default)

    def set(self, key, value, ex=None, **kw):
        self[key] = value

    def delete(self, *keys):
        for k in keys:
            self.pop(k, None)


class Kb:
    def __init__(self, rows):
        self.rows = rows


class Btn:
    def __init__(self, text, url=None, **kw):
        self.text, self.url = text, url


class Msg:
    _n = 100

    def __init__(self, text="", uid=10, chat=GROUP, bot=False, reply_to=None, new_members=None, service=False):
        Msg._n += 1
        self.id = Msg._n
        self.text = text
        self.from_user = NS(id=uid, is_bot=bot)
        self.chat = NS(id=chat)
        self.reply_to_message = NS(id=reply_to) if reply_to else None
        self.new_chat_members = new_members
        self.left_chat_member = None
        self.service = service
        self.empty = False
        self.replies = []
        self.deleted = False

    def reply(self, text, quote=False, **kw):
        Msg._n += 1
        self.replies.append(text)
        return NS(id=Msg._n)

    def delete(self):
        self.deleted = True

    def stop_propagation(self):
        raise StopPropagation()


class Client:
    def __init__(self):
        self.me = NS(id=100)
        self.members = {}        # (chat, uid) -> (status, privileges dict)
        self.chats = {}          # ref -> chat
        self.sent = []
        self.deleted = []
        self.error = None
        self._n = 5000

    def set_member(self, chat, uid, status, **privs):
        self.members[(chat, uid)] = (status, privs)

    def get_chat_member(self, chat, uid):
        if self.error and chat == CHANNEL and uid != self.me.id:
            raise Exception(self.error)
        if (chat, uid) not in self.members:
            raise Exception("USER_NOT_PARTICIPANT")
        status, privs = self.members[(chat, uid)]
        return NS(status=NS(name=status), privileges=NS(**privs) if privs else None, is_member=True)

    def get_chat(self, ref):
        if ref not in self.chats:
            raise Exception("USERNAME_NOT_OCCUPIED")
        return self.chats[ref]

    def send_message(self, chat, text, reply_markup=None, **kw):
        self._n += 1
        self.sent.append((chat, text, reply_markup))
        return NS(id=self._n)

    def delete_messages(self, chat, mid):
        self.deleted.append((chat, mid))


def load(admins=(), plan="paid"):
    ns = {
        "app": NS(on_message=lambda *a, **k: (lambda f: f), on_chat_member_updated=lambda *a, **k: (lambda f: f)),
        "filters": NS(group=1, text=1),
        "r": Store(),
        "hmshelp": "1",
        "RUNTIME_CONFIG": {"plan": plan},
        "PROGRAMMER_ID": 999,
        "get_bot_name": lambda: "لولة",
        "InlineKeyboardMarkup": Kb,
        "InlineKeyboardButton": Btn,
        "admin_pls": lambda u, c: u in admins,
    }
    with open(SRC, encoding="utf-8") as fh:
        exec(compile(fh.read(), SRC, "exec"), ns)
    return ns


def fresh_client(bot_admin=True, delete_right=True):
    c = Client()
    if bot_admin:
        c.set_member(GROUP, 100, "ADMINISTRATOR", can_delete_messages=delete_right)
    c.chats["@VIP_C21"] = NS(id=CHANNEL, type=NS(name="CHANNEL"), title="VIP", username="VIP_C21", invite_link=None)
    c.set_member(CHANNEL, 100, "ADMINISTRATOR", can_invite_users=True)
    return c


def cmd(ns, c, m):
    """ينفذ handler الاوامر ويرجع (الردود، هل اتوقف الانتشار)."""
    try:
        ns["jk74_group_cmd"](c, m)
    except StopPropagation:
        return m.replies, True
    return m.replies, False


def gate(ns, c, m):
    try:
        ns["jk74_gate"](c, m)
    except StopPropagation:
        return True
    return False


def enable(ns, c, uid=10, link="https://t.me/VIP_C21"):
    m = Msg("تفعيل الاشتراك", uid)
    cmd(ns, c, m)
    prompt_id = ns["JK74_WAIT"][(GROUP, uid)][1]
    return cmd(ns, c, Msg(link, uid, reply_to=prompt_id))


class EnableFlow(unittest.TestCase):
    def test_like_reference_bot(self):
        ns, c = load(admins=(10,)), fresh_client()
        replies, stopped = cmd(ns, c, Msg("تفعيل الاشتراك", 10))
        self.assertEqual(replies, ["ارسل رابط القناة الان"])
        self.assertTrue(stopped)
        replies, stopped = enable(ns, c)
        self.assertEqual(replies, ["تم تفعيل الاشتراك الاجباري بنجاح ."])
        self.assertTrue(stopped)
        cfg = ns["jk74_cfg"](GROUP)
        self.assertEqual((cfg["id"], cfg["link"], cfg["by"]), (CHANNEL, "https://t.me/VIP_C21", 10))
        self.assertNotIn((GROUP, 10), ns["JK74_WAIT"])

    def test_channel_without_bot_admin(self):
        ns, c = load(admins=(10,)), fresh_client()
        c.members.pop((CHANNEL, 100))
        replies, stopped = enable(ns, c)
        self.assertEqual(replies, ["يجب ان تقوم بترقيه البوت مشرف في القناه"])
        self.assertTrue(stopped)
        self.assertIsNone(ns["jk74_cfg"](GROUP))
        # الريفرنس: لازم يرجع يكتب «تفعيل الاشتراك» من الاول
        self.assertNotIn((GROUP, 10), ns["JK74_WAIT"])

    def test_bot_only_member_of_channel_is_not_enough(self):
        ns, c = load(admins=(10,)), fresh_client()
        c.set_member(CHANNEL, 100, "MEMBER")
        self.assertEqual(enable(ns, c)[0], ["يجب ان تقوم بترقيه البوت مشرف في القناه"])

    def test_regular_member_denied(self):
        ns, c = load(admins=(10,)), fresh_client()
        replies, stopped = cmd(ns, c, Msg("تفعيل الاشتراك", 77))
        self.assertEqual(replies, ["انت لا تملك الصلاحيه لفعل هذا ✨"])
        self.assertTrue(stopped)
        self.assertNotIn((GROUP, 77), ns["JK74_WAIT"])

    def test_bot_without_group_rights(self):
        for kwargs in ({"bot_admin": False}, {"delete_right": False}):
            ns, c = load(admins=(10,)), fresh_client(**kwargs)
            replies, stopped = cmd(ns, c, Msg("تفعيل الاشتراك", 10))
            self.assertEqual(replies, ["انا لا امتلك الصلاحيات الكافيه للقيام بذلك ✨"], kwargs)
            self.assertTrue(stopped)
            self.assertNotIn((GROUP, 10), ns["JK74_WAIT"])

    def test_bad_links(self):
        ns, c = load(admins=(10,)), fresh_client()
        c.chats["@someone"] = NS(id=555, type=NS(name="PRIVATE"), title=None, username="someone", invite_link=None)
        c.chats[GROUP] = NS(id=GROUP, type=NS(name="SUPERGROUP"), title="g", username=None, invite_link=None)
        self.assertEqual(enable(ns, c, link="https://t.me/nothere")[0], ["لم يتم العثور على القناة ✨ تأكد من الرابط"])
        self.assertEqual(enable(ns, c, link="@someone")[0], ["هذا حساب عضو وليس قناة ✨ ارسل رابط القناة الان"])
        self.assertEqual(enable(ns, c, link=str(GROUP))[0], ["لا يمكن ربط الجروب بنفسه ✨"])
        self.assertIsNone(ns["jk74_cfg"](GROUP))

    def test_wrong_text_reply_to_prompt_keeps_waiting(self):
        ns, c = load(admins=(10,)), fresh_client()
        cmd(ns, c, Msg("تفعيل الاشتراك", 10))
        pid = ns["JK74_WAIT"][(GROUP, 10)][1]
        replies, stopped = cmd(ns, c, Msg("مش رابط", 10, reply_to=pid))
        self.assertEqual(replies, ["الرابط غير صحيح ✨ ارسل رابط القناة الان"])
        self.assertTrue(stopped)
        self.assertEqual(cmd(ns, c, Msg("@VIP_C21", 10, reply_to=pid))[0], ["تم تفعيل الاشتراك الاجباري بنجاح ."])

    def test_unrelated_message_while_waiting_passes_through(self):
        ns, c = load(admins=(10,)), fresh_client()
        cmd(ns, c, Msg("تفعيل الاشتراك", 10))
        m = Msg("ايدي", 10)
        self.assertEqual(cmd(ns, c, m), ([], False))
        self.assertNotIn((GROUP, 10), ns["JK74_WAIT"])

    def test_link_from_other_user_is_ignored(self):
        ns, c = load(admins=(10, 11)), fresh_client()
        cmd(ns, c, Msg("تفعيل الاشتراك", 10))
        self.assertEqual(cmd(ns, c, Msg("https://t.me/VIP_C21", 11)), ([], False))
        self.assertIn((GROUP, 10), ns["JK74_WAIT"])

    def test_cancel_and_expiry(self):
        ns, c = load(admins=(10,)), fresh_client()
        cmd(ns, c, Msg("تفعيل الاشتراك", 10))
        self.assertEqual(cmd(ns, c, Msg("الغاء", 10))[0], ["تم الالغاء"])
        cmd(ns, c, Msg("تفعيل الاشتراك", 10))
        ns["JK74_WAIT"][(GROUP, 10)] = (0, 1)
        self.assertEqual(cmd(ns, c, Msg("https://t.me/VIP_C21", 10)), ([], False))

    def test_private_channel_needs_invite_link(self):
        ns, c = load(admins=(10,)), fresh_client()
        c.chats[-1001000000007] = NS(id=-1001000000007, type=NS(name="CHANNEL"), title="p", username=None, invite_link=None)
        c.set_member(-1001000000007, 100, "ADMINISTRATOR")
        self.assertEqual(enable(ns, c, link="-1001000000007")[0], ["القناة خاصة ✨ ارسل رابط الدعوة الخاص بها (t.me/+...)"])
        pid = ns["JK74_WAIT"][(GROUP, 10)][1]
        c.chats["https://t.me/+abcDEF123"] = c.chats[-1001000000007]
        self.assertEqual(cmd(ns, c, Msg("https://t.me/+abcDEF123", 10, reply_to=pid))[0],
                         ["تم تفعيل الاشتراك الاجباري بنجاح ."])
        self.assertEqual(ns["jk74_cfg"](GROUP)["link"], "https://t.me/+abcDEF123")

    def test_command_variants(self):
        ns = load()
        for t in ("تفعيل الاشتراك", "تفعيل الاشتراك الإجباري", "  تفعيل   الاشتراك ", "لولة تفعيل الاشتراك"):
            self.assertEqual(ns["jk74_cmd"](t), "on", t)
        for t in ("تعطيل الاشتراك", "تعطيل الاشتراك الاجباري"):
            self.assertEqual(ns["jk74_cmd"](t), "off", t)
        for t in ("تفعيل الاشتراك للجميع", "عايز اعطل الاشتراك", "", "قفل الروابط"):
            self.assertIsNone(ns["jk74_cmd"](t), t)

    def test_ref_parsing(self):
        p = load()["jk74_parse_ref"]
        self.assertEqual(p("https://t.me/VIP_C21"), ("name", "VIP_C21"))
        self.assertEqual(p("t.me/VIP_C21/55"), ("name", "VIP_C21"))
        self.assertEqual(p("@VIP_C21"), ("name", "VIP_C21"))
        self.assertEqual(p("https://t.me/+AbC-12_x"), ("invite", "https://t.me/+AbC-12_x"))
        self.assertEqual(p("https://t.me/c/1234567890/5"), ("id", -1001234567890))
        self.assertEqual(p("-1001234567890"), ("id", -1001234567890))
        for bad in ("", "كلام عادي", "مرحبا", "@ab"):
            self.assertIsNone(p(bad), bad)

    def test_free_plan_works_by_default(self):
        ns, c = load(admins=(10,), plan="free"), fresh_client()
        sent, stopped = cmd(ns, c, Msg("تفعيل الاشتراك", 10))
        self.assertEqual((sent, stopped), (["ارسل رابط القناة الان"], True))

    def test_free_plan_untouched_when_switched_off(self):
        os.environ["JK_GROUP_FSUB_FREE"] = "0"
        try:
            ns, c = load(admins=(10,), plan="free"), fresh_client()
            self.assertEqual(cmd(ns, c, Msg("تفعيل الاشتراك", 10)), ([], False))
            self.assertEqual(cmd(ns, c, Msg("تعطيل الاشتراك", 10)), ([], False))
        finally:
            os.environ.pop("JK_GROUP_FSUB_FREE", None)


class DisableFlow(unittest.TestCase):
    def test_disable(self):
        ns, c = load(admins=(10,)), fresh_client()
        enable(ns, c)
        replies, stopped = cmd(ns, c, Msg("تعطيل الاشتراك", 10))
        self.assertEqual(replies, ["تم تعطيل الاشتراك الاجباري بنجاح ."])
        self.assertTrue(stopped)
        self.assertIsNone(ns["jk74_cfg"](GROUP))
        self.assertEqual(cmd(ns, c, Msg("تعطيل الاشتراك", 10))[0], ["تم تعطيل الاشتراك الاجباري بنجاح ."])

    def test_member_cannot_disable(self):
        ns, c = load(admins=(10,)), fresh_client()
        enable(ns, c)
        self.assertEqual(cmd(ns, c, Msg("تعطيل الاشتراك", 77))[0], ["انت لا تملك الصلاحيه لفعل هذا ✨"])
        self.assertIsNotNone(ns["jk74_cfg"](GROUP))

    def test_show_channel(self):
        ns, c = load(admins=(10,)), fresh_client()
        self.assertEqual(cmd(ns, c, Msg("قناة الاشتراك", 10)), ([], False))      # مفيش: القديم يرد
        enable(ns, c)
        self.assertEqual(cmd(ns, c, Msg("قناة الاشتراك", 10))[0], ["قناة الاشتراك هي ( https://t.me/VIP_C21 )"])


class Gate(unittest.TestCase):
    def setUp(self):
        self.ns, self.c = load(admins=(10,)), fresh_client()
        enable(self.ns, self.c)
        self.c.sent.clear()

    def test_non_subscriber_deleted_and_prompted(self):
        m = Msg("صباح الخير", 50)
        self.assertTrue(gate(self.ns, self.c, m))
        self.assertTrue(m.deleted)
        chat, text, kb = self.c.sent[-1]
        self.assertEqual(chat, GROUP)
        self.assertEqual(text, "🚦 يجب ان تشترك في القناة :\n« https://t.me/VIP_C21 »")
        self.assertEqual((kb.rows[0][0].text, kb.rows[0][0].url), ("🚦 اضغط هنا للأشتراك القناة", "https://t.me/VIP_C21"))

    def test_subscriber_untouched(self):
        self.c.set_member(CHANNEL, 50, "MEMBER")
        m = Msg("صباح الخير", 50)
        self.assertFalse(gate(self.ns, self.c, m))
        self.assertFalse(m.deleted)
        self.assertEqual(self.c.sent, [])

    def test_restricted_but_member(self):
        self.c.set_member(CHANNEL, 50, "RESTRICTED")
        self.assertFalse(gate(self.ns, self.c, Msg("هلا", 50)))

    def test_admin_exempt_even_if_not_subscribed(self):
        m = Msg("هلا", 10)
        self.assertFalse(gate(self.ns, self.c, m))
        self.assertFalse(m.deleted)
        self.assertEqual(self.c.sent, [])
        # تاني مرة من الكاش من غير اي سؤال لتليجرام
        self.c.error = "SHOULD NOT BE ASKED"
        self.assertFalse(gate(self.ns, self.c, Msg("هلا", 10)))

    def test_bots_and_anonymous_ignored(self):
        self.assertFalse(gate(self.ns, self.c, Msg("x", 50, bot=True)))
        anon = Msg("x", 50)
        anon.from_user = None
        self.assertFalse(gate(self.ns, self.c, anon))

    def test_prompt_throttled_per_user(self):
        m1, m2 = Msg("1", 50), Msg("2", 50)
        gate(self.ns, self.c, m1)
        gate(self.ns, self.c, m2)
        self.assertTrue(m1.deleted and m2.deleted)             # كل الرسايل بتتمسح
        self.assertEqual(len(self.c.sent), 1)                  # لكن تنبيه واحد
        # بعد المهلة: تنبيه جديد ويمسح القديم
        key = (GROUP, 50)
        t, mid = self.ns["JK74_LAST_PROMPT"][key]
        self.ns["JK74_LAST_PROMPT"][key] = (t - 60, mid)
        gate(self.ns, self.c, Msg("3", 50))
        self.assertEqual(len(self.c.sent), 2)
        self.assertIn((GROUP, mid), self.c.deleted)

    def test_unverifiable_fails_open_with_hourly_notice(self):
        self.c.error = "CHAT_ADMIN_REQUIRED"
        m = Msg("هلا", 50)
        self.assertFalse(gate(self.ns, self.c, m))
        self.assertFalse(m.deleted)
        self.assertEqual([s[1] for s in self.c.sent], ["يجب ان تقوم بترقيه البوت مشرف في القناه"])
        gate(self.ns, self.c, Msg("تاني", 51))
        self.assertEqual(len(self.c.sent), 1)                  # مرة في الساعة

    def test_other_errors_fail_open_silently(self):
        self.c.error = "FLOOD_WAIT_X"
        m = Msg("هلا", 50)
        self.assertFalse(gate(self.ns, self.c, m))
        self.assertFalse(m.deleted)
        self.assertEqual(self.c.sent, [])

    def test_join_prompts_without_deleting(self):
        m = Msg("", 50, new_members=[NS(id=50, is_bot=False), NS(id=60, is_bot=True)], service=True)
        self.assertFalse(gate(self.ns, self.c, m))
        self.assertFalse(m.deleted)
        self.assertEqual(len(self.c.sent), 1)
        # ادمن ينضم او مشترك: مفيش تنبيه
        self.c.sent.clear()
        self.c.set_member(CHANNEL, 51, "MEMBER")
        gate(self.ns, self.c, Msg("", 51, new_members=[NS(id=51, is_bot=False)], service=True))
        gate(self.ns, self.c, Msg("", 10, new_members=[NS(id=10, is_bot=False)], service=True))
        self.assertEqual(self.c.sent, [])

    def test_other_service_messages_ignored(self):
        self.assertFalse(gate(self.ns, self.c, Msg("", 50, service=True)))
        self.assertEqual(self.c.sent, [])

    def test_group_without_config_or_free_plan(self):
        other = Msg("هلا", 50, chat=-2002)
        self.assertFalse(gate(self.ns, self.c, other))
        self.assertFalse(other.deleted)
        self.ns["RUNTIME_CONFIG"]["plan"] = "free"
        os.environ["JK_GROUP_FSUB_FREE"] = "0"
        try:
            m = Msg("هلا", 50)
            self.assertFalse(gate(self.ns, self.c, m))
            self.assertFalse(m.deleted)
        finally:
            os.environ.pop("JK_GROUP_FSUB_FREE", None)

    def test_disabled_group_not_gated(self):
        cmd(self.ns, self.c, Msg("تعطيل الاشتراك", 10))
        m = Msg("هلا", 50)
        self.assertFalse(gate(self.ns, self.c, m))
        self.assertFalse(m.deleted)

    def test_subscribe_event_removes_prompt(self):
        gate(self.ns, self.c, Msg("هلا", 50))
        mid = self.ns["JK74_LAST_PROMPT"][(GROUP, 50)][1]
        upd = NS(chat=NS(id=CHANNEL), old_chat_member=NS(user=NS(id=50), status=NS(name="LEFT")),
                 new_chat_member=NS(user=NS(id=50), status=NS(name="MEMBER")))
        self.ns["jk74_member_event"](self.c, upd)
        self.assertIn((GROUP, mid), self.c.deleted)
        # ولما يخرج: التأكيد بيتمسح فورا
        self.assertIn((CHANNEL, 50), self.ns["JK74_OK"])
        left = NS(chat=NS(id=CHANNEL), old_chat_member=NS(user=NS(id=50), status=NS(name="MEMBER")),
                  new_chat_member=NS(user=NS(id=50), status=NS(name="LEFT")))
        self.ns["jk74_member_event"](self.c, left)
        self.assertNotIn((CHANNEL, 50), self.ns["JK74_OK"])

    def test_member_who_left_is_caught_after_cache(self):
        self.c.set_member(CHANNEL, 50, "MEMBER")
        self.assertFalse(gate(self.ns, self.c, Msg("هلا", 50)))
        self.c.members.pop((CHANNEL, 50))
        self.ns["JK74_OK"][(CHANNEL, 50)] -= 120               # عدّى الكاش
        m = Msg("هلا", 50)
        self.assertTrue(gate(self.ns, self.c, m))
        self.assertTrue(m.deleted)

    def test_events_for_unknown_chats_ignored(self):
        upd = NS(chat=NS(id=-555), old_chat_member=None,
                 new_chat_member=NS(user=NS(id=50), status=NS(name="MEMBER")))
        self.ns["jk74_member_event"](self.c, upd)
        self.assertNotIn((-555, 50), self.ns["JK74_OK"])


class Wording(unittest.TestCase):
    def test_rewrites(self):
        rw = load()["jk74_rewrite"]
        self.assertEqual(rw("البوت نفسه محتاج صلاحية إضافة مشرفين عشان ينزله 🎸"),
                         "انا لا امتلك الصلاحيات الكافيه للقيام بذلك ✨")
        self.assertEqual(rw("✨ لا املك الصلاحيه لفعل هذا"), "انا لا امتلك الصلاحيات الكافيه للقيام بذلك ✨")
        self.assertEqual(rw("ما قدرت انزل العضو من الادمن\nلازم اكون انا اللي رافعه ومعايا صلاحية اضافة المشرفين"),
                         "لا يمكنني تنزيل هذا المستخدم من قائمه المشرفين ✨")
        for other in ("تم تنزيل العضو من الادمن بنجاح ✅", "العضو مو ادمن من قبل", "", None, 5):
            self.assertIsNone(rw(other), other)

    def test_wrapper_rewrites_reply(self):
        ns = load()
        seen = []

        class FakeMessage:
            def reply(self, text=None, *a, **k):
                seen.append(text)

            def reply_text(self, text=None, *a, **k):
                seen.append(text)

        ns["jk74_install"](FakeMessage)
        ns["jk74_install"](FakeMessage)                        # مرتين: مفيش تغليف مضاعف
        FakeMessage().reply("✨ لا املك الصلاحيه لفعل هذا", quote=True)
        FakeMessage().reply(text="ما قدرت انزل العضو من الادمن\nلازم اكون انا اللي رافعه ومعايا صلاحية اضافة المشرفين")
        FakeMessage().reply_text("تم تنزيل العضو من الادمن بنجاح ✅")
        self.assertEqual(seen, ["انا لا امتلك الصلاحيات الكافيه للقيام بذلك ✨",
                                "لا يمكنني تنزيل هذا المستخدم من قائمه المشرفين ✨",
                                "تم تنزيل العضو من الادمن بنجاح ✅"])


if __name__ == "__main__":
    unittest.main()
