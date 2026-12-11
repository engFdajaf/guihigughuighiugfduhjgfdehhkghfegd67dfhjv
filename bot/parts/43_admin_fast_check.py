# -*- coding: utf-8 -*-
"""Fast admin verification (3s).

The bot used to trust its stored admin rank for up to 15s (group admin list)
and 4s (single admin) and the full reconcile only ran every 30 minutes, so a
demoted admin could keep being obeyed. This part tightens everything to 3s
WITHOUT editing the sealed file 18_moderator_addons.py: it only overrides the
TTL globals that file reads at call time and adds a background poller for
chats that are currently active.

  - JK_ADM_TTL / JK_ADM_VER_TTL  -> 3 seconds
  - every message / button press in a group marks that chat as "active"
  - a daemon thread re-reads the real admin list of every active chat every
    3 seconds and removes the stored rank of anybody who is no longer admin
"""

import os as _os43


def _jk43_env(name, default):
    try:
        return max(1, int(_os43.environ.get(name, default)))
    except (TypeError, ValueError):
        return default


# Default 1s. Raise JK_FAST_ADMIN_SEC (e.g. 10) for fewer Telegram calls = faster replies in busy chats,
# at the price of noticing a demoted admin a few seconds later.
JK_FAST_ADMIN_SEC = _jk43_env("JK_FAST_ADMIN_SEC", 1)   # how often the real admin status is re-checked
JK_FAST_ACTIVE_SEC = 180       # a chat counts as active for 3 minutes after its last event
JK_FAST_MAX_CHATS = _jk43_env("JK_FAST_MAX_CHATS", 20)  # safety cap per cycle (Telegram flood protection)

JK_ADM_TTL = JK_FAST_ADMIN_SEC
JK_ADM_VER_TTL = JK_FAST_ADMIN_SEC

JK43_ACTIVE = {}               # chat id -> last time (epoch) something happened there


def jk43_mark(cid):
    try:
        JK43_ACTIVE[int(cid)] = _tm.time()
        if len(JK43_ACTIVE) > 5000:      # keep memory bounded
            cut = _tm.time() - JK_FAST_ACTIVE_SEC
            for k in [k for k, v in JK43_ACTIVE.items() if v < cut]:
                JK43_ACTIVE.pop(k, None)
    except Exception:
        pass


@app.on_message(filters.group, group=-5001)
def jk43_note_msg(c, m):
    try:
        if m.chat:
            jk43_mark(m.chat.id)
    except Exception:
        pass


@app.on_callback_query(group=-5001)
def jk43_note_cb(c, cq):
    try:
        if cq.message and cq.message.chat and cq.message.chat.type != ChatType.PRIVATE:
            jk43_mark(cq.message.chat.id)
    except Exception:
        pass


def jk43_active_chats(now=None):
    now = now or _tm.time()
    live = [(t, cid) for cid, t in JK43_ACTIVE.items() if now - t <= JK_FAST_ACTIVE_SEC]
    live.sort(reverse=True)                     # most recently active first
    return [cid for _, cid in live[:JK_FAST_MAX_CHATS]]


def jk43_cycle(client):
    """One pass over the active chats. jk_admin_refresh itself skips a chat that
    was already refreshed less than JK_ADM_TTL seconds ago."""
    n = 0
    for cid in jk43_active_chats():
        try:
            if not r.get(f"{cid}:enable:{hmshelp}"):
                continue
            jk_admin_refresh(client, cid)
            n += 1
        except Exception as e:
            print(f"jk43_cycle {cid}: {type(e).__name__}: {e}")
        _tm.sleep(0.15)                         # spread the calls out
    return n


def jk43_loop():
    _tm.sleep(20)
    while True:
        t0 = _tm.time()
        try:
            jk43_cycle(app)
        except Exception as e:
            print(f"jk43_loop: {type(e).__name__}: {e}")
        _tm.sleep(max(0.5, JK_FAST_ADMIN_SEC - (_tm.time() - t0)))


if not globals().get("JK43_NO_THREAD"):
    _th.Thread(target=jk43_loop, daemon=True).start()
