# -*- coding: utf-8 -*-
"""تقرير البطء جوه تيليجرام: «تقرير البطء» (للمطورين) بيعرض اكتر الاوامر/الالعاب/الردود بطء من وقت تشغيل البوت،
بالاسم وملف:سطر، وعلامة ⚠️ على اللي عدّى 3 ثواني. من غير ما تفتح سجل السيرفر.
الاعداد: JK_SLOW_SEC (افتراضي 1) هو اقل زمن بيتسجّل.
"""
JK93_WORDS = ("تقرير البطء", "تقرير البطئ", "تقرير السرعة", "تقرير السرعه")
JK93_BUDGET = 3.0


def jk93_text(rows):
    if not rows:
        return "مفيش اي امر عدّى ثانية من وقت تشغيل البوت ✅"
    out = ["الاوامر الابطأ من وقت التشغيل:"]
    for name, st in rows:
        flag = "⚠️" if st["max"] >= JK93_BUDGET else "•"
        avg = st["sum"] / max(1, st["n"])
        out.append(f"{flag} {name}\n   اقصى {st['max']:.2f}ث | متوسط {avg:.2f}ث | {st['n']} مرة | {st['where']}")
    return "\n".join(out)


@app.on_message(filters.text, group=-3963)
def jk93_report(c, m):
    t = " ".join((m.text or "").split())
    if t not in JK93_WORDS or not m.from_user:
        return
    if not jk_is_dev(m.from_user.id):
        return
    try:
        from bot import slowprobe as _sp
        rows = _sp.top(10)
    except Exception as e:
        return m.reply(f"التقرير مش متاح: {type(e).__name__}", quote=True)
    m.reply(jk93_text(rows), quote=True)
    m.stop_propagation()
