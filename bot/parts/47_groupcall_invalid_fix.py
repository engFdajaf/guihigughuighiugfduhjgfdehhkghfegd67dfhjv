# -*- coding: utf-8 -*-
"""GROUPCALL_INVALID: مكالمة قديمة محفوظة في كاش المكالمات (المحادثة الصوتية اتقفلت واتفتحت من جديد).

- بنمسح كاش المكالمة للشات ده ونخرج من المكالمة ونحاول تاني (لحد 3 مرات).
- لو فضلت غلط: نرد برسالة عربي بسيطة «قم بتشغيل المكالمة أولاً» من غير أي نص إنجليزي.
- أخطاء التشغيل/الانضمام مابتتبعتش لجروب المطور (بتتسجل في اللوج بس).
- أي خطأ خام من تيليجرام مابيظهرش للمستخدم أبداً، بيتحول لجملة عربي.
"""
import re as _gc_re
import time as _gc_time

_GC_INVALID_NAMES = {"GroupcallInvalid", "GroupCallInvalid"}
_GC_RETRIES = 3
_GC_RETRY_DELAY = 1.5
_GC_RAW_TG = _gc_re.compile(r"Telegram says|\[\d{3}[^\]]*\]|caused by|[A-Z]{4,}_[A-Z_]{3,}")
_GC_SILENT_ALERTS = ("assist-play", "assist-join")


class NoActiveGroupCall(Exception):
    """اسمها مهم: باقي الكود بيرد بـ «قم بتشغيل المكالمة أولاً» من غير تنبيه."""


def _gc_is_invalid(exc):
    seen = 0
    while exc is not None and seen < 6:
        if type(exc).__name__ in _GC_INVALID_NAMES or "GROUPCALL_INVALID" in str(exc).upper():
            return True
        exc = exc.__cause__ or exc.__context__
        seen += 1
    return False


def _gc_purge_dicts(obj, cid, depth=0):
    """يمسح أي كاش dict جوه كائن المكالمات بيخص الشات ده (من غير الاعتماد على أسماء داخلية ثابتة)."""
    if obj is None or depth > 2:
        return
    try:
        attrs = vars(obj)
    except Exception:
        return
    keys = {cid, str(cid)}
    try:
        keys.add(-abs(int(cid)))
        keys.add(abs(int(cid)))
    except Exception:
        pass
    for name, value in list(attrs.items()):
        low = str(name).lower()
        if isinstance(value, dict) and ("cache" in low or "call" in low or "chat" in low):
            for k in keys:
                try:
                    value.pop(k, None)
                except Exception:
                    pass
        elif "cache" in low or low in ("_app", "_mtproto", "_client"):
            _gc_purge_dicts(value, cid, depth + 1)


def jk_groupcall_reset(cid):
    calls = JK_ASSIST.get("calls")
    try:
        jk_run(_stop_chat(cid), 30)
    except Exception as exc:
        print(f"groupcall reset leave: {type(exc).__name__}: {exc}")
    _gc_purge_dicts(calls, cid)


_GC_ORIG_PLAY_SAFE = jk_play_safe


def jk_play_safe(cid, item, un):
    for attempt in range(_GC_RETRIES):
        try:
            return _GC_ORIG_PLAY_SAFE(cid, item, un)
        except Exception as exc:
            if not _gc_is_invalid(exc):
                raise
            print(f"GROUPCALL_INVALID on {cid} (attempt {attempt + 1}/{_GC_RETRIES}); resetting cached call")
            jk_groupcall_reset(cid)
            _gc_time.sleep(_GC_RETRY_DELAY)
    raise NoActiveGroupCall("stale-group-call")


_GC_ORIG_CLEAN_ERR = jk_clean_err


def jk_clean_err(e):
    text = _GC_ORIG_CLEAN_ERR(e)
    if _gc_is_invalid(e) or _GC_RAW_TG.search(str(text or "")):
        return "حصلت مشكلة مؤقتة في المكالمة الصوتية، تأكد انها مفتوحة وجرب تاني بعد شوية"
    return text


_GC_ORIG_SUPPORT_TEXT = jk_support_text


def jk_support_text(extra=""):
    if extra and (_gc_re.search(r"[A-Za-z]{4,}", str(extra)) or _GC_RAW_TG.search(str(extra))):
        extra = ""
    return _GC_ORIG_SUPPORT_TEXT(extra)


_GC_ORIG_DEV_ALERT = jk_dev_alert


def jk_dev_alert(key, title, details, every=900):
    if str(key).startswith(_GC_SILENT_ALERTS):
        print(f"{title}: {str(details)[:300]}")
        return False
    return _GC_ORIG_DEV_ALERT(key, title, details, every)
