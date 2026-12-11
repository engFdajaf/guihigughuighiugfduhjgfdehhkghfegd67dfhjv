# -*- coding: utf-8 -*-
"""رسايل الرفع والتنزيل («تم رفع ...» / «تم تنزيل ...») بقت لينك ازرق مباشر لاضافة البوت.

  في مجموعة  -> t.me/<البوت>?startgroup=...&admin=...    (نفس لينك «Add Me To Your Group» بنفس الصلاحيات)
  في قناة    -> t.me/<البوت>?startchannel=...&admin=...  (اضافة البوت لقناة)

الرسايل دي متفرقة في ملفات كتير (11 / 06 / 21 مختومة) فبنعترض Message.reply / reply_text / edit_text / edit
و Client.send_message مرة واحدة هنا (نفس اسلوب 64) ونبدّل السطر اللي فيه الرفع/التنزيل بس بلينك:
  * نص عادي (من غير تنسيق)       -> السطر ينقلب لينك والرد يبقى HTML.
  * رد parse_mode=HTML اصلا        -> السطور اللي من غير وسوم بس بتتحول (سطر المنشن / <b> زي ما هو).
  * نص فيه markdown (` ** __ ](...) -> بيعدّي زي ما هو (عشان ما نبوّظش المنشن).
اللي مش رفع/تنزيل (نسخة البنك، طرد البوت من قناة، ...) بيعدّي زي ما هو. لو اسم البوت مش معروف بيتبعت النص من غير لينك.
نصوص 75 المبدّلة (✅ -> ✨) بنطبقها هنا الاول عشان الربط ما يمنعش تبديلها.
"""
import asyncio as _p96_asyncio
import html as _p96_html
import re as _p96_re

JK96_RE = _p96_re.compile(r"تم\s+(?:رفع|تنزيل)")
JK96_SKIP = ("نسخة", "البوت", "تنزيل/طرد", "تعذر")
JK96_MAX_LINE = 200
JK96_MD = ("`", "**", "__", "](")
JK96_GROUP_RIGHTS = ("ban_users+restrict_members+delete_messages+add_admins+change_info+invite_users+"
                     "pin_messages+manage_call+manage_chat+manage_video_chats+promote_members")
JK96_CHANNEL_RIGHTS = "change_info+post_messages+edit_messages+delete_messages+invite_users+add_admins+manage_chat+manage_call"
_JK96_CHAT_KIND = {}


def jk96_is_promo_line(line):
    return (isinstance(line, str) and len(line) <= JK96_MAX_LINE and "<" not in line
            and bool(JK96_RE.search(line)) and not any(x in line for x in JK96_SKIP))


def jk96_url(username, channel=False):
    username = str(username or "").lstrip("@")
    if not username:
        return ""
    if channel:
        return f"https://t.me/{username}?startchannel=Commands&admin={JK96_CHANNEL_RIGHTS}"
    return f"https://t.me/{username}?startgroup=Commands&admin={JK96_GROUP_RIGHTS}"


def _jk96_is_html(pm):
    return pm is not None and "HTML" in str(pm).upper() and "DEFAULT" not in str(pm).upper()


def jk96_rewrite(text, parse_mode, username, channel=False):
    """(نص جديد, parse_mode جديد) لو فيه رفع/تنزيل، والا None."""
    if not isinstance(text, str) or not username:
        return None
    mapped = globals().get("_P75_MAP", {}).get(text.strip())      # ✅ -> ✨ (نفس تبديل 75)
    if mapped:
        text = mapped
    if not any(jk96_is_promo_line(ln) for ln in text.split("\n")):
        return None
    url = jk96_url(username, channel)
    html_mode = _jk96_is_html(parse_mode)
    if not html_mode:
        if parse_mode is not None or "<" in text or any(x in text for x in JK96_MD):
            return None
    out = []
    for ln in text.split("\n"):
        if jk96_is_promo_line(ln):
            body = ln if html_mode else _p96_html.escape(ln, quote=False)
            out.append(f'<a href="{url}">{body}</a>')
        else:
            out.append(ln if html_mode else _p96_html.escape(ln, quote=False))
    return "\n".join(out), _jk96_parse_html()


def _jk96_parse_html():
    return globals()["_enums"].ParseMode.HTML


def _jk96_username(obj):
    u = globals().get("botUsername") or ""
    if u:
        return u
    try:
        client = getattr(obj, "_client", obj)
        return client.me.username or ""
    except Exception:
        return ""


def _jk96_msg_channel(msg):
    t = getattr(getattr(msg, "chat", None), "type", None)
    return "CHANNEL" in str(t).upper()


def jk96_wrap_msg(orig):
    def wrapped(self, text, *args, **kwargs):
        try:
            new = jk96_rewrite(text, kwargs.get("parse_mode"), _jk96_username(self), _jk96_msg_channel(self))
            if new:
                text = new[0]
                kwargs = dict(kwargs)
                kwargs["parse_mode"] = new[1]
                kwargs.setdefault("disable_web_page_preview", True)
        except Exception as e:
            print(f"jk96 rewrite: {type(e).__name__}: {e}", flush=True)
        return orig(self, text, *args, **kwargs)
    wrapped.__jk96__ = True
    wrapped.__doc__ = getattr(orig, "__doc__", None)
    return wrapped


def _jk96_client_channel(client, chat_id):
    if chat_id in _JK96_CHAT_KIND:
        return _JK96_CHAT_KIND[chat_id]
    try:
        _p96_asyncio.get_running_loop()
        return False                      # جوه event loop: مش هنعمل طلب اضافي، بنفترض مجموعة
    except RuntimeError:
        pass
    try:
        res = client.get_chat(chat_id)
        kind = "CHANNEL" in str(res.type).upper()
    except Exception:
        kind = False
    _JK96_CHAT_KIND[chat_id] = kind
    return kind


def jk96_wrap_client(orig):
    def wrapped(self, chat_id, text, *args, **kwargs):
        try:
            if isinstance(text, str) and any(jk96_is_promo_line(ln) for ln in text.split("\n")):
                new = jk96_rewrite(text, kwargs.get("parse_mode"), _jk96_username(self),
                                   _jk96_client_channel(self, chat_id))
                if new:
                    text = new[0]
                    kwargs = dict(kwargs)
                    kwargs["parse_mode"] = new[1]
                    kwargs.setdefault("disable_web_page_preview", True)
        except Exception as e:
            print(f"jk96 rewrite: {type(e).__name__}: {e}", flush=True)
        return orig(self, chat_id, text, *args, **kwargs)
    wrapped.__jk96__ = True
    wrapped.__doc__ = getattr(orig, "__doc__", None)
    return wrapped


def jk96_install(cls, names, wrap):
    for name in names:
        orig = getattr(cls, name, None)
        if orig is not None and not getattr(orig, "__jk96__", False):
            setattr(cls, name, wrap(orig))


try:
    from pyrogram.types import Message as _Jk96Message
    jk96_install(_Jk96Message, ("reply_text", "reply", "edit_text", "edit"), jk96_wrap_msg)
except Exception as _e96:
    print(f"jk96 install message: {type(_e96).__name__}: {_e96}", flush=True)

try:
    from pyrogram import Client as _Jk96Client
    jk96_install(_Jk96Client, ("send_message",), jk96_wrap_client)
except Exception as _e96b:
    print(f"jk96 install client: {type(_e96b).__name__}: {_e96b}", flush=True)
