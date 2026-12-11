# -*- coding: utf-8 -*-
"""تنبيه كل ساعة في خاص المطور (صاحب البوت) لو مفيش حساب مساعد مربوط، والرسالة بتتثبت.

    - مافيش حساب مساعد في البوت اضف حساب مساعد الان ⚠️

  * كل ساعة بتتبعت رسالة جديدة وبتتثبت في خاص صاحب البوت، والرسالة القديمة بتتمسح (فمفيش تراكم).
  * اول ما يتربط حساب مساعد الرسالة المثبتة بتتمسح والتنبيه بيقف. لو اتفصل الحساب بعدها التنبيه بيرجع.
  * التوقيت بيتخزن في قاعدة البيانات فريستارت البوت مابيكررش الرسالة قبل ما تعدي ساعة.
  * لو صاحب البوت لسه ما فتحش خاص البوت (/start) الارسال بيفشل وبيتحاول تاني بعد 5 دقايق.
"""
import threading as _na_th
import time as _na_tm

JK54_TEXT = "- مافيش حساب مساعد في البوت اضف حساب مساعد الان ⚠️"
JK54_INTERVAL = 3600
JK54_RETRY = 300
JK54_AT_KEY = f"{hmshelp}:NoAssistNoticeAt"
JK54_MSG_KEY = f"{hmshelp}:NoAssistNoticeMsg"


def _jk54_text(v):
    if isinstance(v, bytes):
        v = v.decode("utf-8", "ignore")
    return str(v or "").strip()


def _jk54_remove(rec):
    try:
        chat, _, mid = _jk54_text(rec).partition("|")
        if chat and mid:
            app.delete_messages(int(chat), int(mid))          # مسح الرسالة بيشيل التثبيت كمان
    except Exception as e:
        print(f"jk54 remove: {type(e).__name__}: {e}", flush=True)


def jk54_tick(now=None):
    """بيرجّع: linked / wait / sent / failed (للاختبار)."""
    now = _na_tm.time() if now is None else now
    rec = _jk54_text(r.get(JK54_MSG_KEY))
    if _jk54_text(r.get(f"{hmshelp}:AssistSession")):
        if rec:
            _jk54_remove(rec)
            r.delete(JK54_MSG_KEY)
        return "linked"
    try:
        last = float(_jk54_text(r.get(JK54_AT_KEY)) or 0)
    except ValueError:
        last = 0.0
    if now - last < JK54_INTERVAL:
        return "wait"
    owner = int(jk_owner_id())
    try:
        msg = app.send_message(owner, JK54_TEXT)
    except Exception as e:
        print(f"jk54 send: {type(e).__name__}: {e}", flush=True)
        r.set(JK54_AT_KEY, str(now - JK54_INTERVAL + JK54_RETRY))
        return "failed"
    try:
        app.pin_chat_message(owner, msg.id, disable_notification=True)
    except Exception as e:
        print(f"jk54 pin: {type(e).__name__}: {e}", flush=True)
    if rec:
        _jk54_remove(rec)
    r.set(JK54_AT_KEY, str(now))
    r.set(JK54_MSG_KEY, f"{owner}|{msg.id}")
    return "sent"


def _jk54_loop():
    _na_tm.sleep(25)
    while True:
        try:
            jk54_tick()
        except Exception as e:
            print(f"jk54 loop: {type(e).__name__}: {e}", flush=True)
        _na_tm.sleep(30)


_na_th.Thread(target=_jk54_loop, daemon=True).start()
