# -*- coding: utf-8 -*-
"""Telegram is the single source of truth for admin power, checked live (about one second).

Problems this fixes:
  * a real group owner / admin typing «كتم» or «رفع ادمن» was answered «هذا الامر يخص ( المدير وفوق ) بس»
    because the bot only trusted its own stored ranks;
  * an admin demoted inside Telegram could keep controlling the bot until the next background sweep.

How it works (no sealed file is touched):
  * jk49_live(cid, uid) asks Telegram about the user (cached JK49_TTL seconds). When get_chat_member is refused it falls
    back to the chat's administrator list. If Telegram cannot be asked at all it returns None and the stored rank decides.
  * admin_pls: a live owner/admin always passes; a user Telegram says is NOT an admin loses the mirrored «ادمن» rank at once.
  * mod_pls / owner_pls: the live group owner passes both, an admin holding «add admins» passes mod_pls.
  * a live admin -> member transition (seen by the member-update event or by any check) revokes that user's chat ranks
    (ادمن / مدير / مالك / مالك اساسي) in that chat immediately. Global developer ranks and the bot owner are never touched.
  * the member-update event refreshes the cache the same second, for groups and channels.
"""
import asyncio as _t49_asyncio
import inspect as _t49_inspect
import threading as _t49_th
import time as _t49_time

try:
    JK49_TTL = float(__import__("os").environ.get("JK_LIVE_ADMIN_TTL", "20"))   # كان 1 ثانية = طلب تيليجرام مع كل رسالة
except (TypeError, ValueError):
    JK49_TTL = 20.0
JK49_CACHE = {}          # (chat id, user id) -> (time, "owner" | "admin" | "member", can_promote)
JK49_LAST = {}           # (chat id, user id) -> last known state, used to spot a demotion
JK49_LOCK = _t49_th.Lock()
JK49_CHAT_RANKS = ("rankADMIN", "rankMOD", "rankOWNER", "rankGOWNER")
JK49_CHAT_LISTS = ("listADMIN", "listMOD", "listOWNER", "listGOWNER")


def _jk49_state_of(status, privileges=None):
    if status == ChatMemberStatus.OWNER:
        return ("owner", True)
    if status == ChatMemberStatus.ADMINISTRATOR:
        return ("admin", bool(getattr(privileges, "can_promote_members", False)))
    return ("member", False)


def _jk49_protected(uid):
    try:
        uid = int(uid)
        if uid == int(PROGRAMMER_ID):
            return True
        owner = int((globals().get("RUNTIME_CONFIG") or {}).get("owner_id") or 0)
        return bool(owner and uid == owner)
    except Exception:
        return False


def jk49_revoke(cid, uid):
    """The user stopped being a Telegram admin of this chat: remove every chat-level rank they held there."""
    if _jk49_protected(uid):
        return
    try:
        for name in JK49_CHAT_RANKS:
            r.delete(f"{cid}:{name}:{uid}{hmshelp}")
        for name in JK49_CHAT_LISTS:
            r.srem(f"{cid}:{name}:{hmshelp}", uid)
    except Exception as e:
        print(f"jk49_revoke {cid}:{uid}: {type(e).__name__}", flush=True)


def jk49_note(cid, uid, state):
    """Record a fresh state, and revoke ranks when a known admin turned out not to be one any more."""
    key = (int(cid), int(uid))
    with JK49_LOCK:
        if len(JK49_CACHE) > 20000:
            JK49_CACHE.clear()
        if len(JK49_LAST) > 50000:
            JK49_LAST.clear()
        JK49_CACHE[key] = (_t49_time.time(),) + tuple(state)
        before = JK49_LAST.get(key)
        JK49_LAST[key] = state[0]
    if state[0] == "member":
        if before in ("owner", "admin"):
            jk49_revoke(key[0], key[1])
        else:
            try:
                jk_sync_admin(key[0], key[1], ChatMemberStatus.MEMBER)   # drop a stale mirrored «ادمن»
            except Exception:
                pass


def _jk49_from_admin_list(cid, uid):
    try:
        found = None
        total = 0
        for mem in app.get_chat_members(cid, filter=ChatMembersFilter.ADMINISTRATORS):
            total += 1
            user = getattr(mem, "user", None)
            if user and int(user.id) == int(uid):
                found = _jk49_state_of(mem.status, getattr(mem, "privileges", None))
        if found:
            return found
        return ("member", False) if total else None
    except Exception:
        return None


def jk49_live(cid, uid):
    """("owner"|"admin"|"member", can_promote) from Telegram, or None when it could not be checked."""
    try:
        cid, uid = int(cid), int(uid)
    except Exception:
        return None
    if cid >= 0:
        return None
    key = (cid, uid)
    now = _t49_time.time()
    hit = JK49_CACHE.get(key)
    if hit and now - hit[0] < JK49_TTL:
        return (hit[1], hit[2])
    try:
        _t49_asyncio.get_running_loop()
        return (hit[1], hit[2]) if hit else None      # never block the event loop with a sync Telegram call
    except RuntimeError:
        pass
    state = None
    try:
        member = app.get_chat_member(cid, uid)
        if _t49_inspect.isawaitable(member):
            try:
                member.close()
            except Exception:
                pass
            return None
        state = _jk49_state_of(getattr(member, "status", None), getattr(member, "privileges", None))
    except Exception as e:
        if type(e).__name__ in ("UserNotParticipant", "PeerIdInvalid", "UserIdInvalid"):
            state = ("member", False)
        else:
            state = _jk49_from_admin_list(cid, uid)
            if state is None:
                print(f"jk49 live check {cid}:{uid}: {type(e).__name__}", flush=True)
                return None
    jk49_note(cid, uid, state)
    return state


@app.on_chat_member_updated(group=-3315)
def jk49_member_event(c, upd):
    """Demotion / promotion is known the same second, in groups and channels."""
    try:
        new, old = upd.new_chat_member, upd.old_chat_member
        mem = new or old
        if not mem or not getattr(mem, "user", None):
            return
        if new is not None:
            state = _jk49_state_of(new.status, getattr(new, "privileges", None))
        else:
            state = ("member", False)
        if old is not None and _jk49_state_of(old.status)[0] in ("owner", "admin"):
            JK49_LAST[(int(upd.chat.id), int(mem.user.id))] = _jk49_state_of(old.status)[0]
        jk49_note(upd.chat.id, mem.user.id, state)
    except Exception as e:
        print(f"jk49_member_event: {type(e).__name__}: {e}", flush=True)


_jk49_orig_admin_pls = admin_pls
_jk49_orig_mod_pls = mod_pls
_jk49_orig_owner_pls = owner_pls


def admin_pls(id, cid):
    live = jk49_live(cid, id)
    if live and live[0] in ("owner", "admin"):
        return True
    return _jk49_orig_admin_pls(id, cid)


def mod_pls(id, cid):
    live = jk49_live(cid, id)
    if live and (live[0] == "owner" or (live[0] == "admin" and live[1])):
        return True
    return _jk49_orig_mod_pls(id, cid)


def owner_pls(id, cid):
    live = jk49_live(cid, id)
    if live and live[0] == "owner":
        return True
    return _jk49_orig_owner_pls(id, cid)
