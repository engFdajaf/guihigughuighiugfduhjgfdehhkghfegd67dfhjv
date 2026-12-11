import os, unittest
from types import SimpleNamespace as NS
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def make(k="«"):
    ns = {"jk_k": lambda: k}
    with open(os.path.join(ROOT, "bot", "parts", "68_no_results_wording.py"), encoding="utf-8") as fh:
        exec(compile(fh.read(), "68", "exec"), ns)

    class Message:
        def __init__(self): self.out = []
        def reply_text(self, text=None, quote=None, **kw): self.out.append(text); return "ok"
        reply = reply_text

    class CB:
        def __init__(self): self.out = []
        def answer(self, text=None, show_alert=None): self.out.append(text)
    ns["jk68_install"](Message, ("reply_text", "reply"))
    ns["jk68_install"](Message, ("reply_text", "reply"))     # idempotent
    ns["jk68_install"](CB, ("answer",))
    return ns, Message(), CB()


class T(unittest.TestCase):
    def test_rewrite(self):
        ns, m, cb = make()
        f = ns["jk68_rewrite"]
        self.assertEqual(f("« مافيه محظورين"), "لا يوجد محظورين")
        self.assertEqual(f("« مافيه مقيديين"), "لا يوجد مقيدين")
        self.assertEqual(f("« مافيه مقيدين"), "لا يوجد مقيدين")
        self.assertEqual(f("مافيه محظورين"), "لا يوجد محظورين")
        self.assertEqual(f("« مافي عضو بهذا اليوزر"), "لا يوجد عضو بهذا اليوزر")
        self.assertEqual(f("« ما فيه ردود مضافه"), "لا يوجد ردود مضافه")
        self.assertEqual(f("« مافي ولا ميزة مضافة"), "لا يوجد ميزة مضافة")
        self.assertEqual(make("🔥")[0]["jk68_rewrite"]("🔥 مافيه مكتومين"), "لا يوجد مكتومين")

    def test_untouched(self):
        f = make()[0]["jk68_rewrite"]
        for t in ("تم حظر المستخدم بنجاح ✅", "« تم مسحت ( 3 ) من المحظورين", "الحمد لله مافيه مشاكل",
                  "« مافيه\nسطرين", "لا يوجد محظورين", "", None, "مافيه", "« مافيه " + "ك" * 200):
            self.assertIsNone(f(t), t)

    def test_wrappers(self):
        ns, m, cb = make()
        m.reply("« مافيه محظورين", quote=True)
        m.reply_text(text="« مافيه مقيديين")
        m.reply("تم")
        cb.answer("« مافيه حسابات بالبنك", show_alert=True)
        self.assertEqual(m.out, ["لا يوجد محظورين", "لا يوجد مقيدين", "تم"])
        self.assertEqual(cb.out, ["لا يوجد حسابات بالبنك"])


if __name__ == "__main__":
    unittest.main()
