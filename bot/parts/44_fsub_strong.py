# -*- coding: utf-8 -*-
"""Strong forced-subscription verification.

Problem: members who ARE subscribed to the channel (e.g. @T4_4C) kept getting the join prompt again.
Cause: any hiccup while asking Telegram / the factory verifier (rate limit, timeout, busy verifier, restart)
was treated as "not subscribed", and that wrong answer was then cached for 8 seconds.

This part replaces fs_is_member with a three-state check:

  True   Telegram confirmed the user is in the channel
  False  Telegram confirmed the user is NOT in the channel  (always blocks, always wins)
  None   could not be verified (error / timeout / rate limit)

  - None is retried once. If it still cannot be verified, a user confirmed as a member within the last
    FS_GRACE_SEC keeps access; a user we never confirmed stays blocked (fail-closed is kept for strangers).
  - A "not a member" answer for somebody confirmed recently is asked once more (FS_DOUBLE_CHECK_SEC) before
    the prompt is shown, so a single stale / flapping answer cannot produce a false prompt.
  - A wrong "missing" answer is cached for 2 seconds instead of 8, so a user who has just joined is let in
    on the very next message.
"""

FS_MISSING_TTL = 2             # was 8: a user who just joined must pass on the next message
FS_GRACE_SEC = 1800            # unverifiable error: keep a user we confirmed in the last 30 minutes
FS_DOUBLE_CHECK_SEC = 900      # "not a member" for somebody confirmed in the last 15 min: ask again once
FS_RETRY_DELAY = 0.5           # pause before the retry

FS_KNOWN_OK = {}               # (user id, channel id) -> time Telegram last confirmed membership


def _fs44_key(ch, uid):
    return (int(uid), str(ch.get("id")))


def _fs44_known(ch, uid, within):
    t = FS_KNOWN_OK.get(_fs44_key(ch, uid))
    return t is not None and _ftm.time() - t < within


def _fs44_remember(ch, uid, member):
    try:
        if member:
            if len(FS_KNOWN_OK) > 20000:
                FS_KNOWN_OK.clear()
            FS_KNOWN_OK[_fs44_key(ch, uid)] = _ftm.time()
        else:
            FS_KNOWN_OK.pop(_fs44_key(ch, uid), None)
    except Exception:
        pass


def _fs44_ask(c, ch, uid):
    """One lookup -> True / False / None (None = could not verify)."""
    if ch.get("factory"):
        verifier = globals().get("fs_factory_verify_member")
        if not callable(verifier):
            print("fsub factory verifier is not installed", flush=True)
            return None
        try:
            return verifier(ch, uid) is True
        except Exception as e:
            print(f"fsub factory verify ({ch.get('id')}): {type(e).__name__}", flush=True)
            return None
    try:
        mem = c.get_chat_member(ch["id"], uid)
        st = mem.status
        remember = globals().get("jk115_remember")
        if callable(remember) and st in FS_MEMBER_ST:
            try:
                remember(ch["id"])                    # نحفظ القناة عشان تتعرف تلقائي بعد اي ريستارت (115)
            except Exception:
                pass
        if st in FS_MEMBER_ST:
            return True
        if st == _fen.ChatMemberStatus.RESTRICTED:
            return bool(getattr(mem, "is_member", True))
        return False
    except _FUnp:
        return False
    except _FFlood as e:
        print(f"fsub flood: {e}", flush=True)
        return None
    except Exception as e:
        if "USER_NOT_PARTICIPANT" in str(e):
            return False
        if any(x in f"{type(e).__name__} {e}" for x in ("PEER_ID_INVALID", "PeerIdInvalid", "CHANNEL_INVALID",
                                                         "ChannelInvalid", "Peer id invalid", "ID not found")):
            heal = globals().get("jk115_member_after_peer_error")
            if callable(heal):
                try:
                    return heal(c, ch["id"], uid)     # True / False / None بعد ما الذاكرة ترجع او Bot API
                except Exception as e2:
                    print(f"fsub peer heal ({ch.get('id')}): {type(e2).__name__}", flush=True)
                    return None
        print(f"fsub check ({ch.get('id')}): {e}", flush=True)
        return None


def _fs44_lookup(c, ch, uid):
    """Ask, and retry once if the answer could not be verified."""
    res = _fs44_ask(c, ch, uid)
    if res is None:
        _ftm.sleep(FS_RETRY_DELAY)
        res = _fs44_ask(c, ch, uid)
    return res


def fs_is_member(c, ch, uid):
    """True only when membership is confirmed (or, on an unverifiable error, was confirmed recently)."""
    res = _fs44_lookup(c, ch, uid)
    if res is True:
        _fs44_remember(ch, uid, True)
        return True
    if res is None:
        if _fs44_known(ch, uid, FS_GRACE_SEC):
            print(f"fsub: could not verify {uid} in {ch.get('id')}, kept recently confirmed member", flush=True)
            return True
        return False
    # res is False: Telegram says not a member
    if _fs44_known(ch, uid, FS_DOUBLE_CHECK_SEC):
        _ftm.sleep(FS_RETRY_DELAY)
        again = _fs44_ask(c, ch, uid)
        if again is True:
            _fs44_remember(ch, uid, True)
            return True
        if again is None and _fs44_known(ch, uid, FS_GRACE_SEC):
            return True
    _fs44_remember(ch, uid, False)
    return False
