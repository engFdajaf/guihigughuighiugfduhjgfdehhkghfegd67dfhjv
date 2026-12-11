# -*- coding: utf-8 -*-
from ..app import route, admin_panel, is_programmer
from .. import config


@route("• لوحة المصنع •", admin=True)
async def open_admin(c, m):
    await m.reply("- اهلا بك في لوحة المصنع\n- اختار من الأزرار :",
                  reply_markup=admin_panel(programmer=is_programmer(m.from_user.id)))
