# -*- coding: utf-8 -*-
"""كتم الادمن: خاص بمبرمج السورس فقط (PROGRAMMER_ID).

- «كتم ادمن» بالرد او باليوزر/الايدي: كل رسالة بيبعتها الشخص ده في الجروب بتتحذف تلقائي.
- «الغاء كتم ادمن» (او «فك كتم ادمن»): يرجع يتكلم طبيعي.
- «الادمنيه المكتومين»: قايمة المكتومين في الجروب.

ليه الحذف بدل تقييد تيليجرام؟ تيليجرام ما بيسمحش للبوت يقيّد ادمن (ولا مالك الجروب)
الا لو نزّله الاول، والتنزيل ممكن ما يتعملش ولو اتعمل بيضيّع صلاحياته. الحذف التلقائي
بيشتغل على اي ادمن ومالك، من غير ما ياخد منه رتبته، وبيتلغي بامر واحد.
اي حد غير مبرمج السورس بيكتب الامر مش بيحصله اي حاجة والامر يكمل في باقي البوت عادي.
الشرط الوحيد: البوت يكون ادمن بصلاحية حذف الرسائل في الجروب.
ملف مستقل غير محمي بختم الحقوق.
"""

import html as _pam_html

_PAM_HANDLER_GROUP = -70


def _pam_is_programmer(user_id):
    try:
        programmer = int(globals().get("PROGRAMMER_ID") or globals().get("JK_PROG_ID") or 0)
        return bool(programmer and int(user_id) == programmer)
    except Exception:
        return False


def _pam_key(cid, uid):
    return f"{cid}:admmute:{uid}:{hmshelp}"


def _pam_list_key(cid):
    return f"{cid}:admmuteList:{hmshelp}"


def _pam_text(m):
    text = getattr(m, "text", None) or getattr(m, "caption", None) or ""
    try:
        return _rp_normalize(text)
    except Exception:
        return " ".join(str(text).split())


def _pam_parse(text):
    """(action, rest) او (None, None). action: mute / unmute / list."""
    t = " ".join(str(text or "").split())
    t = t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    for prefix in ("الغاء كتم ادمن", "فك كتم ادمن", "رفع كتم ادمن"):
        if t == prefix or t.startswith(prefix + " "):
            return "unmute", t[len(prefix):].strip()
    if t in ("الادمنيه المكتومين", "الادمنية المكتومين", "المكتومين ادمن"):
        return "list", ""
    for prefix in ("كتم ادمن",):
        if t == prefix or t.startswith(prefix + " "):
            return "mute", t[len(prefix):].strip()
    return None, None


def _pam_mention(user_id, name):
    return f'<a href="tg://user?id={int(user_id)}">{_pam_html.escape(str(name or user_id))}</a>'


def _pam_resolve(c, m, rest):
    """(id, name) للهدف من الرد او من يوزر/ايدي، او (None, سبب)."""
    replied = getattr(m, "reply_to_message", None)
    ruser = getattr(replied, "from_user", None) if replied else None
    if ruser and not rest:
        return int(ruser.id), (getattr(ruser, "first_name", None) or str(ruser.id))
    token = (rest or "").split(" ", 1)[0].strip()
    if not token:
        return None, "رد على رسالة الادمن او اكتب يوزره/ايديه بعد الامر"
    try:
        chat = c.get_chat(int(token) if token.lstrip("-").isdigit() else token)
    except Exception:
        return None, "مش لاقي الشخص ده، جرب بالرد على رسالته"
    return int(chat.id), (getattr(chat, "first_name", None) or getattr(chat, "title", None) or str(chat.id))


def _pam_bot_can_delete(c, cid):
    """True / False / None (مش قادر يتأكد)."""
    try:
        me = c.get_chat_member(int(cid), int(c.me.id))
    except Exception:
        return None
    status = str(getattr(me, "status", "")).lower().split(".")[-1]
    if status == "owner":
        return True
    if status != "administrator":
        return False
    return bool(getattr(getattr(me, "privileges", None), "can_delete_messages", False))


def _pam_muted_ids(cid):
    ids = []
    for raw in r.smembers(_pam_list_key(cid)) or ():
        try:
            ids.append(int(raw.decode() if isinstance(raw, bytes) else raw))
        except Exception:
            continue
    return ids


def _pam_handle_command(c, m, action, rest):
    cid = m.chat.id
    if action == "list":
        ids = [i for i in _pam_muted_ids(cid) if r.get(_pam_key(cid, i))]
        if not ids:
            return m.reply("مفيش ادمنيه مكتومين في الجروب ده ✅", quote=True)
        lines = []
        for i, uid in enumerate(ids, 1):
            name = str(uid)
            try:
                chat = c.get_chat(uid)
                name = getattr(chat, "first_name", None) or getattr(chat, "title", None) or name
            except Exception:
                pass
            lines.append(f"{i}- {_pam_mention(uid, name)} <code>{uid}</code>")
        return m.reply("الادمنيه المكتومين:\n" + "\n".join(lines), quote=True, parse_mode="html")

    uid, info = _pam_resolve(c, m, rest)
    if uid is None:
        return m.reply(info, quote=True)
    name = info
    if _pam_is_programmer(uid):
        return m.reply("مش هكتمك يا كبير 😂🎸", quote=True)
    if uid == int(hmshelp) or uid == int(c.me.id):
        return m.reply("مش هكتم نفسي 😹", quote=True)

    if action == "unmute":
        if not r.get(_pam_key(cid, uid)):
            return m.reply(f"{_pam_mention(uid, name)} مش مكتوم أصلاً", quote=True, parse_mode="html")
        r.delete(_pam_key(cid, uid))
        r.srem(_pam_list_key(cid), uid)
        return m.reply(f"تم فك الكتم عن {_pam_mention(uid, name)} ✅", quote=True, parse_mode="html")

    # mute
    if r.get(_pam_key(cid, uid)):
        return m.reply(f"{_pam_mention(uid, name)} مكتوم من قبل", quote=True, parse_mode="html")
    r.set(_pam_key(cid, uid), 1)
    r.sadd(_pam_list_key(cid), uid)
    can_delete = _pam_bot_can_delete(c, cid)
    note = ""
    if can_delete is False:
        note = "\n⚠️ البوت مش ادمن بصلاحية «حذف الرسائل» هنا، اديله الصلاحية دي عشان الكتم يشتغل."
    return m.reply(f"تم كتم {_pam_mention(uid, name)} ✅\nكل رسايله هتتحذف تلقائي.{note}",
                   quote=True, parse_mode="html")


@app.on_message(filters.group & (filters.text | filters.caption), group=_PAM_HANDLER_GROUP)
def _pam_programmer_commands(c, m):
    try:
        if not m.from_user or not _pam_is_programmer(m.from_user.id):
            return
        action, rest = _pam_parse(_pam_text(m))
        if not action:
            return
        _pam_handle_command(c, m, action, rest)
        m.stop_propagation()
    except Exception as exc:
        if type(exc).__name__ == "StopPropagation":
            raise
        print(f"programmer admin mute command: {type(exc).__name__}: {exc}", flush=True)


@app.on_message(filters.group, group=_PAM_HANDLER_GROUP + 1)
def _pam_delete_muted(c, m):
    try:
        user = getattr(m, "from_user", None)
        if not user or _pam_is_programmer(user.id):
            return
        if not r.get(_pam_key(m.chat.id, user.id)):
            return
        try:
            m.delete()
        except Exception as exc:
            print(f"admin mute delete failed: {type(exc).__name__}: {exc}", flush=True)
        m.stop_propagation()
    except Exception as exc:
        if type(exc).__name__ == "StopPropagation":
            raise
        print(f"admin mute guard: {type(exc).__name__}: {exc}", flush=True)
