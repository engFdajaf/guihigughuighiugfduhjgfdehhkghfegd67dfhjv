import os, unittest
from types import SimpleNamespace as NS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "bot", "parts", "67_member_denial.py")


class Stop(Exception):
    pass


Stop.__name__ = "StopPropagation"


class Msg:
    def __init__(self, text, uid=10, bot=False):
        self.text, self.from_user = text, NS(id=uid, is_bot=bot)
        self.chat = NS(id=-1)
        self.replies = []
    def reply(self, text, quote=False): self.replies.append(text)
    def stop_propagation(self): raise Stop()


def load(admins=(), mods=(), banners=()):
    ns = {"get_bot_name": lambda: "جوكر", "app": NS(on_message=lambda *a, **k: (lambda f: f)),
          "filters": NS(group=1, text=1),
          "admin_pls": lambda u, c: u in admins or u in mods,
          "mod_pls": lambda u, c: u in mods,
          "ban_pls": lambda u, c: u in mods or u in banners}
    with open(SRC, encoding="utf-8") as fh:
        exec(compile(fh.read(), SRC, "exec"), ns)
    return ns


def run(ns, text, uid=10, bot=False):
    m = Msg(text, uid, bot)
    stopped = False
    try:
        ns["jk67_denial"](None, m)
    except Stop:
        stopped = True
    return m.replies, stopped


class T(unittest.TestCase):
    def test_member_denied_without_reply(self):
        ns = load()
        for t in ("حظر", "طرد", "كتم", "تقييد", "الغاء الحظر", "الغاء الكتم", "رفع القيود", "مسح المحظورين",
                  "حظر @abcde", "كتم 123456", "جوكر حظر", "إلغاء الحظر".replace("إ", "ا")):
            replies, stopped = run(ns, t)
            self.assertEqual(replies, ["انت لا تملك الصلاحيه لفعل هذا ✨"], t)
            self.assertTrue(stopped, t)

    def test_levels(self):
        ns = load(admins=(20, 21), mods=(30,), banners=(21,))
        self.assertEqual(run(ns, "كتم", 20), ([], False))      # ادمن يكتم
        self.assertEqual(run(ns, "طرد", 20), ([], False))      # الادمن يطرد
        self.assertEqual(run(ns, "حظر", 20)[0], [ns["JK67_TEXT"]])   # ادمن من غير صلاحية الحظر ممنوع
        self.assertEqual(run(ns, "حظر", 21), ([], False))      # ادمن معاه صلاحية الحظر
        self.assertEqual(run(ns, "حظر", 99)[0], [ns["JK67_TEXT"]])   # العضو العادي ممنوع
        self.assertEqual(run(ns, "حظر", 30), ([], False))
        self.assertEqual(run(ns, "مسح المحظورين", 30), ([], False))

    def test_normal_chat_untouched(self):
        ns = load()
        for t in ("حظر الكلب", "صباح الخير", "طرد كلمه طويله", "كتم الصوت لو سمحت", "الحظر", ""):
            self.assertEqual(run(ns, t), ([], False), t)

    def test_bots_ignored(self):
        self.assertEqual(run(load(), "حظر", bot=True), ([], False))


if __name__ == "__main__":
    unittest.main()
