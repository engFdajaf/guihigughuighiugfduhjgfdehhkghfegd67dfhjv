"""«تف» and the fun system must always answer, even when pyrogram rejects string parse modes."""
import asyncio, enum, os, sys, types, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "bot", "parts", "31_fun_fix.py")
H = "999"


class ParseMode(enum.Enum):
    HTML = "html"; MARKDOWN = "markdown"; DISABLED = "disabled"


def fake_pyrogram():
    class Parser:
        async def parse(self, text, mode=None):
            if not isinstance(mode, ParseMode) and mode is not None:
                raise ValueError(f'Invalid parse mode "{mode}"')
            return (text, mode)
    pg = types.ModuleType("pyrogram"); pg.enums = types.SimpleNamespace(ParseMode=ParseMode)
    pm = types.ModuleType("pyrogram.parser"); pp = types.ModuleType("pyrogram.parser.parser")
    pp.Parser = Parser; pm.parser = pp; pg.parser = pm
    sys.modules.update({"pyrogram": pg, "pyrogram.enums": pg.enums,
                        "pyrogram.parser": pm, "pyrogram.parser.parser": pp})
    return Parser


class FakeR:
    def __init__(s): s.kv = {}
    def get(s, k): return s.kv.get(k)
    def set(s, k, v, ex=None, nx=False, **kw):
        if nx and k in s.kv: return False
        s.kv[k] = str(v); return True


class Msg:
    def __init__(s, text, uid=1, strict=True, fail_media=False):
        s.text = text; s.from_user = types.SimpleNamespace(id=uid, is_bot=False)
        s.chat = types.SimpleNamespace(id=-100); s.out = []; s.strict = strict; s.fail_media = fail_media
    def _check(s, mode):
        if s.strict and mode is not None and not isinstance(mode, ParseMode):
            raise ValueError("Invalid parse mode")
    def reply(s, t, quote=True, parse_mode=None, **kw):
        s._check(parse_mode); s.out.append(("text", t)); return "sent"
    def reply_animation(s, p, caption="", quote=True, parse_mode=None):
        s._check(parse_mode)
        if s.fail_media: raise RuntimeError("upload failed")
        s.out.append(("anim", caption)); return "sent"
    reply_video = reply_animation


def load(items=(), orig_spit=None):
    Parser = fake_pyrogram()
    r = FakeR()
    ns = {"r": r, "hmshelp": H, "get_bot_name": lambda: "جوكر", "JK_FUN_ALIAS": {"كيكه": "cake"},
          "jk_fun_factory_media_items": lambda cat: list(items),
          "jk_fun_send_sticker": lambda c, m, p: "stk",
          "app": types.SimpleNamespace(on_message=lambda *a, **k: (lambda f: f)),
          "filters": types.SimpleNamespace(text=1, group=1)}
    ns["filters"] = type("F", (), {"text": 1, "group": 1, "__and__": lambda s, o: s})()
    ns["jk26_fun_spit"] = orig_spit or (lambda c, m: m.reply("<b>x</b>", parse_mode="html"))
    exec(compile(open(SRC, encoding="utf-8").read(), SRC, "exec"), ns)
    return ns, r, Parser


class T(unittest.TestCase):
    def test_string_parse_mode_is_normalised(self):
        ns, r, Parser = load()
        res = asyncio.run(Parser().parse("hi", "html"))
        self.assertEqual(res[1], ParseMode.HTML)
        asyncio.run(Parser().parse("hi", mode="html"))
        self.assertTrue(ns["jk31_patch_parse_mode"]())          # idempotent

    def test_text_only_when_no_media(self):
        ns, r, _ = load([])
        m = Msg("x"); ns["jk_fun_send_factory_media"](None, m, "spit", "<b>مرحبا</b>")
        self.assertEqual(m.out, [("text", "<b>مرحبا</b>")])

    def test_animation_with_caption(self):
        ns, r, _ = load([{"path": "/a.mp4", "type": "animation"}])
        m = Msg("x"); ns["jk_fun_send_factory_media"](None, m, "spit", "مرحبا")
        self.assertEqual(m.out, [("anim", "مرحبا")])

    def test_media_failure_falls_back_to_text(self):
        ns, r, _ = load([{"path": "/a.mp4", "type": "video"}])
        m = Msg("x", fail_media=True); ns["jk_fun_send_factory_media"](None, m, "spit", "<b>مرحبا</b>")
        self.assertEqual(m.out, [("text", "<b>مرحبا</b>")])

    def test_sticker_then_text(self):
        ns, r, _ = load([{"path": "/a.webp", "type": "sticker"}])
        m = Msg("x"); ns["jk_fun_send_factory_media"](None, m, "spit", "مرحبا")
        self.assertEqual(m.out, [("text", "مرحبا")])

    def test_spit_error_is_answered_not_swallowed(self):
        def boom(c, m): raise RuntimeError("boom")
        ns, r, _ = load(orig_spit=boom)
        m = Msg("تف"); ns["jk_fun_spit"](None, m)
        self.assertEqual(len(m.out), 1); self.assertIn("تف", m.out[0][1])

    def test_disabled_fun_hint_once_per_minute(self):
        ns, r, _ = load(); r.kv[f"-100:disableFun:{H}"] = "1"
        m1 = Msg("تف"); ns["jk31_fun_hint"](None, m1)
        self.assertIn("التسلية معطلة", m1.out[0][1])
        m2 = Msg("رفع كيكه"); ns["jk31_fun_hint"](None, m2)
        self.assertEqual(m2.out, [])

    def test_hint_ignores_normal_text_and_enabled_fun(self):
        ns, r, _ = load(); r.kv[f"-100:disableFun:{H}"] = "1"
        m = Msg("صباح الخير"); ns["jk31_fun_hint"](None, m); self.assertEqual(m.out, [])
        ns, r, _ = load()
        m = Msg("تف"); ns["jk31_fun_hint"](None, m); self.assertEqual(m.out, [])


if __name__ == "__main__":
    unittest.main()
