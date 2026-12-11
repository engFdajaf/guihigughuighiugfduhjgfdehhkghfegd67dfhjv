# -*- coding: utf-8 -*-
import os
from pyrogram.enums import ParseMode
from ..app import app, user_panel, is_admin, is_programmer, send_photo_styled, StyledKB
from .. import config, db, progphoto

K = "«"


async def _reply(m, txt, markup, parse_mode=None):
    """لو في صورة للمصنع تتبعت كصورة والنص كتعليق، ولو فشلت يرجع للنص العادي"""
    path = db.get("factory_photo_path", "")
    if path and os.path.isfile(path) and len(txt) <= 1000:
        try:
            if isinstance(markup, StyledKB):
                # نفس الصورة بس بكيبورد ملون (reply_photo العادي بيشيل الألوان)
                if await send_photo_styled(m.chat.id, path, txt, markup, parse_mode, reply_to=m.id):
                    return None
            kw = {"parse_mode": parse_mode} if parse_mode else {}
            return await m.reply_photo(path, caption=txt, reply_markup=markup, quote=True, **kw)
        except Exception as e:
            print(f"factory photo: {type(e).__name__}: {e}")
    kw = {"parse_mode": parse_mode} if parse_mode else {}
    return await m.reply(txt, reply_markup=markup, quote=True, **kw)


async def send_start(c, m):
    uid = m.from_user.id
    if is_programmer(uid):
        await progphoto.refresh(c)      # يحدّث صورة المبرمج المحفوظة للبوتات
    if is_admin(uid):
        # نفس شكل /start في بوتات السورس (لوحة المطور)
        english = db.get(f"lang:{uid}", "ar") == "en"
        rank = ("Source programmer" if is_programmer(uid) else "Developer") if english else ("مبرمج السورس" if is_programmer(uid) else "المطور")
        txt = (f"<b>{K} Hello {rank}\n{K} This is the source control panel.\n\n{K} Channel Source</b>" if english
               else f"<b>{K} هلا {rank}\n{K} هذه لوحة التحكم الخاصة بالسورس\n\n{K} Channel Source</b>")
        return await _reply(m, txt, user_panel(uid), ParseMode.HTML)
    english = db.get(f"lang:{uid}", "ar") == "en"
    txt = (f"- Welcome.\n- You are using {config.FACTORY_NAME} factory." if english
           else f"- مرحبا .\n- اهلا بك عزيزي في بوت {config.FACTORY_NAME} .")
    await _reply(m, txt, user_panel(uid))
