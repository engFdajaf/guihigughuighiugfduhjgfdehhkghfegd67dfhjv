import ast
import copy
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parents[1]


def load(path, names, ns):
    src = (ROOT / "bot" / "parts" / path).read_text(encoding="utf-8")
    tree = ast.parse(src)
    body = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            node = copy.deepcopy(node); node.decorator_list = []; body.append(node)
        elif isinstance(node, ast.Assign) and any(getattr(t, "id", "") in names for t in node.targets):
            body.append(copy.deepcopy(node))
    exec(compile(ast.Module(body=body, type_ignores=[]), path, "exec"), ns)
    return ns


class GroupCommandPrompt(unittest.TestCase):
    def setUp(self):
        import re
        ns = {"get_bot_name": lambda: "جوكر", "botUsername": "my_bot", "_fs_re": re,
              "JK_CMD_STARTERS": {"حظ", "كنز"}, "JK_ENT": {"تويت": None, "لو خيروك": None}}
        load("16_forced_sub.py", {"FS_CMD_ARGS", "FS_CMD_SHORT", "FS_CMD_MAX_WORDS", "FS_CMD_SHORT_WORDS",
                                  "_FS_NORM_DROP", "_FS_NORM_MAP", "fs_norm_cmd", "fs_is_group_command",
                                  "FS_PLAYBACK_VERBS", "FS_MEDIA_VERBS", "FS_MEDIA_SHORT_VERBS", "FS_REPLY_VERBS",
                                  "FS_OBJECTS", "FS_OBJECTS_N", "fs_obj_token", "fs_obj_rule", "fs_reply_kind", "fs_prompt_wanted"}, ns)
        load("26_ui_bank_enhancements.py", {"_jk26_fsub_prompt_requested"}, ns)
        self.ns = ns

    def asks(self, text, private=False, reply=None):
        """reply: None | 'human' | 'bot' - who the message replies to."""
        who = None if reply is None else NS(is_self=(reply == "bot"), username="x")
        msg = NS(text=text, caption=None, reply_to_message=(NS(from_user=who, id=5) if who else None),
                 message_thread_id=None)
        return self.ns["_jk26_fsub_prompt_requested"](msg, private=private)

    def test_commands_get_prompt_in_groups(self):
        for t in ("ايقاف", "إيقاف", "ثبت", "ث", "كتم", "تشغيل اغنية", "شغل عمرو دياب", "/play x", "جوكر اي كلمة",
                  "بوت", "الاوامر", "تويت", "ايدي", "لو خيروك", "قفل الصور", "رفع ادمن @user", "كنز", "رتبتي"):
            self.assertTrue(self.asks(t), t)

    def test_ordinary_chat_is_ignored(self):
        for t in ("صباح الخير", "هههههه", "ازيكم يا شباب", "", "انا شغل كتير النهاردة", "ايه ده يا جماعة",
                  "حظ سعيد ان شاء الله يا شباب", "فتح الباب ده بقاله ساعة وانا مستني حد يفتحه لي",
                  "تعالوا نلعب كورة بكرة", "مين نايم؟", "ابعتلي الموقع بعدين"):
            self.assertFalse(self.asks(t), t)

    def test_reply_to_another_member_is_chat(self):
        for t in ("منا قولتلك فكك كله كلام وبس", "انا بديكي فيها وانتي مبسوطه وعايزه تخلعي", "هههههه", "بوت",
                  "اسكت بقى", "كتم ده يا عم", "انا هنا اهو، بطل تنادي كتير هتوحشني"):
            self.assertFalse(self.asks(t, reply="human"), t)

    def test_reply_actions_on_a_member_are_commands(self):
        for t in ("كتم", "حظر", "طرد", "ث", "ثبت", "رفع ادمن", "رفع مدير", "تنزيل مميز", "ايدي", "جوكر كتم"):
            self.assertTrue(self.asks(t, reply="human"), t)

    def test_reply_to_the_bot_is_addressed_to_it(self):
        self.assertTrue(self.asks("اي حاجه", reply="bot"))

    def test_sentences_starting_with_a_command_word_are_chat(self):
        for t in ("رفع حاجه من الارض", "حذف الرسالة دي يا عم", "مسح الدموع دي يا جماعة", "فتح الباب بقى",
                  "العب معايا يا عم", "سجل اسمك هنا", "رابط الجروب فين", "اسكت بقى يا عم والله"):
            self.assertFalse(self.asks(t), t)

    def test_command_for_another_bot_is_ignored(self):
        self.assertFalse(self.asks("/start@other_bot"))
        self.assertTrue(self.asks("/start@my_bot"))
        self.assertTrue(self.asks("/start"))

    def test_real_commands_with_arguments(self):
        for t in ("قفل الصور", "فتح الروابط", "تفعيل الترحيب", "مسح الردود", "توب الفلوس", "توب 10", "زرف @user",
                  "رفع ادمن @user", "تشغيل اغنية كل حياتي"):
            self.assertTrue(self.asks(t), t)

    def test_prompt_wanted_helper_matches_the_rules(self):
        m = NS(text="اخخخخ مال هتنيك في اي", caption=None, reply_to_message=NS(from_user=NS(is_self=False, username="x"), id=5),
               message_thread_id=None)
        self.assertFalse(self.ns["fs_prompt_wanted"](m))
        m2 = NS(text="شغل عمرو دياب", caption=None, reply_to_message=None)
        self.assertTrue(self.ns["fs_prompt_wanted"](m2))
        self.assertFalse(self.ns["fs_prompt_wanted"](NS(text=None, caption=None)))

    def test_private_unchanged(self):
        self.assertTrue(self.asks("/start", private=True))
        self.assertFalse(self.asks("صباح الخير", private=True))


if __name__ == "__main__":
    unittest.main()
