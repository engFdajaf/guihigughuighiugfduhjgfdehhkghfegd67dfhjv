# -*- coding: utf-8 -*-
"""فحص صلاحية توكن كل بوت في المصنع.

  * التوكن اتلغى او البوت اتحذف من BotFather (تيليجرام بيرد 401/404 على getMe) = البوت بيتوقف، حالته 'invalid'،
    ومش بيظهر في قايمة البوتات، ومش بيتشغل تاني.
  * بياناته (الجلسات + تخزين Postgres + مجلد النسخة) بتفضل زي ما هي، فلو صاحبه بعت توكن جديد للمصنع
    (token_refresh) البوت بيرجع بنفس بياناته وبيظهر في القايمة تاني.
  * اي خطأ شبكة او رد مش واضح = 'unknown': مفيش ايقاف ولا اخفاء (عشان انقطاع نت مايوقفش بوتات سليمة).
  * الفحص: عند كل تشغيل (lifecycle.start) + كل INTERVAL ثانية لكل البوتات.
"""
import threading
import time

import requests

from . import db, runner

import os
from concurrent.futures import ThreadPoolExecutor

INTERVAL = max(3, int(os.environ.get("JK_TOKEN_SWEEP_SEC", "15") or 15))   # شبكة امان بس؛ الكشف الاساسي لحظي عند وقوف البوت
WIPE_DEAD = os.environ.get("JK_WIPE_DEAD_BOTS", "1") != "0"                # 0 = ما تمسحش بيانات البوت الميت (يفضل invalid)
INVALID_MSG = "التوكن غير صالح (اتلغى او البوت اتحذف من BotFather) — ابعت توكن جديد للمصنع."
HIDDEN = "('deleted','invalid')"


def token_state(tok):
    """'ok' | 'bad' | 'unknown'"""
    tok = (tok or "").strip()
    if not tok or ":" not in tok:
        return "unknown"
    try:
        resp = requests.get(f"https://api.telegram.org/bot{tok}/getMe", timeout=10)
        try:
            j = resp.json()
        except Exception:
            return "unknown"
        if j.get("ok"):
            return "ok"
        if j.get("error_code") in (401, 404):
            return "bad"
    except Exception:
        pass
    return "unknown"


def confirmed_bad(tok, wait=3):
    """401 مرتين ورا بعض (بينهم wait ثواني) = توكن ميت فعلا."""
    if token_state(tok) != "bad":
        return False
    time.sleep(wait)
    return token_state(tok) == "bad"


def mark_invalid(b, notify=True):
    bid = b["bot_id"]
    runner.stop(bid, "invalid")
    try:
        with runner._lock:
            runner._crashes.pop(bid, None)
    except Exception:
        pass
    print(f"[tokenwatch] توكن @{b.get('username')} ({bid}) غير صالح: اتوقف واتشال من القايمة", flush=True)
    if not notify:
        return
    fn = getattr(runner, "notify", None)
    if not callable(fn):
        return
    text = (f"توكن بوتك @{b.get('username')} اتلغى او البوت اتحذف من BotFather، فاتوقف واتشال من القايمة.\n"
            "لو عايزه يرجع: ابعت التوكن الجديد هنا في المصنع وهيرجع بنفس بياناته.")
    try:
        fn(b["owner_id"], text)      # صاحب البوت بس؛ الادارة ما بتستلمش تنبيه «توكنه غير صالح»
    except Exception as exc:
        print(f"[tokenwatch] notify: {type(exc).__name__}: {exc}", flush=True)


def retire(b):
    """بوت توكنه ميت (اتحذف من BotFather او اتحظر): يتوقف ويتشال من القايمة وتتمسح بياناته من السيرفر فورا.
    JK_WIPE_DEAD_BOTS=0 يرجّعه للسلوك القديم (يفضل invalid وبياناته محفوظة)."""
    if not WIPE_DEAD:
        return mark_invalid(b)
    bid = b["bot_id"]
    try:
        runner.delete(bid)
    except Exception as exc:
        print(f"[tokenwatch] wipe {bid}: {type(exc).__name__}: {exc}", flush=True)
        return mark_invalid(b)
    print(f"[tokenwatch] توكن @{b.get('username')} ({bid}) ميت: اتوقف واتمسحت بياناته", flush=True)
    fn = getattr(runner, "notify", None)
    if callable(fn):
        try:
            fn(b["owner_id"], f"بوتك @{b.get('username')} اتحذف من BotFather او اتحظر من تيليجرام، فاتوقف واتمسحت بياناته من السيرفر.")
            for a in db.admin_ids():
                if a != b["owner_id"]:
                    fn(a, f"البوت @{b.get('username')} ({bid}) توكنه ميت — اتوقف واتمسحت بياناته.")
        except Exception as exc:
            print(f"[tokenwatch] notify: {type(exc).__name__}: {exc}", flush=True)


def on_exit(bot_id):
    """بيتنادى لحظة وقوف عملية بوت: لو توكنه ميت (401/404 مرتين ورا بعض) بيتشال فورا. بيرجع True لو اتشال."""
    b = db.bot(bot_id)
    if not b or b.get("status") != "active" or not b.get("token"):
        return False
    if confirmed_bad(b["token"], wait=0.5):
        retire(b)
        return True
    return False


def _check(b):
    try:
        if confirmed_bad(b.get("token"), wait=0.5):
            retire(b)
    except Exception as exc:
        print(f"[tokenwatch] {b.get('bot_id')}: {type(exc).__name__}: {exc}", flush=True)


def sweep():
    rows = db.q("SELECT * FROM bots WHERE banned=0 AND status NOT IN ('deleted','banned','invalid')")
    with ThreadPoolExecutor(max_workers=8, thread_name_prefix="tokenwatch") as pool:
        list(pool.map(_check, rows))


def _loop():
    time.sleep(5)
    while True:
        try:
            sweep()
        except Exception as exc:
            print(f"[tokenwatch] {type(exc).__name__}: {exc}", flush=True)
        time.sleep(INTERVAL)


_started = False


def start_background():
    global _started
    if _started:
        return
    _started = True
    threading.Thread(target=_loop, daemon=True, name="tokenwatch").start()
