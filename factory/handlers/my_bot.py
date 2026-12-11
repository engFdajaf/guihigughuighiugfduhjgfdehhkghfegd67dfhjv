# -*- coding: utf-8 -*-
import asyncio
from pyrogram import filters
from ..app import app, route, ikb, is_admin, _HTTP
from .. import config, db, runner, startcheck

ST = {"active": "شغال", "expired": "منتهي الاشتراك", "crashed": "متوقف بسبب خطأ", "stopped": "موقوف", "suspended": "موقوف من الادارة", "invalid": "التوكن غير صالح"}


def _state(b):
    if b.get("banned"):
        return "محظور"
    return "شغال" if runner.is_running(b["bot_id"]) else ST.get(b["status"], b["status"])


def bot_menu(b, admin=False):
    bid = b["bot_id"]
    rows = [[("تشغيل", f"bot:start:{bid}"), ("ايقاف", f"bot:stop:{bid}")],
            [("تحديث/ريستارت", f"bot:restart:{bid}"), ("سجل الاخطاء", f"bot:log:{bid}")],
            [("حذف البوت", f"bot:del:{bid}")]]
    return ikb(rows)


@route("• تحديث بوتي •")
async def update_bots(c, m):
    bots = db.user_bots(m.from_user.id)
    if not bots:
        return await m.reply("- ليس لديك بوت، استخدم ( • صنع بوت • ) لإنشاء بوتك .")
    for b in bots:
        off = startcheck.log_offset(b["bot_id"])
        ok, why = await asyncio.to_thread(runner.restart, b["bot_id"])
        if ok:
            ok, why = await asyncio.to_thread(startcheck.wait_ready_soft, b["bot_id"], off)
        await m.reply(f"{'تم تحديث' if ok else ('جاري تحديث' if ok is None else 'تعذر تحديث')} @{b['username']}" + ("" if ok else f"\n{why}"))


async def _done(q, bid, text, as_admin):
    """الادمن: نعدّل نفس رسالة اللوحة. صاحب البوت: رد عادي زي الاول."""
    if as_admin:
        from .admin2 import show_panel
        return await show_panel(q, bid, extra=text)
    return await q.message.reply(text[:3900])


async def _edit_colored(q, text, rows):
    """يعدّل نفس الرسالة بأزرار ملونة (style = success اخضر / danger احمر) عن طريق Bot API.
    لو فشل (او تيليجرام مش بيدعم الالوان) بيعدّل بأزرار عادية بدل ما يبعت رسالة جديدة."""
    import json

    def _post():
        markup = {"inline_keyboard": [[{"text": t, "callback_data": d, **({"style": st} if st else {})}
                                       for t, d, st in row] for row in rows]}
        res = _HTTP.post(f"https://api.telegram.org/bot{config.FACTORY_TOKEN}/editMessageText",
                         data={"chat_id": q.message.chat.id, "message_id": q.message.id, "text": text,
                               "reply_markup": json.dumps(markup, ensure_ascii=False)}, timeout=15).json()
        return res.get("ok") or "not modified" in str(res.get("description", ""))

    try:
        if await asyncio.to_thread(_post):
            return
    except Exception as e:
        print("colored edit error:", e, flush=True)
    await q.message.edit_text(text, reply_markup=ikb([[(t, d) for t, d, _ in row] for row in rows]))


@app.on_callback_query(filters.regex(r"^bot:(start|stop|restart|log|del|delok|delno):(\d+)$"))
async def bot_cb(c, q):
    act, bid = q.matches[0].group(1), int(q.matches[0].group(2))
    b = db.bot(bid)
    if not b or (b["owner_id"] != q.from_user.id and not is_admin(q.from_user.id)):
        return await q.answer("مش بوتك", show_alert=True)
    adm = is_admin(q.from_user.id)
    if act == "start":
        await q.answer("جاري التشغيل ...")
        off = startcheck.log_offset(bid)
        ok, why = await asyncio.to_thread(runner.start, bid)
        if ok:
            ok, why = await asyncio.to_thread(startcheck.wait_ready_soft, bid, off)
        return await _done(q, bid, "تم تشغيل البوت ✅" if ok else (why if ok is None else f"تعذر التشغيل:\n{why}"), adm)
    if act == "stop":
        await asyncio.to_thread(runner.stop, bid, "stopped")
        await q.answer("تم الايقاف")
        if adm:
            from .admin2 import show_panel
            await show_panel(q, bid, extra="تم الايقاف ⏹")
        return
    if act == "restart":
        await q.answer("جاري التحديث ...")
        off = startcheck.log_offset(bid)
        ok, why = await asyncio.to_thread(runner.restart, bid)
        if ok:
            ok, why = await asyncio.to_thread(startcheck.wait_ready_soft, bid, off)
        return await _done(q, bid, "تم التحديث ✅" if ok else (why if ok is None else f"تعذر التحديث:\n{why}"), adm)
    if act == "log":
        t = runner.tail_log(bid) or "مفيش سجل لسه."
        await q.answer()
        import html
        from pyrogram.enums import ParseMode
        if adm:
            from .admin2 import panel_text, _bot_admin_kb
            body = panel_text(b) + f"\n\n<pre>{html.escape(t[-2800:])}</pre>"
            try:
                return await q.message.edit_text(body, reply_markup=_bot_admin_kb(b), parse_mode=ParseMode.HTML)
            except Exception:
                return
        return await q.message.reply(f"<pre>{html.escape(t[-3500:])}</pre>", parse_mode=ParseMode.HTML)
    if act == "del":
        if b.get("protected") and not is_admin(q.from_user.id):
            return await q.answer("البوت ده محمي من الادارة، محدش يقدر يحذفه غيرهم.", show_alert=True)
        await q.answer()
        cancel = f"ab2o:{bid}" if adm else f"bot:delno:{bid}"
        txt = f"متأكد تحذف @{b['username']} ؟ مش هترجع."
        # نفس الرسالة بتتعدّل (مفيش رسالة جديدة): الغاء اخضر، احذف احمر
        return await _edit_colored(q, txt, [[("احذف", f"bot:delok:{bid}", "danger"), ("الغاء", cancel, "success")]])
    if act == "delno":
        await q.answer("تم الالغاء")
        return await q.message.edit_text("- تم الالغاء .")
    if act == "delok":
        await asyncio.to_thread(runner.delete, bid)
        await q.answer("تم الحذف")
        rid = getattr(q.message, "reply_to_message_id", None)
        if rid:      # جاي من زر «حذف بوت»: رسالة نتيجة واحدة بتقتبس رسالة المستخدم
            try:
                await q.message.delete()
            except Exception:
                pass
            try:
                return await c.send_message(q.message.chat.id, "✅ تم حذف بوتك بنجاح", reply_to_message_id=rid)
            except Exception:
                pass
        return await q.message.edit_text(f"تم حذف @{b['username']}")


@app.on_callback_query(filters.regex(r"^noop$"))
async def noop(c, q):
    await q.answer("تم الالغاء")
    await q.message.delete()
