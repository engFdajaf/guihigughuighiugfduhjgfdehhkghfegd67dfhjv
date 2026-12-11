# -*- coding: utf-8 -*-
"""«الردود العام» و«الردود العامة» = «الردود العامه» (وكمان «مسح الردود العام/العامة»).

الاوامر الاصلية في 07/10 مختومة وبتقارن النص حرفيا بـ «الردود العامه»، فهنا handler مبكر
بيحوّل النص لنفس الصيغة وبيسيب الرسالة تكمل لباقي المعالجات زي ما هي (من غير stop_propagation).
"""
import re as _g65_re

JK65_RE = _g65_re.compile(r"^(مسح\s+)?(الردود\s+العام[هة]?)$")


def jk65_canonical(text):
    """النص بالصيغة الاصلية لو هو احد البدائل، والا None. بيقبل اسم البوت قبل الامر."""
    t = " ".join(str(text or "").replace("ـ", "").split())
    prefix = ""
    try:
        nm = get_bot_name()
        if nm and t.startswith(nm + " "):
            prefix, t = nm + " ", t[len(nm) + 1:].strip()
    except Exception:
        pass
    mt = JK65_RE.match(t)
    if not mt:
        return None
    new = prefix + (mt.group(1) or "").strip() + (" " if mt.group(1) else "") + "الردود العامه"
    return new if new != " ".join(str(text or "").split()) else None


@app.on_message(filters.text, group=-3960)
def jk65_alias(c, m):
    try:
        new = jk65_canonical(m.text)
        if new:
            m.text = new
    except Exception as e:
        print(f"jk65 alias: {type(e).__name__}: {e}", flush=True)
