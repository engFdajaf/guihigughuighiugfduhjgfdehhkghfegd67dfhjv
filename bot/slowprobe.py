# -*- coding: utf-8 -*-
"""سرعة الاستجابة: اعدادات عميل Pyrogram + كشف الـhandlers البطيئة.

* client_kwargs(): عدد خيوط اكبر (workers) عشان handler بطيء/نايم ما يوقفش باقي الردود، و max_concurrent_transmissions
  (تحميل/رفع اكتر من ملف في نفس الوقت؛ الافتراضي في Pyrogram ملف واحد بس). بيتحط بس لو نسخة Pyrogram بتدعمه.
  تقدر تغيّرهم من غير كود: JK_WORKERS=96  JK_TRANSMISSIONS=8
* install(app, label): بيلف كل handler مسجّل بتايمر. اي handler خد اكتر من JK_SLOW_SEC (افتراضي 1 ثانية) بيتطبع
  في السجل سطر زي:  [slow] 2.31s on_message handle_music (parts/40_x.py:120)  — كده نعرف بالظبط انهي جزء هو اللي بيبطّئ.
  JK_SLOW_SEC=0 يقفل الكشف.
"""
import functools
import inspect
import os
import threading
import time

_MARK = "_jk_slowprobe"
_last = {}
_lock = threading.Lock()


def _num(name, default, cast=float):
    try:
        return cast(os.environ.get(name, default))
    except (TypeError, ValueError):
        return cast(default)


def client_kwargs(default_workers=96):
    kw = {"workers": _num("JK_WORKERS", default_workers, int), "sleep_threshold": 30}
    try:
        from pyrogram import Client
        if "max_concurrent_transmissions" in inspect.signature(Client.__init__).parameters:
            kw["max_concurrent_transmissions"] = _num("JK_TRANSMISSIONS", 8, int)
    except Exception:
        pass
    return kw


STATS = {}          # name -> {"n": عدد المرات, "max": اطول زمن, "sum": مجموع, "where": ملف:سطر, "kind": نوع}


def _where(fn):
    try:
        code = inspect.unwrap(fn).__code__
        return f"{os.path.basename(code.co_filename)}:{code.co_firstlineno}"
    except Exception:
        return "?"


def top(n=10):
    """اكتر الـhandlers بطء (اطول زمن) من وقت تشغيل البوت: [(name, info), ...]"""
    with _lock:
        rows = sorted(STATS.items(), key=lambda kv: kv[1]["max"], reverse=True)[:n]
        return [(k, dict(v)) for k, v in rows]


def _report(kind, fn, took):
    name = getattr(fn, "__name__", str(fn))
    now = time.monotonic()
    with _lock:
        st = STATS.setdefault(name, {"n": 0, "max": 0.0, "sum": 0.0, "where": _where(fn), "kind": kind})
        st["n"] += 1
        st["sum"] += took
        st["max"] = max(st["max"], took)
        if now - _last.get(name, -999) < 30:           # نفس الـhandler مرة كل 30 ثانية بس عشان السجل ما يتملاش
            return
        _last[name] = now
    try:
        code = inspect.unwrap(fn).__code__
        where = f"{os.path.basename(code.co_filename)}:{code.co_firstlineno}"
    except Exception:
        where = "?"
    print(f"[slow] {took:.2f}s {kind} {name} ({where})", flush=True)


def _wrap(handler, limit):
    fn = handler.callback
    if getattr(fn, _MARK, False):
        return False
    kind = type(handler).__name__.replace("Handler", "")
    if inspect.iscoroutinefunction(fn):
        @functools.wraps(fn)
        async def timed(*a, **k):
            t0 = time.monotonic()
            try:
                return await fn(*a, **k)
            finally:
                took = time.monotonic() - t0
                if took >= limit:
                    _report(kind, fn, took)
    else:
        @functools.wraps(fn)
        def timed(*a, **k):
            t0 = time.monotonic()
            try:
                return fn(*a, **k)
            finally:
                took = time.monotonic() - t0
                if took >= limit:
                    _report(kind, fn, took)
    setattr(timed, _MARK, True)
    handler.callback = timed
    return True


def install(app, label=""):
    """بيلف الـhandlers المسجّلة حاليا. بيرجع عددهم."""
    limit = _num("JK_SLOW_SEC", 1.0)
    if limit <= 0:
        return 0
    done = 0
    try:
        for group in list(app.dispatcher.groups.values()):
            for handler in list(group):
                if hasattr(handler, "callback") and _wrap(handler, limit):
                    done += 1
    except Exception as exc:
        print(f"slowprobe {label}: {type(exc).__name__}: {exc}", flush=True)
    return done
