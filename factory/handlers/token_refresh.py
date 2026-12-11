# -*- coding: utf-8 -*-
"""استقبال التوكن في أي وقت + تعافي تلقائي للبوتات الواقفة.

1) صاحب بوت مسجل (او الادمن) يبعت توكن البوت (حتى لو اتجدد من BotFather) في اي وقت من غير ما يضغط اي زر:
   المصنع يحدّث التوكن، يمسح الجلسة القديمة، يصفّر عدّاد الاخطاء ويشغّل البوت.
2) «• صنع بوت •» بنفس التوكن لبوت مسجل قبل كده بقت تحدّثه بدل رسالة «متسجل بالفعل».
3) بوت وقف بسبب اخطاء متكررة (crashed) بيتحاول تشغيله تاني تلقائي كل كام دقيقة بدل ما يفضل واقف.
ملف غير محمي بختم الحقوق (runner.py المحمي ما اتلمسش).
"""
import asyncio
import glob
import os
import re
import threading
import time

from pyrogram import filters

from ..app import app, STATES, clear_state, is_admin
from .. import db, runner, config, startcheck, install_guard

TOKEN_RE = re.compile(r"^\d{6,12}:[A-Za-z0-9_-]{30,}$")
REVIVE_TICK = 60            # المراجعة كل دقيقة، والمحاولة الفعلية بتتباعد (backoff) عشان ما نزعجش الصاحب
REVIVE_FIRST_DELAY = 120
REVIVE_BACKOFF = (300, 600, 1200, 2400, 3600)   # 5د، 10د، 20د، 40د، ساعة (وتفضل ساعة)
_revive_tries = {}          # bot_id -> عدد المحاولات المتتالية
_revive_next = {}           # bot_id -> وقت المحاولة الجاية


def purge_sessions(bot_id):
    """يمسح ملفات جلسة البوت القديمة (التوكن الجديد = تسجيل دخول جديد)"""
    removed = 0
    for folder in {config.ROOT, runner.inst_dir(bot_id)}:
        for path in glob.glob(os.path.join(glob.escape(folder), f"{bot_id}r3d.session*")):
            try:
                os.remove(path)
                removed += 1
            except OSError:
                pass
    return removed


def reset_crash_state(bot_id):
    try:
        with runner._lock:
            runner._crashes.pop(bot_id, None)
    except Exception:
        runner._crashes.pop(bot_id, None)
    _revive_tries.pop(bot_id, None)
    _revive_next.pop(bot_id, None)


def can_manage(uid, b):
    return bool(b) and (b["owner_id"] == uid or is_admin(uid))


def apply_new_token(b, tok, me):
    """يحدّث التوكن في السجل ويصفّي كل حاجة قديمة. (blocking)"""
    bid = b["bot_id"]
    runner.stop(bid)
    purge_sessions(bid)
    reset_crash_state(bid)
    db.x("UPDATE bots SET token=?, username=?, name=?, status='active' WHERE bot_id=?",
         (tok, me.get("username", ""), me.get("first_name", ""), bid))
    return db.bot(bid)


def restart_and_wait(bid, timeout=60):
    off = startcheck.log_offset(bid)
    ok, why = runner.start(bid)
    if ok:
        ok, why = startcheck.wait_ready_soft(bid, off)
    return ok, why


async def refresh_existing(c, uid, b, tok, me, show):
    """show(text) بيعرض الرسالة للمستخدم. يرجع True لو البوت اشتغل."""
    await show("التوكن اتحدّث، جاري تنضيف الجلسة القديمة وتشغيل البوت ...")
    b = await asyncio.to_thread(apply_new_token, b, tok, me)
    ok, why = await asyncio.to_thread(restart_and_wait, b["bot_id"])
    if ok:
        await show(f"تم تحديث توكن @{me.get('username')} وتشغيله بنجاح ✅\n\n- ادخل البوت واكتب /start .")
    elif ok is None:
        await show(f"تم تحديث توكن @{me.get('username')}.\n{why}")
    else:
        await show(f"- اتحدّث التوكن بس البوت ما اشتغلش:\n{why}"[:3900])
    return ok


@app.on_message(filters.private & filters.text, group=-3)
async def token_anytime(c, m):
    """توكن بوت مسجل وصل في اي وقت = تحديث وتشغيل (من غير ما يحتاج المستخدم زر)."""
    try:
        if not m.from_user:
            return
        uid = m.from_user.id
        tok = (m.text or "").strip()
        if not TOKEN_RE.match(tok) or tok == config.FACTORY_TOKEN:
            return
        st = STATES.get(uid)
        if st and st[0] == "await_token":
            return                         # خطوة «صنع بوت» بتتعامل معاه (وبتحدّث لو البوت متسجل)
        if db.is_banned(uid) and not is_admin(uid):
            return
        b = db.bot(int(tok.split(":")[0]))
        if not b or b["status"] == "deleted" or not can_manage(uid, b):
            return
        try:
            await m.delete()               # التوكن حساس
        except Exception:
            pass
        from .make_bot import _getme, CHECKING_TOKEN, BAD_TOKEN
        checking = await c.send_message(uid, CHECKING_TOKEN)
        me = await asyncio.to_thread(_getme, tok)
        if not me:
            try:
                await checking.edit_text(BAD_TOKEN + "\nهات توكن جديد من @BotFather وابعته.")
            except Exception:
                pass
        else:
            msg = checking

            async def show(text):
                try:
                    await msg.edit_text(text)
                except Exception:
                    pass
            clear_state(uid)
            if install_guard.installed(b["bot_id"], tok):      # متنصب وشغال بنفس التوكن: بلّغه بس
                await show(install_guard.ALREADY_MSG)
            elif not install_guard.claim(b["bot_id"]):
                await show("- البوت ده بيتنصّب دلوقتي، استنى ثواني .")
            else:
                try:
                    await refresh_existing(c, uid, b, tok, me, show)
                finally:
                    install_guard.release(b["bot_id"])
        m.stop_propagation()
    except Exception as exc:
        if type(exc).__name__ == "StopPropagation":
            raise
        print(f"token_anytime: {type(exc).__name__}: {exc}", flush=True)


def _revive_loop():
    time.sleep(REVIVE_FIRST_DELAY)
    while True:
        try:
            for b in db.q("SELECT * FROM bots WHERE status='crashed' AND banned=0"):
                bid = b["bot_id"]
                if runner.is_running(bid):
                    continue
                if time.time() < _revive_next.get(bid, 0):
                    continue
                n = _revive_tries.get(bid, 0) + 1
                _revive_tries[bid] = n
                _revive_next[bid] = time.time() + REVIVE_BACKOFF[min(n - 1, len(REVIVE_BACKOFF) - 1)]
                if n >= 2:
                    purge_sessions(bid)    # بعد محاولة فاشلة: جلسة جديدة بالتوكن
                ok, why = runner.start(bid)
                print(f"[revive] @{b['username']} ({bid}) try {n}: {'ok' if ok else why}", flush=True)
                time.sleep(2)
            for bid in list(_revive_tries):
                b = db.bot(bid)
                if not b or b["status"] != "crashed":
                    _revive_tries.pop(bid, None)
                    _revive_next.pop(bid, None)
        except Exception as exc:
            print(f"revive loop: {type(exc).__name__}: {exc}", flush=True)
        time.sleep(REVIVE_TICK)


threading.Thread(target=_revive_loop, daemon=True, name="bot-revive").start()
