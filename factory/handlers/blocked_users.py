# -*- coding: utf-8 -*-
"""اي مستخدم يحظر المصنع (Stop/Block) بيتشال من قايمة المستخدمين فورا.

  * تحديث my_chat_member من تيليجرام (المستخدم حظر البوت) => مسح.
  * اي ارسال للمستخدم (اذاعة/توجيه/تنبيه) يفشل بسبب انه حظر البوت او حسابه اتحذف => مسح (forget_if_blocked).
  * المحظور من الادارة (banned=1) والادمنز والمبرمج ما بيتمسحوش: الحظر لازم يفضل مسجل.
  * لو رجع وعمل /start بيتسجل من جديد عادي (touch_user).
"""
from pyrogram import filters
from pyrogram.enums import ChatMemberStatus
from pyrogram import errors as _err

from .. import config, db
from ..app import app

_NAMES = ("UserIsBlocked", "InputUserDeactivated", "UserDeactivated", "UserDeactivatedBan")
BLOCK_ERRORS = tuple(getattr(_err, n) for n in _NAMES if hasattr(_err, n))


def forget_user(uid):
    """بيمسح المستخدم من القايمة. بيرجع True لو اتمسح."""
    try:
        uid = int(uid)
        if uid == config.PROGRAMMER_ID or uid in db.admin_ids():
            return False
        row = db.one("SELECT banned FROM users WHERE id=?", (uid,))
        if not row or row["banned"]:
            return False
        db.x("DELETE FROM users WHERE id=? AND banned=0", (uid,))
        db._SEEN_USERS.pop(uid, None)           # عشان لو رجع يتسجل تاني
        try:
            db._cache_clear()
        except Exception:
            pass
        return True
    except Exception as exc:
        print(f"[blocked] {uid}: {type(exc).__name__}: {exc}", flush=True)
        return False


def forget_if_blocked(uid, exc):
    """لو الخطأ معناه ان المستخدم حظر المصنع/حسابه اتحذف => يتمسح. بيرجع True لو اتمسح."""
    if BLOCK_ERRORS and isinstance(exc, BLOCK_ERRORS):
        return forget_user(uid)
    return False


@app.on_chat_member_updated(filters.private, group=-5)
async def _user_stopped_bot(c, upd):
    try:
        new = upd.new_chat_member
        uid = (new.user.id if new and new.user else None) or (upd.chat.id if upd.chat else None)
        if uid and new and new.status in (ChatMemberStatus.BANNED, ChatMemberStatus.LEFT):
            forget_user(uid)
    except Exception as exc:
        print(f"[blocked] update: {type(exc).__name__}: {exc}", flush=True)
