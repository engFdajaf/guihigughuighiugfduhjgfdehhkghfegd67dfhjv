# -*- coding: utf-8 -*-
"""حماية بدء المصنع من «sqlite3.OperationalError: database is locked» في ملف جلسة تيليجرام.

السبب المعتاد: نسخة تانية من المصنع (او تشغيل قديم لسه بيقفل) ماسكة ملف factory_session.session، فبايروجرام بيقع وقت
app.start(). الحارس بيشتغل قبل البدء:
  1) لو الملف مقفول بيستنى لحد WAIT ثانية (النسخة القديمة غالبا بتقفل لوحدها).
  2) لو فضل مقفول: المصنع بيشتغل بجلسة في الذاكرة (in_memory) بدل الملف؛ بوت بيدخل بالتوكن فمفيش حاجة بتضيع، بس لازم
     تتأكد انه مفيش نسخة تانية شغالة بنفس التوكن (دي اللي بتسبب تكرار الردود).
"""
import os
import sqlite3
import time

WAIT = 60


def session_path(config):
    return os.path.join(config.DATA_DIR, "factory_session.session")


def is_locked(path):
    """True لو الملف مقفول بنسخة تانية. ملف مش موجود/مش اتفتح لسبب تاني = False."""
    if not os.path.exists(path):
        return False
    conn = None
    try:
        conn = sqlite3.connect(path, timeout=1)
        conn.execute("BEGIN IMMEDIATE")
        conn.rollback()
        return False
    except sqlite3.OperationalError as exc:
        return "locked" in str(exc).lower()
    except Exception:
        return False
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass


def wait_free(path, wait=WAIT, sleep=time.sleep, now=time.monotonic, log=print):
    """بيرجع True لو الملف فاضي للاستخدام، False لو فضل مقفول بعد المهلة."""
    end = now() + wait
    told = False
    while is_locked(path):
        if now() >= end:
            return False
        if not told:
            log("[session] ملف جلسة المصنع مقفول (نسخة تانية شغالة؟) ... بستنى لحد %d ثانية" % wait)
            told = True
        sleep(2)
    return True


def protect(app, config, log=print):
    path = session_path(config)
    if wait_free(path, log=log):
        return "file"
    log("[session] الملف لسه مقفول: المصنع هيشتغل بجلسة في الذاكرة. اتأكد انك مش مشغّل المصنع مرتين.")
    try:
        from pyrogram.storage import MemoryStorage
        app.in_memory = True
        app.storage = MemoryStorage(app.name)
        return "memory"
    except Exception as exc:
        log(f"[session] تعذر التحويل لجلسة الذاكرة: {type(exc).__name__}: {exc}")
        return "failed"
