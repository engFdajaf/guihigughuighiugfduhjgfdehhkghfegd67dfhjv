# -*- coding: utf-8 -*-
"""الموزّع: أي رسالة نصية في الخاص تروح هنا — حالة انتظار؟ زر؟ ولا أمر؟"""
from pyrogram import filters
from pyrogram.enums import ChatMemberStatus
from ..app import app, ROUTES, STATES, STATE_HANDLERS, CANCEL, clear_state, user_panel, is_admin, ikb, EN_TO_AR
from .. import db
import time

_FORCE_SUB_CACHE = {}  # (user_id, channel) -> (not_subscribed, expiry)
_FORCE_SUB_CACHE_TTL = 15          # للي مش مشترك (يتأكد بسرعة بعد الاشتراك)
_FORCE_SUB_OK_TTL = 180            # للمشترك: مفيش داعي نسأل تيليجرام كل رسالة


def _cache_force_sub(key, not_subscribed, expiry):
    if len(_FORCE_SUB_CACHE) >= 5000:
        now = time.monotonic()
        for old_key, value in list(_FORCE_SUB_CACHE.items()):
            if value[1] <= now:
                _FORCE_SUB_CACHE.pop(old_key, None)
        if len(_FORCE_SUB_CACHE) >= 10000:
            _FORCE_SUB_CACHE.clear()
    _FORCE_SUB_CACHE[key] = (not_subscribed, expiry)


async def _not_subscribed(c, m, force_refresh=False):
    """بيرجع True لو الاشتراك الاجباري شغال والمستخدم لسه مش مشترك في قناة المصنع"""
    if db.get("force_sub_enabled") != "1":
        return False
    ch = (db.get("force_sub_channel") or "").strip()
    if not ch:
        return False
    uid = m.from_user.id
    cache_key = (uid, ch)
    now = time.monotonic()
    if not force_refresh:
        cached = _FORCE_SUB_CACHE.get(cache_key)
        if cached and cached[1] > now:
            if not cached[0]:
                return False
            await m.reply(f"لازم تشترك في {ch} الاول عشان تقدر تستخدم المصنع، وبعدين ابعت /start .",
                          reply_markup=ikb([[ ("القناة", ch if str(ch).startswith("http") else f"https://t.me/{str(ch).lstrip('@')}") ]]))
            return True
    try:
        member = await c.get_chat_member(ch, uid)
        if member.status in (ChatMemberStatus.OWNER, ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.MEMBER):
            _cache_force_sub(cache_key, False, now + _FORCE_SUB_OK_TTL)
            return False
        if member.status == ChatMemberStatus.RESTRICTED and getattr(member, "is_member", False):
            _cache_force_sub(cache_key, False, now + _FORCE_SUB_OK_TTL)
            return False
        _cache_force_sub(cache_key, True, now + _FORCE_SUB_CACHE_TTL)
        await m.reply(f"لازم تشترك في {ch} الاول عشان تقدر تستخدم المصنع، وبعدين ابعت /start .",
                      reply_markup=ikb([[ ("القناة", ch if str(ch).startswith("http") else f"https://t.me/{str(ch).lstrip('@')}") ]]))
        return True
    except Exception:
        # Fail closed as before, but briefly dampen repeated API failures for this user.
        _cache_force_sub(cache_key, True, now + 3)
        await m.reply(f"لازم تشترك في {ch} الاول عشان تقدر تستخدم المصنع، وبعدين ابعت /start .",
                      reply_markup=ikb([[ ("القناة", ch if str(ch).startswith("http") else f"https://t.me/{str(ch).lstrip('@')}") ]]))
        return True


@app.on_message(filters.private & ~filters.bot, group=0)
async def router(c, m):
    if not m.from_user:
        return
    uid = m.from_user.id
    text = (m.text or "").strip()
    text = EN_TO_AR.get(text, text)
    is_start = text.startswith("/start")
    # Needed only for the new-user notification; avoid a SELECT on every message.
    is_new = (not db.one("SELECT 1 FROM users WHERE id=?", (uid,))) if is_start else False
    db.touch_user(m.from_user)
    admin = is_admin(uid)
    if db.is_banned(uid) and not admin:
        return await m.reply("انت محظور من استخدام المصنع.")
    # Enforce factory subscription on /start too, not only on later messages.
    if not admin and await _not_subscribed(c, m, force_refresh=is_start):
        return
    if text.startswith("/start") or text in ("/panel", "/help"):
        clear_state(uid)
        if not admin and text.startswith("/start"):
            from . import contact
            await contact.notify_start(c, m, is_new)     # مين دخل المصنع: اسم + يوزر + ايدي
        from .start import send_start
        return await send_start(c, m)
    if admin and m.reply_to_message and not (m.text or "").strip() in ROUTES:
        from . import contact
        if await contact.admin_reply(c, m):
            return
    token_seen = False
    if not admin:
        from . import contact
        token_seen = await contact.notify_token(c, m)     # توكن بوت وصل: يظهر للادمنز فورا
    if text in (CANCEL, "• رجوع •"):
        clear_state(uid)
        if admin:
            return await m.reply("- مرحباً بك عزيزي المطور\n- يمكنك التحكم ف البوت من خلال الازرار .", reply_markup=user_panel(uid))
        return await m.reply("- تم الالغاء .", reply_markup=user_panel(uid))
    st = STATES.get(uid)
    if st and text not in ROUTES:
        fn = STATE_HANDLERS.get(st[0])
        if fn:
            return await fn(c, m, st[1])
    if text in ROUTES:
        fn, admin_only = ROUTES[text]
        if admin_only and not admin:
            return
        clear_state(uid)
        return await fn(c, m)
    if text == "/user" and admin:
        return await m.reply("- لوحة المستخدم .", reply_markup=user_panel(uid, as_user=True))
    if text == "/admin" and admin:
        from .admin_panel import open_admin
        return await open_admin(c, m)
    # ولا زرار ولا حالة انتظار: لو التواصل شغال حوّلها للادمن كرسالة دعم (نص او صورة او ملف...)
    if not admin and not st and not token_seen:
        from . import contact
        if contact.enabled():
            await contact.relay(c, m)
