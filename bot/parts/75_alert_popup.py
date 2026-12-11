# -*- coding: utf-8 -*-
"""نافذة منبثقة (alert) لازرار التحكم في التشغيل (استكمال / ايقاف مؤقت / اعادة / تخطي / انهاء).

ملف 13 مختوم بالحقوق فمش بنعدّل فيه: بنلف m.answer قبل ما يوصل لـ jk_control_cb (group=-48) فيطلع show_alert=True.
عنوان النافذة (اسم البوت) بيحطه تيليجرام نفسه، فبيظهر باسم كل بوت فرعي تلقائي.
"""
import functools as _p75_ft


@app.on_callback_query(filters.regex(r"^jkc:"), group=-5002)
def jk75_alert_popup(c, m):
    try:
        orig = m.answer

        @_p75_ft.wraps(orig)
        def answer(*a, **k):
            k["show_alert"] = True
            return orig(*a, **k)

        m.answer = answer
    except Exception as e:
        print(f"jk75_alert_popup: {type(e).__name__}: {e}", flush=True)


# رسالة الانهاء: «⚡ تم انهاء التشغيل بنجاح» بتظهر معكوسة في العربي، فبنخلي الايموجي في الاخر.
# (ملف 13 مختوم، فالتعديل هنا على Message.reply للرسالة دي بس)
try:
    from pyrogram.types import Message as _P75Msg

    # نصوص الردود المبدّلة: القديم -> الجديد (تنزيل ادمن بنفس صياغة البوت التاني)
    _P75_MAP = {
        "⚡ تم انهاء التشغيل بنجاح": "تم انهاء التشغيل بنجاح ⚡",
        "العضو مو ادمن من قبل": "هذا المستخدم غير موجود في قائمه المشرفين ✨",
        "تم تنزيل العضو من الادمن بنجاح ✅": "تم تنزيل العضو من الادمن بنجاح ✨",
    }
    _p75_orig_reply_text = _P75Msg.reply_text

    def _p75_reply_text(self, text, *a, **kw):
        if isinstance(text, str):
            text = _P75_MAP.get(text.strip(), text)
        return _p75_orig_reply_text(self, text, *a, **kw)

    _P75Msg.reply_text = _p75_reply_text
    _P75Msg.reply = _p75_reply_text
except Exception as _p75_e:
    print(f"stop text patch failed: {_p75_e}", flush=True)
