# -*- coding: utf-8 -*-
"""منع التنصيب المكرر للبوتات.

  * claim(bot_id) / release(bot_id): تنصيب واحد بس لنفس البوت في نفس الوقت (لو ضغط/بعت التوكن مرتين او
    مستخدم وادمن في نفس اللحظة، التاني بيتجاهل بدل ما يشغّل البوت مرتين).
  * claim_user(uid): نفس الفكرة لكل مستخدم (رسالتين توكن ورا بعض).
  * installed(bot_id, token): لو البوت متنصب فعلا (متسجل + شغال + نفس التوكن) بيرجع البوت، والمصنع بيكتفي
    بإبلاغ صاحبه إن البوت متنصب من غير ما يعيد تشغيله او يبعت كارت تشغيل تاني.
  * start_lock(bot_id): قفل لكل بوت يخلي start بتاعت lifecycle (قفل العمليات القديمة + التشغيل) تتنفذ واحدة واحدة
    فمفيش start تقفل العملية اللي لسه شغّلتها start تانية.
"""
import threading

from . import db, runner

ALREADY_MSG = "- البوت ده متنصب بالفعل وشغال ✅\n\n- ادخل البوت واكتب /start ."

_guard = threading.Lock()
_busy_bots = set()
_busy_users = set()
_start_locks = {}


def claim(bot_id):
    with _guard:
        if bot_id in _busy_bots:
            return False
        _busy_bots.add(bot_id)
        return True


def release(bot_id):
    with _guard:
        _busy_bots.discard(bot_id)


def claim_user(uid):
    with _guard:
        if uid in _busy_users:
            return False
        _busy_users.add(uid)
        return True


def release_user(uid):
    with _guard:
        _busy_users.discard(uid)


def start_lock(bot_id):
    with _guard:
        lk = _start_locks.get(bot_id)
        if lk is None:
            lk = _start_locks[bot_id] = threading.RLock()
        return lk


def installed(bot_id, token=None):
    """البوت المتنصب فعلا (متسجل، مش محذوف، شغال دلوقتي، ونفس التوكن لو اتحدد) او None."""
    try:
        b = db.bot(int(bot_id))
    except Exception:
        return None
    if not b or b.get("status") == "deleted" or b.get("banned"):
        return None
    if token is not None and (b.get("token") or "") != token:
        return None
    return b if runner.is_running(b["bot_id"]) else None
