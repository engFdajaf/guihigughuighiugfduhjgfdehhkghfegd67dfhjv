# -*- coding: utf-8 -*-
"""Block duplicate reply keywords for all four kinds of custom replies.

Covers: normal reply (group), random/"مميز" reply (group), global reply, global random reply.
Runs as an early guard (group=-60) so the protected handlers in 07_games.py stay untouched.

A keyword is "taken" when any of these exist:
  * a finished normal reply in this group or globally
  * a finished random reply in this group or globally
  * a random reply still being built (answers already stored, not yet finished with "تم")
  * another user currently adding the same keyword (short-lived ownership marker)
"""

_RD_TTL = 1800          # seconds an unfinished "being added" marker lives
_RD_CANCEL = 'الغاء'
_RD_DONE = 'تم'

# kind: (scope, keyword-step flag, content-step flag, permission function name, is_random)
_RD_FLOWS = (
    ('n',  'chat',   'addFilter',   'addFilter2',   None,       False),
    ('r',  'chat',   'addFilterR',  'addFilterR2',  'devp_pls', True),
    ('g',  'global', 'addFilterG',  'addFilter2GG', 'dev2_pls', False),
    ('rg', 'global', 'addFilterRG', 'addFilterRG2', 'dev2_pls', True),
)

_RD_LABEL = {
    'n': 'رد',
    'r': 'رد مميز',
    'g': 'رد عام',
    'rg': 'رد متعدد عام',
}


def _rd_s(v):
    if isinstance(v, bytes):
        return v.decode('utf-8', 'ignore')
    return None if v is None else str(v)


def rd_marker_key(scope_id, kw):
    return f'{kw}:replyOwner:{scope_id}{hmshelp}'


def rd_taken(cid, kw, uid, scope, ignore_building=False):
    """Return a short label of what already uses `kw`, or None if it is free.

    scope is 'chat' (checks this group AND global) or 'global' (checks global
    and this group). `ignore_building` skips the half-built random set so the
    person building it is not blocked by their own answers.
    """
    kw = (kw or '').strip()
    if not kw:
        return None
    done = (
        (f'{kw}:filterInfo:{cid}{hmshelp}', 'رد'),
        (f'{kw}:randomFilter:{cid}{hmshelp}', 'رد مميز'),
        (f'{kw}:filterInfo:{hmshelp}', 'رد عام'),
        (f'{kw}:randomFilter:{hmshelp}', 'رد متعدد عام'),
    )
    for key, label in done:
        if r.get(key):
            return label
    if not ignore_building:
        for key, label in ((f'{kw}:randomfilter:{cid}{hmshelp}', 'رد مميز'),
                           (f'{kw}:randomfilter:{hmshelp}', 'رد متعدد عام')):
            if r.smembers(key):
                return label + ' (قيد الإضافة)'
    for sid in (str(cid), 'G'):
        owner = _rd_s(r.get(rd_marker_key(sid, kw)))
        if owner and owner != str(uid):
            return 'فيه حد تاني بيضيف الرد ده دلوقتي'
    return None


def rd_claim(scope_id, kw, uid):
    """Reserve the keyword for `uid`. True if reserved (or already ours)."""
    key = rd_marker_key(scope_id, kw)
    if r.set(key, str(uid), ex=_RD_TTL, nx=True):
        return True
    return _rd_s(r.get(key)) == str(uid)


def rd_release(scope_id, kw, uid):
    key = rd_marker_key(scope_id, kw)
    if _rd_s(r.get(key)) == str(uid):
        r.delete(key)


def _rd_refresh(scope_id, kw, uid):
    key = rd_marker_key(scope_id, kw)
    if _rd_s(r.get(key)) == str(uid):
        r.set(key, str(uid), ex=_RD_TTL)


def _rd_perm_ok(perm, uid, cid):
    if perm is None:
        return True
    try:
        return bool(globals()[perm](uid, cid))
    except Exception:
        return False


def _rd_muted(m, uid, cid):
    try:
        if r.get(f'{uid}:mute:{cid}{hmshelp}') or r.get(f'{uid}:mute:{hmshelp}'):
            return True
        if r.get(f'{cid}:mute:{hmshelp}') and not admin_pls(uid, cid):
            return True
    except Exception:
        pass
    return False


def _rd_deny(m, label, kw, kind):
    k = r.get(f'{hmshelp}:botkey') or ''
    where = 'عام ' if kind in ('g', 'rg') else ''
    try:
        m.reply(f'{k} الكلمة ( {kw} ) عليها {label} مسبقًا\n'
                f'{k} احذف القديم أولًا أو اختر كلمة ثانية', quote=True)
    except Exception:
        pass


def rd_guard(c, m):
    """Return True when the message was blocked (caller stops propagation)."""
    if not getattr(m, 'from_user', None) or not getattr(m, 'chat', None):
        return False
    uid, cid = m.from_user.id, m.chat.id
    text = (getattr(m, 'text', None) or '').strip()
    if r.get(f'{cid}:addCustom:{uid}{hmshelp}') or r.get(f'{cid}addCustomG:{uid}{hmshelp}'):
        return False

    for kind, scope, kw_flag, ct_flag, perm, is_random in _RD_FLOWS:
        kw_key = f'{cid}:{kw_flag}:{uid}{hmshelp}'
        ct_key = f'{cid}:{ct_flag}:{uid}{hmshelp}'
        sid = str(cid) if scope == 'chat' else 'G'

        # ---- step 1: the person just typed the keyword ----
        if text and r.get(kw_key):
            if not _rd_perm_ok(perm, uid, cid) or _rd_muted(m, uid, cid):
                continue
            if text == _RD_CANCEL:
                continue                       # original handler cancels
            taken = rd_taken(cid, text, uid, scope)
            if taken or not rd_claim(sid, text, uid):
                r.delete(kw_key)
                _rd_deny(m, taken or 'فيه حد تاني بيضيف الرد ده دلوقتي', text, kind)
                return True
            continue

        # ---- step 2: the person is sending the reply content ----
        kw = _rd_s(r.get(ct_key))
        if kw:
            if not _rd_perm_ok(perm, uid, cid) or _rd_muted(m, uid, cid):
                continue
            if text == _RD_CANCEL:
                rd_release(sid, kw, uid)       # original handler cancels
                continue
            if is_random:
                if text == _RD_DONE:
                    rd_release(sid, kw, uid)   # original handler finishes
                    continue
                if not text:
                    continue                   # random flow only takes text
                taken = rd_taken(cid, kw, uid, scope, ignore_building=True)
                if not rd_claim(sid, kw, uid):
                    taken = taken or 'فيه حد تاني بيضيف الرد ده دلوقتي'
                if taken:
                    r.delete(ct_key)
                    _rd_deny(m, taken, kw, kind)
                    return True
                _rd_refresh(sid, kw, uid)
                answers = r.smembers(f'{kw}:randomfilter:{cid}{hmshelp}' if scope == 'chat'
                                     else f'{kw}:randomfilter:{hmshelp}')
                html = getattr(getattr(m, 'text', None), 'html', None) or text
                if html in {_rd_s(a) for a in (answers or ())}:
                    k = r.get(f'{hmshelp}:botkey') or ''
                    try:
                        m.reply(f'{k} هذي الإجابة مضافة قبل كذا\n'
                                f'{k} ارسل إجابة ثانية أو ارسل تم', quote=True)
                    except Exception:
                        pass
                    return True
                continue
            # normal / global reply: any content type, last re-check before saving
            rd_release(sid, kw, uid)
            taken = rd_taken(cid, kw, uid, scope)
            if taken:
                r.delete(ct_key)
                _rd_deny(m, taken, kw, kind)
                return True
            continue
    return False


@app.on_message(filters.group, group=-60)
def reply_dedup_guard(c, m):
    try:
        blocked = rd_guard(c, m)
    except Exception as e:                      # never let the guard break the bot
        print(f'reply_dedup_guard error: {e}')
        blocked = False
    if blocked:
        m.stop_propagation()
