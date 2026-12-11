# -*- coding: utf-8 -*-
"""اوامر الحظر والتقييد والطرد دايما ليها رد: لو تيليجرام رفض التنفيذ، البوت يرد برد قصير بدل ما يسكت.

القديم (03 / 09): البوت بينادي restrict_chat_member / ban_chat_member / unban_chat_member، ولو تيليجرام رفض (البوت مالوش صلاحية،
المستهدف مشرف البوت مارفعهوش، ...) الـ handler بيقع بخطأ والعضو ما بيشوفش اي رد.
هنا: بنلف الدوال التلاتة على Client. لو الاستدعاء جه من handler امر اشراف (نفس اوامر 97) كتبه ادمن او فوق،
ورفض تيليجرام اتحول لرد قصير على رسالة الامر، وبعدين الخطأ بيتكمل زي ما كان (فالامر القديم ما بيرجعش «تم ... ✅» غلط).
  • مفيش صلاحية للبوت / حقوق ناقصة  -> «لا املك الصلاحيه لفعل هذا ✨»
  • المستهدف مشرف / مالك             -> «لا يمكنني تنفيذ هذا الامر على مشرف ✨»
  • اي رفض تاني من تيليجرام           -> «تعذر تنفيذ الامر ✨»
تدور على رسالة الامر في الـ handler الي ناده (متغير m) ومابترد الا على اوامر الاشراف بس، فالطرد/الحظر التلقائي (حماية، تصفية...) ما بيتأثرش.
بتتخطى الاستدعاءات اللي جوه event loop (زي Chat.unban_member): دي بتعدّي زي ما هي.
"""
import sys as _g98_sys

JK98_NO_RIGHT = ("ChatAdminRequired", "RightForbidden", "ChatAdminInviteRequired", "ChatWriteForbidden")
JK98_ON_ADMIN = ("UserAdminInvalid", "UserCreator", "UserIdInvalid_ADMIN")
JK98_SKIP = ("FloodWait", "FloodTest", "SlowmodeWait")
JK98_TEXT_NO_RIGHT = "لا املك الصلاحيه لفعل هذا ✨"
JK98_TEXT_ON_ADMIN = "لا يمكنني تنفيذ هذا الامر على مشرف ✨"
JK98_TEXT_GENERIC = "تعذر تنفيذ الامر ✨"
_JK98_DONE = {}


def jk98_error_text(exc):
    """رد قصير لخطأ تيليجرام (RPCError)، او None لو مش خطأ تيليجرام / مش محتاج رد."""
    names = [c.__name__ for c in type(exc).__mro__]
    if "RPCError" not in names:
        return None
    if any(n in JK98_SKIP for n in names):
        return None
    if any(n in JK98_NO_RIGHT for n in names):
        return JK98_TEXT_NO_RIGHT
    if any(n in JK98_ON_ADMIN for n in names):
        return JK98_TEXT_ON_ADMIN
    return JK98_TEXT_GENERIC


def jk98_find_msg(depth=2):
    f = _g98_sys._getframe(depth)
    for _ in range(60):
        if f is None:
            return None
        mm = f.f_locals.get("m")
        if mm is not None and hasattr(mm, "reply") and hasattr(mm, "from_user") and hasattr(mm, "text"):
            return mm
        f = f.f_back
    return None


def jk98_text_of(m):
    text = " ".join((getattr(m, "text", "") or "").split())
    try:
        name = str(get_bot_name() or "").strip()
        if name and text.startswith(name + " "):
            text = text[len(name) + 1:].strip()
    except Exception:
        pass
    return text


def jk98_on_error(exc):
    reply = jk98_error_text(exc)
    if not reply:
        return
    m = jk98_find_msg(3)
    if m is None or not getattr(m, "from_user", None) or getattr(m.from_user, "is_bot", False):
        return
    if not jk97_is_restrict_cmd(jk98_text_of(m), bool(getattr(m, "reply_to_message", None))):
        return
    if not admin_pls(m.from_user.id, m.chat.id):
        return
    key = (m.chat.id, getattr(m, "id", id(m)))
    if key in _JK98_DONE:
        return
    if len(_JK98_DONE) > 500:
        _JK98_DONE.clear()
    _JK98_DONE[key] = 1
    m.reply(reply, quote=True)


def jk98_wrap(orig):
    def wrapped(self, *args, **kwargs):
        try:
            return orig(self, *args, **kwargs)
        except Exception as e:
            try:
                jk98_on_error(e)
            except Exception as e2:
                print(f"jk98 reply: {type(e2).__name__}: {e2}", flush=True)
            raise
    wrapped.__jk98__ = True
    wrapped.__doc__ = getattr(orig, "__doc__", None)
    return wrapped


def jk98_install(cls, names):
    for name in names:
        orig = getattr(cls, name, None)
        if orig is not None and not getattr(orig, "__jk98__", False):
            setattr(cls, name, jk98_wrap(orig))


try:
    from pyrogram import Client as _Jk98Client
    jk98_install(_Jk98Client, ("restrict_chat_member", "ban_chat_member", "unban_chat_member"))
except Exception as _e98:
    print(f"jk98 install: {type(_e98).__name__}: {_e98}", flush=True)
