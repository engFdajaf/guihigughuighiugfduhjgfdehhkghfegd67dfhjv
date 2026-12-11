# -*- coding: utf-8 -*-
"""شيل نظام «تغير اسم التشغيل» بالكامل (زر لوحة المطور + الامر + الكلمة المخصصة).

22_factory_panel مختوم بالحقوق فمش بنعدّل فيه؛ بنشيل الزر والامر من القوايم وقت التحميل، وبنمسح اي كلمة تشغيل
كانت محفوظة عشان «شغل» ترجع هي الوحيدة (fp_playword مبقاش ليه اي كلمة يشتغل بيها).
"""
_JK85_NAMES = ("تغير اسم التشغيل", "تغيير اسم التشغيل")

try:
    _jk85_norm = {_dv_norm(x) for x in _JK85_NAMES}
    for _rows in (FP_OWNER_ROWS, FP_FACTORY_ROWS, FP_PROG_ROWS, FP_DEV2_ROWS):
        _rows[:] = [row for row in _rows if not any(str(b).strip() in _JK85_NAMES for b in row)]
    for _n in _JK85_NAMES:
        FP_LABELS.discard(_n)
    for _n in _jk85_norm:
        FP_CMDS.pop(_n, None)
    r.delete(f"{hmshelp}:PlayWord")
except Exception as _e85:
    print(f"jk85 remove play word: {_e85}", flush=True)
