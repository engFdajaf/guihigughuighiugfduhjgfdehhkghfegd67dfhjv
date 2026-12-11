# -*- coding: utf-8 -*-
"""صور فورية: أي تغيير في صورة البروفايل (البوت / المطور / مبرمج السورس) بيظهر في نفس اللحظة.

القديم (12_source_identity) كان بيحتفظ بالصورة 10 دقايق، و55 دقيقة اضافية. هنا بنسأل تليجرام في كل مرة
(get_chat = طلب خفيف) ونقارن file_unique_id: لو نفس الصورة بنستخدم الملف المحمّل، ولو اتغيرت أو اتشالت بنتصرف فورا.
ملف 12 مختوم فالدالة بتتعرف تاني هنا، وhooks.py بياخدها من الـ namespace.
"""
import os as _o59_os
import time as _o59_tm

def _o59_safe(x):
    return "".join(ch if ch.isalnum() else "_" for ch in str(x))[:60]


JK59_PHOTOS = {}       # uid -> (file_unique_id, path)
JK55_TTL = 0           # كاش صورة البوت في 55 = صفر (التحقق الفوري بيحصل في jk_user_photo)


try:
    JK59_TTL = float(_o59_os.environ.get("JK_PHOTO_CHECK_SEC", "10"))   # كل كام ثانية نسأل تيليجرام عن تغيير الصورة (كان كل مرة)
except (TypeError, ValueError):
    JK59_TTL = 10.0
JK59_CHECKED = {}      # uid -> (وقت اخر فحص, المسار او None)


def jk_user_photo(c, uid):
    hit = JK59_CHECKED.get(uid)
    if hit and _o59_tm.time() - hit[0] < JK59_TTL and (hit[1] is None or _o59_os.path.exists(hit[1])):
        return hit[1]
    res = _jk59_photo_live(c, uid)
    JK59_CHECKED[uid] = (_o59_tm.time(), res)
    return res


def _jk59_photo_live(c, uid):
    prev = JK59_PHOTOS.get(uid)
    try:
        chat = c.get_chat(uid)
    except Exception as e:
        print(f"jk_user_photo: {type(e).__name__}: {e}")
        # تليجرام مش متاح لحظيا: نستخدم آخر نسخة محمّلة لو موجودة بدل ما نفقد الصورة
        if prev and _o59_os.path.exists(prev[1]):
            return prev[1]
        return None
    ph = getattr(chat, "photo", None)
    if not ph:
        JK59_PHOTOS.pop(uid, None)          # الصورة اتشالت: السلسلة تكمل للخطوة اللي بعدها
        return None
    uniq = getattr(ph, "big_file_unique_id", None) or getattr(ph, "big_file_id", None)
    if prev and prev[0] == uniq and _o59_os.path.exists(prev[1]):
        return prev[1]
    try:
        path = c.download_media(ph.big_file_id, file_name=f"jk_photo_{uid}_{_o59_safe(uniq)}.jpg")
    except Exception as e:
        print(f"jk_user_photo download: {type(e).__name__}: {e}")
        path = None
    if path:
        if prev and prev[1] != path:
            try:
                _o59_os.remove(prev[1])
            except Exception:
                pass
        JK59_PHOTOS[uid] = (uniq, path)
        return path
    if prev and _o59_os.path.exists(prev[1]):
        return prev[1]
    return None
