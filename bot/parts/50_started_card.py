# -*- coding: utf-8 -*-
"""Publish this bot's storage-group link for the factory's «تم تشغيل بوتك بنجاح» card.

The factory shows the owner  User name / DeV / Storage group  every time this bot starts. The storage group is created by
the assistant account after boot, so the link is handed over through a small file next to instance.json
(storage_card.json). Nothing is sent from here; the factory reads the file and posts the card.
"""
import json as _sc_json
import os as _sc_os
import threading as _sc_th
import time as _sc_time

JK50_FILE = "storage_card.json"
JK50_WAIT_ROUNDS = 60          # x 5s = 5 minutes
JK50_LINK_KEY = f"{hmshelp}:StorageGroupLink"


def _jk50_dir():
    return _sc_os.path.dirname(_sc_os.path.abspath(globals().get("__file__") or "."))


def jk50_write(group, link):
    try:
        path = _sc_os.path.join(_jk50_dir(), JK50_FILE)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            _sc_json.dump({"time": _sc_time.time(), "group": int(group or 0), "link": str(link or ""),
                           "username": str(globals().get("botUsername") or "")}, f, ensure_ascii=False)
        _sc_os.replace(tmp, path)
    except Exception as e:
        print(f"jk50 write: {type(e).__name__}: {e}", flush=True)


def _jk50_link(group):
    """Invite link of the storage group: the one the assistant just made, a saved one, or a new non-revoking one."""
    try:
        inv = globals().get("JK_ASSIST_OWNER_INVITE") or {}
        if inv.get("link") and int(inv.get("group") or 0) == int(group):
            r.set(JK50_LINK_KEY, f"{group}|{inv['link']}")
            return inv["link"]
    except Exception:
        pass
    try:
        saved = r.get(JK50_LINK_KEY)
        if isinstance(saved, bytes):
            saved = saved.decode()
        if saved and str(saved).split("|", 1)[0] == str(group) and "|" in str(saved):
            return str(saved).split("|", 1)[1]
    except Exception:
        pass
    try:
        link = app.create_chat_invite_link(int(group), name="storage")
        url = str(getattr(link, "invite_link", "") or "")
        if url:
            r.set(JK50_LINK_KEY, f"{group}|{url}")
            return url
    except Exception as e:
        print(f"jk50 link: {type(e).__name__}: {e}", flush=True)
    return ""


def _jk50_loop():
    _sc_time.sleep(10)
    try:
        has_assistant = bool(r.get(f"{hmshelp}:AssistSession"))
    except Exception:
        has_assistant = False
    if not has_assistant:
        jk50_write(0, "")            # no assistant -> nothing to wait for
        return
    for _ in range(JK50_WAIT_ROUNDS):
        try:
            group = r.get(f"{hmshelp}:AssistDevGroup")
            if group:
                link = _jk50_link(int(group))
                if link:
                    jk50_write(int(group), link)
                    return
        except Exception as e:
            print(f"jk50 loop: {type(e).__name__}: {e}", flush=True)
        _sc_time.sleep(5)
    jk50_write(0, "")                # gave up: the factory posts the card without the storage line


_sc_th.Thread(target=_jk50_loop, daemon=True).start()
