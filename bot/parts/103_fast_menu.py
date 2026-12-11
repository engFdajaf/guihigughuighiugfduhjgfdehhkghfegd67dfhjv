# -*- coding: utf-8 -*-
"""سرعة «الاوامر»: القائمة بالصورة بتتبعت فورا من غير رفع الصورة من الملف ومن غير سؤال تيليجرام قبل الرد.

المشكلة (في رد «الاوامر»):
  1) jk_menu_photo بيسأل تيليجرام (get_chat) عن صورة البوت كل 10 ثواني قبل الرد.
  2) الصورة بتتبعت كملف محلي، يعني بتتحمّل وبتترفع لتيليجرام من الاول في **كل** رد (ثواني على النت البطيء).
الحل (من غير ما نلمس الملفات المختومة، بنعيد تعريف الدوال لانها بتتقرا بالاسم وقت التشغيل):
  • اول مرة بنرفع الصورة عادي، وتيليجرام بيرجّع file_id؛ بنخزّنه، والمرات اللي بعد كده بتتبعت بالـfile_id (من غير رفع).
    لو الـfile_id فشل لسبب ما بنرجع للملف تلقائي.
  • صورة القائمة بتتجاب من آخر نسخة معروفة فورا، والتحديث بيتم في الخلفية (تغيير الصورة بيظهر في اقل من 10 ثواني).
الرجوع للسلوك القديم: JK_FAST_MENU=0
"""
import inspect as _g103_insp
import os as _g103_os
import threading as _g103_th
import time as _g103_tm

JK103_ON = _g103_os.environ.get("JK_FAST_MENU", "1") != "0"
JK103_FRESH = 8             # ثواني: اقدم من كده بنجدد صورة القائمة في الخلفية
JK103_FID = {}              # (مسار الملف، وقت التعديل، الحجم) -> file_id بتاع تيليجرام
JK103_MENU = {"photo": None, "t": 0.0, "busy": False}


def jk103_key(path):
    try:
        st = _g103_os.stat(path)
        return (_g103_os.path.abspath(path), int(st.st_mtime), st.st_size)
    except Exception:
        return None


def jk103_file_id(res):
    ph = getattr(res, "photo", None)
    return getattr(ph, "file_id", None) if ph is not None else None


def jk103_wrap_photo(orig, pos):
    """pos = مكان معامل الصورة بين الـargs (reply_photo=0 ، send_photo=1 لانه بعد chat_id)."""
    def send(self, *args, **kwargs):
        if not JK103_ON:
            return orig(self, *args, **kwargs)
        photo = kwargs.get("photo") if "photo" in kwargs else (args[pos] if len(args) > pos else None)
        key = jk103_key(photo) if isinstance(photo, str) and _g103_os.path.isfile(photo) else None
        fid = JK103_FID.get(key) if key else None
        if fid:
            a, k = list(args), dict(kwargs)
            if "photo" in k:
                k["photo"] = fid
            else:
                a[pos] = fid
            try:
                return orig(self, *a, **k)
            except Exception as e:
                JK103_FID.pop(key, None)
                print(f"jk103 file_id send failed, re-uploading: {type(e).__name__}: {e}", flush=True)
        res = orig(self, *args, **kwargs)
        if key and not _g103_insp.isawaitable(res):
            new = jk103_file_id(res)
            if new:
                JK103_FID[key] = new
        return res
    send.__jk103__ = True
    send.__doc__ = getattr(orig, "__doc__", None)
    return send


def jk103_install():
    try:
        from pyrogram.types import Message as _M
        from pyrogram import Client as _C
    except Exception as e:
        print(f"jk103 install: {type(e).__name__}: {e}", flush=True)
        return
    for cls, name, pos in ((_M, "reply_photo", 0), (_C, "send_photo", 1)):
        orig = getattr(cls, name, None)
        if orig is not None and not getattr(orig, "__jk103__", False):
            setattr(cls, name, jk103_wrap_photo(orig, pos))


# ---- صورة القائمة: آخر نسخة فورا + تحديث في الخلفية -------------------------------------------------
_JK103_ORIG_MENU_PHOTO = jk_menu_photo


def jk103_refresh_menu():
    try:
        photo = _JK103_ORIG_MENU_PHOTO()
        if photo:
            JK103_MENU.update(photo=photo, t=_g103_tm.time())
    finally:
        JK103_MENU["busy"] = False


def jk_menu_photo():
    if not JK103_ON:
        return _JK103_ORIG_MENU_PHOTO()
    photo, t = JK103_MENU["photo"], JK103_MENU["t"]
    usable = bool(photo) and (not isinstance(photo, str) or not photo.endswith((".jpg", ".jpeg", ".png"))
                              or _g103_os.path.exists(photo))
    if usable:
        if _g103_tm.time() - t >= JK103_FRESH and not JK103_MENU["busy"]:
            JK103_MENU["busy"] = True
            _g103_th.Thread(target=jk103_refresh_menu, daemon=True).start()
        return photo
    photo = _JK103_ORIG_MENU_PHOTO()
    if photo:
        JK103_MENU.update(photo=photo, t=_g103_tm.time())
    return photo


if JK103_ON and not globals().get("JK103_NO_INSTALL"):
    jk103_install()
