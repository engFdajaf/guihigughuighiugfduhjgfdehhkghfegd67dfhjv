# uvloop للبوتات المصنوعة (اختياري): JK_UVLOOP=1. مقفول افتراضيا؛ جرّبه على بوت واحد الاول.
import os as _os


def _enable_uvloop():
    import asyncio
    import uvloop
    uvloop.install()
    try:
        asyncio.set_event_loop(uvloop.new_event_loop())
        asyncio.get_event_loop()
    except Exception:
        asyncio.set_event_loop_policy(None)
        asyncio.set_event_loop(asyncio.new_event_loop())
        raise


def _ensure_loop():
    """بايثون 3.12+ (و3.14 على Termux): من غير uvloop مفيش حلقة افتراضية وpyrogram بيقع وقت الاستيراد
    بـ "There is no current event loop". نضمن وجود حلقة عادية دايما."""
    import asyncio
    try:
        asyncio.get_event_loop()
    except Exception:
        asyncio.set_event_loop(asyncio.new_event_loop())


if _os.environ.get("JK_UVLOOP", "1") != "0":
    try:
        _enable_uvloop()
    except Exception:
        pass
try:
    _ensure_loop()
except Exception:
    pass

# مكتبات اتثبتت تلقائي جوه المشروع (.pylibs) لو صلاحيات بايثون ممنوعة: نضيفها لمسار الاستيراد.
try:
    import os as _os3, sys as _sys3
    _libs3 = _os3.path.join(_os3.path.dirname(_os3.path.dirname(_os3.path.abspath(__file__))), ".pylibs")
    if _os3.path.isdir(_libs3) and _libs3 not in _sys3.path:
        _sys3.path.insert(0, _libs3)
except Exception:
    pass
