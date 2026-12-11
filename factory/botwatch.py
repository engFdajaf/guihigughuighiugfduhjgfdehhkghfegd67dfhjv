# -*- coding: utf-8 -*-
"""مراقب البوتات «الحية بس المتجمدة».

runner._watchdog بيعيد تشغيل البوت لو **العملية وقفت**. لكن بوت عمليته شغالة وهو متجمد (كل الـworkers محجوزة / الـevent loop واقف /
اتصال ميت) كان بيفضل كده لحد ما حد يعيده يدويا — العَرَض: بعد يومين بعض الاوامر ما بترودش وبعضها بيرد.

كل بوت بيكتب ملف `heartbeat` في فولدره كل 10 ثواني **وهو سليم** (bot/parts/118_hang_guard.py). لو الملف بقاله اكتر من STALE ثانية
والعملية عدّى عليها GRACE ثانية، المصنع بيعيد تشغيل البوت ده بس (ومرة واحدة كل MIN_GAP ثانية للبوت الواحد عشان ما يدورش).
بوت من غير heartbeat (نسخة قديمة / لسه بيبدأ) مش بيتلمس. JK_BOTWATCH=0 يقفل المراقب.
runner.py مقفول بختم الحقوق فالمراقب بيتركّب من بره زي janitor.
"""
import os
import threading
import time

from . import runner

EVERY = 30
STALE = 150           # عمر heartbeat المسموح (البوت بيكتبه كل 10ث)
GRACE = 240           # اقل عمر لعملية البوت قبل ما نحكم عليها
MIN_GAP = 600         # اقل فاصل بين اعادتين تشغيل لنفس البوت من المراقب
ENABLED = os.environ.get("JK_BOTWATCH", "1") != "0"

_last = {}
_seen = {}            # bot_id -> (pid, اول مرة شوفناه): بديل لو psutil مش متاح
_thread = None


def hb_path(bot_id):
    return os.path.join(runner.inst_dir(bot_id), "heartbeat")


def _proc_started(bot_id, proc, now):
    try:
        import psutil
        return psutil.Process(proc.pid).create_time()
    except Exception:
        pid, t = _seen.get(bot_id, (None, None))
        if pid != proc.pid:
            _seen[bot_id] = (proc.pid, now)
            return now
        return t


def stale_bots(now=None):
    """[(bot_id, heartbeat_age)] للبوتات الشغالة اللي heartbeat بتاعها قديم"""
    now = now or time.time()
    out = []
    with runner._lock:
        procs = list(runner._procs.items())
    for bid, p in procs:
        try:
            if p.poll() is not None:
                continue
            path = hb_path(bid)
            if not os.path.exists(path):
                continue
            if now - _proc_started(bid, p, now) < GRACE:
                continue
            age = now - os.path.getmtime(path)
            if age > STALE:
                out.append((bid, age))
        except Exception:
            continue
    return out


def check_once(now=None, restart=None):
    now = now or time.time()
    restart = restart or runner.restart
    done = []
    for bid, age in stale_bots(now):
        if now - _last.get(bid, 0) < MIN_GAP:
            continue
        _last[bid] = now
        print(f"[botwatch] البوت {bid} متجمّد (heartbeat قديم {age:.0f}s) — اعادة تشغيل", flush=True)
        try:
            os.remove(hb_path(bid))
        except OSError:
            pass
        try:
            restart(bid)
            done.append(bid)
        except Exception as exc:
            print(f"[botwatch] restart {bid}: {type(exc).__name__}: {exc}", flush=True)
    return done


def _loop():
    time.sleep(GRACE)
    while True:
        try:
            check_once()
        except Exception as exc:
            print(f"[botwatch] {type(exc).__name__}: {exc}", flush=True)
        time.sleep(EVERY)


def start_background():
    global _thread
    if not ENABLED or (_thread and _thread.is_alive()):
        return
    _thread = threading.Thread(target=_loop, daemon=True, name="botwatch")
    _thread.start()
