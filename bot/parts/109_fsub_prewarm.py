# -*- coding: utf-8 -*-
"""سرعة اول امر: فحص الاشتراك الاجباري يتسخّن في الخلفية قبل ما العضو يكتب «الاوامر».

السبب: الفحص السريع (fs_fast_ok في 16) بيرد فورا بس لو العضو اتأكد اشتراكه من اقل من 15 دقيقة؛ غير كده اول امر
بيستنى سؤال المصنع/تيليجرام (ثواني) قبل ما يتنفذ. وفي جروبات الاشتراك الاجباري المدفوع (74) الكاش كان 60 ثانية بس.
الحل (من غير ما نلمس ملف مختوم): اي رسالة عادية من العضو في الجروب بتبدأ تأكيد اشتراكه في الخلفية (من غير ما توقف
الرسالة ومن غير ما تمنع حد)، فاول امر بعدها يلاقي الكاش جاهز. القرار نفسه مبيتغيرش: غير المشترك لسه بيتمنع.
الرجوع للسلوك القديم: JK_FSUB_WARM=0
"""
import os as _o109
import time as _t109
import threading as _th109
from concurrent.futures import ThreadPoolExecutor as _Pool109

JK109_ON = _o109.environ.get("JK_FSUB_WARM", "1") != "0"
JK109_REFRESH_AGE = 1          # ثواني: اقدم من كده نجدد التأكيد في الخلفية
JK109_POOL = _Pool109(max_workers=4, thread_name_prefix="jk109")
JK109_SEEN = {}                  # uid -> وقت اخر محاولة تسخين
JK109_LOCK = _th109.Lock()



def _jk109_warm(c, uid):
    ctx = globals().get("_JK26_FSUB_CTX")
    try:
        if ctx is not None:
            ctx.fresh = True
        fs_missing(c, uid, use_cache=False)      # نجاح = يحدّث FS_OK ، ناقص = يتسجل ناقص
    except Exception as e:
        print(f"jk109 warm: {type(e).__name__}", flush=True)
    finally:
        if ctx is not None:
            ctx.fresh = False


@app.on_message(filters.group, group=-1000000000000000010)
def jk109_prewarm(c, m):
    try:
        if not JK109_ON or not fs_enabled():
            return
        u = getattr(m, "from_user", None)
        if not u or getattr(u, "is_bot", False):
            return
        if (getattr(m, "new_chat_members", None) or getattr(m, "left_chat_member", None)
                or getattr(m, "service", None) or getattr(m, "empty", False)):
            return
        uid = u.id
        now = _t109.time()
        cached = FS_OK.get(uid)
        if isinstance(cached, tuple) and len(cached) == 2 and now - cached[0] < JK109_REFRESH_AGE:
            return
        with JK109_LOCK:
            if now - JK109_SEEN.get(uid, 0) < 1:
                return
            JK109_SEEN[uid] = now
            if len(JK109_SEEN) > 20000:
                JK109_SEEN.clear()
        JK109_POOL.submit(_jk109_warm, c, uid)
    except Exception as e:
        print(f"jk109 prewarm: {type(e).__name__}: {e}", flush=True)
    return
