# -*- coding: utf-8 -*-
"""سرعة الرد: الامر ما يستناش اي استعلام تيليجرام قبل ما يتنفذ.

المشكلة: كل رسالة في جروب بتعدّي على ~60 handler ورا بعض (كل واحد بياخد خيط)، واتنين منهم كانوا بيكلموا تيليجرام *قبل*
الامر وبيستنوا الرد (≈100-300ms لكل واحد):
  1) jk_admin_verify  (18): لو اللي كتب ادمن، كل 15 ثانية بيسأل تيليجرام «هو لسه ادمن؟» قبل ما الامر يشتغل.
  2) jk_admin_refresh (18): كل 15 ثانية بيجيب قايمة الادمنية كلها قبل الامر.
  وكمان «بنج» كان بيقيس Ping حي قبل الرد (رحلة زيادة لتيليجرام).
الحل (من غير ما نلمس الملفات المختومة، بنعيد تعريف الدوال لأن الـhandlers بتقراها بالاسم وقت التشغيل):
  • التحقق من الادمن بقى في الخلفية (stale-while-revalidate): الامر الحالي بيكمل على الرتبة المخزنة، والتحقق بيخلص في ثانية
    ويحدّث الرتبة. التنزيل الفعلي لسه بيتعرف فورا من حدث تغيير الاشراف (jk_admin_sync_event) ومن الـpoller بتاع 43.
  • «بنج» بيرد فورا بآخر قياس Ping حقيقي (بيتحدّث كل 5 ثواني في الخلفية) بدل ما يقيس قبل الرد.
  • handlers بسيطة جدا (بتعدّل النص بس من غير اي نداء لتيليجرام) بتشتغل مباشرة من غير ما تاخد خيط لوحدها.
الرجوع للسلوك القديم: JK_FAST_LANE=0
"""
import functools as _g102_ft
import inspect as _g102_insp
import os as _g102_os
import threading as _g102_th
import time as _g102_tm
from concurrent.futures import ThreadPoolExecutor as _G102Pool

JK102_ON = _g102_os.environ.get("JK_FAST_LANE", "1") != "0"
JK102_PING_EVERY = 5          # ثواني بين قياسات Ping الخلفية
JK102_PING_MAX_AGE = 30       # لو آخر قياس اقدم من كده بنقيس حي
JK102_INLINE = ("jk43_note_msg", "jk65_alias", "jk69_alias", "jk99_alias", "jk_qrb_norm", "jk_prog_on_message")

_JK102_POOL = _G102Pool(max_workers=4, thread_name_prefix="jk102")
_JK102_LOCK = _g102_th.Lock()
_JK102_BUSY = set()


def jk102_bg(key, fn, *args):
    """يشغّل fn في الخلفية (مرة واحدة لكل key في نفس الوقت). بيرجع فورا."""
    with _JK102_LOCK:
        if key in _JK102_BUSY:
            return False
        _JK102_BUSY.add(key)

    def run():
        try:
            fn(*args)
        except Exception as e:
            print(f"jk102 bg {key[0]}: {type(e).__name__}: {e}", flush=True)
        finally:
            with _JK102_LOCK:
                _JK102_BUSY.discard(key)
    try:
        _JK102_POOL.submit(run)
    except Exception:
        with _JK102_LOCK:
            _JK102_BUSY.discard(key)
        return False
    return True


# ---- التحقق من الادمن في الخلفية -------------------------------------------------------------------------
_JK102_ORIG_REFRESH = jk_admin_refresh
_JK102_ORIG_VERIFY = jk_admin_verify


def jk_admin_refresh(c, cid, force=False):
    if force or not JK102_ON:
        return _JK102_ORIG_REFRESH(c, cid, force)
    if _g102_tm.time() - JK_ADM_SNAP.get(cid, 0) < JK_ADM_TTL:
        return
    jk102_bg(("refresh", cid), _JK102_ORIG_REFRESH, c, cid, False)


def jk_admin_verify(c, cid, uid):
    if not JK102_ON:
        return _JK102_ORIG_VERIFY(c, cid, uid)
    if not r.get(f"{cid}:rankADMIN:{uid}{hmshelp}"):
        return
    if _g102_tm.time() - JK_ADM_VER.get((cid, uid), 0) < JK_ADM_VER_TTL:
        return
    jk102_bg(("verify", cid, uid), _JK102_ORIG_VERIFY, c, cid, uid)


# ---- بنج: بدون قياس قبل الرد ---------------------------------------------------------------------------
JK102_PING = {"ms": None, "t": 0.0}
_JK102_ORIG_MEASURE = jk78_measure


def jk78_measure(c, tries=3):
    if JK102_ON:
        ms, t = JK102_PING["ms"], JK102_PING["t"]
        if ms is not None and _g102_tm.time() - t < JK102_PING_MAX_AGE:
            return ms
    ms = _JK102_ORIG_MEASURE(c, tries)
    if ms is not None:
        JK102_PING.update(ms=ms, t=_g102_tm.time())
    return ms


def jk102_ping_loop():
    _g102_tm.sleep(15)
    while True:
        try:
            if getattr(app, "is_connected", True):
                ms = _JK102_ORIG_MEASURE(app, 3)
                if ms is not None:
                    JK102_PING.update(ms=ms, t=_g102_tm.time())
        except Exception as e:
            print(f"jk102 ping: {type(e).__name__}: {e}", flush=True)
        _g102_tm.sleep(JK102_PING_EVERY)


# ---- handlers بسيطة تشتغل مباشرة ------------------------------------------------------------------------
def jk102_make_inline(fn):
    @_g102_ft.wraps(fn)
    async def inline(*a, **k):
        return fn(*a, **k)
    inline._jk102 = True
    return inline


def jk102_install_inline(client):
    """بيحوّل handlers القايمة البيضا (دوال نص بس، من غير اي نداء تيليجرام) لشغل مباشر. بيرجع عددهم."""
    done = 0
    try:
        groups = list(client.dispatcher.groups.values())
    except Exception:
        return 0
    for group in groups:
        for h in list(group):
            cb = getattr(h, "callback", None)
            if (cb is None or getattr(cb, "_jk102", False) or _g102_insp.iscoroutinefunction(cb)
                    or getattr(cb, "__name__", "") not in JK102_INLINE
                    or type(h).__name__ != "MessageHandler"):
                continue
            h.callback = jk102_make_inline(cb)
            done += 1
    return done


def jk102_late_install():
    for _ in range(3):
        _g102_tm.sleep(30)
        try:
            jk102_install_inline(app)
        except Exception as e:
            print(f"jk102 inline: {type(e).__name__}: {e}", flush=True)


if JK102_ON and not globals().get("JK102_NO_THREAD"):
    try:
        jk102_install_inline(app)
    except Exception as _e102:
        print(f"jk102 inline: {type(_e102).__name__}: {_e102}", flush=True)
    _g102_th.Thread(target=jk102_late_install, daemon=True).start()
    _g102_th.Thread(target=jk102_ping_loop, daemon=True).start()
