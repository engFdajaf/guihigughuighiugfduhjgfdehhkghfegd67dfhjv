# -*- coding: utf-8 -*-
"""كشف الـhandlers البطيئة (اكتر من JK_SLOW_SEC ثانية) في سجل البوت؛ شوف bot/slowprobe.py. بيتحمّل اخر حاجة بعد تسجيل كل الـhandlers."""
try:
    from bot import slowprobe as _jk73_probe
    _jk73_probe.install(app, "bot")
except Exception as _jk73_exc:
    print(f"speed probe: {type(_jk73_exc).__name__}: {_jk73_exc}", flush=True)
