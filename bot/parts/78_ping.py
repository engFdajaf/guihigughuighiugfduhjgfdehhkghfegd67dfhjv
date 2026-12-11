# -*- coding: utf-8 -*-
"""بنج بنفس نظام البوتات التانية: زمن رحلة واحدة حقيقية لتيليجرام (MTProto Ping) بالملي ثانية بثلاث ارقام عشرية.

القديم (13_assistant_player) كان بيقيس ارسال رسالة + تعديلها = رحلتين لتيليجرام، فالرقم كان بيطلع ضعف الحقيقي تقريبا.
هنا: Ping خام واحد، والرد بالشكل:
    🏓 PONG!!
    ⚡ 151.848 ms
الملف 13 مختوم فمش بنعدّل فيه: الـhandler هنا بيسبقه ويوقف الانتشار.
"""
import time as _p78_time

JK78_WORDS = ("بنج", "ping", "Ping", "PING")


def jk78_measure(c, tries=3):
    """اقل زمن من كام محاولة Ping خام (ms). None لو فشلت كلها."""
    from pyrogram.raw.functions import Ping as _Ping
    best = None
    for _ in range(max(1, tries)):
        t0 = _p78_time.perf_counter()
        try:
            c.invoke(_Ping(ping_id=int(_p78_time.time() * 1000) & 0x7FFFFFFF))
        except Exception:
            continue
        ms = (_p78_time.perf_counter() - t0) * 1000
        best = ms if best is None or ms < best else best
    return best


def jk78_text(ms):
    return f"🏓 PONG!!\n⚡ {ms:.3f} ms"


@app.on_message(filters.group & filters.text, group=-3957)
def jk78_ping(c, m):
    t = " ".join((m.text or "").split())
    if t not in JK78_WORDS:
        return
    ms = jk78_measure(c, 1)
    if ms is None:                                   # Ping الخام مش متاح: نقيس اقرب رحلة واحدة (جلب بيانات البوت)
        t0 = _p78_time.perf_counter()
        try:
            c.get_me()
            ms = (_p78_time.perf_counter() - t0) * 1000
        except Exception:
            ms = None
    if ms is None:
        return                                       # سيب القديم يرد
    m.reply(jk78_text(ms), quote=True)
    m.stop_propagation()
