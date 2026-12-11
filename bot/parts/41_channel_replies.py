# -*- coding: utf-8 -*-
"""ردود «بوت» و«شغل» في القنوات (زي ما بتشتغل في الجروبات بالظبط).

لما ادمن القناة ينشر:
- «بوت» (او اسم البوت): البوت يحط ❤ على المنشور ويرد برد النداء العشوائي بنفس شكل الجروبات
  (نص ازرق بيفتح اضافة البوت)، باسم البوت اللي ضابطه صاحبه.
- «شغل» / «تشغيل» / «فيد» / «فيديو» لوحدها (من غير اسم اغنية ومن غير رد على ملف):
  يرد «الرجاء كتابة اسم الاغنيه لتشغيلها». و«بحث» لوحدها برضو.
- «شغل اسم الاغنية» عادي زي الأول (بيتنفذ في مشغل المكالمة).
مش بيشتغل لو الموسيقى مقفولة في القناة (نفس قفل الجروبات)، ولا لو المنشور اتحذف
بقفل الشات / قفل الحماية (الحماية بتتنفذ الاول).
البوت لازم يكون ادمن في القناة بصلاحية نشر الرسائل (ولازم يكون ادمن اصلاً عشان يشوف المنشورات).
ملف مستقل غير محمي بختم الحقوق.
"""

import html as _jkch_html


def _jkch_norm(text):
    return " ".join(str(text or "").split())


def jkch_is_bot_call(text):
    """«بوت» لوحدها او اسم البوت لوحده."""
    t = _jkch_norm(text).lower()
    if not t:
        return False
    if t == "بوت":
        return True
    try:
        return bool(jk_is_name_call(t, get_bot_name()))
    except Exception:
        return False


def jkch_call_reply():
    """نص رد النداء (رابط ازرق يفتح اضافة البوت) زي الجروبات."""
    name = str(get_bot_name() or "")
    text = jk_name_reply(name)
    return f'<a href="{jk_add_url()}">{_jkch_html.escape(text)}</a>'


@app.on_message(filters.channel & filters.text, group=-401)
def jkch_channel_replies(c, m):
    try:
        text = _jkch_norm(getattr(m, "text", None))
        if not text or getattr(m, "edit_date", None):
            return
        cid = m.chat.id
        if r.get(f"{cid}:musicOff:{hmshelp}"):
            return

        if jkch_is_bot_call(text):
            Thread(target=_jk_heart_react, args=(c, m), daemon=True).start()
            m.reply(jkch_call_reply(), parse_mode=_enums.ParseMode.HTML, disable_web_page_preview=True)
            m.stop_propagation()
            return

        answer = jk37_bare_text(text, getattr(m, "reply_to_message", None), True)
        if answer:
            m.reply(answer, quote=True)
            m.stop_propagation()
    except Exception as exc:
        if type(exc).__name__ == "StopPropagation":
            raise
        print(f"jkch channel replies: {type(exc).__name__}: {exc}", flush=True)
