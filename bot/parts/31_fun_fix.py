# -*- coding: utf-8 -*-
"""Make «تف» and the fun (التسلية) commands answer reliably.

Fixes, without touching the protected 06_fun.py:
  1. parse_mode="html" passed as a plain string is normalised to the pyrogram enum
     (a rejected parse_mode made every fun reply fail).
  2. Sending the text + animation/video/sticker falls back step by step
     (formatted caption -> plain caption -> plain text) instead of failing silently.
  3. An error inside «تف» is logged and answered, no longer swallowed by stop_propagation().
  4. If التسلية is disabled in the group, the bot says so (once a minute) instead of staying silent.
"""
import html as _jk31_html
import inspect as _jk31_inspect
import random as _jk31_random
import re as _jk31_re
import traceback as _jk31_tb


def jk31_mode(name):
    """pyrogram ParseMode member by name ('HTML', 'DISABLED'), or None if unavailable."""
    try:
        from pyrogram import enums as _en
        return getattr(_en.ParseMode, name)
    except Exception:
        return None


def jk31_plain(text):
    return _jk31_html.unescape(_jk31_re.sub(r"<[^>]+>", "", text or ""))


def jk31_patch_parse_mode():
    """Accept parse_mode="html"/"markdown" strings everywhere (idempotent)."""
    try:
        from pyrogram.parser import parser as _pp
        Parser = _pp.Parser
        orig = Parser.parse
        if getattr(orig, "_jk31", False):
            return True

        def _norm(value):
            if isinstance(value, str):
                member = jk31_mode(value.strip().upper())
                if member is not None:
                    return member
            return value

        def _fix(args, kwargs):
            if args:
                args = (_norm(args[0]),) + tuple(args[1:])
            if "mode" in kwargs:
                kwargs["mode"] = _norm(kwargs["mode"])
            return args, kwargs

        if _jk31_inspect.iscoroutinefunction(orig):
            async def parse(self, text, *args, **kwargs):
                args, kwargs = _fix(args, kwargs)
                return await orig(self, text, *args, **kwargs)
        else:
            def parse(self, text, *args, **kwargs):
                args, kwargs = _fix(args, kwargs)
                return orig(self, text, *args, **kwargs)
        parse._jk31 = True
        Parser.parse = parse
        return True
    except Exception as e:
        print(f"jk31 parse_mode patch skipped: {type(e).__name__}: {e}", flush=True)
        return False


jk31_patch_parse_mode()


def jk31_reply(m, text, **kw):
    """Reply with HTML; if Telegram/pyrogram rejects it, send the same text as plain text."""
    try:
        return m.reply(text, quote=True, parse_mode=jk31_mode("HTML"), **kw)
    except Exception as e:
        print(f"jk31 reply html failed: {type(e).__name__}: {e}", flush=True)
    return m.reply(jk31_plain(text), quote=True, parse_mode=jk31_mode("DISABLED"), **kw)


def jk31_send_media(c, m, category, text):
    """Text + a random factory media item. Always ends with at least the text."""
    try:
        items = list(jk_fun_factory_media_items(category) or [])
    except Exception as e:
        print(f"jk31 media list [{category}]: {type(e).__name__}: {e}", flush=True)
        items = []
    _jk31_random.shuffle(items)
    for item in items[:3]:
        path, kind = item["path"], item["type"]
        try:
            if kind == "sticker":
                sent = jk_fun_send_sticker(c, m, path)
                jk31_reply(m, text)
                return sent if sent is not None else True
            send = m.reply_animation if kind == "animation" else m.reply_video
            last = None
            for mode, caption in ((jk31_mode("HTML"), text), (jk31_mode("DISABLED"), jk31_plain(text))):
                try:
                    return send(path, caption=caption, quote=True, parse_mode=mode)
                except Exception as e:
                    last = e
            raise last
        except Exception as e:
            print(f"jk31 media send [{category}/{kind}] {path}: {type(e).__name__}: {e}", flush=True)
    return jk31_reply(m, text)


jk_fun_send_factory_media = jk31_send_media

_jk31_orig_spit = globals().get("jk26_fun_spit") or globals().get("jk_fun_spit")


def jk31_fun_spit(c, m):
    """«تف» that can never fail silently."""
    try:
        return _jk31_orig_spit(c, m)
    except Exception as e:
        print("jk31 spit error:\n" + _jk31_tb.format_exc(), flush=True)
    try:
        return jk31_reply(m, "😂 تف! (حصلت مشكلة بسيطة وقت العرض، جرب مرة ثانية)")
    except Exception as e:
        print(f"jk31 spit fallback failed: {type(e).__name__}: {e}", flush=True)
    return None


jk_fun_spit = jk31_fun_spit


def jk31_fun_command(text):
    """True if `text` is one of the fun commands (تف / رفع X / تنزيل X)."""
    t = " ".join((text or "").split())
    if t.startswith("/"):
        t = t[1:].split("@", 1)[0].strip()
    if t in ("تف", "تفل"):
        return True
    parts = t.split(" ", 1)
    aliases = globals().get("JK_FUN_ALIAS") or {}
    return len(parts) == 2 and parts[0] in ("رفع", "تنزيل") and parts[1] in aliases


def jk31_fun_hint(c, m):
    user = getattr(m, "from_user", None)
    if not user or getattr(user, "is_bot", False):
        return
    cid = m.chat.id
    if not r.get(f"{cid}:disableFun:{hmshelp}"):
        return
    text = (getattr(m, "text", None) or "").strip()
    try:
        name = (get_bot_name() or "").strip()
        if name and text.startswith(name + " "):
            text = text[len(name):].strip()
    except Exception:
        pass
    if not jk31_fun_command(text):
        return
    if r.get(f"{user.id}:mute:{cid}{hmshelp}") or r.get(f"{user.id}:mute:{hmshelp}"):
        return
    if not r.set(f"{cid}:funHint:{hmshelp}", 1, ex=60, nx=True):
        return                                   # already told the group in the last minute
    k = r.get(f"{hmshelp}:botkey") or ""
    m.reply(f"{k} التسلية معطلة في هذا الجروب\n{k} المدير يكتب «تفعيل التسلية» وترجع الأوامر تشتغل", quote=True)


@app.on_message(filters.text & filters.group, group=-59)
def jk31_fun_disabled_hint(c, m):
    try:
        jk31_fun_hint(c, m)
    except Exception as e:
        print(f"jk31 fun hint: {type(e).__name__}: {e}", flush=True)
