import asyncio, importlib.util, sys, types, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


class C:
    def __init__(self): self.texts = []
    async def send_message(self, uid, text, reply_markup=None, **kw):
        self.texts.append(text); return types.SimpleNamespace(chat=types.SimpleNamespace(id=uid), id=len(self.texts))
    async def edit_message_text(self, chat, mid, text, reply_markup=None, **kw):
        self.texts.append(text)


class M:
    def __init__(self, text): self.text = text; self.id = 1; self.from_user = types.SimpleNamespace(id=7)
    async def delete(self): pass


def load():
    deco = lambda *a, **k: (lambda f: f)
    app_mod = types.ModuleType("factory.app")
    app_mod.app = types.SimpleNamespace(on_message=deco, on_callback_query=deco)
    app_mod.route = deco; app_mod.state_handler = deco
    app_mod.set_state = app_mod.clear_state = lambda *a, **k: None
    app_mod.cancel_kb = app_mod.user_panel = lambda *a, **k: None
    app_mod.ikb = lambda rows: rows; app_mod.STATES = {}
    pg = types.ModuleType("pyrogram"); pg.Client = object; pg.filters = mock.MagicMock()
    pe = types.ModuleType("pyrogram.errors")
    class SPN(Exception): pass
    class MNM(Exception): pass
    pe.SessionPasswordNeeded, pe.MessageNotModified = SPN, MNM
    cfg = types.SimpleNamespace(FACTORY_TOKEN="1:factory")
    fpkg = types.ModuleType("factory"); fpkg.__path__ = []
    hpkg = types.ModuleType("factory.handlers"); hpkg.__path__ = []
    stubs = {n: types.ModuleType("factory." + n) for n in ("db", "runner", "startcheck", "install_guard", "phonelogin", "started_card")}
    stubs["install_guard"].claim_user = lambda uid: True; stubs["install_guard"].release_user = lambda uid: None
    fpkg.config = cfg
    for _n, _m in stubs.items(): setattr(fpkg, _n, _m)
    mods = {"pyrogram": pg, "pyrogram.errors": pe, "factory": fpkg, "factory.handlers": hpkg,
            "factory.app": app_mod, "factory.config": cfg, **{"factory." + k: v for k, v in stubs.items()}}
    src = ROOT / "factory" / "handlers" / "make_bot.py"
    spec = importlib.util.spec_from_file_location("factory.handlers.make_bot", src)
    mod = importlib.util.module_from_spec(spec)
    with mock.patch.dict(sys.modules, mods):
        spec.loader.exec_module(mod)
    mod._fmt = lambda: None      # بدون parse_mode: النتيجة ما تتأثرش بوجود pyrogram.enums من اختبارات تانية
    return mod


class TokenCheck(unittest.TestCase):
    def test_garbage_text_shows_checking_then_invalid(self):
        mod = load(); c = C()
        asyncio.run(mod.got_token(c, M("Info Source"), {}))
        self.assertEqual(c.texts, ["جاري فحص التوكن ..🚦", "التوكن غير صحيح 🚦"])

    def test_well_formed_but_rejected_token(self):
        mod = load(); c = C()
        tok = "123456789:" + "A" * 35
        with mock.patch.object(mod, "_getme", return_value=None):
            asyncio.run(mod.got_token(c, M(tok), {}))
        self.assertEqual(c.texts, ["جاري فحص التوكن ..🚦", "التوكن غير صحيح 🚦"])


if __name__ == "__main__":
    unittest.main()
