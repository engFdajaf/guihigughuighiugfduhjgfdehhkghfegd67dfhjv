import ast, copy, unittest
from pathlib import Path
from types import SimpleNamespace as NS
ROOT = Path(__file__).resolve().parents[1]
src = (ROOT/"bot"/"parts"/"37_play_ask.py").read_text(encoding="utf-8")
body=[]
for n in ast.parse(src).body:
    if isinstance(n, ast.FunctionDef) and n.name in {"jk37_has_media","jk37_should_ask","jk37_bare_text","jk_cmd_play","jk37_send_wait","jk37_views","jk37_search_blocks"}:
        n=copy.deepcopy(n); n.decorator_list=[]; body.append(n)
    elif isinstance(n, ast.ClassDef): body.append(n)
    elif isinstance(n, ast.Assign): body.append(n)
CALLS=[]
class Msg:
    def __init__(self): self.log=[]
    chat = "chat"
    def reply(self, text, *a, **kw):
        self.log.append(("reply", text)); w=Msg(); w.parent=self; return w
    def edit_text(self, text, **kw): self.parent.log.append(("edit", text))
READY=[True]
ns={"get_bot_name": lambda: "جوكر", "jk_cmd_play": lambda *a, **k: CALLS.append(a),
    "jk_assist_ready": lambda: READY[0], "jk_cmd_search": lambda *a: None, "jk_assist_unavailable_text": lambda: "- لا يوجد حساب مساعد في البوت .",
    "_enums": NS(ParseMode=NS(HTML="html")), "jk_fmt_dur": lambda d: "1:22:45" if d else ""}
exec(compile(ast.Module(body=body,type_ignores=[]),"37","exec"),ns)
ask=ns["jk37_should_ask"]

class T(unittest.TestCase):
    def test_bare_words(self):
        for t in ("شغل","تشغيل","فيد","فيديو","جوكر شغل","  شغل  "):
            self.assertTrue(ask(t,None,True),t)
    def test_with_name_or_chat(self):
        for t in ("شغل عيال جديده لانج","شغل كتير","ايقاف","هههه",""):
            self.assertFalse(ask(t,None,True),t)
    def test_reply_to_media_keeps_old_flow(self):
        self.assertFalse(ask("شغل",NS(audio=object()),True))
        self.assertTrue(ask("شغل",NS(audio=None,voice=None,video=None,document=None,video_note=None),True))
    def test_music_off(self):
        self.assertFalse(ask("شغل",None,False))

    def test_no_assistant_edits_the_wait_message(self):
        READY[0]=False; m=Msg(); CALLS.clear()
        ns["jk_cmd_play"](None, m, "عيال", False)
        self.assertEqual(m.log, [("reply", ns["JK37_FAST"]), ("edit", ns["JK37_WAIT"]),
                                 ("edit", "- لا يوجد حساب مساعد في البوت .")])
        self.assertEqual(CALLS, [])
    def test_assistant_ready_uses_old_flow(self):
        READY[0]=True; m=Msg(); CALLS.clear()
        ns["jk_cmd_play"](None, m, "عيال", False)
        self.assertEqual(len(CALLS), 1); self.assertEqual(m.log, [])
    def test_wrapper_turns_first_wait_reply_into_fast_then_wait(self):
        m=Msg(); w=ns["Jk37Msg"](m)
        w.reply(ns["JK37_WAIT"], parse_mode="html")
        self.assertEqual(m.log, [("reply", ns["JK37_FAST"]), ("edit", ns["JK37_WAIT"])])
        m2=Msg(); w2=ns["Jk37Msg"](m2); w2.reply("hello", quote=True)
        self.assertEqual(m2.log, [("reply","hello")]); self.assertEqual(w2.chat, "chat")
    def test_ready_path_passes_wrapper(self):
        READY[0]=True; CALLS.clear(); ns["jk_cmd_play"](None, Msg(), "x", False)
        self.assertEqual(type(CALLS[0][1]).__name__, "Jk37Msg")
    def test_bare_search_asks_for_a_query(self):
        self.assertEqual(ns["jk37_bare_text"]("بحث", None, True), ns["JK37_SEARCH_ASK"])
        self.assertIsNone(ns["jk37_bare_text"]("بحث فلم اكشن", None, True))
        self.assertIsNone(ns["jk37_bare_text"]("بحث", None, False))
    def test_search_result_format_matches_alnaqeeb(self):
        entries=[{"title":"فيلم اكشن","url":"https://youtube.com/watch?v=a","duration":4965,"view_count":4950531,"channel":"Iron Blood Blade"},
                 {"title":None,"url":"x"}, {"title":"بدون مشاهدات","url":"https://youtube.com/watch?v=b"}]
        blocks=ns["jk37_search_blocks"](entries)
        self.assertEqual(len(blocks), 2)
        self.assertEqual(blocks[0], "عنوان - فيلم اكشن\nالمدة - 1:22:45\nالمشاهدات - 4.950.531\nالقناة - Iron Blood Blade\nhttps://youtube.com/watch?v=a")
        self.assertEqual(blocks[1], "عنوان - بدون مشاهدات\nhttps://youtube.com/watch?v=b")
if __name__=="__main__": unittest.main()


class PendingTests(unittest.TestCase):
    def setUp(self):
        import time as _t
        self.ns = {"get_bot_name": lambda: "جوكر", "_tm": NS(time=_t.time), "JK_PAUSE": ("ايقاف مؤقت",),
                   "JK_RESUME": (), "JK_SKIP": ("تخطي",), "JK_STOP": ("ايقاف",), "JK_CMD_STARTERS": {"رفع", "كتم"},
                   "JK37_SEARCH_ASK": "بحث اكتب شيئ للبحث .🚦"}
        body = []
        for n in ast.parse(src).body:
            if isinstance(n, ast.FunctionDef) and n.name in {"jk37_set_pending", "jk37_take_pending"}:
                body.append(n)
            elif isinstance(n, ast.Assign) and n.targets[0].id in {"JK37_PENDING", "JK37_PENDING_TTL", "JK37_MAX_NAME", "JK37_ASK", "JK37_SEARCH_ASK"}:
                body.append(n)
        exec(compile(ast.Module(body=body, type_ignores=[]), "37p", "exec"), self.ns)

    def test_name_after_bare_play_is_taken_once(self):
        n = self.ns
        n["jk37_set_pending"](1, 7, n["JK37_ASK"], "شغل")
        self.assertEqual(n["jk37_take_pending"](1, 7, "عصام صاصا"), ("play", False, "عصام صاصا"))
        self.assertIsNone(n["jk37_take_pending"](1, 7, "عصام صاصا"))

    def test_video_and_search_kinds(self):
        n = self.ns
        n["jk37_set_pending"](1, 7, n["JK37_ASK"], "جوكر فيد")
        self.assertEqual(n["jk37_take_pending"](1, 7, "كليب")[:2], ("play", True))
        n["jk37_set_pending"](1, 7, n["JK37_SEARCH_ASK"], "بحث")
        self.assertEqual(n["jk37_take_pending"](1, 7, "كليب")[0], "search")

    def test_only_same_user_and_chat(self):
        n = self.ns
        n["jk37_set_pending"](1, 7, n["JK37_ASK"], "شغل")
        self.assertIsNone(n["jk37_take_pending"](1, 8, "اغنية"))
        self.assertIsNone(n["jk37_take_pending"](2, 7, "اغنية"))
        self.assertIsNotNone(n["jk37_take_pending"](1, 7, "اغنية"))

    def test_other_commands_cancel(self):
        n = self.ns
        for t in ("الغاء", "تخطي", "رفع ادمن", "/start", "x" * 200):
            n["jk37_set_pending"](1, 7, n["JK37_ASK"], "شغل")
            self.assertIsNone(n["jk37_take_pending"](1, 7, t), t)
            self.assertIsNone(n["jk37_take_pending"](1, 7, "اغنية"), t)

    def test_expires(self):
        n = self.ns
        n["jk37_set_pending"](1, 7, n["JK37_ASK"], "شغل")
        k, v = next(iter(n["JK37_PENDING"].items()))
        n["JK37_PENDING"][k] = (v[0], v[1], v[2] - 500)
        self.assertIsNone(n["jk37_take_pending"](1, 7, "اغنية"))
