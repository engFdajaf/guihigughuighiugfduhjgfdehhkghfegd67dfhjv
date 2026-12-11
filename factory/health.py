# -*- coding: utf-8 -*-
"""حارس اتصال المصنع بتيليجرام.

العَرَض: المصنع ما بيردش على /start وفي الكونسول بيتكرر «socket.send() raised exception.» (اتصال المصنع بتيليجرام
مات وبايروجرام فضل يكتب على سوكيت مقفول) بينما البوتات المصنوعة شغالة عادي لأنها عمليات منفصلة.

الحارس بيفحص المصنع كل دقيقة (get_me بمهلة) وبيصعّد على مراحل:
  1) فشلين ورا بعض  -> إعادة اتصال العميل من جوه نفس العملية (app.restart)
  2) 4 فشل ورا بعض  -> ايقاف عمليات البوتات المصنوعة (حالتها في القاعدة بتفضل active) وإعادة تشغيل عملية المصنع
     بالكامل في مكانها (execv)، والبوتات بترجع تشتغل لوحدها من boot_all.
مفيش اي تأثير لو الاتصال سليم.
"""
import asyncio
import inspect
import os
import sys
import threading
import time

INTERVAL = 60          # ثواني بين كل فحص
GRACE = 180            # مهلة بعد التشغيل قبل اول فحص
PROBE_TIMEOUT = 25
SOFT_AFTER = 2
HARD_AFTER = 4


class Watchdog:
    def __init__(self, probe, soft_restart, hard_restart, log=print):
        self.probe, self.soft_restart, self.hard_restart, self.log = probe, soft_restart, hard_restart, log
        self.fails = 0

    def step(self):
        """بيرجع: ok | fail | soft | hard"""
        try:
            ok = bool(self.probe())
        except TypeError as exc:
            # خطأ برمجة في الفحص نفسه (مش مشكلة اتصال): ما نعتبرهوش فشل ومانعيدش تشغيل المصنع بسببه
            self.log(f"[health] probe bug (متجاهل): {type(exc).__name__}: {exc}")
            return "ok"
        except Exception as exc:
            self.log(f"[health] probe error: {type(exc).__name__}: {exc}")
            ok = False
        if ok:
            if self.fails:
                self.log(f"[health] الاتصال رجع سليم بعد {self.fails} فشل")
            self.fails = 0
            return "ok"
        self.fails += 1
        self.log(f"[health] المصنع مش بيرد على تيليجرام ({self.fails})")
        if self.fails >= HARD_AFTER:
            self.hard_restart()
            return "hard"
        if self.fails == SOFT_AFTER:
            try:
                self.soft_restart()
            except Exception as exc:
                self.log(f"[health] soft restart failed: {type(exc).__name__}: {exc}")
            return "soft"
        return "fail"


def _make_for_app(app):
    def on_loop(coro, timeout):
        fut = asyncio.run_coroutine_threadsafe(coro, app.loop)
        try:
            return fut.result(timeout)
        except BaseException:
            fut.cancel()
            raise

    async def _await(value):
        # pyrogram.sync بيخلي app.get_me() يرجّع النتيجة نفسها (مش coroutine) لو اتنادت من ثريد تاني،
        # وده كان بيطلّع «A coroutine object is required» ويعتبر المصنع واقع. بننادي جوه الـ loop ونستنى لو لازم.
        if inspect.isawaitable(value):
            return await value
        return value

    async def _get_me():
        return await _await(app.get_me())

    async def _restart():
        return await _await(app.restart(block=False))

    queue_state = {"prev": None, "stuck": 0}

    def queue_stalled():
        """طابور التحديثات فيه حاجة ومش بينقص 3 فحوصات ورا بعض (= 3 دقايق) = كل workers المصنع محجوزة في handlers واقفة.
        get_me بيشتغل على الـloop من غير workers فكان بيعدّي والمصنع اطرش (اوامر زي «اعادة تشغيل البوتات» ما بتردش)."""
        try:
            n = app.dispatcher.updates_queue.qsize()
        except Exception:
            return False
        if n >= 1 and queue_state["prev"] is not None and n >= queue_state["prev"]:
            queue_state["stuck"] += 1
        else:
            queue_state["stuck"] = 0
        queue_state["prev"] = n
        return queue_state["stuck"] >= 3

    def probe():
        if not app.is_connected:
            return False
        on_loop(_get_me(), PROBE_TIMEOUT)
        if queue_stalled():
            print(f"[health] طابور التحديثات واقف ({queue_state['prev']} مستني) — الـworkers محجوزة", flush=True)
            return False
        return True

    def soft():
        print("[health] إعادة اتصال العميل ...", flush=True)
        on_loop(_restart(), 90)

    def hard():
        print("[health] إعادة تشغيل المصنع بالكامل ...", flush=True)
        try:
            from . import runner
            for bid in list(runner._procs):
                try:
                    runner.stop(bid)
                except Exception:
                    pass
        except Exception:
            pass
        try:
            sys.stdout.flush()
            os.execv(sys.executable, [sys.executable] + sys.argv)
        except Exception as exc:
            print(f"[health] execv failed: {exc}", flush=True)
            os._exit(1)

    return Watchdog(probe, soft, hard, log=lambda s: print(s, flush=True))


def start_background(app):
    def run():
        time.sleep(GRACE)
        wd = _make_for_app(app)
        while True:
            wd.step()
            time.sleep(INTERVAL)
    threading.Thread(target=run, daemon=True, name="factory-health").start()
