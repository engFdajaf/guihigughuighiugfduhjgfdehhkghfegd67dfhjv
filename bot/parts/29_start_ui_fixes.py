# -*- coding: utf-8 -*-
"""Start-screen fixes for child bots.

1) Bot name: use the name set from the control panel; if none was set, use the bot's
   Telegram display name (first_name) instead of its @username.
2) Buttons: keep the coloured (style) inline keyboard when a button URL is rejected by the
   Bot API (typically tg://user?id=... for owners the child bot has not seen yet). The
   developer button is downgraded to a t.me link / callback instead of dropping the colours
   from the whole keyboard.

This file only redefines helpers loaded earlier; it does not edit any protected file.
"""

# ---------------------------------------------------------------- bot name
_JK29_NAME = {"t": 0.0, "v": ""}


def _jk29_text(v):
    if isinstance(v, bytes):
        v = v.decode("utf-8", "ignore")
    return str(v).strip() if v is not None else ""


def jk_display_name():
    """Telegram display name of this bot (cached 10 minutes, survives API hiccups)."""
    now = _tm.time()
    if _JK29_NAME["v"] and now - _JK29_NAME["t"] < 600:
        return _JK29_NAME["v"]
    name = ""
    try:
        name = _jk29_text(getattr(app.me, "first_name", None))
    except Exception:
        name = ""
    if not name:
        try:
            res = requests.get(f"https://api.telegram.org/bot{token}/getMe", timeout=5).json()
            name = _jk29_text(res.get("result", {}).get("first_name"))
        except Exception:
            name = ""
    if name:
        _JK29_NAME.update(t=now, v=name)
        return name
    return _JK29_NAME["v"]


def get_bot_name():
    try:
        v = _jk29_text(r.get(f"{hmshelp}:BotName"))
        if v:
            return v
    except Exception:
        pass
    name = jk_display_name()
    if name:
        return name
    return str(globals().get("botUsername") or "البوت").lstrip("@")


# Name-call handler (``<bot name> <text>`` in groups) was registered at import time with the
# old fallback (@username). Register the same handler for the display name as well.
try:
    _jk29_dn = jk_display_name()
    _jk29_old = str(globals().get("botUsername") or "").lstrip("@")
    if _jk29_dn and _jk29_dn != _jk29_old and "hams" in globals():
        app.on_message(filters.regex(rf"^{re.escape(_jk29_dn)} (.*)") & filters.group)(hams)
except Exception as _e29:
    print(f"29_start_ui_fixes name-call: {type(_e29).__name__}: {_e29}", flush=True)


# ---------------------------------------------------------------- buttons
_JK29_OWNER = {"id": None, "t": 0.0, "url": None}


def _jk29_owner_link():
    """https://t.me/<username> of the bot owner, or None when the owner has no username."""
    try:
        oid = int(jk_owner_id())
    except Exception:
        return None
    now = _tm.time()
    if _JK29_OWNER["id"] == oid and now - _JK29_OWNER["t"] < 3600:
        return _JK29_OWNER["url"]
    url = None
    try:
        un = getattr(app.get_chat(oid), "username", None)
        if un:
            url = f"https://t.me/{un}"
    except Exception:
        pass
    _JK29_OWNER.update(id=oid, t=now, url=url)
    return url



def jk_send(chat_id, text, rows=None, style=None, photo=None, reply_to=None, html_mode=False):
    """Send a message/photo with a coloured inline keyboard (retry before dropping colours)."""
    def _payload(use_rows):
        p = {"chat_id": chat_id}
        if reply_to:
            p["reply_parameters"] = _json.dumps({"message_id": reply_to, "allow_sending_without_reply": True})
        if use_rows:
            p["reply_markup"] = _json.dumps(jk_kb(use_rows, style))
        if html_mode:
            p["parse_mode"] = "HTML"
        key, ent_key = ("caption", "caption_entities") if photo else ("text", "entities")
        p[key] = text
        if not html_mode and jk_bold_ents(text):
            p[ent_key] = jk_bold_ents(text)
        if not photo:
            p["disable_web_page_preview"] = "true"
        return p

    def _call(use_rows):
        p = _payload(use_rows)
        fh = None
        files = None
        try:
            if photo:
                if isinstance(photo, str) and _os.path.exists(photo):
                    fh = open(photo, "rb")
                    files = {"photo": fh}
                else:
                    p["photo"] = photo
                return jk_api("sendPhoto", p, files)
            return jk_api("sendMessage", p)
        finally:
            if fh:
                try:
                    fh.close()
                except Exception:
                    pass

    res = _call(rows)
    if not res.get("ok") and rows:
        JK_LAST_ERR["call"] = f"send(style): {str(res.get('description'))[:200]}"
        res = _call(_jk29_safe_rows(rows))
    if res.get("ok"):
        return res["result"]
    JK_LAST_ERR["call"] = f"send: {str(res.get('description'))[:200]}"
    # last resort: pyrogram (no colours)
    try:
        kw = {}
        if rows:
            kw["reply_markup"] = jk_py_kb(_jk29_safe_rows(rows))
        if reply_to:
            kw["reply_to_message_id"] = reply_to
        if html_mode:
            kw["parse_mode"] = _enums.ParseMode.HTML
        if photo:
            msg = app.send_photo(chat_id, photo, caption=text, **kw)
        else:
            msg = app.send_message(chat_id, text, disable_web_page_preview=True, **kw)
        return {"message_id": msg.id, "chat": {"id": chat_id}}
    except Exception as e:
        JK_LAST_ERR["call"] = f"send: {e}"
        return None


def jk_edit(chat_id, message_id, text, rows=None, style=None, caption=False):
    def _call(use_rows):
        p = {"chat_id": chat_id, "message_id": message_id}
        if use_rows is not None:
            p["reply_markup"] = _json.dumps(jk_kb(use_rows, style))
        key, ent_key, method = (("caption", "caption_entities", "editMessageCaption") if caption
                                else ("text", "entities", "editMessageText"))
        p[key] = text
        if jk_bold_ents(text):
            p[ent_key] = jk_bold_ents(text)
        if not caption:
            p["disable_web_page_preview"] = "true"
        return jk_api(method, p)

    res = _call(rows)
    if not res.get("ok") and rows:
        desc = str(res.get("description") or "")
        if "not modified" not in desc:
            res = _call(_jk29_safe_rows(rows))
    return res.get("ok", False)
