# -*- coding: utf-8 -*-
"""القنوات: الادمن اللي ضاف البوت + «صلي على النبي وتبسم» في القناة.

  * لما البوت يتضاف ادمن في قناة (او يتضاف تاني) بنسجل مين الادمن اللي ضافه (`jk_chp_ctl_key`): هو ومالك القناة اللي بيأكدوا قفل/فتح الحماية
    (قفل الروابط وغيره)، ومنشوراتهم مابتتحذفش؛ والتحكم بيرجع للمالك لوحده لو الادمن ده اتنزل او مش معروف (راجع 38_channel_protection).
    لما البوت يتشال من القناة التسجيل بيتمسح.
  * اول ما البوت يتضاف ادمن في قناة بينزل فيها «صلي على النبي وتبسم ♥️✨» (محتاج صلاحية نشر الرسائل).
  * كتابة «.» لوحدها في القناة بترد بنفس الرسالة زي الجروبات.
"""
import time as _ca_tm
import threading as _ca_th

JK53_PRAYER = "<b>صلي على النبي وتبسم ♥️✨</b>"
JK53_DOT_LAST = {}


def jk53_say_prayer(c, cid, delay=1.0):
    try:
        if delay:
            _ca_tm.sleep(delay)
        c.send_message(cid, JK53_PRAYER, parse_mode=_enums.ParseMode.HTML)
    except Exception as e:
        print(f"jk53 prayer {cid}: {type(e).__name__}: {e}", flush=True)


@app.on_chat_member_updated(filters.channel, group=-3314)
def jk53_bot_membership(c, upd):
    try:
        new, old = upd.new_chat_member, upd.old_chat_member
        if not new or not getattr(new, "user", None) or new.user.id != c.me.id:
            return
        cid = upd.chat.id
        if new.status != ChatMemberStatus.ADMINISTRATOR:
            if new.status in (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED):
                r.delete(jk_chp_ctl_key(cid))
                JK_CHP_CTL_CACHE.pop(cid, None)
            return
        if old is not None and old.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER):
            return                                   # تعديل صلاحيات بس، مش اضافة جديدة
        actor = getattr(upd, "from_user", None)
        if actor and not actor.is_bot and actor.id != c.me.id:
            name = jk_chp_norm_name(f"{actor.first_name or ''} {actor.last_name or ''}")
            r.set(jk_chp_ctl_key(cid), f"{actor.id}|{name}")
            JK_CHP_CTL_CACHE.pop(cid, None)
        _ca_th.Thread(target=jk53_say_prayer, args=(c, cid), daemon=True).start()
    except Exception as e:
        print(f"jk53_bot_membership: {type(e).__name__}: {e}", flush=True)


@app.on_message(filters.channel & filters.text, group=-402)
def jk53_channel_dot(c, m):
    try:
        if (m.text or "").strip() != "." or getattr(m, "edit_date", None):
            return
        cid = m.chat.id
        now = _ca_tm.time()
        if now - JK53_DOT_LAST.get(cid, 0) < 2:
            return
        JK53_DOT_LAST[cid] = now
        if len(JK53_DOT_LAST) > 2000:
            JK53_DOT_LAST.clear()
        m.reply(JK53_PRAYER, quote=True, parse_mode=_enums.ParseMode.HTML)
        m.stop_propagation()
    except Exception as e:
        if type(e).__name__ == "StopPropagation":
            raise
        print(f"jk53_channel_dot: {type(e).__name__}: {e}", flush=True)
