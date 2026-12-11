# -*- coding: utf-8 -*-
"""الربط الاختياري مع فولدر bot/ : لو موجود بيتستخدم، ولو مش موجود المصنع يشتغل عادي
وتشغيل البوتات بس هو اللي بيرد برسالة خطأ واضحة."""
import os
from . import config

BOT_DIR = os.path.join(config.ROOT, "bot")
RUN_BOT = os.path.join(config.ROOT, "run_bot.py")

try:
    from bot import rights_guard
    HAS_RIGHTS = True
except Exception:
    rights_guard = None
    HAS_RIGHTS = False

try:
    from bot.panel_groups import BUTTON_GROUPS, GROUP_TITLES, PROGRAMMER_ONLY
except Exception:
    BUTTON_GROUPS = ["identity"]
    GROUP_TITLES = {"identity": "الهوية"}
    PROGRAMMER_ONLY = []


def missing():
    """سبب عدم جاهزية تشغيل البوتات (نص) او None لو كله تمام"""
    if not os.path.isdir(BOT_DIR) or not HAS_RIGHTS:
        return "ملفات البوت (فولدر bot/) غير موجودة على السيرفر"
    if not os.path.isfile(RUN_BOT):
        return "ملف run_bot.py غير موجود على السيرفر"
    return None


def verify_rights():
    """True لو الختم سليم او لو ملفات البوت مش موجودة اصلا (وضع التجربة)"""
    if not HAS_RIGHTS:
        return True
    return bool(rights_guard.verify(fatal=False))
