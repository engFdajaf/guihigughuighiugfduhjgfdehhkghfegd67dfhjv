# -*- coding: utf-8 -*-
"""عميل المصنع + سجل الأوامر/الحالات + أدوات مشتركة للوحات"""
from pyrogram import Client, filters
from pyrogram.types import (ReplyKeyboardMarkup, InlineKeyboardMarkup, InlineKeyboardButton)
from . import config

from bot import slowprobe as _slowprobe

app = Client("factory_session", api_id=config.API_ID, api_hash=config.API_HASH,
             bot_token=config.FACTORY_TOKEN, workdir=config.DATA_DIR,
             **_slowprobe.client_kwargs(128))

ROUTES = {}      # نص الزر -> coroutine
STATES = {}      # user_id -> (state_name, data)
STATE_HANDLERS = {}
CANCEL = "• الغاء •"


def route(*texts, admin=False):
    def deco(fn):
        for t in texts:
            ROUTES[t] = (fn, admin)
        return fn
    return deco


def state_handler(name):
    def deco(fn):
        STATE_HANDLERS[name] = fn
        return fn
    return deco


def set_state(uid, name, **data):
    STATES[uid] = (name, data)


def clear_state(uid):
    STATES.pop(uid, None)


def is_programmer(uid):
    return uid == config.PROGRAMMER_ID


def is_admin(uid):
    from . import db
    return uid == config.PROGRAMMER_ID or uid in set(db.devs())


class StyledKB(ReplyKeyboardMarkup):
    """كيبورد عادي + بيتبعت عبر Bot API بلون أزرق (style=primary) لو التليجرام يدعمه"""
    pass


def kb(rows):
    return StyledKB(rows, resize_keyboard=True)


def _styled_json(markup):
    rows = [[{"text": (b if isinstance(b, str) else getattr(b, "text", str(b))), "style": "primary"} for b in row]
            for row in markup.keyboard]
    return {"keyboard": rows, "resize_keyboard": True}


_orig_send_message = Client.send_message

import requests as _requests
from requests.adapters import HTTPAdapter as _HTTPAdapter
_HTTP = _requests.Session()          # اتصال دايم (keep-alive): من غير TLS جديد كل رسالة
_HTTP.mount("https://", _HTTPAdapter(pool_connections=4, pool_maxsize=32))


async def _send_message(self, chat_id, text, *args, **kwargs):
    mk = kwargs.get("reply_markup")
    if isinstance(mk, StyledKB):
        try:
            import asyncio, json, requests
            payload = {"chat_id": chat_id, "text": text, "reply_markup": json.dumps(_styled_json(mk), ensure_ascii=False)}
            pm = kwargs.get("parse_mode")
            if pm is not None and "HTML" in str(pm).upper():
                payload["parse_mode"] = "HTML"
            rid = kwargs.get("reply_to_message_id")
            if rid:
                payload["reply_parameters"] = json.dumps({"message_id": rid, "allow_sending_without_reply": True})
            res = await asyncio.to_thread(lambda: _HTTP.post(
                f"https://api.telegram.org/bot{config.FACTORY_TOKEN}/sendMessage", data=payload, timeout=15).json())
            if res.get("ok"):
                return None
            print("styled kb failed:", res.get("description"), flush=True)
        except Exception as e:
            print("styled kb error:", e, flush=True)
    return await _orig_send_message(self, chat_id, text, *args, **kwargs)


Client.send_message = _send_message


async def send_photo_styled(chat_id, photo_path, caption, markup, parse_mode=None, reply_to=None):
    """صورة + كابشن + كيبورد ملون (style=primary) عن طريق Bot API.
    بايروجرام لما يبعت صورة مع كيبورد بيبعته عادي من غير الألوان، فبنبعتها بنفسنا.
    بيرجع True لو نجح."""
    import asyncio, json, requests

    def _post():
        data = {"chat_id": chat_id, "caption": caption,
                "reply_markup": json.dumps(_styled_json(markup), ensure_ascii=False)}
        if parse_mode is not None and "HTML" in str(parse_mode).upper():
            data["parse_mode"] = "HTML"
        if reply_to:
            data["reply_parameters"] = json.dumps({"message_id": reply_to, "allow_sending_without_reply": True})
        with open(photo_path, "rb") as f:
            res = _HTTP.post(f"https://api.telegram.org/bot{config.FACTORY_TOKEN}/sendPhoto",
                                data=data, files={"photo": f}, timeout=30).json()
        if not res.get("ok"):
            print("styled photo failed:", res.get("description"), flush=True)
        return bool(res.get("ok"))

    try:
        return await asyncio.to_thread(_post)
    except Exception as e:
        print("styled photo error:", e, flush=True)
        return False


def ikb(rows):
    return InlineKeyboardMarkup([[InlineKeyboardButton(*b) if isinstance(b, tuple) and len(b) == 2 and not b[1].startswith("http")
                                  else InlineKeyboardButton(b[0], url=b[1]) for b in row] for row in rows])


EN_TO_AR = {
    "• Create bot •": "• صنع بوت •", "• Delete bot •": "• حذف بوت •",
    "- Language -": "- اللغه -", "• Update my bot •": "• تحديث بوتي •",
    "• Extract session •": "• استخراج جلسه •", "Source information": "معلومات السورس",
    "Create bot": "صنع بوت", "Delete bot": "حذف بوت", "Enable maker": "تفعيل الصانع",
    "Disable maker": "تعطيل الصانع", "Paid bots": "البوتات المدفوعة", "Free bots": "البوتات المجانية",
    "Enable forced subscription": "تفعيل الاشتراك الاجباري", "Disable forced subscription": "تعطيل الاشتراك الاجباري",
    "Enable subscription": "تفعيل الاشتراك", "Disable subscription": "تعطيل الاشتراك",
    "Add paid subscription": "اشتراك مدفوع لمستخدم", "Bot subscription": "اشتراك بوت",
    "Cancel subscription": "الغاء اشتراك مستخدم", "Subscribers": "المشتركين",
    "Extract session": "استخراج جلسه", "Forward": "توجه عام", "Broadcast": "اذاعه عام",
    "Broadcast to all bots": "اذاعه عام بجميع البوتات", "Clear storage": "تنظيف التخزين",
    "Clean bots": "تصفية البوتات", "Broadcast to developers": "اذاعه للمطورين",
    "Check bots": "التحقق من البوتات", "Ban bot": "حظر بوت", "Unban bot": "الغاء حظر بوت",
    "Ban user": "حظر مستخدم", "Unban user": "الغاء حظر مستخدم", "Add developer": "رفع مطور",
    "Remove developer": "تنزيل مطور", "Enable contact": "تفعيل التواصل", "Disable contact": "تعطيل التواصل",
    "Set install limit": "تعيين عدد التنصيب", "Developers": "المطورين", "Mark bot paid": "تفعيل المدفوع لبوت",
    "Unmark bot paid": "تعطيل المدفوع لبوت", "Update bot": "تحديث بوت", "Stop bot": "ايقاف بوت",
    "Enable protection": "تفعيل الحمايه", "Restart bot": "اعادة تشغيل بوت",
    "Restart all bots": "اعادة تشغيل البوتات", "Update source files": "تحديث ملفات السورس",
    "Entertainment media": "قسم وسائط التسالي", "Images and avatars": "قسم الصور والرمزيات",
    "Source channel and group": "قسم قناة وجروب السورس", "Set source video": "وضع فيديو السورس",
    "Remove source video": "مسح فيديو السورس", "Backup": "نسخة احتياطية", "Restore backup": "استعادة نسخة احتياطية",
    "Cancel": "• الغاء •", "Back": "• رجوع •",
    "Developer": "المطور", "Source channel": "قناه السورس", "Return": "رجوع",
}


def user_panel(uid, as_user=False):
    """المستخدم العادي: لوحة المستخدم. الادمن/المبرمج: لوحة المصنع (او لوحة المستخدم بالامر /user)"""
    from . import db
    english = db.get(f"lang:{uid}", "ar") == "en"
    if not as_user and is_admin(uid):
        return admin_panel(programmer=is_programmer(uid), lang="en" if english else "ar")
    rows = [["• صنع بوت •", "• حذف بوت •"], ["- اللغه -"],
            ["• تحديث بوتي •", "• استخراج جلسه •"], ["معلومات السورس"]]
    if english:
        return kb([[next((en for en, ar in EN_TO_AR.items() if ar == label), label) for label in row] for row in rows])
    return kb(rows)


def admin_panel(programmer=False, lang="ar"):
    # الترتيب زي صور لوحة المبرمج (الزر الاول في الصف بيظهر يمين في تليجرام)
    rows = [
        ["صنع بوت", "حذف بوت"],
        ["تفعيل الصانع", "تعطيل الصانع"],
        ["البوتات المدفوعة", "البوتات المجانية"],
        ["تفعيل الاشتراك", "تعطيل الاشتراك"],
        ["اشتراك مدفوع لمستخدم", "اشتراك بوت"],
        ["الغاء اشتراك مستخدم", "المشتركين"],
        ["استخراج جلسه"],
        ["توجه عام", "اذاعة عام"],
        ["اذاعة عام بجميع البوتات"],
        ["تنظيف التخزين", "التحقق من البوتات"],
        ["تصفية البوتات", "اذاعه للمطورين"],
        ["حظر بوت", "الغاء حظر بوت"],
        ["حظر مستخدم", "الغاء حظر مستخدم"],
        ["رفع مطور", "تنزيل مطور"],
        ["تفعيل التواصل", "تعطيل التواصل"],
        ["تعيين عدد التنصيب", "المطورين"],
        ["تفعيل المدفوع لبوت", "تعطيل المدفوع لبوت"],
        ["تحديث بوت", "ايقاف بوت"],
        ["اعادة تشغيل بوت", "اعادة تشغيل البوتات"],
        ["تفعيل الحمايه", "تحديث ملفات السورس"],
    ]
    if programmer:
        rows.extend([
            [SEC_LINKS, SEC_IMAGES],
            [SEC_FUN_MEDIA],
            ["نسخة احتياطية", "استعادة نسخة احتياطية"],
        ])
    if lang == "en":
        rows = [[next((en for en, ar in EN_TO_AR.items() if ar == label), label) for label in row] for row in rows]
    return kb(rows)


SEC_IMAGES = "قسم الصور والرمزيات"
SEC_LINKS = "قسم قناة وجروب السورس"
SEC_FUN_MEDIA = "قسم وسائط التسالي"
BACK = "• رجوع •"


def images_panel():
    return kb([
        ["اضافة صور", "مسح صور"],
        ["عدد الرمزيات"],
        ["اضافة صورة للمصنع", "مسح صورة المصنع"],
        [BACK],
    ])


def links_panel():
    return kb([
        ["تعيين قناة السورس", "مسح قناة السورس"],
        ["تعيين جروب السورس", "مسح جروب السورس"],
        ["اضافة قناة الاشتراك الاجباري", "مسح قناة الاشتراك الاجباري"],
        ["تفعيل الاشتراك الاجباري", "تعطيل الاشتراك الاجباري"],
        [BACK],
    ])


def cancel_kb():
    return kb([[CANCEL]])


def fmt_time(ts):
    import time
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(ts)) if ts else "—"


def days_left(ts):
    import time
    return max(0, int((ts - time.time()) / 86400)) if ts else 0
