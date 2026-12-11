import unittest
from pathlib import Path
from types import SimpleNamespace


class StopPropagation(Exception):
    pass


class _FakeFilters:
    def __getattr__(self, name):
        return self

    def __and__(self, other):
        return self

    def __or__(self, other):
        return self


class _FakeApp:
    def on_message(self, *a, **k):
        return lambda fn: fn


class _FakeRedis:
    def __init__(self):
        self.kv, self.sets = {}, {}

    def get(self, k):
        return self.kv.get(k)

    def set(self, k, v, **kw):
        self.kv[k] = v

    def delete(self, k):
        self.kv.pop(k, None)

    def sadd(self, k, v):
        self.sets.setdefault(k, set()).add(v)

    def srem(self, k, v):
        self.sets.get(k, set()).discard(v)

    def smembers(self, k):
        return set(self.sets.get(k, set()))


class _Msg:
    def __init__(self, sender, text, reply_to=None):
        self.text, self.caption = text, None
        self.chat = SimpleNamespace(id=-100)
        self.from_user = SimpleNamespace(id=sender, first_name="x")
        self.reply_to_message = SimpleNamespace(from_user=SimpleNamespace(id=reply_to, first_name="Adm")) if reply_to else None
        self.replies, self.deleted = [], False

    def reply(self, text, **kw):
        self.replies.append(text)

    def delete(self):
        self.deleted = True

    def stop_propagation(self):
        raise StopPropagation()


class _Client:
    me = SimpleNamespace(id=7)

    def get_chat_member(self, cid, uid):
        return SimpleNamespace(status="administrator", privileges=SimpleNamespace(can_delete_messages=True))


class ProgrammerAdminMuteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        src = Path(__file__).resolve().parents[1] / "bot" / "parts" / "39_programmer_admin_mute.py"
        cls.ns = {"app": _FakeApp(), "filters": _FakeFilters(), "r": _FakeRedis(),
                  "hmshelp": "7", "PROGRAMMER_ID": 999}
        exec(compile(src.read_text(encoding="utf-8"), str(src), "exec"), cls.ns)

    def test_parse(self):
        p = self.ns["_pam_parse"]
        self.assertEqual(p("كتم ادمن"), ("mute", ""))
        self.assertEqual(p("كتم أدمن @user"), ("mute", "@user"))
        self.assertEqual(p("الغاء كتم ادمن 123"), ("unmute", "123"))
        self.assertEqual(p("الادمنيه المكتومين"), ("list", ""))
        self.assertEqual(p("كتم @user"), (None, None))

    def test_only_programmer_can_mute_and_muted_messages_are_deleted(self):
        cmd, guard = self.ns["_pam_programmer_commands"], self.ns["_pam_delete_muted"]
        # عضو عادي: ولا حاجة
        msg = _Msg(55, "كتم ادمن", reply_to=200)
        cmd(_Client(), msg)
        self.assertEqual(msg.replies, [])
        self.assertIsNone(self.ns["r"].get("-100:admmute:200:7"))
        # المبرمج
        msg = _Msg(999, "كتم ادمن", reply_to=200)
        with self.assertRaises(StopPropagation):
            cmd(_Client(), msg)
        self.assertTrue(self.ns["r"].get("-100:admmute:200:7"))
        # رسالة الادمن المكتوم بتتحذف
        adm = _Msg(200, "هاي")
        with self.assertRaises(StopPropagation):
            guard(_Client(), adm)
        self.assertTrue(adm.deleted)
        # غيره ما بيتأثرش، والمبرمج ما بيتحذفلوش
        other = _Msg(201, "هاي")
        guard(_Client(), other)
        self.assertFalse(other.deleted)
        # فك الكتم
        msg = _Msg(999, "الغاء كتم ادمن", reply_to=200)
        with self.assertRaises(StopPropagation):
            cmd(_Client(), msg)
        adm = _Msg(200, "هاي")
        guard(_Client(), adm)
        self.assertFalse(adm.deleted)

    def test_cannot_mute_programmer(self):
        msg = _Msg(999, "كتم ادمن", reply_to=999)
        with self.assertRaises(StopPropagation):
            self.ns["_pam_programmer_commands"](_Client(), msg)
        self.assertIsNone(self.ns["r"].get("-100:admmute:999:7"))


if __name__ == "__main__":
    unittest.main()
