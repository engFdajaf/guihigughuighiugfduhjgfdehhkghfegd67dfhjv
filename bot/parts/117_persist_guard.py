# -*- coding: utf-8 -*-
"""حماية بيانات الالعاب والنقاط واللايكات (Postgres) من الضياع عند ايقاف/تشغيل السيرفر.

اللي كان بيضيّع الداتا في طبقة PostgresRedisClient (ملف 00 المختوم):
  1) الكتابة لـ Postgres بتتعمل في خيط خلفي بيبلع اي خطأ (except: pass) → لو الاتصال وقع لحظة، الكتابة بتتشال من الطابور وتضيع للابد.
  2) الخيط daemon ومفيش flush عند الايقاف: المصنع بيعمل terminate للبوت، فاللي لسه في الطابور بيضيع.
  3) _preload_db بيبلع الخطأ: لو التحميل اتقطع في النص، البوت بيبدأ بداتا ناقصة/فاضية، واي incr (نقطة/لايك) بيكتب
     «1» فوق القيمة الحقيقية في الداتابيز → الكل يرجع من الصفر.

الحل (من غير ما نلمس الملف المختوم، بنركّب فوق الكائن الشغال):
  • تحقق بعد التحميل: بنقارن عدد المفاتيح في الكاش بعدد الموجود فعلا في Postgres، ولو ناقص بنكمّل التحميل (merge) مع إعادة محاولة.
    لو فشل نهائيا: بيكمل بس incr بيقرا القيمة الحقيقية من الداتابيز الاول (read-through) وبيتبلّغ المطور، وبيحاول يكمل التحميل كل 15 ثانية.
  • كاتب جديد: بيعيد المحاولة لحد ما الكتابة تنجح (من غير ما يفقد الترتيب) بدل ما يرمي الكتابة؛ الخطأ الدائم (قيمة مش مقبولة) بس هو اللي بيتخطى مع طباعة.
  • flush عند الايقاف: atexit + SIGTERM بيستنوا الطابور يفضى (حتى JK_FLUSH_SECS ثانية) قبل ما البوت يقفل.
الرجوع للسلوك القديم: JK_PERSIST_GUARD=0
"""
import atexit as _p117_atexit
import os as _p117_os
import queue as _p117_q
import signal as _p117_sig
import sys as _p117_sys
import threading as _p117_th
import time as _p117_t

JK117_ON = _p117_os.environ.get("JK_PERSIST_GUARD", "1") != "0"
JK117_FLUSH_SECS = float(_p117_os.environ.get("JK_FLUSH_SECS", "8"))
JK117_VERIFY_TRIES = int(_p117_os.environ.get("JK_VERIFY_TRIES", "6"))
JK117_STATE = {"verified": False, "writer_fail": 0, "writer_dropped": 0, "writer_retries": 0, "stop": False}

_JK117_RAW = globals().get("_raw_redis")


# ------------------------------------------------------------------ التحقق من التحميل
def _p117_db_counts(raw):
    now = int(_p117_t.time())
    kv = raw._execute("SELECT COUNT(*) FROM redis_kv WHERE expires_at IS NULL OR expires_at > %s", (now,), fetch="one")[0]
    st = raw._execute("SELECT COUNT(*) FROM redis_sets", fetch="one")[0]
    hs = raw._execute("SELECT COUNT(*) FROM redis_hashes", fetch="one")[0]
    zs = raw._execute("SELECT COUNT(*) FROM redis_zsets", fetch="one")[0]
    return int(kv), int(st), int(hs), int(zs)


def _p117_cache_counts(raw):
    with raw._lock:
        now = int(_p117_t.time())
        kv = sum(1 for (_v, exp) in raw._kv_cache.values() if exp is None or exp > now)
        st = sum(len(v) for v in raw._sets_cache.values())
        hs = sum(len(v) for v in raw._hashes_cache.values())
        zs = sum(len(v) for v in raw._zsets_cache.values())
    return kv, st, hs, zs


def jk117_reload_merge(raw):
    """يكمّل التحميل من Postgres من غير ما يكتب فوق اللي في الكاش (الكاش ممكن يكون فيه كتابات احدث لسه في الطابور)."""
    now = int(_p117_t.time())
    kv = raw._execute("SELECT key, value, expires_at FROM redis_kv WHERE expires_at IS NULL OR expires_at > %s", (now,), fetch="all") or []
    st = raw._execute("SELECT key, member FROM redis_sets", fetch="all") or []
    hs = raw._execute("SELECT key, field, value FROM redis_hashes", fetch="all") or []
    zs = raw._execute("SELECT key, member, score FROM redis_zsets", fetch="all") or []
    with raw._lock:
        for k, v, exp in kv:
            raw._kv_cache.setdefault(k, (v, exp))
        for k, m in st:
            raw._sets_cache.setdefault(k, set()).add(m)
        for k, f, v in hs:
            raw._hashes_cache.setdefault(k, {}).setdefault(f, v)
        for k, m, sc in zs:
            raw._zsets_cache.setdefault(k, {}).setdefault(m, float(sc))


def jk117_verify(raw, tries=None, sleep=2.0):
    """True لو الكاش فيه كل اللي في Postgres (او اكتر)."""
    tries = tries or JK117_VERIFY_TRIES
    for i in range(tries):
        try:
            db, cache = _p117_db_counts(raw), _p117_cache_counts(raw)
            if all(c >= d for c, d in zip(cache, db)):
                return True
            print(f"jk117: التحميل ناقص (DB={db} cache={cache}) — بكمّل التحميل…", flush=True)
            jk117_reload_merge(raw)
        except Exception as e:
            print(f"jk117 verify {i + 1}/{tries}: {type(e).__name__}: {e}", flush=True)
        _p117_t.sleep(sleep * (1 + i * 0.5))
    return False


# ------------------------------------------------------------------ الكاتب الجديد (بيعيد المحاولة)
_P117_TRANSIENT = ("OperationalError", "InterfaceError", "AdminShutdown", "ConnectionException")


def _p117_is_transient(exc):
    return any(c.__name__ in _P117_TRANSIENT for c in type(exc).__mro__)


def jk117_apply(raw, task):
    """نفس عمليات الكاتب القديم بالظبط."""
    ex = raw._execute
    op = task[0]
    if op == "set":
        _, key, val, exp = task
        ex("INSERT INTO redis_kv (key, value, expires_at) VALUES (%s, %s, %s) "
           "ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, expires_at = EXCLUDED.expires_at", (key, val, exp))
    elif op == "del":
        _, keys = task
        ph = ",".join(["%s"] * len(keys))
        for t in ("redis_kv", "redis_sets", "redis_hashes", "redis_zsets"):
            ex(f"DELETE FROM {t} WHERE key IN ({ph})", keys)
    elif op == "expire":
        _, key, exp = task
        ex("UPDATE redis_kv SET expires_at = %s WHERE key = %s", (exp, key))
    elif op == "sadd":
        _, key, values = task
        for val in values:
            ex("INSERT INTO redis_sets (key, member) VALUES (%s, %s) ON CONFLICT (key, member) DO NOTHING", (key, val))
    elif op == "srem":
        _, key, values = task
        for val in values:
            ex("DELETE FROM redis_sets WHERE key = %s AND member = %s", (key, val))
    elif op == "hset":
        _, key, field, val = task
        ex("INSERT INTO redis_hashes (key, field, value) VALUES (%s, %s, %s) "
           "ON CONFLICT (key, field) DO UPDATE SET value = EXCLUDED.value", (key, field, val))
    elif op == "hdel":
        _, key, fields = task
        for f in fields:
            ex("DELETE FROM redis_hashes WHERE key = %s AND field = %s", (key, f))
    elif op == "zadd":
        _, key, mem, sc = task
        ex("INSERT INTO redis_zsets (key, member, score) VALUES (%s, %s, %s) "
           "ON CONFLICT (key, member) DO UPDATE SET score = EXCLUDED.score", (key, mem, sc))


def jk117_writer_loop(raw, q, apply=None, max_backoff=10.0):
    apply = apply or jk117_apply
    backoff = 0.5
    while True:
        task = q.get()
        if task is None:
            q.task_done()
            return
        while True:
            try:
                apply(raw, task)
                if backoff > 0.5:
                    print("jk117: الكتابة لـ Postgres رجعت تشتغل ✅", flush=True)
                backoff = 0.5
                break
            except Exception as e:
                if _p117_is_transient(e):
                    JK117_STATE["writer_retries"] += 1
                    if backoff == 0.5:
                        print(f"jk117: Postgres مش متاح ({type(e).__name__}) — الكتابات محفوظة في الطابور وبعيد المحاولة", flush=True)
                    _p117_t.sleep(backoff)
                    backoff = min(max_backoff, backoff * 2)
                    continue
                JK117_STATE["writer_dropped"] += 1
                print(f"jk117: كتابة مرفوضة نهائيا {task[0]} {str(task[1])[:80]}: {type(e).__name__}: {str(e)[:120]}", flush=True)
                break
        q.task_done()


def jk117_flush(raw=None, timeout=None):
    """يستنى لحد ما طابور الكتابة يفضى. بيرجع True لو فضى."""
    raw = raw or _JK117_RAW
    q = getattr(raw, "_writer_queue", None)
    if q is None:
        return True
    end = _p117_t.time() + (JK117_FLUSH_SECS if timeout is None else timeout)
    while q.unfinished_tasks and _p117_t.time() < end:
        _p117_t.sleep(0.05)
    return q.unfinished_tasks == 0


def _p117_install_writer(raw):
    old_q = raw._writer_queue
    old_q.put(None)                       # الكاتب القديم يخلص اللي قدامه الاول (FIFO) وبعدين يقف
    t0 = getattr(raw, "_writer_thread", None)
    if t0 is not None:
        t0.join(timeout=15)
    new_q = _p117_q.Queue()
    raw._writer_queue = new_q
    th = _p117_th.Thread(target=jk117_writer_loop, args=(raw, new_q), daemon=True, name="jk117-writer")
    raw._writer_thread = th
    th.start()
    return th


# ------------------------------------------------------------------ incr امن لو التحميل مش مضمون
def _p117_install_safe_incr(raw):
    orig = raw.incr

    def incr(key, amount=1):
        if not JK117_STATE["verified"]:
            k = str(key)
            with raw._lock:
                present = k in raw._kv_cache
            if not present:
                try:
                    row = raw._execute("SELECT value FROM redis_kv WHERE key=%s", (k,), fetch="one")
                    if row:
                        with raw._lock:
                            raw._kv_cache.setdefault(k, (row[0], None))
                except Exception:
                    pass
        return orig(key, amount)

    raw.incr = incr


def _p117_background_heal(raw):
    def loop():
        while not JK117_STATE["verified"] and not JK117_STATE["stop"]:
            _p117_t.sleep(15)
            if jk117_verify(raw, tries=1, sleep=0):
                JK117_STATE["verified"] = True
                print("jk117: اتمّ التحميل الكامل من Postgres ✅", flush=True)
    _p117_th.Thread(target=loop, daemon=True, name="jk117-heal").start()


# ------------------------------------------------------------------ flush عند الايقاف
def _p117_install_exit_flush(raw):
    def _final():
        JK117_STATE["stop"] = True
        if not jk117_flush(raw):
            print("jk117: الطابور ما فضاش قبل الايقاف — فيه كتابات ممكن تضيع", flush=True)
    _p117_atexit.register(_final)
    try:
        prev = _p117_sig.getsignal(_p117_sig.SIGTERM)

        def on_term(signum, frame):
            _final()
            if callable(prev) and prev not in (_p117_sig.SIG_DFL, _p117_sig.SIG_IGN):
                return prev(signum, frame)
            _p117_sys.exit(0)
        _p117_sig.signal(_p117_sig.SIGTERM, on_term)
    except Exception:
        pass           # مش في الخيط الرئيسي: atexit كفاية


def _p117_boot():
    raw = _JK117_RAW
    if not JK117_ON or raw is None or not hasattr(raw, "_writer_queue"):
        return
    ok = jk117_verify(raw)
    JK117_STATE["verified"] = ok
    _p117_install_safe_incr(raw)
    _p117_install_writer(raw)
    _p117_install_exit_flush(raw)
    if not ok:
        msg = "⚠️ البوت اتشغّل والتحميل من قاعدة البيانات مش كامل — بحاول اكمله تلقائيا. النقاط واللايكات محمية من الكتابة فوق القيم القديمة."
        print("jk117: " + msg, flush=True)
        try:
            jk_dev_alert("persist-verify", "⚠️ تحميل البيانات ناقص", msg)
        except Exception:
            pass
        _p117_background_heal(raw)


_p117_boot()
