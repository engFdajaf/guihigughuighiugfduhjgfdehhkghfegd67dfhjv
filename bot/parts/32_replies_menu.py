# -*- coding: utf-8 -*-
"""«اوامر الردود» page in the new look: dash bullets, a spaced line per command, the meaning in brackets.

Kept under ~900 characters so the menu photo stays on top and the page is its caption
(jk_edit_cb swaps to a plain-text message above 1000 characters). Footer/credits are untouched.
"""
import re as _jk32_re

JK32_RD_BODY = (
    "اوامر الردود ⚡ :\n\n"
    "- اضف رد\n"
    "( اضافة رد للمجموعة نص او صورة او ملصق او وسائط )\n\n"
    "- اضف رد متعدد\n"
    "( اضافة اكتر من رد على كلمة ويتم الرد بشكل عشوائي من الردود المضافة )\n\n"
    "- اضف رد عام\n"
    "( اضافة رد في جميع المحادثات )\n\n"
    "- اضف رد متعدد عام\n"
    "( ردود عشوائية في جميع المحادثات )\n\n"
    "- الردود - الردود المتعدده\n"
    "( عرض الردود المضافة )\n\n"
    "- الردود العامه - الردود المتعدده العامه\n"
    "( عرض الردود العامة )\n\n"
    "- مسح رد - مسح رد متعدد - مسح رد عام\n"
    "( حذف رد واحد )\n\n"
    "- مسح الردود - مسح الردود المتعدده\n"
    "( حذف كل الردود )\n\n"
    "- الرد + الكلمة\n"
    "( تفاصيل الرد )\n\n"
    "- تفعيل - تعطيل الردود\n"
    "( المتعدد والعام لمالك البوت والمطورين فقط )"
)


def jk32_apply():
    try:
        JK_NP_PAGES["rd"] = JK32_RD_BODY
    except Exception as e:
        print(f"jk32 rd page: {type(e).__name__}: {e}")
    try:                                    # the long legacy page: replace only its replies block
        old = JK_PAGES.get("C")
        head, sep, tail = (old or "").partition("\n-\n")
        if sep and head.lstrip().startswith("❨ اوامر الردود ❩"):
            JK_PAGES["C"] = JK32_RD_BODY + "\n\n" + tail.lstrip("\n")
            globals()["JK_PAGE_C"] = JK_PAGES["C"]
    except Exception as e:
        print(f"jk32 legacy page: {type(e).__name__}: {e}")


if "jk_np_build" in globals():              # keep the new look if the pages are ever rebuilt
    _jk32_orig_build = jk_np_build

    def jk_np_build():
        pages = _jk32_orig_build()
        pages["rd"] = JK32_RD_BODY
        return pages

jk32_apply()
