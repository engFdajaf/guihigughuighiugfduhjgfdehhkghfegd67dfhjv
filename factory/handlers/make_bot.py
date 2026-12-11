# -*- coding: utf-8 -*-
import re, asyncio, time, requests, unicodedata, html
from pyrogram import Client, filters
from pyrogram.errors import SessionPasswordNeeded, MessageNotModified
from ..app import app, route, state_handler, set_state, clear_state, cancel_kb, user_panel, ikb, STATES
from .. import db, runner, config, startcheck, install_guard, phonelogin, started_card

TOKEN_RE = re.compile(r"^\d{6,12}:[A-Za-z0-9_-]{30,}$")
_ASSIST_LOGINS = {}
_FLOW = {}   # user_id -> (chat_id, message_id) : آخر رسالة بعتها المصنع في الخطوات
_REPLY_TO = {}   # user_id -> message_id : رسالة المستخدم اللي ردود المصنع بتقتبسها
DELETE_SECRETS = False   # False = التوكن وجلسة المساعد يفضلوا ظاهرين عشان الاقتباس يظهر (True = يتمسحوا والرد من غير اقتباس)
CHECKING_TOKEN = "جاري فحص التوكن ..🚦"
BAD_TOKEN = "التوكن غير صحيح 🚦"
STARTING_BOT = "جاري تشغيل البوت انتظر ....🚦"


def _fmt():
    try:
        from pyrogram.enums import ParseMode
        return ParseMode.HTML
    except Exception:
        return None


def _bold(text):
    """كل رسائل صنع البوت بخط عريض (HTML)؛ لو الـ parse mode مش متاح بتتبعت عادي."""
    pm = _fmt()
    if not pm:
        return text, {}
    return "<b>" + html.escape(text, quote=False) + "</b>", {"parse_mode": pm}


async def _send(c, uid, text, kb=None, reply_to=None):
    """رسالة جديدة كرد (اقتباس) على رسالة المستخدم؛ لو الرسالة اتمسحت بيبعتها من غير اقتباس."""
    text, kw = _bold(text)
    if reply_to:
        try:
            return await c.send_message(uid, text, reply_markup=kb, reply_to_message_id=reply_to, **kw)
        except Exception:
            pass
    return await c.send_message(uid, text, reply_markup=kb, **kw)


async def _show(c, uid, text, kb=None):
    """كل خطوة = رسالة جديدة بترد (اقتباس) على آخر رسالة بعتها المستخدم، زي شكل المصنع القديم."""
    msg = await _send(c, uid, text, kb, _REPLY_TO.get(uid))
    if msg:
        _FLOW[uid] = (msg.chat.id, msg.id)
    return msg


def _created_text(username, link):
    """الرسالة الوحيدة اللي بتظهر لصاحب البوت بعد الصنع (بتتعدل مكان رسالة «جاري تشغيل البوت»)."""
    lines = ["تم انشاء البوت بنجاح   🚦", "", f"يوزر البوت : @{username}"]
    if link:
        lines += ["هذه هي مجموعة للبوت", "يمكن من خلالها رؤيه سجل التشغيل", f"[ {link} ]"]
    return "\n".join(lines)


async def _finish_with_link(c, uid, reply_to, bid, username, since):
    """بيستنى رابط مجموعة البوت (بيتعمل بعد التشغيل بشوية) وبعدين يبعت رسالة النتيجة النهائية."""
    link = ""
    try:
        link = await asyncio.to_thread(started_card.wait_link, bid, since)
    except Exception as exc:
        print(f"make_bot link wait: {type(exc).__name__}: {exc}", flush=True)
    try:
        await _send(c, uid, _created_text(username, link), None, reply_to)
    except Exception as exc:
        print(f"make_bot final msg: {type(exc).__name__}: {exc}", flush=True)


async def _del(m):
    try:
        await m.delete()
    except Exception:
        pass


def _ascii_digits(value):
    out = []
    for ch in value:
        try:
            out.append(str(unicodedata.digit(ch)))
        except (TypeError, ValueError):
            if ch == "+":
                out.append(ch)
    return "".join(out)


SESSION_PROMPT = "قم بارسال كود الجلسة\n\nيمكنك استخراج جلسه من هذا الموقع\nhttps://elnqyb.shop/telegram/session"
BAD_SESSION = "كود الجلسة غير صحيح 🚦"


@state_handler("await_session")
async def got_session(c, m, data):
    uid = m.from_user.id
    session = (m.text or "").strip()
    if not install_guard.claim_user(uid):
        return await _del(m)
    try:
        await _got_session(c, m, data, uid, session)
    finally:
        install_guard.release_user(uid)


async def _got_session(c, m, data, uid, session):
    if DELETE_SECRETS:
        await _del(m)
    else:
        _REPLY_TO[uid] = m.id
    cli = None
    try:
        if len(session) < 100 or " " in session:
            raise ValueError("bad format")
        cli = Client(f"mk_assist_validate_{uid}", api_id=config.API_ID, api_hash=config.API_HASH,
                     session_string=session, in_memory=True)
        await cli.start()
        me = await cli.get_me()
        await cli.stop()
        cli = None
        if not me or getattr(me, "is_bot", False):
            raise ValueError("not a user session")
    except Exception as exc:
        # كود جلسة غلط من المستخدم = حاجة عادية ومتوقعة (بنرد عليه بـ«كود الجلسة غير صحيح»)، مش خطأ في السيرفر
        if not (isinstance(exc, ValueError) and str(exc) in ("bad format", "not a user session")):
            print(f"make_bot session check: {type(exc).__name__}: {exc}", flush=True)
        if cli is not None:
            try:
                await cli.stop()
            except Exception:
                pass
        return await _show(c, uid, BAD_SESSION + "\n\n" + SESSION_PROMPT)
    await _install(c, uid, data["token"], data["me"], session)


@app.on_message(filters.private & filters.text, group=-1)
async def maker_assist_cancel(c, m):
    text = (m.text or "").strip()
    if text not in ("• الغاء •", "/cancel"):
        return
    login = _ASSIST_LOGINS.pop(m.from_user.id, None) if m.from_user else None
    if login:
        try:
            await login["client"].disconnect()
        except Exception:
            pass
    if text == "/cancel" and m.from_user:
        clear_state(m.from_user.id)
        await m.reply("- تم الإلغاء .")
        m.stop_propagation()


def _getme(tok):
    try:
        j = requests.get(f"https://api.telegram.org/bot{tok}/getMe", timeout=10).json()
        return j.get("result") if j.get("ok") else None
    except Exception:
        return None


@route("• صنع بوت •")
async def make_bot(c, m):
    uid = m.from_user.id
    off_msg = f"- الصانع معطل حاليا تواصل مع المطور لتنصيب بوتك @{config.SUPPORT_USERNAME}"
    if db.get("maker_enabled", "1") != "1":
        return await m.reply(*_bold(off_msg)[:1], **_bold(off_msg)[1])
    p = db.effective_plan(uid)
    if not p:
        # وضع المصنع مدفوع: نفس رسالة تعطيل الصانع (التنصيب بيتم عن طريق المطور)
        return await m.reply(*_bold(off_msg)[:1], **_bold(off_msg)[1])
    if len(db.user_bots(uid)) >= p["max_bots"]:
        _t = f"- وصلت للحد الاقصى ({p['max_bots']} بوت).\n- احذف بوتك الاول لو عايز تصنع غيره ."
        return await m.reply(_bold(_t)[0], **_bold(_t)[1])
    set_state(uid, "await_token")
    _REPLY_TO[uid] = m.id
    await _show(c, uid, "ها ابعت الحاجه")
    await _show(c, uid, "• ارسل توكن البوت")


@state_handler("await_token")
async def got_token(c, m, data):
    uid = m.from_user.id
    tok = (m.text or "").strip()
    if not install_guard.claim_user(uid):      # توكن تاني وصل والأول لسه بيتنصّب: تجاهله
        return await _del(m)
    try:
        await _got_token(c, m, data, uid, tok)
    finally:
        install_guard.release_user(uid)


async def _got_token(c, m, data, uid, tok):
    if DELETE_SECRETS:
        await _del(m)                        # التوكن حساس (لو DELETE_SECRETS=True)
    else:
        _REPLY_TO[uid] = m.id                # الردود بتقتبس رسالة التوكن
    await _show(c, uid, CHECKING_TOKEN)      # «جاري فحص التوكن ..🚦» وبعدها رسالة النتيجة
    if not TOKEN_RE.match(tok):
        return await _show(c, uid, BAD_TOKEN, None)
    if tok == config.FACTORY_TOKEN:
        return await _show(c, uid, "- ده توكن المصنع نفسه!", None)
    me = await asyncio.to_thread(_getme, tok)
    if not me:
        return await _show(c, uid, BAD_TOKEN, None)
    bid = int(me["id"])
    old = db.bot(bid)
    if old and old["status"] != "deleted":
        from . import token_refresh
        if not token_refresh.can_manage(uid, old):
            return await _show(c, uid, "- البوت ده متسجل في المصنع باسم مستخدم تاني، كلم الدعم .", None)
        if install_guard.installed(bid, tok):      # متنصب وشغال بنفس التوكن: بلّغه بس من غير اعادة تشغيل
            clear_state(uid)
            _FLOW.pop(uid, None)
            return await _show(c, uid, install_guard.ALREADY_MSG)
        # نفس البوت بتوكن جديد (او البوت وقع): نحدّث التوكن وننضف الجلسة القديمة ونشغّله
        clear_state(uid)
        await token_refresh.refresh_existing(c, uid, old, tok, me, lambda t: _show(c, uid, t))
        _FLOW.pop(uid, None)
        return
    p = db.effective_plan(uid)
    if not p or len(db.user_bots(uid)) >= p["max_bots"]:
        clear_state(uid)
        _FLOW.pop(uid, None)
        return await _show(c, uid, "- الصانع معطل حاليا او وصلت للحد الاقصى .")
    set_state(uid, "await_session", token=tok, me=me)
    await _show(c, uid, SESSION_PROMPT)


async def _install(c, uid, tok, me, session):
    bid = int(me["id"])
    p = db.effective_plan(uid)
    if not p or len(db.user_bots(uid)) >= p["max_bots"]:
        clear_state(uid)
        _FLOW.pop(uid, None)
        return await _show(c, uid, "- الصانع معطل حاليا او وصلت للحد الاقصى .")
    if not install_guard.claim(bid):               # نفس البوت بيتنصّب دلوقتي من حد تاني
        clear_state(uid)
        _FLOW.pop(uid, None)
        return await _show(c, uid, "- البوت ده بيتنصّب دلوقتي، استنى ثواني .")
    started_at = time.time()
    started_card.quiet_on(bid)          # كارت التشغيل العام ما يتبعتش: الرسالة النهائية هنا هي الوحيدة
    ok, why = False, ""
    try:
        db.x("INSERT OR REPLACE INTO bots(bot_id,owner_id,token,username,name,status,created,assist_session) VALUES(?,?,?,?,?,'active',?,?)",
             (bid, uid, tok, me.get("username", ""), me.get("first_name", ""), time.time(), session))
        off = startcheck.log_offset(bid)
        await _show(c, uid, STARTING_BOT)
        ok, why = await asyncio.to_thread(runner.start, bid)
        if ok:
            ok, why = await asyncio.to_thread(startcheck.wait_ready, bid, off, startcheck.HARD_SECONDS)
    finally:
        started_card.quiet_off(bid)
        install_guard.release(bid)
    clear_state(uid)
    reply_to = _REPLY_TO.pop(uid, None)
    _FLOW.pop(uid, None)
    if not ok:
        await _send(c, uid, f"- البوت اتسجل بس ما اشتغلش: {why}"[:3900], None, reply_to)
        return
    username = me.get("username", "")
    asyncio.create_task(_finish_with_link(c, uid, reply_to, bid, username, started_at))   # الرابط بيوصل في الخلفية
