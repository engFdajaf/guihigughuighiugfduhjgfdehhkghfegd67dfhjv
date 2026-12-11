# -*- coding: utf-8 -*-
"""البوت يتحقق من صلاحيات نفسه الاول (قبل صلاحية اللي كتب الامر) في اوامر الحظر والتقييد والطرد.

لو البوت مش ادمن او مفيش معاه صلاحية «حظر الاعضاء» (can_restrict_members) يرد:
    «لا املك الصلاحيه لفعل هذا ✨»
حتى لو اللي كتب الامر ادمن مش واخد صلاحية الحظر (يعني الرد بتاع البوت بيسبق رد «انت لا تملك الصلاحيه»).

الاوامر: حظر / تقييد / طرد (بالرد او بيوزر/ايدي) • الغاء الحظر / رفع الحظر / الغاء التقييد / رفع القيود •
         مسح المحظورين / مسح المقيدين / طرد البوتات.
بيتطبق على الادمنية وفوق بس (العضو العادي بيكمل على رده القديم)، وبيقف عند الرد (stop_propagation) فالاوامر القديمة ما بتتنفذش.
لو تيليجرام ما ردش على سؤال صلاحيات البوت: مفيش حجب، الامر يكمل زي ما كان.
03 مش مختوم لكن مفيش داعي نلمسه: الـ handler هنا في group=-1699 قبل handlers الاوامر.
"""
import time as _g97_time

JK97_TEXT = "لا املك الصلاحيه لفعل هذا ✨"
JK97_WITH_TARGET = ("حظر", "تقييد", "طرد", "الغاء الحظر", "رفع الحظر", "الغاء تقييد", "الغاء التقييد", "رفع القيود")
JK97_ALONE = ("مسح المحظورين", "مسح المقيدين", "طرد البوتات")
JK97_TTL = 5.0
_JK97_CACHE = {}


def jk97_is_restrict_cmd(text, has_reply):
    """نص الامر (بعد تنضيف المسافات) -> هل هو امر محتاج صلاحية حظر للبوت."""
    if text in JK97_ALONE:
        return True
    for cmd in JK97_WITH_TARGET:
        if text == cmd:
            return bool(has_reply)
        if text.startswith(cmd + " ") and len(text.split()) == len(cmd.split()) + 1:
            return True
    return False


def jk97_bot_can_restrict(c, cid):
    """True / False، او None لو تيليجرام ما ردش (مش بنحجب)."""
    now = _g97_time.time()
    hit = _JK97_CACHE.get(cid)
    if hit and now - hit[0] < JK97_TTL:
        return hit[1]
    try:
        gm = c.get_chat_member(cid, c.me.id)
    except Exception as e:
        print(f"jk97 bot rights: {type(e).__name__}: {e}", flush=True)
        return None
    if gm.status == ChatMemberStatus.OWNER:
        ok = True
    elif gm.status == ChatMemberStatus.ADMINISTRATOR:
        ok = bool(getattr(getattr(gm, "privileges", None), "can_restrict_members", False))
    else:
        ok = False
    _JK97_CACHE[cid] = (now, ok)
    return ok


@app.on_message(filters.group & filters.text, group=-1699)
def jk97_gate(c, m):
    try:
        if not m.from_user or m.from_user.is_bot:
            return
        text = " ".join((m.text or "").split())
        try:
            name = str(get_bot_name() or "").strip()
            if name and text.startswith(name + " "):
                text = text[len(name) + 1:].strip()
        except Exception:
            pass
        if not jk97_is_restrict_cmd(text, bool(m.reply_to_message)):
            return
        if not admin_pls(m.from_user.id, m.chat.id):
            return
        if jk97_bot_can_restrict(c, m.chat.id) is not False:
            return
        m.reply(JK97_TEXT, quote=True)
        m.stop_propagation()
    except Exception as e:
        if type(e).__name__ == "StopPropagation":
            raise
        print(f"jk97 gate: {type(e).__name__}: {e}", flush=True)
