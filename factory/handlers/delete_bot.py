# -*- coding: utf-8 -*-
from ..app import route, ikb
from .. import db


@route("• حذف بوت •")
async def delete_bot(c, m):
    bots = db.user_bots(m.from_user.id)
    if not bots:
        return await m.reply("- ليس لديك بوت، استخدم ( • صنع بوت • ) لإنشاء بوتك .")
    await m.reply("- اختار البوت اللي عايز تحذفه :", quote=True,
                  reply_markup=ikb([[(f"@{b['username']}", f"bot:del:{b['bot_id']}")] for b in bots]))
