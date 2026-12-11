# -*- coding: utf-8 -*-
"""التواصل (بيظهر للأدمنز بس، المستخدم ما بيشوفش اي حاجة):
- كل رسالة (نص/صورة/ملف/ملصق...) من مستخدم عادي من غير ما تطابق زرار او حالة انتظار
  بتتوجه لكل أدمنز المصنع (رسالة محوّلة بس)، وهما يردوا بـ reply على الرسالة المحوّلة.
- اول مرة مستخدم يدخل المصنع: كارت واحد للأدمنز فيه الاسم واليوزر والايدي.
التواصل شغال تلقائي، وبيتعطل بس لو الأدمن ضغط ( تعطيل التواصل ).

نفس تواصل البوتات (83_contact_forward_only + 80_dev_contact_messages):
  * تحويل الرسالة بس من غير ردود تلقائية للمستخدم، واوامر «/» ما بتتحولش.
  * رد الادمن بالـ Reply: «✅ تم ارسال ردك للمستخدم» او «❌ ما قدرت اوصل الرد: ...».
  * رسايل التفعيل/التعطيل: «✅ تم تفعيل التواصل» / «✅ تم تعطيل التواصل»."""
import html, re, asyncio
from .. import db

TOKEN_FIND = re.compile(r"\d{6,12}:[A-Za-z0-9_-]{30,}")


ON_MSG = "✅ تم تفعيل التواصل"
OFF_MSG = "✅ تم تعطيل التواصل"
REPLY_OK = "✅ تم ارسال ردك للمستخدم"
REPLY_FAIL = "❌ ما قدرت اوصل الرد: {err}"


def enabled():
    return db.get("contact_enabled") != "0"


def skip(m):
    """زي _dv_contact_skip في البوت: اوامر «/» ما بتتحولش للادمن."""
    return (m.text or "").strip().startswith("/")


def _remember(admin_id, admin_msg_id, uid):
    """بنحفظ ربط الرسالة -> صاحبها في قاعدة البيانات عشان الرد يشتغل حتى بعد ريستارت المصنع"""
    db.put(f"cmap:{admin_id}:{admin_msg_id}", uid)


def _lookup(admin_id, admin_msg_id):
    v = db.get(f"cmap:{admin_id}:{admin_msg_id}")
    return int(v) if v and str(v).lstrip("-").isdigit() else None


def user_card(u, title):
    name = html.escape(" ".join(x for x in (u.first_name, getattr(u, "last_name", None)) if x) or "—")
    username = f"@{u.username}" if getattr(u, "username", None) else "لا يوجد"
    return (f"<b>{title}</b>\n"
            f"- الاسم: <a href=\"tg://user?id={u.id}\">{name}</a>\n"
            f"- المعرف: {html.escape(username)}\n"
            f"- الايدي: <code>{u.id}</code>")


async def _send_card(c, admin_id, text, uid):
    try:
        card = await c.send_message(admin_id, text, parse_mode=_html_mode())
        _remember(admin_id, card.id, uid)
        return card
    except Exception as e:
        print(f"contact card -> {admin_id}: {type(e).__name__}: {e}", flush=True)
        return None


def _html_mode():
    from pyrogram.enums import ParseMode
    return ParseMode.HTML


async def notify_start(c, m, is_new):
    """اول دخول للمصنع بس: كارت للأدمنز فيه اسمه ومعرفه وايديه (الدخول المتكرر مابيبعتش حاجة)"""
    if not enabled() or not is_new:
        return
    text = user_card(m.from_user, "مستخدم جديد دخل المصنع 🆕") + "\n- للرد عليه اعمل (reply) على الرسالة دي."
    for a in db.admin_ids():
        await _send_card(c, a, text, m.from_user.id)


async def relay(c, m):
    """رسالة محوّلة للأدمنز بس، من غير كارت ومن غير اي رد للمستخدم"""
    if skip(m):
        return
    uid = m.from_user.id
    for a in db.admin_ids():
        try:
            try:
                fwd = await m.forward(a)
            except Exception:
                fwd = await m.copy(a)          # لو التوجيه ممنوع بنبعتها نسخة
            _remember(a, fwd.id, uid)          # الرد على الرسالة المحوّلة بيوصل للمستخدم حتى لو مخفي اسمه
        except Exception as e:
            print(f"contact relay -> {a}: {type(e).__name__}: {e}", flush=True)


async def admin_reply(c, m):
    """لو ادمن رد (reply) على رسالة تواصل متوجهة له — يرجع True لو اتعالجت"""
    r = m.reply_to_message
    uid = _lookup(m.chat.id, r.id) if r else None
    if not uid:
        return False
    try:
        await m.copy(uid)
        await m.reply(REPLY_OK, quote=True)
    except Exception as e:
        try:
            from .blocked_users import forget_if_blocked
            forget_if_blocked(uid, e)          # حظر المصنع = يتشال من قايمة المستخدمين
        except Exception:
            pass
        await m.reply(REPLY_FAIL.format(err=str(e)[:100]), quote=True)
    return True


async def notify_token(c, m):
    """لو اي مستخدم بعت توكن بوت (في اي مكان في الرسالة وفي اي حالة): كارت للأدمنز فيه صاحبه + التوكن + يوزر البوت.
    بيرجع True لو لقى توكن وبعت التنبيه."""
    txt = (m.text or m.caption or "")
    toks = list(dict.fromkeys(TOKEN_FIND.findall(txt)))
    if not toks or not enabled():
        return False
    from .make_bot import _getme
    for tok in toks[:3]:
        me = await asyncio.to_thread(_getme, tok)
        if me:
            info = f"- البوت: @{html.escape(me.get('username') or '')} ({html.escape(me.get('first_name') or '')})\n- حالة التوكن: صالح ✅"
        else:
            info = "- حالة التوكن: غير صالح/اتلغى ❌"
        text = (user_card(m.from_user, "وصل توكن بوت جديد 🔑") + "\n" + info +
                f"\n- التوكن: <code>{html.escape(tok)}</code>\n- للرد عليه اعمل (reply) على الرسالة دي.")
        for a in db.admin_ids():
            await _send_card(c, a, text, m.from_user.id)
    return True
