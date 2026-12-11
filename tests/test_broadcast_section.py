import asyncio, os, sys, time, types, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class FloodWait(Exception):
    value = 0


class Blocked(Exception):
    pass


class Msg:
    def __init__(self, text="hi", uid=1):
        self.text = text; self.from_user = types.SimpleNamespace(id=uid); self.out = []; self.edits = []; self.fwd = []

    async def reply(self, t, quote=None, reply_markup=None, **kw):
        self.out.append(t)
        outer = self
        class R:
            async def edit(self, x): outer.edits.append(x)
        return R()

    async def forward(self, to):
        if to in BAD: raise Blocked()
        self.fwd.append(to)


BAD = set()


def load(users=(2, 3, 4), bots=(5, 2, 1)):
    BAD.clear()
    fake_pg = types.ModuleType("pyrogram"); fake_pg.errors = types.SimpleNamespace(FloodWait=FloodWait)
    sys.modules["pyrogram"] = fake_pg
    states, routes, forgot, copies, calls = {}, {}, [], [], []
    EN = {}

    async def copy(c, m, uid):
        if uid in BAD: raise Blocked()
        copies.append(uid)

    async def bfb(c, m, kinds):
        calls.append(kinds); return bots[0], bots[1], bots[2], ""

    appmod = types.SimpleNamespace(admin_panel=lambda programmer=False, lang="ar": types.SimpleNamespace(keyboard=[
        ["صنع بوت", "حذف بوت"], ["استخراج جلسه"], ["توجه عام", "اذاعة عام"], ["اذاعة عام بجميع البوتات"],
        ["تنظيف التخزين", "التحقق من البوتات"], ["تصفية البوتات", "اذاعه للمطورين"], ["حظر بوت"]]))
    ns = {"_appmod": appmod, "db": types.SimpleNamespace(q=lambda sql, a=(): [{"id": u} for u in users]),
          "formatcopy": types.SimpleNamespace(copy=copy),
          "route": lambda *t, admin=False: (lambda f: [routes.__setitem__(x, f) for x in t] and f or f),
          "state_handler": lambda n: (lambda f: f), "set_state": lambda uid, n, **d: states.__setitem__(uid, (n, d)),
          "clear_state": lambda uid: states.pop(uid, None), "kb": lambda rows: rows, "user_panel": lambda uid: "panel",
          "EN_TO_AR": EN, "forget_if_blocked": lambda uid, e: forgot.append(uid) if isinstance(e, Blocked) else False,
          "broadcast_from_factory": bfb, "NO_TARGETS_MSG": "none"}
    src = open(os.path.join(ROOT, "factory/handlers/broadcast_section.py"), encoding="utf-8").read()
    for line in ("from .. import app as _appmod\n", "from .. import db, formatcopy\n",
                 "from ..app import route, state_handler, set_state, clear_state, kb, user_panel, EN_TO_AR\n",
                 "    from .blocked_users import forget_if_blocked\n",
                 "        from .broadcast import broadcast_from_factory, NO_TARGETS_MSG\n"):
        assert line in src, line
        src = src.replace(line, "")
    exec(compile(src, "bs", "exec"), ns)
    return ns, appmod, states, routes, forgot, copies, calls


class Section(unittest.TestCase):
    def tearDown(self):
        if getattr(sys.modules.get("pyrogram"), "errors", None) and sys.modules["pyrogram"].errors.FloodWait is FloodWait:
            sys.modules.pop("pyrogram", None)          # ما نسيبش pyrogram مزيف لباقي الاختبارات

    def test_panel_replaces_old_buttons(self):
        ns, appmod, *_ = load()
        rows = appmod.admin_panel().keyboard
        flat = [b for r in rows for b in r]
        for old in ("توجه عام", "اذاعة عام", "اذاعة عام بجميع البوتات", "اذاعه للمطورين"):
            self.assertNotIn(old, flat)
        self.assertEqual(flat.count("قسم الاذاعه"), 1)
        self.assertIn(["تصفية البوتات"], rows)
        self.assertEqual(rows[2], ["قسم الاذاعه"])

    def test_routes_and_prompts(self):
        ns, _, states, routes, *_ = load()
        for b in ("قسم الاذاعه", "اذاعه عام", "اذاعه للمجموعات", "اذاعه للمستخدمين", "توجيه عام",
                  "توجيه للمجموعات", "توجيه للمستخدمين", "رجوع للقائمة الرئيسيه"):
            self.assertIn(b, routes)
        m = Msg(); asyncio.run(routes["اذاعه للمستخدمين"](None, m))
        self.assertEqual(m.out, ["« ارسل الاذاعة الحين"]); self.assertEqual(states[1][1]["mode"], "اذاعه للمستخدمين")
        m = Msg(); asyncio.run(routes["توجيه عام"](None, m))
        self.assertEqual(m.out, ["- ارسل الرسالة اللي عايز توجهها الحين\n- او ارسل (الغاء)"])

    def test_users_broadcast_report_and_blocked_removal(self):
        ns, _, states, routes, forgot, copies, calls = load(users=(2, 3, 4))
        BAD.add(3)
        m = Msg(); text = asyncio.run(ns["run_broadcast"](None, m, "اذاعه للمستخدمين"))
        self.assertEqual(text, "« اذاعة ناجحة ✅\n« وصلت: 2\n« فشلت: 1")
        self.assertEqual(copies, [2, 4]); self.assertEqual(forgot, [3]); self.assertEqual(calls, [])

    def test_groups_and_all_and_forward(self):
        ns, _, _, _, _, copies, calls = load(users=(2, 3), bots=(10, 4, 2))
        m = Msg()
        self.assertEqual(asyncio.run(ns["run_broadcast"](None, m, "اذاعه للمجموعات")), "« اذاعة ناجحة ✅\n« وصلت: 10\n« فشلت: 4")
        self.assertEqual(calls[-1], ("groups",)); self.assertEqual(copies, [])
        t = asyncio.run(ns["run_broadcast"](None, m, "اذاعه عام"))
        self.assertIn("وصلت: 12", t); self.assertEqual(calls[-1], ("users", "groups"))
        t = asyncio.run(ns["run_broadcast"](None, m, "توجيه عام"))
        self.assertTrue(t.startswith("« اذاعة بالتوجيه ناجحة ✅")); self.assertIn("ملحوظة", t); self.assertEqual(m.fwd, [2, 3])

    def test_cancel_and_timeout(self):
        ns, *_ = load()
        m = Msg("الغاء"); asyncio.run(ns["do_section_broadcast"](None, m, {"mode": "اذاعه عام", "ts": time.time()}))
        self.assertEqual(m.out, ["« تم الغيت كل شي"])
        m = Msg("x"); asyncio.run(ns["do_section_broadcast"](None, m, {"mode": "اذاعه عام", "ts": time.time() - 999}))
        self.assertIn("انتهت مهلة", m.out[0])

    def test_run_progress_and_edit(self):
        ns, *_ = load(users=(2,))
        async def go():
            m = Msg("hello")
            await ns["do_section_broadcast"](None, m, {"mode": "اذاعه للمستخدمين", "ts": time.time()})
            await asyncio.sleep(0.4)
            return m
        m = asyncio.run(go())
        self.assertEqual(m.out, ["جار الاذاعة.."]); self.assertEqual(m.edits, ["« اذاعة ناجحة ✅\n« وصلت: 1\n« فشلت: 0"])


if __name__ == "__main__":
    unittest.main()
