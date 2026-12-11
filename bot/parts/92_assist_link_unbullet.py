# -*- coding: utf-8 -*-
"""اصلاح تعليق قسم «ربط الحساب المساعد».

السبب: ازرار اختيار الطريقة («• ربط الحساب عبر جلسة •» / «• ربط الحساب عبر رقم •» / «• الغاء •») بتتبعت بنقط زخرفية،
و fp_unbullet (في 22 المختوم) بيشيل النقط بس للازرار اللي في FP_LABELS، والازرار دي مش فيها، فالنص كان بيوصل بالنقط،
ما يطابقش اي اختيار، وحالة الربط (as_choice) كانت بتبلع كل حاجة بعدها حتى /start من غير اي رد.
هنا بنشيل النقط من الازرار دي بالتحديد قبل ما يوصل النص لمعالج الربط.
"""
import re as _a92_re

JK92_LABELS = {"ربط الحساب عبر جلسة", "ربط الحساب عبر رقم", "الغاء", "إلغاء"}
_JK92_RE = _a92_re.compile(r"[•·●▪]\s*(.+?)\s*[•·●▪]")


@app.on_message(filters.private & filters.text, group=-9999999999997)
def jk92_unbullet(c, m):
    try:
        mt = _JK92_RE.fullmatch((m.text or "").strip())
        if mt and mt.group(1).strip() in JK92_LABELS:
            m.text = mt.group(1).strip()
    except Exception as e:
        print(f"jk92_unbullet: {e}")
