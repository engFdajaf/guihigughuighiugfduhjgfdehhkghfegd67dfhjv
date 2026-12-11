# -*- coding: utf-8 -*-
"""تشغيل/إيقاف نسخ البوتات كعمليات (subprocess) + مراقب انهيار + مراقب انتهاء الاشتراك"""
import os, sys, json, time, subprocess, threading, shutil
from . import config, db, progphoto
from .plans import groups_of

_procs = {}          # bot_id -> Popen
_crashes = {}        # bot_id -> [timestamps]
_lock = threading.RLock()
notify = lambda uid, text: None      # بيتضبط من run_factory
_wake = threading.Event()            # بيصحّي المراقب فورا لما اي عملية بوت تقف (بدل ما يستنى دورته)


def _await_exit(bot_id, proc):
    """خيط لكل بوت: اول ما العملية تقف من غير ما المصنع يوقفها، نفحص التوكن لحظيا وبعدها نصحّي المراقب."""
    try:
        proc.wait()
        with _lock:
            unexpected = _procs.get(bot_id) is proc
        if not unexpected:
            return
        try:
            from . import tokenwatch
            if tokenwatch.on_exit(bot_id):
                return                       # التوكن ميت: اتشال خلاص، مفيش اعادة تشغيل
        except Exception as exc:
            print(f"exit-check {bot_id}: {type(exc).__name__}: {exc}", flush=True)
    finally:
        _wake.set()


def inst_dir(bot_id):
    return os.path.join(config.INSTANCES_DIR, str(bot_id))


def grandfathered_free_bot(bot):
    """Legacy free bot created before the latest free->paid factory transition."""
    try:
        if db.mode() != "paid" or not bot or bot.get("force_paid"):
            return False
        # A user who ever had a subscription is governed by the subscription lifecycle,
        # including expiration; do not turn an expired paid bot into a free bot.
        if db.one("SELECT 1 FROM subs WHERE user_id=?", (bot["owner_id"],)):
            return False
        cutoff = float(db.get("paid_since", "0") or 0)
        created = float(bot.get("created") or 0)
        return cutoff > 0 and created > 0 and created <= cutoff
    except Exception:
        return False


def build_cfg(b):
    p = db.effective_plan(b["owner_id"])
    if not p and grandfathered_free_bot(b):
        p = db.plan("free")
    if b.get("force_paid") and (not p or p["id"] != "paid"):
        p = db.plan("paid")
    s = db.active_sub(b["owner_id"])
    groups = groups_of(p, b.get("groups_override")) if p else []
    # اشتراك المصنع الإجباري يُفرض على البوتات المجانية فقط؛ المدفوع يحتفظ بإعدادات مالكه.
    ch = (db.get("force_sub_channel") or "").strip()
    is_paid_bot = bool(b.get("force_paid")) or bool(p and p["id"] == "paid")
    fs_on = bool(db.get("force_sub_enabled") == "1" and ch and not is_paid_bot)
    try:
        avatar_paths = json.loads(db.get("factory_avatar_paths", "[]") or "[]")
        if not isinstance(avatar_paths, list):
            avatar_paths = []
    except Exception:
        avatar_paths = []
    try:
        from bot import rights_guard
        default_channel = rights_guard.SOURCE_CHANNEL_URL
        default_group = rights_guard.SOURCE_GROUP_URL
    except Exception:
        default_channel = default_group = ""
    return {
        "force_sub": {"enabled": fs_on, "channel": ch if fs_on else ""},
        "bot_id": b["bot_id"], "token": b["token"], "owner_id": b["owner_id"],
        "assist_session": b.get("assist_session") or "",
        "factory_developer_ids": [int(uid) for uid in db.devs()],
        "api_id": config.API_ID, "api_hash": config.API_HASH, "dsn": config.DATABASE_URL,
        "plan": p["id"] if p else None, "panel_groups": groups,
        "expires_at": s["expires_at"] if s else None,
        "source_channel_url": db.get("source_channel_url", default_channel),
        "source_group_url": db.get("source_group_url", default_group),
        "source_video_path": db.get("source_video_path", ""),
        "factory_db_path": config.DB_PATH,
        "factory_fun_media_dir": os.path.join(config.FACTORY_ASSETS_DIR, "fun_media"),
        "factory_avatar_paths": avatar_paths,
        "programmer_photo_path": progphoto.PATH,
    }


def write_cfg(b):
    d = inst_dir(b["bot_id"])
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "instance.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(build_cfg(b), f, ensure_ascii=False, indent=1)
    try:
        os.chmod(path, 0o600)
    except Exception:
        pass


def sync_force_sub():
    """يحدّث اعدادات الاشتراك الاجباري للبوتات الشغالة (ريستارت للي اتغيرت حالته بس)"""
    for b in db.q("SELECT * FROM bots WHERE status='active' AND banned=0"):
        if not is_running(b["bot_id"]):
            continue
        try:
            with open(os.path.join(inst_dir(b["bot_id"]), "instance.json"), encoding="utf-8") as f:
                old = json.load(f).get("force_sub")
        except Exception:
            old = None
        if old != build_cfg(b)["force_sub"]:
            restart(b["bot_id"])


def is_running(bot_id):
    with _lock:
        p = _procs.get(bot_id)
        return bool(p and p.poll() is None)


def running_count():
    with _lock:
        return sum(1 for p in _procs.values() if p.poll() is None)


def start(bot_id):
    """بيرجع (True, '') أو (False, سبب)"""
    from . import botlink
    b = db.bot(bot_id)
    if not b:
        return False, "البوت مش موجود"
    why = botlink.missing()
    if why:
        if b["status"] == "active":
            db.x("UPDATE bots SET status='crashed' WHERE bot_id=?", (bot_id,))
        return False, why
    if not botlink.verify_rights():
        return False, "ختم حقوق السورس مكسور — المصنع رفض التشغيل"
    if b.get("banned"):
        return False, "البوت محظور من الادارة"
    if not b.get("force_paid") and not db.effective_plan(b["owner_id"]) and not grandfathered_free_bot(b):
        return False, f"لا يوجد اشتراك فعال (انتهى او لم يُفعّل) — كلم @{config.SUPPORT_USERNAME}"
    with _lock:
        if is_running(bot_id):
            return True, ""
        if running_count() >= config.MAX_RUNNING_BOTS:
            return False, "السيرفر وصل للحد الأقصى من البوتات الشغالة"
        write_cfg(b)
        d = inst_dir(bot_id)
        log = open(os.path.join(d, "bot.log"), "ab")
        try:
            proc = subprocess.Popen(
                [sys.executable, os.path.join(config.ROOT, "run_bot.py"), d],
                stdout=log, stderr=subprocess.STDOUT, cwd=d,
                env={**os.environ, "PYTHONUNBUFFERED": "1", "FACTORY_TOKEN": "", "PYTHONIOENCODING": "utf-8"},
            )
        except Exception as e:
            return False, f"فشل التشغيل: {e}"
        _procs[bot_id] = proc
        threading.Thread(target=_await_exit, args=(bot_id, proc), daemon=True, name=f"exit-{bot_id}").start()
    db.x("UPDATE bots SET status='active' WHERE bot_id=?", (bot_id,))
    return True, ""


def stop(bot_id, status=None):
    with _lock:
        p = _procs.pop(bot_id, None)
    if p and p.poll() is None:
        p.terminate()
        try:
            p.wait(10)
        except Exception:
            p.kill()
    if status:
        db.x("UPDATE bots SET status=? WHERE bot_id=?", (status, bot_id))


def restart(bot_id):
    stop(bot_id)
    time.sleep(1)
    return start(bot_id)


_refresh_lock = threading.Lock()
_refresh_dirty = False


def refresh_active():
    """Restart active child bots so they pick up shared source links and media.
    Only one refresh runs at a time; requests that arrive meanwhile are merged into one extra pass."""
    global _refresh_dirty
    if not _refresh_lock.acquire(blocking=False):
        _refresh_dirty = True
        return 0, 0
    restarted = 0
    failed = 0
    try:
        while True:
            _refresh_dirty = False
            for b in db.q("SELECT * FROM bots WHERE status='active' AND banned=0"):
                if not is_running(b["bot_id"]):
                    continue
                ok, _ = restart(b["bot_id"])
                restarted += 1 if ok else 0
                failed += 0 if ok else 1
            if not _refresh_dirty:
                break
    finally:
        _refresh_lock.release()
    return restarted, failed


def delete(bot_id):
    """حذف بوت: يوقفه ويمسح كل بياناته (مجلد النسخة + الجلسات + تخزين Postgres + جلسة المساعد)،
    فلو اتنصّب تاني بنفس التوكن يبدأ من الصفر."""
    from . import cleanup
    stop(bot_id, "deleted")
    d = inst_dir(bot_id)
    with _lock:
        _crashes.pop(bot_id, None)
    result = cleanup.wipe_bot(bot_id, d)
    shutil.rmtree(d, ignore_errors=True)
    try:
        db.x("UPDATE bots SET assist_session='' WHERE bot_id=?", (bot_id,))
    except Exception:
        pass
    return result


def tail_log(bot_id, n=25):
    try:
        with open(os.path.join(inst_dir(bot_id), "bot.log"), "rb") as f:
            data = f.read()[-6000:].decode("utf-8", "ignore")
        return "\n".join(data.splitlines()[-n:])
    except Exception:
        return ""


def enforce_user(uid):
    """يطبّق حالة الاشتراك على بوتات مستخدم: يوقف لو خلص، ويشغّل لو فعّال"""
    bots = [b for b in db.user_bots(uid) if not b.get("banned")]
    forced = [b for b in bots if b.get("force_paid")]
    p = db.effective_plan(uid)
    started = 0
    if not p:
        for b in db.user_bots(uid):
            if b.get("force_paid"):
                continue
            if grandfathered_free_bot(b):
                if b["status"] in ("active", "expired", "crashed") and not is_running(b["bot_id"]):
                    ok, _ = start(b["bot_id"])
                    started += 1 if ok else 0
                continue
            if b["status"] in ("active", "crashed") or is_running(b["bot_id"]):
                stop(b["bot_id"], "expired")
        for b in forced:
            if not is_running(b["bot_id"]):
                write_cfg(b)
                start(b["bot_id"])
        return started
    cap = db.get("install_limit")
    max_bots = p["max_bots"] if not cap or not cap.isdigit() or int(cap) <= 0 else min(p["max_bots"], int(cap))
    allowed = bots[: max(1, max_bots)] + forced
    for b in bots:
        if b in allowed and b["status"] in ("active", "expired", "crashed"):
            if not is_running(b["bot_id"]):
                write_cfg(b)
                ok, _ = start(b["bot_id"])
                started += 1 if ok else 0
            else:
                restart(b["bot_id"])        # لتحديث الباقة/الأزرار
        elif b not in allowed and b["status"] == "active":
            stop(b["bot_id"], "expired")
    return started


def enforce_all():
    for r in db.q("SELECT DISTINCT owner_id FROM bots WHERE status!='deleted'"):
        enforce_user(r["owner_id"])


def boot_all():
    for b in db.q("SELECT * FROM bots WHERE status='active'"):
        if b.get("banned"):
            pass
        elif b.get("force_paid") or db.effective_plan(b["owner_id"]):
            start(b["bot_id"])
        else:
            db.x("UPDATE bots SET status='expired' WHERE bot_id=?", (b["bot_id"],))
        time.sleep(0.4)      # فاصل صغير بين البوتات (كان 1.5 ثانية): كل البوتات تقوم أسرع بعد ريستارت المصنع


def _watchdog():
    while True:
        _wake.wait(20)                       # اقصى انتظار 20ث كشبكة امان؛ وقوف اي بوت بيصحّيه في نفس اللحظة
        _wake.clear()
        try:
            for b in db.q("SELECT * FROM bots WHERE status='active'"):
                bid = b["bot_id"]
                if is_running(bid):
                    continue
                with _lock:
                    p = _procs.get(bid)
                    if p is not None and p.poll() == 78:
                        _procs.pop(bid, None)
                        db.x("UPDATE bots SET status='crashed' WHERE bot_id=?", (bid,))
                        continue
                    ts = [t for t in _crashes.get(bid, []) if time.time() - t < 600]
                    ts.append(time.time())
                    _crashes[bid] = ts
                if len(ts) > 5:
                    db.x("UPDATE bots SET status='crashed' WHERE bot_id=?", (bid,))
                    tail = tail_log(bid, 40)
                    print(f"[crash] @{b['username']} ({bid}) آخر السجل:\n{tail}", flush=True)   # السجل الكامل في كونسول السيرفر بس
                    from . import startcheck
                    reason, fix = startcheck.friendly_error(tail)
                    detail = f"السبب: {reason}" + (f"\nالحل: {fix}" if fix else "")
                    notify(b["owner_id"], f"بوتك @{b['username']} وقف.\n{detail}")
                    for a in db.admin_ids():
                        if a != b["owner_id"]:
                            notify(a, f"بوت @{b['username']} ({bid}) وقف.\n{detail}")
                    continue
                start(bid)
        except Exception as e:
            print("watchdog:", e, flush=True)


def _expiry():
    """مراقب الاشتراكات المدفوعة بالأيام:
    - قبل الانتهاء بـ 24 ساعة (يعني بعد اليوم 29 من اشتراك 30 يوم): تنبيه لصاحب البوت في الخاص
      انه يكلم مبرمج السورس للتجديد + تنبيه للادارة.
    - عند الانتهاء: ايقاف بوتات المستخدم تلقائي، وبيرجعوا يشتغلوا لوحدهم أول ما الاشتراك يتجدد.
    علامات التنبيه متخزنة في قاعدة البيانات عشان محدش يتبعتله مرتين حتى لو المصنع اتعمله ريستارت."""
    support = "@" + config.SUPPORT_USERNAME
    while True:
        time.sleep(60)
        try:
            now = time.time()
            for s in db.q("SELECT * FROM subs"):
                uid, exp = s["user_id"], s["expires_at"] or 0
                if not exp:
                    continue
                tag = str(int(exp))
                left = exp - now
                if 0 < left <= 86400 and db.get(f"warn1d:{uid}") != tag:
                    db.put(f"warn1d:{uid}", tag)
                    notify(uid, f"تنبيه: اشتراكك المدفوع هيخلص خلال أقل من 24 ساعة (ينتهي {time.strftime('%Y-%m-%d %H:%M', time.localtime(exp))}).\n"
                                f"كلم مطور السورس {support} في الخاص عشان يجدد لك الاشتراك وبوتك ما يقفش.")
                    for a in db.admin_ids():
                        notify(a, f"اشتراك المستخدم {uid} هيخلص خلال أقل من 24 ساعة. جدد له من ( اشتراك مدفوع لمستخدم ) لو دفع.")
                elif left <= 0 and db.get(f"expd:{uid}") != tag:
                    db.put(f"expd:{uid}", tag)
                    enforce_user(uid)      # مفيش باقة فعالة دلوقتي: بيوقف بوتاته (ماعدا اللي دفعهم قسري من الادارة)
                    notify(uid, f"انتهى اشتراكك المدفوع وتم إيقاف بوتك.\nكلم مطور السورس {support} للتجديد وهيرجع يشتغل تلقائي.")
                    for a in db.admin_ids():
                        notify(a, f"انتهى اشتراك المستخدم {uid} وتم ايقاف بوتاته تلقائي.")
            # شبكة امان: اي مستخدم لسه بوته شغال من غير باقة فعالة
            for r in db.q("SELECT DISTINCT owner_id FROM bots WHERE status='active'"):
                uid = r["owner_id"]
                if db.effective_plan(uid):
                    continue
                if [b for b in db.user_bots(uid) if not b.get("force_paid") and not b.get("banned")]:
                    enforce_user(uid)
        except Exception as e:
            print("expiry:", e, flush=True)


def start_background():
    threading.Thread(target=_watchdog, daemon=True).start()
    threading.Thread(target=_expiry, daemon=True).start()
    threading.Thread(target=boot_all, daemon=True).start()
