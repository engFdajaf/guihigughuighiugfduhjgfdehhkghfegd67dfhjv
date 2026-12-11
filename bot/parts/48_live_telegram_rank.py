# -*- coding: utf-8 -*-
"""Recognise the REAL Telegram rank of a group's owner / full-rights admins.

Problem: the bot only knew ranks stored in its own database. A group's Telegram owner and an admin who holds
\"add admins\" got `this command is for ( المدير وفوق ) only` because the sync only gives them the plain `ادمن` rank.

Fix (no sealed file is touched): `mod_pls` / `owner_pls` also answer True when Telegram itself says the user is
  - the creator (owner) of the group      -> owner level (and therefore manager level)
  - an administrator with `can_promote_members` (full rights) -> manager level
The answer is cached for a few seconds. If Telegram cannot be asked (error, event-loop thread) the original
stored-rank answer is returned unchanged, so nothing becomes more permissive by accident.
"""
import asyncio as _lr_asyncio
import inspect as _lr_inspect
import time as _lr_time

JK48_TTL = 15
JK48_CACHE = {}          # (chat id, user id) -> (time, "owner" | "mod" | "")


def jk48_level_from_admins(cid, uid):
    """Same answer as jk48_level but from the chat's administrator list; None when it cannot be read."""
    try:
        found = ""
        for mem in app.get_chat_members(cid, filter=ChatMembersFilter.ADMINISTRATORS):
            user = getattr(mem, "user", None)
            if not user or int(user.id) != int(uid):
                continue
            if mem.status == ChatMemberStatus.OWNER:
                return "owner"
            if bool(getattr(getattr(mem, "privileges", None), "can_promote_members", False)):
                found = "mod"
        return found
    except Exception:
        return None


def jk48_level(cid, uid):
    """\"owner\" / \"mod\" / \"\" from the live Telegram status, or None when it could not be checked."""
    try:
        cid, uid = int(cid), int(uid)
    except Exception:
        return None
    if cid >= 0:                       # private chat: there is no group rank
        return None
    key = (cid, uid)
    now = _lr_time.time()
    hit = JK48_CACHE.get(key)
    if hit and now - hit[0] < JK48_TTL:
        return hit[1]
    try:
        _lr_asyncio.get_running_loop()
        return hit[1] if hit else None  # never block the event loop thread with a sync Telegram call
    except RuntimeError:
        pass
    try:
        member = app.get_chat_member(cid, uid)
        if _lr_inspect.isawaitable(member):
            try:
                member.close()
            except Exception:
                pass
            return None
        status = getattr(member, "status", None)
        if status == ChatMemberStatus.OWNER:
            level = "owner"
        elif (status == ChatMemberStatus.ADMINISTRATOR
              and bool(getattr(getattr(member, "privileges", None), "can_promote_members", False))):
            level = "mod"
        else:
            level = ""
    except Exception as e:
        name = type(e).__name__
        if name in ("UserNotParticipant", "PeerIdInvalid", "UserIdInvalid"):
            level = ""
        else:
            # get_chat_member can be refused (e.g. the bot is not admin there); the admin list is always readable
            level = jk48_level_from_admins(cid, uid)
            if level is None:
                print(f"jk48 live rank {cid}:{uid}: {name}", flush=True)
                return None
    if len(JK48_CACHE) > 20000:
        JK48_CACHE.clear()
    JK48_CACHE[key] = (now, level)
    return level


_jk48_orig_mod_pls = mod_pls
_jk48_orig_owner_pls = owner_pls


def _jk48_is_bot_owner(id):
    try:
        cfg_owner = int((globals().get("RUNTIME_CONFIG") or {}).get("owner_id") or 0)
        return bool(cfg_owner and int(id) == cfg_owner)
    except Exception:
        return False


def mod_pls(id, cid):
    if _jk48_is_bot_owner(id) or _jk48_orig_mod_pls(id, cid):
        return True
    return jk48_level(cid, id) in ("owner", "mod")


def owner_pls(id, cid):
    if _jk48_is_bot_owner(id) or _jk48_orig_owner_pls(id, cid):
        return True
    return jk48_level(cid, id) == "owner"
