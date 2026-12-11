# -*- coding: utf-8 -*-
"""التواصل: تحويل رسالة المستخدم للمطور فقط (زي بوت حماية سورس نافا).

قبل كده بعد كل تحويل البوت كان بيبعت:
  • للمطور: «📩 رسالة جديدة من ... / الايدي / ارد على الرسالة دي عشان توصله»
  • للمستخدم: «✅ تم ارسال رسالتك للمطور وهيرد عليك قريب»
الرسالتين اتشالوا. اللي بيحصل دلوقتي: الرسالة بتتحوّل للمطور («محولة من ...») وخلاص، والمطور بيرد بالـ Reply
على الرسالة المحوّلة نفسها فيوصل للمستخدم (نفس الربط المحفوظ قبل كده). المستخدم مبيوصلوش اي رد تلقائي.
وكمان ضغطات ازرار القوائم (السورس / صراحه / المطور / الاوامر ...) واي نص بيتحوّلوا للمطور زي نافا؛ مش بنحوّل غير
اوامر «/» (زي /start) ورسايل الهمسة الجارية.
21_source_programmer مختوم بالحقوق فمش بنعدّل فيه؛ بنعيد تعريف _dv_user_contact من فوق.
"""


def _jk83_skip(m):
    t = (m.text or "").strip()
    if t.startswith("/"):
        return True
    try:
        if wsdb.get(f"hmsa-{m.from_user.id}"):
            return True
    except Exception:
        pass
    return False


def _dv_user_contact(c, m, uid):
    if not _dv_val(f"{hmshelp}:ContactOn"):
        return
    if m.from_user.is_bot or _jk83_skip(m):
        return
    try:
        owner = int(r.get(f"{hmshelp}botowner"))
        fwd = m.forward(owner)
        r.set(f"{hmshelp}:dvc:{owner}:{fwd.id}", uid)
    except Exception as e:
        print(f"_dv_user_contact: {e}")
