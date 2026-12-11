# -*- coding: utf-8 -*-
"""تثبيت سريع: اي ادمن يرد على رسالة ويكتب «ث» او «ثبت» → الرسالة تتثبت في الجروب.

- الادمن = رتبة «ادمن» وفوق في البوت، او مشرف حقيقي في تيليجرام (مالك الجروب، او مشرف عنده صلاحية تثبيت الرسائل).
- لو العضو مش ادمن (وكاتب «ث» / «ثبت» بالرد على رسالة): البوت يرد «يجب انت تكون ادمن للقيام بذلك».
- لو مفيش رد على رسالة: البوت يسكت تماما (عشان «ث» ما تعملش دوشة في الكلام العادي).
- الامر القديم «تثبيت» / «الغاء التثبيت» (للمدير وفوق) فاضل زي ما هو.
ملف مستقل غير محمي بختم الحقوق.
"""

JK36_WORDS = ("ث", "ثبت")
JK36_NOT_ADMIN = "يجب انت تكون ادمن للقيام بذلك"


def jk36_clean(text):
    """يشيل المسافات الزايدة واسم البوت من اول الرسالة (لو مكتوب) ويرجع النص النضيف"""
    t = " ".join(str(text or "").split())
    try:
        nm = get_bot_name()
        if nm and t.startswith(nm + " "):
            t = t[len(nm) + 1:].strip()
    except Exception:
        pass
    return t


def jk36_is_admin(c, cid, uid):
    """رتبة ادمن وفوق في البوت، او مشرف تيليجرام يقدر يثبت"""
    try:
        if admin_pls(uid, cid):
            return True
    except Exception:
        pass
    try:
        gm = c.get_chat_member(cid, uid)
    except Exception as e:
        print(f"jk36 get_chat_member: {e}")
        return False
    if gm.status == ChatMemberStatus.OWNER:
        return True
    return bool(gm.status == ChatMemberStatus.ADMINISTRATOR and gm.privileges
                and getattr(gm.privileges, "can_pin_messages", False))


def jk36_flow(c, m):
    """True لو الرسالة كانت امر تثبيت واتعامل معاها"""
    user = getattr(m, "from_user", None)
    if not user or user.is_bot:
        return False
    if jk36_clean(m.text) not in JK36_WORDS:
        return False
    target = getattr(m, "reply_to_message", None)
    if not target:
        return False
    uid, cid = user.id, m.chat.id
    if r.get(f"{uid}:mute:{cid}{hmshelp}") or r.get(f"{uid}:mute:{hmshelp}"):
        return False
    k = r.get(f"{hmshelp}:botkey") or "«"
    if not jk36_is_admin(c, cid, uid):
        m.reply(f"{k} {JK36_NOT_ADMIN}", quote=True)
        return True
    try:
        c.pin_chat_message(cid, target.id, disable_notification=False)
    except Exception as e:
        err = str(e).upper()
        print(f"jk36 pin: {e}")
        if "ADMIN_REQUIRED" in err or "RIGHT_FORBIDDEN" in err or "NOT_ENOUGH_RIGHTS" in err:
            m.reply(f"{k} ما اقدر اثبت، اديني صلاحية ( تثبيت الرسائل ) في الجروب", quote=True)
        else:
            m.reply(f"{k} تيليجرام رفض تثبيت الرسالة دي", quote=True)
        return True
    m.reply(f"{k} تم ثبتت الرسالة", quote=True)
    return True


@app.on_message(filters.text & filters.group, group=-1671)
def jk36_text(c, m):
    handled = False
    try:
        handled = jk36_flow(c, m)
    except Exception as e:
        print(f"jk36_flow: {e}")
    if handled:
        m.stop_propagation()


try:
    JK_PAGE_A = JK_PAGE_A + "\n⌯ ث / ثبت ↢ بالرد على رسالة تثبتها في الجروب (لأي ادمن)"
    JK_PAGES["A"] = JK_PAGE_A
except Exception as _e:
    print(f"jk36 help page: {_e}")
