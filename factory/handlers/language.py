# -*- coding: utf-8 -*-
"""زر (- اللغه -): اختيار لغة المستخدم (بيتحفظ في الاعدادات)"""
from pyrogram import filters
from ..app import app, route, ikb, user_panel
from .. import db


@route("- اللغه -")
async def language(c, m):
    cur = db.get(f"lang:{m.from_user.id}", "ar")
    await m.reply(f"- اختار اللغه (الحالية : {'العربية' if cur == 'ar' else 'English'}) :",
                  reply_markup=ikb([[("العربية", "lang:ar"), ("English", "lang:en")]]))


@app.on_callback_query(filters.regex(r"^lang:(ar|en)$"))
async def set_lang(c, q):
    code = q.matches[0].group(1)
    db.put(f"lang:{q.from_user.id}", code)
    await q.answer("تم" if code == "ar" else "Done")
    await q.message.edit_text("- تم تعيين اللغه : العربية ." if code == "ar" else "- Language set to English .")
    await c.send_message(q.from_user.id,
                         "- لوحة المصنع بالعربية جاهزة." if code == "ar" else "- Factory menu updated to English.",
                         reply_markup=user_panel(q.from_user.id))
