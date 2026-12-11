# -*- coding: utf-8 -*-
"""حارس التهنيج: البوت يكتشف لوحده انه «واقف» (شغال بس مش بيرد) ويعيد تشغيل نفسه، وبيطبع السبب بالتفصيل في bot.log.

المشكلة: مراقب المصنع (runner._watchdog) بيعيد تشغيل البوت بس لو **العملية ماتت**. لو العملية حية بس متجمدة (كل الـworkers
اتحجزت في handlers واقفة، او الـevent loop اتقفل، او اتصال تيليجرام/Postgres ميت من غير ما يتقفل) البوت بيفضل «شغال» ومش بيرد
على اوامر وبيرد على اوامر تانية، لحد ما حد يعيده يدويا.

اللي بيعمله الملف ده (كله من غير ما نلمس الملفات المختومة):
  1) تتبع كل handler شغال (اسمه + بقاله قد ايه + stack بتاعه). اللي بقاله اكتر من JK_HANG_WARN ثانية بيتسجل في اللوج باسمه وسطره
     [hang]؛ والـasync اللي بقاله اكتر من JK_HANG_CANCEL بيتلغي عشان يحرر الـworker.
  2) خيط مراقبة مستقل (مش على الـloop) كل 10 ثواني بيفحص:
       • الـevent loop بيرد؟            • خيوط الـexecutor (اللي بتنفذ الـhandlers العادية) بتتنفذ؟
       • طابور تحديثات تيليجرام بيتفرغ؟ (طابور ثابت/بيكبر = كل الـworkers واقفة = البوت اطرش)
       • اتصال تيليجرام (get_me كل دقيقة)  • عدد الخيوط / الذاكرة (تسريب)
     لو اتأكد انه متجمد: يطبع كل stacks الخيوط (عشان نعرف المتسبب) + يعمل flush لكتابات قاعدة البيانات + يخرج، والمصنع بيشغّله تاني فورا.
  3) بيكتب ملف heartbeat كل 10 ثواني وهو سليم؛ مراقب المصنع (factory/botwatch.py) بيعيد تشغيل اي بوت heartbeat بتاعه قديم
     (يغطي حالة ان خيط المراقبة نفسه او العملية كلها اتجمدت).
  4) وقاية من اسباب التهنيج الشائعة: مهلة افتراضية لكل طلب requests (JK_HTTP_TIMEOUT=40) بدل الانتظار للأبد، وkeepalive لاتصال
     Postgres (اتصال بيموت بعد ايام من غير ما يتقفل كان بيعلّق الكتابة للأبد).
متغيرات: JK_HANG_GUARD=0 يقفل الكل • JK_HANG_WARN=120 • JK_HANG_CANCEL=300 • JK_HANG_RESTART_N=12 • JK_MAX_THREADS=900
         • JK_MAX_RSS_MB=0 (0=ايقاف؛ مثال 1500) • JK_HTTP_TIMEOUT=40 • JK_BOT_MAX_UPTIME_H=0 (0=ايقاف؛ مثال 24 = ريستارت يومي هادي)
"""
import asyncio as _h118_aio
import faulthandler as _h118_fh
import functools as _h118_ft
import inspect as _h118_insp
import os as _h118_os
import sys as _h118_sys
import threading as _h118_th
import time as _h118_t
import traceback as _h118_tb


def _h118_num(name, default, cast=float):
    try:
        return cast(_h118_os.environ.get(name, default))
    except (TypeError, ValueError):
        return cast(default)


JK118_ON = _h118_os.environ.get("JK_HANG_GUARD", "1") != "0"
JK118_WARN = _h118_num("JK_HANG_WARN", 120)
JK118_CANCEL = _h118_num("JK_HANG_CANCEL", 300)
JK118_RESTART_N = _h118_num("JK_HANG_RESTART_N", 12, int)
JK118_MAX_THREADS = _h118_num("JK_MAX_THREADS", 900, int)
JK118_MAX_RSS_MB = _h118_num("JK_MAX_RSS_MB", 0)
JK118_MAX_UPTIME_H = _h118_num("JK_BOT_MAX_UPTIME_H", 0)
JK118_HTTP_TIMEOUT = _h118_num("JK_HTTP_TIMEOUT", 40)
JK118_EVERY = _h118_num("JK_HANG_EVERY", 10)
JK118_GRACE = _h118_num("JK_HANG_GRACE", 90)
JK118_HB_PATH = _h118_os.path.join(_h118_os.getcwd(), "heartbeat")
JK118_MARK = _h118_os.path.join(_h118_os.getcwd(), "selfrestart.ts")
JK118_PROBE_T = 30            # مهلة فحص الـloop والـexecutor (ث)
JK118_MIN_GAP = 300             # اقل فاصل بين اعادتين تشغيل ذاتيين (يمنع الدوران لو المشكلة برا البوت، زي سقوط تيليجرام)
_JK118_INFLIGHT = {}            # token -> [name, t0, kind, ident|task, warned]
_JK118_DONE = [0]               # عدد الـhandlers اللي خلصت (بيفرّق «مزحوم» عن «اطرش»)
_JK118_START = _h118_t.time()


# ------------------------------------------------------------------ وقاية: مهلة requests + keepalive لـPostgres
def jk118_patch_requests(timeout=None):
    try:
        import requests
        orig = requests.sessions.Session.request
        if getattr(orig, "_jk118", False):
            return False
        default = JK118_HTTP_TIMEOUT if timeout is None else timeout

        def request(self, method, url, **kw):
            if kw.get("timeout") is None:
                kw["timeout"] = default
            return orig(self, method, url, **kw)
        request._jk118 = True
        requests.sessions.Session.request = request
        return True
    except Exception as e:
        print(f"jk118 requests patch: {type(e).__name__}: {e}", flush=True)
        return False


def jk118_patch_postgres(raw=None):
    try:
        import psycopg2
        orig = psycopg2.connect
        if not getattr(orig, "_jk118", False):
            ka = dict(keepalives=1, keepalives_idle=30, keepalives_interval=10, keepalives_count=3, tcp_user_timeout=30000)

            def connect(*a, **kw):
                try:
                    return orig(*a, **{**ka, **kw})
                except psycopg2.ProgrammingError:          # libpq قديم مش فاهم اختيار → من غيره
                    return orig(*a, **kw)
            connect._jk118 = True
            psycopg2.connect = connect
        # الاتصال الحالي اتفتح قبل التعديل: نقفله عشان الاتصال الجاي ياخد keepalive
        if raw is not None and getattr(raw, "_conn", None) is not None:
            try:
                raw._conn.close()
            except Exception:
                pass
            raw._conn = None
        return True
    except Exception as e:
        print(f"jk118 pg patch: {type(e).__name__}: {e}", flush=True)
        return False


# ------------------------------------------------------------------ تتبع الـhandlers
def _jk118_wrap(handler):
    fn = getattr(handler, "callback", None)
    if fn is None or getattr(fn, "_jk118", False):
        return False
    name = getattr(fn, "__name__", str(fn))
    if _h118_insp.iscoroutinefunction(fn):
        @_h118_ft.wraps(fn)
        async def tracked(*a, **k):
            key = object()
            try:
                task = _h118_aio.current_task()
            except Exception:
                task = None
            _JK118_INFLIGHT[key] = [name, _h118_t.monotonic(), "async", task, False]
            try:
                return await fn(*a, **k)
            finally:
                _JK118_INFLIGHT.pop(key, None)
                _JK118_DONE[0] += 1
    else:
        @_h118_ft.wraps(fn)
        def tracked(*a, **k):
            key = object()
            _JK118_INFLIGHT[key] = [name, _h118_t.monotonic(), "sync", _h118_th.get_ident(), False]
            try:
                return fn(*a, **k)
            finally:
                _JK118_INFLIGHT.pop(key, None)
                _JK118_DONE[0] += 1
    tracked._jk118 = True
    handler.callback = tracked
    return True


def jk118_install_tracking(client):
    n = 0
    try:
        for group in list(client.dispatcher.groups.values()):
            for handler in list(group):
                if _jk118_wrap(handler):
                    n += 1
    except Exception as e:
        print(f"jk118 install: {type(e).__name__}: {e}", flush=True)
    return n


def _jk118_stack_of(entry):
    kind, ref = entry[2], entry[3]
    try:
        if kind == "sync":
            frame = _h118_sys._current_frames().get(ref)
            return "".join(_h118_tb.format_stack(frame)[-8:]) if frame else "(الخيط خلص)"
        if ref is not None:
            return "".join("".join(_h118_tb.format_stack(f)) for f in ref.get_stack(limit=6))
    except Exception:
        pass
    return "(مفيش stack)"


def jk118_check_handlers(loop=None, now=None, log=print):
    """بيرجع عدد الـhandlers اللي بقالها اكتر من JK118_WARN. بيسجّل كل واحد مرة، وبيلغي الـasync الطويل جدا."""
    now = now or _h118_t.monotonic()
    stuck = 0
    for key, e in list(_JK118_INFLIGHT.items()):
        age = now - e[1]
        if age < JK118_WARN:
            continue
        stuck += 1
        if not e[4]:
            e[4] = True
            log(f"[hang] handler {e[0]} ({e[2]}) شغال بقاله {age:.0f}s\n{_jk118_stack_of(e)}")
        if e[2] == "async" and age >= JK118_CANCEL and e[3] is not None and loop is not None:
            try:
                loop.call_soon_threadsafe(e[3].cancel)
                log(f"[hang] الغيت handler {e[0]} (async) بعد {age:.0f}s")
            except Exception:
                pass
    return stuck


# ------------------------------------------------------------------ الفحوصات
class JK118Monitor:
    """كل فحص بيرجع None (سليم) او نص المشكلة. self.severe بيتحسب بعدد مرات الفشل المتتالي."""

    def __init__(self, client, log=print):
        self.c = client
        self.log = log
        self.fail = {"loop": 0, "exec": 0, "queue": 0, "tg": 0}
        self.q_prev = None
        self.done_prev = None
        self.cycle = 0

    def _on_loop(self, coro_fn, timeout):
        fut = _h118_aio.run_coroutine_threadsafe(coro_fn(), self.c.loop)
        try:
            return fut.result(timeout)
        except BaseException:
            fut.cancel()
            raise

    def check_loop(self):
        async def noop():
            return True
        try:
            self._on_loop(noop, JK118_PROBE_T)
            self.fail["loop"] = 0
            return None
        except BaseException:
            self.fail["loop"] += 1
            return f"event loop مش بيرد ({self.fail['loop']})"

    def check_executor(self):
        ex = getattr(self.c, "executor", None)
        if ex is None:
            return None
        try:
            ex.submit(lambda: True).result(JK118_PROBE_T)
            self.fail["exec"] = 0
            return None
        except BaseException:
            self.fail["exec"] += 1
            return f"خيوط تنفيذ الـhandlers كلها محجوزة ({self.fail['exec']})"

    def check_queue(self):
        try:
            n = self.c.dispatcher.updates_queue.qsize()
        except Exception:
            return None
        done = _JK118_DONE[0]
        progressed = self.done_prev is not None and done != self.done_prev      # فيه handlers لسه بتخلص = مزحوم مش اطرش
        self.done_prev = done
        if n >= 1 and self.q_prev is not None and n >= self.q_prev and not progressed:
            self.fail["queue"] += 1
        else:
            self.fail["queue"] = 0
        self.q_prev = n
        if self.fail["queue"] >= 6:
            return f"طابور التحديثات واقف ({n} تحديث مستني من {self.fail['queue'] * JK118_EVERY:.0f}s) = كل الـworkers محجوزة"
        return None

    def check_telegram(self):
        async def me():
            v = self.c.get_me()
            if _h118_insp.isawaitable(v):
                v = await v
            return v
        try:
            if not getattr(self.c, "is_connected", True):
                raise RuntimeError("not connected")
            self._on_loop(me, 25)
            self.fail["tg"] = 0
            return None
        except BaseException as e:
            self.fail["tg"] += 1
            return f"اتصال تيليجرام مش بيرد ({self.fail['tg']}): {type(e).__name__}"

    def check_resources(self):
        n = _h118_th.active_count()
        if n > JK118_MAX_THREADS:
            return f"عدد الخيوط {n} (تسريب)"
        if JK118_MAX_RSS_MB:
            try:
                import psutil
                rss = psutil.Process().memory_info().rss / 1048576
                if rss > JK118_MAX_RSS_MB:
                    return f"الذاكرة {rss:.0f}MB (تسريب)"
            except Exception:
                pass
        if JK118_MAX_UPTIME_H and _h118_t.time() - _JK118_START > JK118_MAX_UPTIME_H * 3600:
            return "ريستارت دوري مجدول"
        return None

    def step(self):
        """دورة فحص كاملة. بيرجع (healthy, severe_reasons)"""
        self.cycle += 1
        reasons, severe = [], []
        for name, thr, res in (("loop", 2, self.check_loop()), ("exec", 2, self.check_executor()),
                               ("queue", 6, self.check_queue())):
            if res:
                reasons.append(res)
                if self.fail[name] >= thr:
                    severe.append(res)
        if self.cycle % 6 == 0:
            res = self.check_telegram()
            if res:
                reasons.append(res)
                if self.fail["tg"] >= 3:
                    severe.append(res)
        stuck = jk118_check_handlers(self.c.loop, log=self.log)
        if stuck >= JK118_RESTART_N:
            r = f"{stuck} handler واقفين اكتر من {JK118_WARN:.0f}s"
            reasons.append(r)
            severe.append(r)
        res = self.check_resources()
        if res:
            reasons.append(res)
            severe.append(res)
        if reasons and not severe:
            self.log(f"[hang-guard] تحذير: {' | '.join(reasons)}")
        return (not reasons), severe


def jk118_beat(path=None):
    try:
        with open(path or JK118_HB_PATH, "w") as f:
            f.write(str(_h118_t.time()))
        return True
    except Exception:
        return False


def jk118_selfrestart(reasons, exit_fn=None, log=print):
    """طباعة السبب + stacks كل الخيوط + flush لقاعدة البيانات + خروج (المصنع بيشغّله تاني). True لو خرج."""
    exit_fn = exit_fn or _h118_os._exit
    try:
        last = float(open(JK118_MARK).read().strip())
    except Exception:
        last = 0.0
    if _h118_t.time() - last < JK118_MIN_GAP:
        log(f"[hang-guard] البوت واقف ({'; '.join(reasons)}) بس لسه معادش تشغيل من اقل من {JK118_MIN_GAP}s — مستني")
        return False
    log("[hang-guard] ⚠️ البوت متجمّد — هيعيد تشغيل نفسه. السبب: " + "; ".join(reasons))
    try:
        _h118_fh.dump_traceback(file=_h118_sys.stdout, all_threads=True)
        _h118_sys.stdout.flush()
    except Exception:
        pass
    try:
        open(JK118_MARK, "w").write(str(_h118_t.time()))
    except Exception:
        pass
    try:
        flush = globals().get("jk117_flush")
        if callable(flush):
            flush(timeout=8)
    except Exception:
        pass
    exit_fn(75)
    return True


def jk118_monitor_loop(client, sleep=_h118_t.sleep, max_cycles=None, exit_fn=None, log=print):
    mon = JK118Monitor(client, log=log)
    jk118_beat()
    cycles = 0
    while True:
        sleep(JK118_EVERY)
        cycles += 1
        try:
            healthy, severe = mon.step()
            if severe:
                if jk118_selfrestart(severe, exit_fn=exit_fn, log=log):
                    return
            elif healthy or not severe:
                jk118_beat()
        except Exception as e:
            log(f"[hang-guard] {type(e).__name__}: {e}")
        if max_cycles and cycles >= max_cycles:
            return


def _jk118_boot():
    if not JK118_ON:
        return
    jk118_patch_requests()
    jk118_patch_postgres(globals().get("_raw_redis"))
    client = globals().get("app")
    if client is None:
        return
    jk118_install_tracking(client)

    def runner():
        # استنى لحد ما العميل يتوصل (البوت بيشتغل بعد تحميل كل الاجزاء) وبعدين مهلة سماح
        for _ in range(600):
            if getattr(client, "is_connected", False):
                break
            _h118_t.sleep(1)
        _h118_t.sleep(JK118_GRACE)
        jk118_monitor_loop(client)
    _h118_th.Thread(target=runner, daemon=True, name="jk118-monitor").start()


_jk118_boot()
