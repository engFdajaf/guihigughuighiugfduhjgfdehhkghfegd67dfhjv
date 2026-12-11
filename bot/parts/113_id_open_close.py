# -*- coding: utf-8 -*-
"""فتح / قفل / تفعيل / تعطيل الايدي — نفس النظام بالظبط (زي كوبرا).

    فتح الايدي  = تفعيل الايدي  -> «تم تفعيل الأيدي»
    قفل الايدي  = تعطيل الايدي  -> «تم تعطيل الأيدي»
    (نفس الشي لـ «الايدي بالصوره»: تم تفعيل/تعطيل الأيدي بالصوره)

قبل كده «تفعيل/تعطيل الايدي» بس كانوا بيردوا و«فتح/قفل الايدي» مفيش حد بيرد عليهم.
هنا handler مبكر بيشغّل الاربع كلمات مباشرة (نفس مفتاح enableID ونفس شرط الادمن) بدل ما يعتمد على تحويل النص،
وبيقبل «الايدي» و«الأيدي» وبيقبل اسم البوت قبل الامر («لولا فتح الايدي»).
"""
import re as _i113_re

_JK113_RE = _i113_re.compile(r"^(فتح|افتح|تفعيل|قفل|اقفل|تعطيل)\s+(?:ال)?[اأإ]يدي(\s+بالصوره|\s+بالصورة)?$")
_JK113_ON = {"فتح", "افتح", "تفعيل"}


def jk113_parse(text):
    """(enable: bool, photo: bool) لو النص امر فتح/قفل/تفعيل/تعطيل الايدي، والا None."""
    t = " ".join(str(text or "").split())
    if not t:
        return None
    try:
        nm = get_bot_name()
        if nm and t.startswith(nm + " "):
            t = t[len(nm) + 1:].strip()
    except Exception:
        pass
    mt = _JK113_RE.match(t)
    if not mt:
        return None
    return (mt.group(1) in _JK113_ON), bool(mt.group(2))


@app.on_message(filters.group & filters.text, group=-3970)
def jk113_id_toggle(c, m):
    try:
        if not m.from_user:
            return
        res = jk113_parse(m.text)
        if res is None:
            return
        enable, photo = res
        cid, uid = m.chat.id, m.from_user.id
        if not admin_pls(uid, cid):
            m.reply(f"{jk_k()} عذراً الامر يخص ↤〖 الادمن 〗فقط .")
            return m.stop_propagation()
        if photo:
            key = f"{cid}:disableIDPHOTO:{hmshelp}"       # غايب = الايدي بالصوره شغال
            if enable:
                r.delete(key)
            else:
                r.set(key, 1)
            m.reply("تم تفعيل الأيدي بالصوره" if enable else "تم تعطيل الأيدي بالصوره")
        else:
            key = f"{cid}:enableID:{hmshelp}"             # غايب = الايدي مقفول
            if enable:
                r.set(key, 1)
            else:
                r.delete(key)
            m.reply("تم تفعيل الأيدي" if enable else "تم تعطيل الأيدي")
        m.stop_propagation()
    except Exception as e:
        if type(e).__name__ == "StopPropagation":
            raise
        print(f"jk113_id_toggle: {type(e).__name__}: {e}", flush=True)
