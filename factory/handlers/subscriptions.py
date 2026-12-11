# -*- coding: utf-8 -*-
"""اشتراكات مدفوعة بالأيام (للادمن بس): ايدي المستخدم + عدد الايام والمصنع يتعامل تلقائي.
- التفعيل/التجديد: db.grant (التجديد بيمدّ من تاريخ الانتهاء لو لسه فعال)
- قبل الانتهاء بـ 24 ساعة: تنبيه لصاحب البوت + الادمن (runner._expiry)
- عند الانتهاء: ايقاف بوتات المستخدم تلقائي، ويرجعوا يشتغلوا لوحدهم عند التجديد"""
import asyncio, time
from ..app import route, state_handler, set_state, clear_state, cancel_kb, admin_panel, fmt_time
from .. import db, runner, config

MAX_DAYS = 3650


FOREVER = {"دائم", "دايم", "دائما", "دائماً", "دايما", "للابد", "للأبد", "مدى الحياة", "forever"}


def is_forever(txt):
    return " ".join((txt or "").split()).strip().lower() in FOREVER


def _parse(txt):
    """'123456 30' -> (123456, 30) | '123456' -> (123456, None) | غير ذلك -> (None, None)"""
    parts = (txt or "").replace(",", " ").replace("،", " ").split()
    try:
        uid = int(parts[0])
    except Exception:
        return None, None
    if len(parts) == 1:
        return uid, None
    try:
        return uid, int(parts[1])
    except Exception:
        return None, None


async def grant_paid(c, admin_id, uid, days):
    exp = await asyncio.to_thread(db.grant, uid, "paid", days)
    await asyncio.to_thread(runner.enforce_user, uid)        # يشغّل/يعيد تشغيل بوتاته بالباقة المدفوعة
    # علامات التنبيه القديمة متتحسبش على التاريخ الجديد (التاريخ نفسه جزء من العلامة)
    try:
        await c.send_message(uid, f"تم تفعيل اشتراكك المدفوع لمدة {days} يوم ✅\n"
                                  f"ينتهي في: {fmt_time(exp)}\nبوتك شغال بكل المميزات تلقائي.")
        sent = "وتم اخطاره"
    except Exception:
        sent = "(ما قدرتش ابعتله — لازم يكون عمل /start للمصنع)"
    n = len(db.user_bots(uid))
    await c.send_message(admin_id, f"تم تفعيل اشتراك مدفوع للمستخدم {uid} لمدة {days} يوم {sent}.\n"
                                   f"- ينتهي: {fmt_time(exp)}\n- عدد بوتاته: {n}", reply_markup=admin_panel(admin_id == config.PROGRAMMER_ID))


@route("اشتراك مدفوع لمستخدم", admin=True)
async def sub_ask(c, m):
    set_state(m.from_user.id, "adm_sub_user")
    await m.reply("- ابعت ايدي المستخدم وعدد الايام في رسالة واحدة\n- مثال: 123456789 30\n- او ابعت الايدي لوحده وهسألك عن الايام :",
                  reply_markup=cancel_kb())


@state_handler("adm_sub_user")
async def sub_user(c, m, data):
    uid, days = _parse(m.text)
    if uid is None:
        return await m.reply("- ابعت ايدي رقمي، او ايدي + ايام (مثال: 123456789 30).")
    if days is None:
        set_state(m.from_user.id, "adm_sub_days", target=uid)
        return await m.reply(f"- المستخدم {uid}\n- ابعت عدد ايام الاشتراك (مثال: 30) :", reply_markup=cancel_kb())
    await _finish(c, m, uid, days)


@state_handler("adm_sub_days")
async def sub_days(c, m, data):
    try:
        days = int((m.text or "").strip())
    except Exception:
        return await m.reply("- ابعت عدد ايام رقمي.")
    await _finish(c, m, data["target"], days)


async def _finish(c, m, uid, days):
    if not 1 <= days <= MAX_DAYS:
        return await m.reply(f"- عدد الايام لازم يكون من 1 الى {MAX_DAYS}.")
    clear_state(m.from_user.id)
    await grant_paid(c, m.from_user.id, uid, days)


@route("الغاء اشتراك مستخدم", admin=True)
async def unsub_ask(c, m):
    set_state(m.from_user.id, "adm_unsub")
    await m.reply("- ابعت ايدي المستخدم اللي عايز تلغي اشتراكه المدفوع :", reply_markup=cancel_kb())


@state_handler("adm_unsub")
async def unsub_do(c, m, data):
    uid, _ = _parse(m.text)
    if uid is None:
        return await m.reply("- ابعت ايدي رقمي.")
    clear_state(m.from_user.id)
    if not db.one("SELECT 1 FROM subs WHERE user_id=?", (uid,)):
        return await m.reply("- المستخدم ده مالوش اشتراك.", reply_markup=admin_panel(m.from_user.id == config.PROGRAMMER_ID))
    await asyncio.to_thread(db.revoke, uid)
    await asyncio.to_thread(runner.enforce_user, uid)
    await m.reply(f"تم الغاء اشتراك {uid}.", reply_markup=admin_panel(m.from_user.id == config.PROGRAMMER_ID))


@route("المشتركين", admin=True)
async def subs_list(c, m):
    now = time.time()
    rows = db.q("SELECT * FROM subs ORDER BY expires_at")
    live = [r for r in rows if (r["expires_at"] or 0) > now]
    dead = [r for r in rows if (r["expires_at"] or 0) <= now]
    forever = db.q("SELECT username, owner_id FROM bots WHERE force_paid=1 AND status!='deleted'")
    if not rows and not forever:
        return await m.reply("- مفيش مشتركين لسه.")
    lines = [f"المشتركين الفعالين ({len(live)}):"]
    for r in live[:40]:
        u = db.one("SELECT username FROM users WHERE id=?", (r["user_id"],))
        un = f" @{u['username']}" if u and u["username"] else ""
        left = r["expires_at"] - now
        lines.append(f"• {r['user_id']}{un} — باقي {int(left // 86400)} يوم و{int(left % 86400 // 3600)} ساعة")
    if len(live) > 40:
        lines.append(f"... و{len(live) - 40} تاني")
    if dead:
        lines.append(f"\nمنتهين ({len(dead)}):")
        for r in dead[-15:]:
            lines.append(f"• {r['user_id']} — انتهى {fmt_time(r['expires_at'])}")
    if forever:
        lines.append(f"\nبوتات دائمة ({len(forever)}):")
        for b in forever[:30]:
            lines.append(f"• @{b['username']} — المالك {b['owner_id']}")
    await m.reply("\n".join(lines)[:3900])


# ---------------------------------------------------------------- اشتراك بوت معيّن: دائم او بالايام
@route("اشتراك بوت", admin=True)
async def botsub_ask(c, m):
    set_state(m.from_user.id, "adm_botsub_bot")
    await m.reply("- ابعت توكن البوت او معرفه :", reply_markup=cancel_kb())


@state_handler("adm_botsub_bot")
async def botsub_bot(c, m, data):
    b = db.find_bot((m.text or "").strip())
    if not b:
        return await m.reply("- مفيش بوت بالتوكن/المعرف ده.")
    set_state(m.from_user.id, "adm_botsub_dur", bot_id=b["bot_id"])
    await m.reply(f"- البوت @{b['username']} (المالك {b['owner_id']})\n"
                  "- ابعت ( دائم ) لو هيشتغل دايما من غير انتهاء\n"
                  "- او ابعت عدد الايام (مثال: 30) :", reply_markup=cancel_kb())


@state_handler("adm_botsub_dur")
async def botsub_dur(c, m, data):
    b = db.bot(data["bot_id"])
    if not b:
        clear_state(m.from_user.id)
        return await m.reply("- البوت مش موجود.")
    kb = admin_panel(m.from_user.id == config.PROGRAMMER_ID)
    txt = (m.text or "").strip()
    if is_forever(txt):
        clear_state(m.from_user.id)
        db.x("UPDATE bots SET force_paid=1 WHERE bot_id=?", (b["bot_id"],))
        await asyncio.to_thread(runner.restart, b["bot_id"])
        return await m.reply(f"@{b['username']} بقى مدفوع دايم (من غير انتهاء) وشغال بكل المميزات.", reply_markup=kb)
    try:
        days = int(txt)
    except Exception:
        return await m.reply("- ابعت ( دائم ) او عدد ايام رقمي.")
    if not 1 <= days <= MAX_DAYS:
        return await m.reply(f"- عدد الايام لازم يكون من 1 الى {MAX_DAYS}.")
    clear_state(m.from_user.id)
    was_forever = bool(b.get("force_paid"))
    if was_forever:
        db.x("UPDATE bots SET force_paid=0 WHERE bot_id=?", (b["bot_id"],))
    await grant_paid(c, m.from_user.id, b["owner_id"], days)
    if was_forever:
        await m.reply(f"@{b['username']} اتحول من دايم لاشتراك {days} يوم (الاشتراك على حساب المالك {b['owner_id']}).")
