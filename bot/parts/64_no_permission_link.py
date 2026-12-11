# -*- coding: utf-8 -*-
"""رسالتين لغير المشرف (زي بوت النقيب):
  - اوامر التحكم (ايقاف/تخطي/استكمال/تثبيت...): «يجب انت تكون مشرف لاستخدام الامر 🖱️»
  - باقي الاوامر المحجوبة (كتم/حظر/...): «انت لا تملك الصلاحيه لفعل هذا ✨» لينك ازرق على البوت.

رسالة «انت لا تملك الصلاحيه لفعل هذا ✨» برابط ازرق مباشر على البوت.

اي عضو ما عندوش صلاحية الامر بيشوف نفس الرسالة في كل الاوامر، والرسالة كلها لينك على البوت (t.me/<البوت>).
الرفض متفرق في اكتر من ملف («عذراً الامر يخص ↤〖 الادمن 〗فقط .» / «هذا الامر يخص ( المدير وفوق ) بس» /
«✨ انت لا تملك الصلاحيه لفعل هذا») ومنها ملفات مختومة، فبنعترض Message.reply مرة واحدة هنا ونبدّل نص الرفض بس.
كمان «هذا المستخدم غير موجود في قائمه المشرفين ✨» (تنزيل ادمن لعضو مش مشرف) بقت لينك ازرق على البوت بنفس الطريقة.
كمان «تم تعيين الاسم بنجاح ✨» و«تم تعيين الصورة بنجاح ✨» و«انا لا امتلك الصلاحيات الكافيه للقيام بذلك ✨» (زي بوت كوبرا) لينك ازرق على البوت.
اي رد تاني بيعدّي زي ما هو. لو اسم البوت مش معروف بيتبعت النص من غير لينك.
"""

JK64_TEXT = "انت لا تملك الصلاحيه لفعل هذا ✨"
JK64_MARKERS = ("عذراً الامر يخص", "عذرا الامر يخص", "عذراً الأمر يخص", "عذرا الأمر يخص",
                "هذا الامر يخص", "هذا الأمر يخص", "انت لا تملك الصلاحيه لفعل هذا",
                "انت لا تملك الصلاحية لفعل هذا")
JK64_MAX_LEN = 120
# رسائل تانية بتتعرض لينك ازرق على البوت (النص نفسه بيفضل زي ما هو)
JK64_LINK_ONLY = ("هذا المستخدم غير موجود في قائمه المشرفين ✨",
                  "تم تعيين الاسم بنجاح ✨", "تم تعيين الصورة بنجاح ✨",
                  "انا لا امتلك الصلاحيات الكافيه للقيام بذلك ✨")
# اوامر التحكم (ايقاف / تخطي / استكمال / تثبيت ...): نفس رسالة بوت النقيب لغير المشرف، من غير لينك.
JK64_ADMIN_TEXT = "يجب انت تكون مشرف لاستخدام الامر 🖱️"
JK64_ADMIN_MARKERS = ("يجب انت تكون ادمن للقيام بذلك", "يجب ان تكون ادمن لتنفيذ الامر",
                      "يجب ان تكون ادمن لاستخدام الامر", "يجب انت تكون مشرف لاستخدام الامر")


def jk64_is_denial(text):
    return isinstance(text, str) and len(text) <= JK64_MAX_LEN and any(x in text for x in JK64_MARKERS)


def jk64_is_admin_denial(text):
    return isinstance(text, str) and len(text) <= JK64_MAX_LEN and any(x in text for x in JK64_ADMIN_MARKERS)


def jk64_link_text(username):
    username = str(username or "").lstrip("@")
    if not username:
        return JK64_TEXT, False
    return f'<a href="https://t.me/{username}">{JK64_TEXT}</a>', True


def jk64_is_link_only(text):
    return isinstance(text, str) and text.strip() in JK64_LINK_ONLY


def jk64_link_same(text, username):
    """(نص HTML بلينك على البوت، True) او (النص زي ما هو، False) لو اسم البوت مش معروف."""
    username = str(username or "").lstrip("@")
    text = str(text).strip()
    if not username:
        return text, False
    return f'<a href="https://t.me/{username}">{text}</a>', True


def jk64_username(msg):
    u = globals().get("botUsername") or ""
    if u:
        return u
    try:
        return msg._client.me.username or ""
    except Exception:
        return ""


def jk64_wrap(orig):
    def reply(self, *args, **kwargs):
        try:
            if args:
                text, rest = args[0], args[1:]
                key = None
            else:
                text, rest, key = kwargs.get("text"), (), "text"
            if jk64_is_admin_denial(text):
                new = JK64_ADMIN_TEXT
                if key:
                    kwargs[key] = new
                else:
                    args = (new,) + tuple(rest)
            elif jk64_is_link_only(text):
                new, is_link = jk64_link_same(text, jk64_username(self))
                if is_link:
                    kwargs = dict(kwargs)
                    kwargs["parse_mode"] = _enums.ParseMode.HTML
                    kwargs.setdefault("disable_web_page_preview", True)
                if key:
                    kwargs[key] = new
                else:
                    args = (new,) + tuple(rest)
            elif jk64_is_denial(text):
                new, is_link = jk64_link_text(jk64_username(self))
                if is_link:
                    kwargs = dict(kwargs)
                    kwargs["parse_mode"] = _enums.ParseMode.HTML
                    kwargs.setdefault("disable_web_page_preview", True)
                if key:
                    kwargs[key] = new
                else:
                    args = (new,) + tuple(rest)
        except Exception as e:
            print(f"jk64 rewrite: {type(e).__name__}: {e}", flush=True)
        return orig(self, *args, **kwargs)
    reply.__jk64__ = True
    reply.__doc__ = getattr(orig, "__doc__", None)
    return reply


def jk64_install(message_cls):
    for name in ("reply_text", "reply"):
        orig = getattr(message_cls, name, None)
        if orig is not None and not getattr(orig, "__jk64__", False):
            setattr(message_cls, name, jk64_wrap(orig))


try:
    from pyrogram.types import Message as _Jk64Message
    jk64_install(_Jk64Message)
except Exception as _e64:
    print(f"jk64 install: {type(_e64).__name__}: {_e64}", flush=True)
