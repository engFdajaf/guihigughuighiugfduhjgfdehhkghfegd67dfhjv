# -*- coding: utf-8 -*-
"""اصلاح ازرار لوحة المطور اللي مش بترجع ومش بترد (رجوع / الغاء / ازرار قسم الاذاعه).

السبب 1: hooks.install بيعيد بناء FP_LABELS بعد تحميل كل الاجزاء من صفوف اللوحة الاساسية بس، فكل ازرار الاجزاء
        التانية (قسم الاذاعه 84، الاحصائيات 56 ...) بتتشال منها. الازرار بتتبعت بنقط زخرفية («• رجوع للقائمة الرئيسيه •»)
        و fp_unbullet بيشيل النقط بس للي في FP_LABELS، فالنص بيوصل بالنقط، ما يطابقش اي امر، ومحدش بيرد.
        هنا بنشيل النقط من اي زر هو فعلا امر معروف في لوحة المطور (_DV_CMDS / FP_CMDS / FP_ALIAS).
السبب 2: لو المطور في خطوة (ارسل ايدي / ارسل اذاعة ...) وداس زر قسم تاني، الخطوة كانت بتبلع الزر. دلوقتي ازرار
        اللوحة بتلغي الخطوة الحالية وتشتغل.
السبب 3: «• الغاء •» جوه ربط الحساب المساعد كان بيرد «من عيوني لغيت» والكيبورد يفضل كيبورد اختيار الطريقة؛
        دلوقتي بيرجّع كيبورد قسم التحكم في المساعد (او لوحة المطور لو الخطوة من مكان تاني).
21 و22 مختومين بالحقوق فمش بنعدّل فيهم: بنضيف معالج من فوق ونلف jk_dev_flow.
"""
import re as _a111_re

_JK111_RE = _a111_re.compile(r"[•·●▪]\s*(.+?)\s*[•·●▪]")
JK111_ASSIST_ROWS = [
    ["ربط الحساب المساعد", "فصل الحساب المساعد"],
    ["حالة الحساب المساعد"],
    ["تغيير اسم المساعد", "تغيير بايو المساعد"],
    ["تغيير يوزر المساعد", "تغيير صوره المساعد"],
    ["انهاء كل المكالمات"],
    [BTN_BACK],
]


def _jk111_is_panel_cmd(inner):
    n = _dv_norm(inner)
    try:
        if n in _DV_CMDS:
            return True
    except Exception:
        pass
    try:
        if n in FP_CMDS or n in FP_ALIAS or n in set(FP_ALIAS.values()):
            return True
    except Exception:
        pass
    return False


@app.on_message(filters.private & filters.text, group=-9999999999996)
def jk111_panel_buttons(c, m):
    try:
        if not m.from_user:
            return
        uid = m.from_user.id
        if not jk_is_dev(uid):
            return
        t = (m.text or "").strip()
        mt = _JK111_RE.fullmatch(t)
        if mt:
            if t in JK_PROMO_ALL:
                return
            inner = mt.group(1).strip()
            if not _jk111_is_panel_cmd(inner):
                return
            m.text = FP_ALIAS.get(_dv_norm(inner), inner)
            t = m.text.strip()
        # زر من ازرار اللوحة بيلغي اي خطوة معلّقة بدل ما الخطوة تبلعه
        cmd = _DV_CMDS.get(_dv_norm(t))
        if cmd and cmd != "home" and _dv_val(_dv_state_key(uid)):
            _dv_clear_state(uid)
    except Exception as e:
        print(f"jk111_panel_buttons: {type(e).__name__}: {e}", flush=True)


_jk111_orig_flow = jk_dev_flow


def jk_dev_flow(c, m, t):
    try:
        uid = m.from_user.id
        skey = f"{uid}:jkstate:{hmshelp}"
        st = r.get(skey)
        if st and t in ("الغاء", "إلغاء", "/cancel"):
            if isinstance(st, bytes):
                st = st.decode("utf-8", "ignore")
            r.delete(skey)
            jk_cancel_login_attempt(uid)
            if str(st).startswith("as_"):
                kb = _fp_markup(JK111_ASSIST_ROWS)
            else:
                kb = fs_panel_markup(uid)
            m.reply(f"تم الالغاء ✅", quote=True, reply_markup=kb)
            return True
    except Exception as e:
        print(f"jk111 cancel: {type(e).__name__}: {e}", flush=True)
    return _jk111_orig_flow(c, m, t)
