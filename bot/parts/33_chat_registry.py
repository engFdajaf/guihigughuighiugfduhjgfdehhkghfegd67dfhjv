# -*- coding: utf-8 -*-
"""Rebuild and verify the groups/channels registry (the numbers behind «الاحصائيات»).

A Telegram bot cannot ask Telegram "which chats am I in", so the registry is rebuilt from what is
persisted (enablelist, jk_channels, channel-admin list and every per-chat setting key), and each id is
checked through the Bot API, which needs no Pyrogram peer cache and so also works right after a fresh
login with no session file. Runs once at startup, every 6 hours, and on demand with «فحص المحادثات».
Only a definitive answer from Telegram (kicked / left / chat not found) removes a chat; a network
error never does.
"""
import re as _jk33_re
import threading as _jk33_th
import time as _jk33_tm

JK33_DEAD_MARKS = ("chat not found", "was kicked", "not a member", "was deleted", "deactivated",
                   "chat_not_found", "bot was blocked")
JK33_KEY_RE = _jk33_re.compile(r"^(?:bot:\d+:)?(-100\d{5,}|-\d{6,}):")
JK33_LOCK = _jk33_th.Lock()
JK33_LAST = {}


def jk33_bot_id():
    try:
        return int(hmshelp)
    except Exception:
        return 0


def jk33_candidates():
    """{chat_id: where it was found}, negative ids only (groups/supergroups/channels)."""
    found = {}

    def add(raw, src):
        try:
            cid = int(raw)
        except Exception:
            return
        if cid < 0:
            found.setdefault(cid, src)

    for key, src in ((f"enablelist:{hmshelp}", "groups"), (f"jk_channels:{hmshelp}", "channels"),
                     (f"chlist:{hmshelp}", "channels")):
        try:
            for x in (r.smembers(key) or []):
                add(x, src)
        except Exception:
            pass
    try:                       # any chat that has settings saved (locks, ranks, welcome ...) was a chat of this bot
        for key in (r.keys("*") or []):
            m = JK33_KEY_RE.match(str(key))
            if m:
                add(m.group(1), "keys")
    except Exception:
        pass
    return found


def jk33_check(cid):
    """(state, kind): state is admin | member | gone | unknown; kind is channel | group | None."""
    chat, err = jk_promo_api("getChat", {"chat_id": cid}, tries=2)
    if err is not None:
        low = str(err).lower()
        return ("gone" if any(m in low for m in JK33_DEAD_MARKS) else "unknown"), None
    kind = "channel" if chat.get("type") == "channel" else ("group" if chat.get("type") in ("group", "supergroup") else None)
    me, err = jk_promo_api("getChatMember", {"chat_id": cid, "user_id": jk33_bot_id()}, tries=2)
    if err is not None:
        low = str(err).lower()
        return ("gone" if any(m in low for m in JK33_DEAD_MARKS) else "unknown"), kind
    status = str(me.get("status") or "")
    if status in ("administrator", "creator"):
        return "admin", kind
    if status in ("left", "kicked"):
        return "gone", kind
    return "member", kind


def jk33_sync():
    """Verify every known chat and fix the registry. Returns a summary dict (or None if already running)."""
    if not JK33_LOCK.acquire(blocking=False):
        return None
    try:
        gkey, ckey = f"enablelist:{hmshelp}", f"jk_channels:{hmshelp}"
        cands = jk33_candidates()
        out = {"checked": len(cands), "groups": 0, "channels": 0, "added": 0, "removed": 0, "unknown": 0}
        for cid in sorted(cands):
            state, kind = jk33_check(cid)
            in_g, in_c = bool(r.sismember(gkey, cid)), bool(r.sismember(ckey, cid))
            if state == "unknown":
                out["unknown"] += 1
            elif state == "gone":
                if in_g or in_c:
                    out["removed"] += 1
                r.srem(gkey, cid)
                r.srem(ckey, cid)
            elif kind == "channel":
                if state != "admin":            # a channel only counts while the bot is admin there
                    r.srem(gkey, cid)
                    r.srem(ckey, cid)
                    out["removed"] += int(in_g or in_c)
                else:
                    r.sadd(gkey, cid)           # same as the live tracker: channels also live in enablelist
                    r.sadd(ckey, cid)
                    out["channels"] += 1
                    out["added"] += int(not (in_g and in_c))
            elif kind == "group":
                r.sadd(gkey, cid)
                r.srem(ckey, cid)
                out["groups"] += 1
                out["added"] += int(not in_g)
            _jk33_tm.sleep(0.08)
        JK33_LAST.update(out, at=int(_jk33_tm.time()))
        print(f"chat registry sync: {out}", flush=True)
        return out
    finally:
        JK33_LOCK.release()


def jk33_member_privs(cid, fields):
    """Bot's own admin rights in a chat straight from the Bot API ({field: bool}, or None if not admin).
    Fallback for when Pyrogram cannot resolve the chat (fresh session, no peer cache)."""
    me, err = jk_promo_api("getChatMember", {"chat_id": cid, "user_id": jk33_bot_id()}, tries=2)
    if err is not None or not me:
        return None
    status = me.get("status")
    if status == "creator":
        return {f: True for f in fields}
    if status != "administrator":
        return None
    return {f: bool(me.get(f)) for f in fields}


def jk33_boot():
    for _ in range(24):
        try:
            app.get_me()
            break
        except Exception:
            _jk33_tm.sleep(5)
    else:
        return
    _jk33_tm.sleep(20)                      # let the other startup tasks settle first
    while True:
        try:
            jk33_sync()
        except Exception as e:
            print(f"chat registry sync failed: {type(e).__name__}: {e}", flush=True)
        _jk33_tm.sleep(6 * 3600)


_jk33_th.Thread(target=jk33_boot, daemon=True).start()


@app.on_message(filters.text, group=-62)
def jk33_command(c, m):
    try:
        if (m.text or "").strip() != "فحص المحادثات" or not m.from_user:
            return
        if not dev2_pls(m.from_user.id, m.chat.id):
            return
        m.stop_propagation()
        k = jk_k()
        note = m.reply(f"{k} جاري فحص المجموعات والقنوات ...", quote=True)

        def work():
            res = jk33_sync()
            if res is None:
                text = f"{k} الفحص شغال بالفعل، استنى لحد ما يخلص"
            else:
                text = (f"{k} تم الفحص ✅\n{k} المجموعات ~ {res['groups']}\n{k} القنوات ~ {res['channels']}\n"
                        f"{k} اتضاف ~ {res['added']}\n{k} اتشال ~ {res['removed']}\n{k} تعذر فحصه ~ {res['unknown']}")
            try:
                note.edit_text(text)
            except Exception:
                m.reply(text, quote=True)
        _jk33_th.Thread(target=work, daemon=True).start()
    except Exception as e:
        print(f"jk33_command: {type(e).__name__}: {e}", flush=True)
