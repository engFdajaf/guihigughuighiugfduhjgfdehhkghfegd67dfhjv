# -*- coding: utf-8 -*-
"""الهمسة بنافذة منبثقة: لما الهمسة توصل للشخص بيظهر له «فتح الهمسه» و«حذف الهمسه».

  • فتح الهمسه  -> نافذة (alert) فيها نص الهمسة، لصاحبها ومرسلها بس.
                  الهمسة الطويلة (اكتر من 200 حرف) او الميديا بتتفتح في خاص البوت زي الاول.
  • حذف الهمسه  -> بيمسح الهمسة والرسالة، للمرسل او المستلم او المطورين.
"""
import html as _hp_html
import re as _hp_re

HP_ALERT_LIMIT = 200          # حد تيليجرام لنص النافذة

HP_NOT_YOURS = "الهمسه مش ليك يعسل انت بتحب تحشر نفسك في الي مالكش فيه 😂♥"
HP_EXPIRED = "الهمسه دي انتهت او اتحذفت"


def hp_plain(data):
    """نص الهمسة كنص عادي (بدون اي تنسيق HTML) او None لو ميديا."""
    if data.get("file"):
        return None
    text = data.get("plain")
    if text is None:
        text = _hp_html.unescape(_hp_re.sub(r"<[^>]+>", "", str(data.get("text") or "")))
    return text


def hp_is_dev(uid, chat_id):
    try:
        return bool(dev_pls(uid, chat_id))
    except Exception:
        return False


async def hp_notify_snooper(c, q, data):
    """نفس تنبيه «الملقوف» القديم للمرسل والمستلم، مرة واحدة لكل شخص."""
    key = f"hms-snoop-{q.data.split(':', 1)[1]}-{q.from_user.id}"
    try:
        if wsdb.get(key):
            return
        wsdb.set(key, 1)
    except Exception:
        return
    for target, text in (
        (data.get("to"), "حاول شخص ملقوف فتح الهمسة الخاصة بك 😱"),
        (data.get("from"), "حاول شخص ملقوف فتح الهمسة التي قمت بإرسالها"),
    ):
        if not target:
            continue
        try:
            await c.send_message(
                target, f"{text}\n\n👤 الملقوف : [{q.from_user.first_name}](tg://user?id={q.from_user.id})",
                parse_mode=enums.ParseMode.MARKDOWN)
        except Exception:
            pass


@app.on_callback_query(filters.regex(r"^jkhms_(open|del):"), group=-7000)
async def jk_hms_callback(c, q):
    action, hid = q.data.split(":", 1)
    try:
        data = wsdb.get(f"hms-{hid}")
    except Exception:
        data = None
    if not data:
        await q.answer(HP_EXPIRED, show_alert=True)
        return q.stop_propagation()
    uid = q.from_user.id
    chat_id = q.message.chat.id if q.message else 0
    related = uid in (data.get("to"), data.get("from"))
    privileged = uid == PROGRAMMER_ID or hp_is_dev(uid, chat_id)

    if not (related or privileged):
        await q.answer(HP_NOT_YOURS, show_alert=True)
        if action == "jkhms_open":
            await hp_notify_snooper(c, q, data)
        return q.stop_propagation()

    if action == "jkhms_del":
        try:
            wsdb.delete(f"hms-{hid}")
        except Exception:
            pass
        await q.answer("تم حذف الهمسه ✅")
        try:
            await q.message.delete()
        except Exception:
            pass
        return q.stop_propagation()

    text = hp_plain(data)
    if text is not None and len(text) <= HP_ALERT_LIMIT:
        await q.answer(text, show_alert=True, cache_time=0)
    else:
        # ميديا او همسة طويلة: بتتفتح في خاص البوت (نفس مسار /start openhms القديم)
        try:
            await q.answer(url=f"t.me/{c.me.username}?start=openhms{hid}")
        except Exception:
            await q.answer("افتح خاص البوت واضغط start عشان تشوف الهمسه", show_alert=True)
    return q.stop_propagation()
