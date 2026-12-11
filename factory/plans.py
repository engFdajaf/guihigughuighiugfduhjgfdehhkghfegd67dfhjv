# -*- coding: utf-8 -*-
"""الباقات الافتراضية (الأدمن يعدّل الأسعار والمدد من لوحة المصنع). مجموعات الأزرار من bot/panel_groups.py"""
import json
from .botlink import BUTTON_GROUPS, GROUP_TITLES, PROGRAMMER_ONLY

ASSIGNABLE = [g for g in BUTTON_GROUPS if g not in PROGRAMMER_ONLY]

DEFAULT_PLANS = [
    # id, الاسم, السعر, المدة بالأيام (0 = بلا انتهاء), أقصى بوتات, مجموعات أزرار لوحة المطور
    # نظامين بس: مجاني ومدفوع (مفيش باقات وسطى زي "احترافي" او "VIP")
    ("free", "المجانية", 0,  0,  1, ["identity"]),
    ("paid", "المدفوعة", 50, 30, 1, ASSIGNABLE),
]


def groups_of(plan_row, override=None):
    if override:
        try:
            return [g for g in json.loads(override) if g in ASSIGNABLE]
        except Exception:
            pass
    try:
        return [g for g in json.loads(plan_row["groups"]) if g in ASSIGNABLE]
    except Exception:
        return ["identity"]
