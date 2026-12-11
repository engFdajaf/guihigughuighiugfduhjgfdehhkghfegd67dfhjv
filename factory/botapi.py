# -*- coding: utf-8 -*-
"""Direct Bot API call for the factory bot (no Pyrogram peer cache needed)."""
import json
import urllib.error
import urllib.request

from . import config


def call(method, payload, timeout=15):
    """(result, None) on success, (None, description) on failure. Never raises, never logs the token."""
    url = f"https://api.telegram.org/bot{config.FACTORY_TOKEN}/{method}"
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try:
            data = json.loads(exc.read(4096).decode("utf-8"))
        except Exception:
            return None, f"http {exc.code}"
    except Exception as exc:
        return None, type(exc).__name__
    if data.get("ok"):
        return data.get("result"), None
    return None, str(data.get("description") or "error")


def factory_status_in(chat):
    """The factory bot's own status in a chat (administrator/creator/member/left/kicked) or None if unknown."""
    me, err = call("getChatMember", {"chat_id": chat, "user_id": int(config.FACTORY_TOKEN.split(":")[0])})
    return str(me.get("status")) if me else None
