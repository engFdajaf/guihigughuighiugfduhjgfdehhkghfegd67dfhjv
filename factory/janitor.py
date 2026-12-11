# -*- coding: utf-8 -*-
"""حارس التنظيف التلقائي: كل 10 ثواني بيمسح اي حاجة ملهاش لازمة وممكن تتعّب السيرفر او تعطّله.

بيمسح:
  * مجلدات نسخ البوتات المحذوفة/المحظورة/اليتيمة (مالهاش بوت في سجل المصنع) + اي عملية run_bot.py لسه ماسكاها.
  * ملفات الجلسة {id}r3d.session* لبوتات محذوفة/مش موجودة.
  * لوج البوتات (bot.log) لو كبر فوق 5MB: بيفضل اخر 256KB بس.
  * الملفات المؤقتة جوه نسخ البوتات (jk_tmp / تحميلات ناقصة .part / .tmp / core / صوت مؤقت zaid*) لما تقدم.
    السن العادي 6 ساعات، ولو مساحة القرص اقل من 12% بيبقى 10 دقايق بس.
  * صفوف البوتات اللي علامتها deleted (مسح كامل من Postgres مرة واحدة).
مبيلمسش: بوتات شغالة/فعالة، اي حاجة اتعدّلت من اقل من دقيقتين (تنصيب جاري)، ولا بيانات المستخدمين.
runner.py وapp.py مقفولين بختم الحقوق فمفيش تعديل فيهم؛ الحارس بيتركّب من بره.
"""
import glob
import os
import re
import shutil
import threading
import time

from . import config, db

INTERVAL = 10                 # ثواني بين كل دورة
PROC_EVERY = 3                # فحص العمليات كل 3 دورات (30 ثانية) لأنه الأتقل
GRACE = 120                   # اقل عمر (ثواني) لمجلد/ملف قبل ما يتمسح: يحمي التنصيب الجاري
BOOT_SAFE = 600               # اول 10 دقايق من التشغيل: سجل فاضي = ممكن لسه بيتسترجع، فمفيش مسح لليتيم
LOG_MAX = 5 * 1024 * 1024
LOG_KEEP = 256 * 1024
TMP_AGE = 6 * 3600
TMP_AGE_LOW_DISK = 600
LOW_DISK_PCT = 12.0

_SESSION_RE = re.compile(r"^(\d+)r3d\.session")
_TMP_GLOBS = ("zaid*.wav", "zaid*.ogg", "jk_photo_*", "jk_botpic_*", "*.part", "*.ytdl", "*.tmp", "core", "core.*")
_started = time.time()
_thread = None
_tick = 0


def _mtime(path):
    try:
        return os.path.getmtime(path)
    except OSError:
        return 0.0


def _newest(path):
    """احدث تعديل في المجلد نفسه (مش بنمشي في كل ملفاته عشان نفضل خفاف)."""
    m = _mtime(path)
    try:
        for name in os.listdir(path)[:50]:
            m = max(m, _mtime(os.path.join(path, name)))
    except OSError:
        pass
    return m


def registry():
    return {int(r["bot_id"]): r for r in db.q("SELECT bot_id, status, banned FROM bots")}


def is_doomed(row):
    return row is None or bool(row.get("banned")) or row.get("status") in ("deleted", "banned")


def disk_free_pct(path=None):
    try:
        u = shutil.disk_usage(path or config.DATA_DIR)
        return u.free * 100.0 / max(u.total, 1)
    except Exception:
        return 100.0


def tmp_age():
    return TMP_AGE_LOW_DISK if disk_free_pct() < LOW_DISK_PCT else TMP_AGE


def _busy(bid):
    try:
        from . import install_guard
        return bid in install_guard._busy_bots
    except Exception:
        return False


def _kill_bot_procs(bid):
    try:
        from . import lifecycle
        return lifecycle.kill_stale(bid)
    except Exception:
        return 0


def sweep_instances(now=None, reg=None, uptime=None):
    """بيرجّع (مجلدات اتمسحت، صفوف deleted اتمسحت)."""
    now = now or time.time()
    reg = registry() if reg is None else reg
    uptime = (time.time() - _started) if uptime is None else uptime
    base = config.INSTANCES_DIR
    dirs = rows = 0
    if not os.path.isdir(base):
        return 0, 0
    for name in os.listdir(base):
        path = os.path.join(base, name)
        if not (name.isdigit() and os.path.isdir(path)):
            continue
        bid = int(name)
        row = reg.get(bid)
        if not is_doomed(row):
            continue
        if row is None and not reg and uptime < BOOT_SAFE:
            continue                                   # سجل فاضي في اول التشغيل = لسه بيتسترجع
        if _busy(bid) or now - _newest(path) < GRACE:
            continue
        try:
            from . import runner
            if runner.is_running(bid):
                runner.stop(bid)
        except Exception:
            pass
        _kill_bot_procs(bid)
        try:
            from . import cleanup
            if row is not None and row.get("status") == "deleted":
                cleanup.wipe_bot(bid, path)            # Postgres + جلسات
                db.x("DELETE FROM bots WHERE bot_id=?", (bid,))
                rows += 1
            else:
                cleanup.wipe_sessions(bid, path)
        except Exception as exc:
            print(f"[janitor] wipe {bid}: {type(exc).__name__}: {exc}", flush=True)
        shutil.rmtree(path, ignore_errors=True)
        if not os.path.exists(path):
            dirs += 1
    return dirs, rows


def sweep_sessions(now=None, reg=None):
    """جلسات {id}r3d.session* لبوتات مش فعالة (في مجلد المشروع ومجلدات النسخ)."""
    now = now or time.time()
    reg = registry() if reg is None else reg
    removed = 0
    folders = [config.ROOT, config.DATA_DIR]
    for folder in folders:
        for path in glob.glob(os.path.join(glob.escape(folder), "*r3d.session*")):
            m = _SESSION_RE.match(os.path.basename(path))
            if not m:
                continue
            bid = int(m.group(1))
            if not is_doomed(reg.get(bid)) or _busy(bid) or now - _mtime(path) < GRACE:
                continue
            try:
                os.remove(path)
                removed += 1
            except OSError:
                pass
    return removed


def _instance_dirs():
    base = config.INSTANCES_DIR
    try:
        for name in os.listdir(base):
            p = os.path.join(base, name)
            if name.isdigit() and os.path.isdir(p):
                yield p
    except OSError:
        return


def sweep_logs():
    """بيقص bot.log الكبير ويسيب اخره (الملف مفتوح append فالكتابة بتكمّل عادي)."""
    n = 0
    for d in _instance_dirs():
        path = os.path.join(d, "bot.log")
        try:
            if os.path.getsize(path) <= LOG_MAX:
                continue
            with open(path, "rb") as f:
                f.seek(-LOG_KEEP, os.SEEK_END)
                tail = f.read()
            with open(path, "r+b") as f:
                f.truncate(0)
                f.write(tail)
            n += 1
        except OSError:
            pass
    return n


def _rm(path):
    try:
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path, ignore_errors=True)
        else:
            os.remove(path)
        return True
    except OSError:
        return False


def sweep_tmp(now=None, age=None):
    now = now or time.time()
    age = tmp_age() if age is None else age
    n = 0
    for d in _instance_dirs():
        tmp = os.path.join(d, "jk_tmp")
        if os.path.isdir(tmp):
            for root, subdirs, files in os.walk(tmp, topdown=False):
                for fn in files:
                    p = os.path.join(root, fn)
                    if now - _mtime(p) > age and _rm(p):
                        n += 1
                for sd in subdirs:
                    p = os.path.join(root, sd)
                    try:
                        if not os.listdir(p):
                            os.rmdir(p)
                    except OSError:
                        pass
        for pat in _TMP_GLOBS:
            for p in glob.glob(os.path.join(glob.escape(d), pat)):
                if os.path.isfile(p) and now - _mtime(p) > age and _rm(p):
                    n += 1
    return n


def sweep_procs(reg=None):
    """عمليات run_bot.py لبوتات محذوفة/محظورة/مش موجودة = بتتقفل."""
    try:
        import psutil
    except Exception:
        return 0
    reg = registry() if reg is None else reg
    base = os.path.abspath(config.INSTANCES_DIR)
    me = os.getpid()
    killed = 0
    for p in psutil.process_iter(["pid", "cmdline"]):
        try:
            cmd = p.info.get("cmdline") or []
            if p.info["pid"] == me or not any(str(a).endswith("run_bot.py") for a in cmd):
                continue
            for a in cmd[1:]:
                a = os.path.abspath(str(a))
                if os.path.dirname(a) == base and os.path.basename(a).isdigit():
                    bid = int(os.path.basename(a))
                    if is_doomed(reg.get(bid)) and not _busy(bid):
                        p.terminate()
                        try:
                            p.wait(5)
                        except Exception:
                            p.kill()
                        killed += 1
                    break
        except Exception:
            continue
    return killed


def sweep_once(with_procs=True):
    reg = registry()
    out = {}
    steps = [("dirs", lambda: sweep_instances(reg=reg)), ("sessions", lambda: sweep_sessions(reg=reg)),
             ("logs", sweep_logs), ("tmp", sweep_tmp)]
    if with_procs:
        steps.append(("procs", lambda: sweep_procs(reg=reg)))
    for key, fn in steps:
        try:
            out[key] = fn()
        except Exception as exc:                      # خطوة بتفشل ما توقفش الباقي
            print(f"[janitor] {key}: {type(exc).__name__}: {exc}", flush=True)
    return out


def _loop():
    global _tick
    time.sleep(15)
    while True:
        try:
            _tick += 1
            res = sweep_once(with_procs=(_tick % PROC_EVERY == 0))
            d = res.get("dirs") or (0, 0)
            if any([d[0], d[1], res.get("sessions"), res.get("logs"), res.get("tmp"), res.get("procs")]):
                print(f"[janitor] مجلدات={d[0]} بوتات_محذوفة={d[1]} جلسات={res.get('sessions', 0)} "
                      f"لوج={res.get('logs', 0)} مؤقت={res.get('tmp', 0)} عمليات={res.get('procs', 0)}", flush=True)
        except Exception as exc:
            print(f"[janitor] {type(exc).__name__}: {exc}", flush=True)
        time.sleep(INTERVAL)


def start_background():
    global _thread
    if _thread and _thread.is_alive():
        return
    _thread = threading.Thread(target=_loop, daemon=True, name="janitor")
    _thread.start()
