# -*- coding: utf-8 -*-
"""طرد المحظور العام فور ظهوره أو انضمامه إلى أي مجموعة يراها البوت."""

def jk_global_ban_member(c, upd):
    try:
        new = getattr(upd, "new_chat_member", None)
        chat = getattr(upd, "chat", None)
        user = getattr(new, "user", None)
        if not new or not chat or not user or getattr(user, "is_bot", False):
            return
        if jk_is_assist(user.id):
            return
        status = str(getattr(getattr(new, "status", None), "name", getattr(new, "status", ""))).upper()
        if status not in {"MEMBER", "RESTRICTED", "ADMINISTRATOR"}:
            return
        if not r.get(f"{user.id}:gban:{hmshelp}"):
            return
        c.ban_chat_member(chat.id, user.id)
    except Exception as e:
        print(f"jk_global_ban_member: {type(e).__name__}: {e}", flush=True)

@app.on_chat_member_updated(filters.group, group=-3498)
def jk_global_ban_member_handler(c, upd):
    jk_global_ban_member(c, upd)

@app.on_message(filters.group, group=-3497)
def jk_global_ban_group_message(c, m):
    if not m.from_user or not r.get(f"{m.from_user.id}:gban:{hmshelp}"):
        return
    try:
        c.ban_chat_member(m.chat.id, m.from_user.id)
    except Exception:
        try:
            m.delete()
        except Exception:
            pass
    m.stop_propagation()

@app.on_message(filters.private, group=-3497)
def jk_global_ban_private_message(c, m):
    if not m.from_user or not r.get(f"{m.from_user.id}:gban:{hmshelp}"):
        return
    try:
        m.delete()
    except Exception:
        pass
    m.stop_propagation()
