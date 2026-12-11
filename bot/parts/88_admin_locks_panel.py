# -*- coding: utf-8 -*-
"""ازرار القفل/الفتح (jkm:tg) وازرار التفعيل/التعطيل (jkm:es) في قائمة الاوامر: اي ادمن وفوق يقدر يضغطها.

الاصل (12_source_identity، مختوم) كان بيطلب مستوى اعلى. هنا handler ابكر منه بيخلّي
المستوى «الادمن وفوق» لنفس الزرار بنفس السلوك بالظبط، وغير الادمن بيشوف رفض بنفس الصيغة.
"""


@app.on_callback_query(filters.regex(r"^jkm:tg:"), group=-60)
def jk88_lock_toggle(c, m):
    try:
        parts = m.data.split(":")
        key, page = parts[2], int(parts[3])
        uid = int(parts[-1])
    except Exception:
        return
    actor = m.from_user.id
    cid = m.message.chat.id
    if not admin_pls(actor, cid):
        m.answer("هذا الامر يخص ( الادمن وفوق ) بس", show_alert=True)
        m.stop_propagation()
    if key not in [k for _, k in JK_LOCKS_P1 + JK_LOCKS_P2]:
        m.answer()
        m.stop_propagation()
    kk = f"{cid}:{key}:{hmshelp}"
    if r.get(kk):
        r.delete(kk)
        m.answer("تم الفتح ✅")
    else:
        r.set(kk, 1)
        m.answer("تم القفل 🔒")
    jk_edit_cb(m, JK_LOCK_TEXT, jk_lock_markup(cid, page, uid))
    m.stop_propagation()


@app.on_callback_query(filters.regex(r"^jkm:es:"), group=-60)
def jk88_enable_toggle(c, m):
    try:
        parts = m.data.split(":")
        idx, want = int(parts[2]), int(parts[3])
        uid = int(parts[-1])
        label, key, mode = JK_ENABLES[idx]
    except Exception:
        return
    actor = m.from_user.id
    cid = m.message.chat.id
    if not admin_pls(actor, cid):
        m.answer("هذا الامر يخص ( الادمن وفوق ) بس", show_alert=True)
        m.stop_propagation()
    kk = f"{cid}:{key}:{hmshelp}"
    if mode == "en":
        r.set(kk, 1) if want else r.delete(kk)
    else:
        r.delete(kk) if want else r.set(kk, 1)
    m.answer(("تم تفعيل " if want else "تم تعطيل ") + label)
    jk_edit_cb(m, JK_EN_TEXT, jk_enable_markup(cid, uid))
    m.stop_propagation()


# صفحات المساعدة في 12 (مختوم): بنصححها وقت التشغيل بنفس اسلوب 69
# (مستوى الموسيقى، وشيل سطر «تفعيل/تعطيل الحماية» لان الامر اتشال والحماية شغالة تلقائي).
def jk88_fix_help_text(text):
    text = text.replace("تعطيل الموسيقى ( المدير وفوق )", "تعطيل الموسيقى ( الادمن وفوق )")
    return text.replace("⌯ تفعيل ↣ ↢ تعطيل الحماية\n", "")


def jk88_fix_help_labels():
    for _k, _v in list(JK_PAGES.items()):
        if isinstance(_v, str):
            JK_PAGES[_k] = jk88_fix_help_text(_v)
    for _name in ("JK_PAGE_A", "JK_PAGE_B", "JK_PAGE_C", "JK_PAGE_D", "JK_PAGE_E", "JK_PAGE_F", "JK_PAGE_G"):
        _v = globals().get(_name)
        if isinstance(_v, str):
            globals()[_name] = jk88_fix_help_text(_v)


jk88_fix_help_labels()
