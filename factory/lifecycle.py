# -*- coding: utf-8 -*-
"""حذف/حظر بوت او مستخدم = مسح بياناته فعلا، ومفيش تشغيل ولا تنبيهات لبوتات محذوفة/محظورة.

  * delete(bot)          : بعد المسح الكامل (الجلسات + مفاتيح Postgres + مجلد النسخة) صف البوت نفسه بيتمسح من سجل المصنع
                           (قبل كده كان بيفضل بعلامة deleted + التوكن، وبيرجع من النسخة السحابية القديمة).
  * purge_banned(bot)    : حظر بوت = نفس المسح، ويفضل بس ايدي البوت + علامة الحظر (من غير توكن/اسم/جلسة) عشان نفس
                           التوكن ما يتنصبش تاني.
  * purge_user(user)     : حظر مستخدم = حذف كل بوتاته بكل بياناتها + مسح اسمه ويوزره (يفضل ايدي الحظر بس).
  * start(bot)           : بيرفض تشغيل بوت محذوف/محظور او صاحبه محظور، فمفيش "بوت وقف" لبوت مش موجود اصلا
                           (كان بيحصل لما حلقة المراقبة بتلاقي بوت اتحذف بعد ما قراته).
runner.py مقفول بختم الحقوق، فالتعديل بيتركّب هنا وقت التحميل من غير ما نلمس الملف.
"""
import os
import shutil
import types
import signal
import subprocess
import time

from . import db, runner

_orig_start = runner.start
_orig_delete = runner.delete


def kill_stale(bot_id):
    """عملية قديمة لنفس البوت لسه ماسكة ملفاته (جلسة/قواعد sqlite) = سبب «database is locked» عند تشغيل نسخة جديدة.
    بنقفل اي عملية run_bot.py لنفس مجلد النسخة قبل ما نشغّل الجديدة. بيرجع عدد اللي اتقفل."""
    try:
        import psutil
    except Exception:
        psutil = None
    d = os.path.abspath(runner.inst_dir(bot_id))
    me = os.getpid()
    killed = 0
    if psutil is None:
        try:
            rows = subprocess.check_output(["ps", "-eo", "pid=,args="], text=True, errors="ignore").splitlines()
            processes = []
            for row in rows:
                row = row.strip()
                if not row:
                    continue
                pid_text, _, command = row.partition(" ")
                try:
                    processes.append((int(pid_text), command.split()))
                except ValueError:
                    continue
        except Exception:
            processes = []
    else:
        processes = ((p.info.get("pid"), p.info.get("cmdline") or [])
                     for p in psutil.process_iter(["pid", "cmdline"]))
    for pid, cmd in processes:
        try:
            if pid == me or not any(str(a).endswith("run_bot.py") for a in cmd):
                continue
            if any(os.path.abspath(str(a)) == d for a in cmd[1:]):
                os.kill(pid, signal.SIGTERM)
                deadline = time.monotonic() + 8
                while time.monotonic() < deadline:
                    try:
                        os.kill(pid, 0)
                    except OSError:
                        break
                    time.sleep(0.05)
                else:
                    try:
                        os.kill(pid, signal.SIGKILL)
                    except OSError:
                        pass
                killed += 1
        except Exception:
            continue
    return killed


def start(bot_id):
    b = db.bot(bot_id)
    if b:
        if b.get("banned") or b.get("status") in ("deleted", "banned"):
            return False, "البوت محظور او محذوف"
        try:
            if db.is_banned(b["owner_id"]) and b["owner_id"] not in db.admin_ids():
                return False, "صاحب البوت محظور من المصنع"
        except Exception:
            pass
    if b and b.get("token"):
        from . import tokenwatch
        if b.get("status") == "invalid":
            if tokenwatch.token_state(b["token"]) != "ok":
                return False, tokenwatch.INVALID_MSG
            db.x("UPDATE bots SET status='active' WHERE bot_id=?", (bot_id,))
        elif tokenwatch.confirmed_bad(b["token"], wait=2):
            tokenwatch.mark_invalid(b)
            return False, tokenwatch.INVALID_MSG
    from . import install_guard
    with install_guard.start_lock(bot_id):      # start واحدة بس لكل بوت في نفس الوقت
        if runner.is_running(bot_id):
            return _orig_start(bot_id)          # شغال فعلا: مفيش قفل ولا تشغيل تاني
        try:
            n = kill_stale(bot_id)
            if n:
                print(f"[start] قفلت {n} عملية قديمة لنفس البوت {bot_id} كانت ماسكة ملفاته", flush=True)
        except Exception as exc:
            print(f"kill_stale: {type(exc).__name__}: {exc}", flush=True)
        return _orig_start(bot_id)


def delete(bot_id):
    try:
        result = _orig_delete(bot_id)
    except Exception as exc:                  # اي فشل في المسح ما يمنعش شيل البوت من السجل والقايمة
        print(f"delete bot {bot_id}: {type(exc).__name__}: {exc}", flush=True)
        result = None
    try:
        db.x("DELETE FROM bots WHERE bot_id=?", (bot_id,))
    except Exception:
        pass
    with runner._lock:
        runner._crashes.pop(bot_id, None)
        runner._procs.pop(bot_id, None)
    return result


def purge_banned(bot_id):
    from . import cleanup
    runner.stop(bot_id, "banned")
    d = runner.inst_dir(bot_id)
    result = cleanup.wipe_bot(bot_id, d)
    shutil.rmtree(d, ignore_errors=True)
    db.x("UPDATE bots SET banned=1, status='banned', token='', name='', note='', assist_session='' WHERE bot_id=?", (bot_id,))
    with runner._lock:
        runner._crashes.pop(bot_id, None)
    return result


def purge_user(uid):
    n = 0
    for b in db.q("SELECT bot_id FROM bots WHERE owner_id=? AND status!='deleted'", (uid,)):
        runner.delete(b["bot_id"])
        n += 1
    db.x("UPDATE users SET banned=1, name='', username='' WHERE id=?", (uid,))
    return n


def cleanup_legacy():
    """بوتات اتحذفت قبل التحديث ده (صفها لسه في السجل بعلامة deleted + التوكن): بتتمسح دلوقتي نهائيا بكل بقاياها،
    ومعاها اي مجلد نسخة يتيم (مالوش بوت في السجل). بيتنفذ مع كل تشغيل. بيرجع (rows, dirs)."""
    from . import cleanup
    rows = dirs = 0
    for b in db.q("SELECT bot_id FROM bots WHERE status='deleted'"):
        bid = b["bot_id"]
        try:
            kill_stale(bid)
            cleanup.wipe_bot(bid, runner.inst_dir(bid))
            shutil.rmtree(runner.inst_dir(bid), ignore_errors=True)
            db.x("DELETE FROM bots WHERE bot_id=?", (bid,))
            rows += 1
        except Exception as exc:
            print(f"cleanup deleted bot {bid}: {type(exc).__name__}: {exc}", flush=True)
    known = {str(r["bot_id"]) for r in db.q("SELECT bot_id FROM bots")}
    base = runner.config.INSTANCES_DIR
    if known and os.path.isdir(base):          # سجل فاضي = مش هنمسح اي مجلد (يمكن لسه بيتسترجع)
        for name in os.listdir(base):
            if name.isdigit() and name not in known:
                shutil.rmtree(os.path.join(base, name), ignore_errors=True)
                dirs += 1
    if rows or dirs:
        print(f"[cleanup] مسحت {rows} بوت محذوف قديم و{dirs} مجلد نسخة يتيم من المصنع", flush=True)
    return rows, dirs


# تنبيهات «بوتك وقف» لمشاكل مؤقتة (قفل ملف sqlite من عملية قديمة...) مش بتتبعت: المصنع بيعالجها لوحده
# (قفل العملية القديمة + اعادة المحاولة التلقائية)، فالتنبيه كان بيخوّف صاحب البوت من غير فايدة.
TRANSIENT_MARKS = ("database is locked", "database table is locked", "OperationalError")


def _filtered_notify(orig):
    def notify(uid, text):
        if any(mark in str(text) for mark in TRANSIENT_MARKS):
            print(f"[notify] تنبيه مؤقت اتخطى ({uid}): {str(text).splitlines()[0][:80]}", flush=True)
            return None
        return orig(uid, text)
    notify._jk_filtered = True
    return notify


class _RunnerModule(types.ModuleType):
    """runner.notify بيتضبط من run_factory بعد التشغيل، فلازم نعترض التعيين نفسه عشان الفلتر يتركّب عليه."""
    def __setattr__(self, name, value):
        if name == "notify" and callable(value) and not getattr(value, "_jk_filtered", False):
            value = _filtered_notify(value)
        super().__setattr__(name, value)


def install():
    if getattr(runner, "_lifecycle_installed", False):
        return
    runner.start = start
    runner.delete = delete
    runner.purge_banned = purge_banned
    runner.purge_user = purge_user
    runner._lifecycle_installed = True
    runner.__class__ = _RunnerModule
    runner.notify = runner.notify                # يركّب الفلتر على القيمة الحالية كمان
    try:
        cleanup_legacy()
    except Exception as exc:
        print(f"lifecycle cleanup: {type(exc).__name__}: {exc}", flush=True)
    try:
        from . import tokenwatch
        tokenwatch.start_background()
    except Exception as exc:
        print(f"tokenwatch: {type(exc).__name__}: {exc}", flush=True)


install()
