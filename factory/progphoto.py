# -*- coding: utf-8 -*-
"""نسخة محفوظة من صورة مبرمج السورس: البوتات الفرعية بتستخدمها كآخر احتياطي
(لو المطور ما حطش صورة للبوت وما عندوش صورة في حسابه).
البوت الفرعي ممكن ما يقدرش يوصل لحساب المبرمج مباشرة، فالمصنع بيحفظها هنا."""
import os
from . import config

PATH = os.path.join(config.FACTORY_ASSETS_DIR, "programmer_photo.jpg")


async def refresh(client):
    """بيحدّث الصورة المحفوظة من حساب المبرمج. بيرجع True لو نجح (ولا بيرمي أخطاء)."""
    try:
        chat = await client.get_chat(config.PROGRAMMER_ID)
        if not chat.photo:
            return False
        tmp = PATH + ".tmp"
        path = await client.download_media(chat.photo.big_file_id, file_name=tmp)
        if path and os.path.isfile(path):
            os.replace(path, PATH)
            return True
    except Exception as e:
        print(f"programmer photo refresh: {type(e).__name__}: {e}", flush=True)
    return False
