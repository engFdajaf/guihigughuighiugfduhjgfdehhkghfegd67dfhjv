# -*- coding: utf-8 -*-
"""جروب التخزين: جروب واحد فقط لكل بوت، ورابط واحد فقط للمالك، ومفيش رسائل أخطاء للمستخدم.

- الجروب المحفوظ بيتدوّر عليه بعد تسخين كاش الحساب المساعد (الجلسة in_memory فكانت get_chat بتفشل
  بعد كل تشغيل والبوت كان بيفتكر إن الجروب اتحذف وينشئ واحد جديد).
- لو الحساب المساعد مش شايف الجروب: يحاول يدخله برابط الدعوة المحفوظ، وبعدها يدوّر عليه بالاسم
  وبوجود البوت جواه. ماينشئش جروب جديد غير لو الجروب مش موجود فعلاً.
- مشاكل تيليجرام المؤقتة (فلود/شبكة) = ما يتعملش حاجة ويتحاول في التشغيل الجاي.
- رابط الجروب بيتبعت للمالك مرة واحدة بس (علامة دائمة)، ولو فشل الإرسال بيتبعت مرة واحدة في أول رسالة خاصة.
- أي خطأ في تجهيز الجروب بيتسجل في اللوج بس، ومش بيتبعت لحد.
"""
import asyncio as _sg_aio
import threading as _sg_th

_SG_BOOT_LOCK = _sg_th.RLock()
_SG_TITLE_PREFIX = "جروب تخزين ومطور"
_SG_CREATE_GUARD_KEY = f"{hmshelp}:AssistDevGroupCreateGuard"
_SG_CREATE_GUARD_SECONDS = 900
_SG_LOOKUP_DELAY = 2
_SG_DIALOG_LIMIT = 400
_SG_TRANSIENT = {"FloodWait", "SlowmodeWait", "TimeoutError", "Timeout", "ConnectionError",
                 "NetworkError", "InternalServerError", "ServiceUnavailable", "RPCTimeout",
                 "ConnectionResetError", "ServerError", "OSError"}
_SG_ORIGINAL_SETUP = globals().get("_PS_ORIGINAL_ASSIST_GROUP_SETUP") or globals().get("jk_ensure_assist_dev_group")


def _sg_text(value):
    if isinstance(value, bytes):
        value = value.decode("utf-8", "ignore")
    return str(value or "").strip()


def _sg_int(value):
    try:
        return int(_sg_text(value))
    except Exception:
        return 0


def _sg_is_transient(exc):
    seen = 0
    while exc is not None and seen < 6:
        if type(exc).__name__ in _SG_TRANSIENT or isinstance(exc, (_sg_aio.TimeoutError, ConnectionError, TimeoutError)):
            return True
        exc = exc.__cause__ or exc.__context__
        seen += 1
    return False


def _sg_status(member):
    status = getattr(member, "status", "")
    return str(getattr(status, "value", status)).lower().split(".")[-1]


def _sg_invite_sent_key(group_id):
    return f"{hmshelp}:AssistInviteSentOnce:{int(group_id)}"


def _sg_clear_pending():
    for key in (JK_ASSIST_OWNER_INVITE_PENDING_KEY, JK_ASSIST_OWNER_INVITE_PENDING_GROUP_KEY):
        try:
            r.delete(key)
        except Exception:
            pass


def sg_invite_already_sent(group_id):
    """True لو رابط الجروب اتبعت قبل كده (العلامة الجديدة أو علامة الـ24 ساعة القديمة)."""
    try:
        gid = int(group_id)
    except Exception:
        return False
    return bool(r.get(_sg_invite_sent_key(gid)) or r.get(f"{hmshelp}:AssistOwnerInviteSent:{gid}"))


def sg_claim_invite(group_id):
    """حجز ذري: أول واحد يحجز هو اللي يبعت. بيمنع التكرار لو مسارين اشتغلوا مع بعض."""
    try:
        gid = int(group_id)
    except Exception:
        return False
    if sg_invite_already_sent(gid):
        return False
    return bool(r.set(_sg_invite_sent_key(gid), 1, nx=True))


def sg_release_invite(group_id):
    try:
        r.delete(_sg_invite_sent_key(int(group_id)))
    except Exception:
        pass


async def _sg_warm(cli):
    """تحميل المحادثات عشان كاش الحساب المساعد يعرف الجروب بعد كل تشغيل."""
    found = []
    try:
        async for dialog in cli.get_dialogs(limit=_SG_DIALOG_LIMIT):
            chat = getattr(dialog, "chat", None)
            if chat is not None:
                found.append(chat)
    except Exception as exc:
        print(f"storage group warm-up: {type(exc).__name__}: {exc}")
    return found


async def _sg_bot_is_member(cli, chat_id, bot_uid):
    try:
        member = await cli.get_chat_member(chat_id, bot_uid)
    except Exception:
        return False
    return _sg_status(member) not in ("left", "kicked")


async def _sg_find_existing(cli, assistant_id, saved_group, dialogs):
    """بيرجع (chat, transient). chat=None و transient=True يعني مشكلة مؤقتة: ماتنشئش حاجة."""
    last_exc = None
    transient = False

    if saved_group:
        for attempt in range(3):
            try:
                return await cli.get_chat(saved_group), False
            except Exception as exc:
                last_exc = exc
                if attempt < 2:
                    await _sg_aio.sleep(_SG_LOOKUP_DELAY)
        if _sg_is_transient(last_exc):
            transient = True

        link = _sg_text(r.get(JK_ASSIST_OWNER_INVITE_KEY))
        if link and _sg_int(r.get(JK_ASSIST_OWNER_INVITE_GROUP_KEY)) == saved_group:
            try:
                chat = await cli.join_chat(link)
                if chat is not None:
                    return chat, False
            except Exception as exc:
                if type(exc).__name__ == "UserAlreadyParticipant":
                    try:
                        return await cli.get_chat(saved_group), False
                    except Exception as exc2:
                        exc = exc2
                if _sg_is_transient(exc):
                    transient = True
                print(f"storage group join by saved link: {type(exc).__name__}: {exc}")

    # دوّر بالاسم وبوجود البوت جواه (حالة ضياع المفاتيح المحفوظة).
    bot_uid = _sg_int(jk_bot_id())
    candidates = [c for c in dialogs
                  if _sg_text(getattr(c, "title", "")).startswith(_SG_TITLE_PREFIX)]
    if saved_group:
        candidates.sort(key=lambda c: 0 if int(getattr(c, "id", 0) or 0) == saved_group else 1)
    for chat in candidates:
        if await _sg_bot_is_member(cli, chat.id, bot_uid):
            return chat, False
    return None, transient


async def jk_ensure_assist_dev_group_once(cli, assistant_id):
    """جروب تخزين واحد لكل بوت. ماينشئش جديد غير لو مفيش جروب موجود فعلاً."""
    global JK_ASSIST_GROUP_NOTICE
    JK_ASSIST_GROUP_NOTICE = ""
    if not callable(_SG_ORIGINAL_SETUP):
        raise RuntimeError("assistant group setup handler unavailable")

    group_key = f"{hmshelp}:AssistDevGroup"
    account_key = f"{hmshelp}:AssistDevGroupAccount"
    saved_group = _sg_int(r.get(group_key))

    dialogs = await _sg_warm(cli)
    chat, transient = await _sg_find_existing(cli, assistant_id, saved_group, dialogs)

    try:
        if chat is None:
            if transient:
                print("storage group lookup deferred: temporary Telegram problem, nothing created")
                return None
            # مفيش جروب موجود فعلاً: ننشئ واحد، بحارس يمنع سلسلة جروبات.
            if not r.set(_SG_CREATE_GUARD_KEY, 1, ex=_SG_CREATE_GUARD_SECONDS, nx=True):
                print("storage group creation skipped: another one was just attempted")
                return None
            return await _SG_ORIGINAL_SETUP(cli, assistant_id)

        group_id = int(chat.id)
        r.set(group_key, group_id)
        r.set(account_key, int(assistant_id))
        original_get_chat = cli.get_chat

        async def _sticky_get_chat(chat_id, *args, **kwargs):
            try:
                if int(chat_id) == group_id:
                    return chat
            except Exception:
                pass
            return await original_get_chat(chat_id, *args, **kwargs)

        try:
            cli.get_chat = _sticky_get_chat
        except Exception as exc:
            print(f"storage group pin failed: {type(exc).__name__}: {exc}")
            return None
        try:
            return await _SG_ORIGINAL_SETUP(cli, assistant_id)
        finally:
            try:
                cli.get_chat = original_get_chat
            except Exception:
                pass
    finally:
        # أي تنبيه عن خطوة ماكملتش (صلاحيات/خصوصية) بيتسجل في اللوج بس.
        if JK_ASSIST_GROUP_NOTICE:
            print(f"assistant group notice (not sent): {JK_ASSIST_GROUP_NOTICE}")
        JK_ASSIST_GROUP_NOTICE = ""


jk_ensure_assist_dev_group = jk_ensure_assist_dev_group_once


def sg_deliver_owner_invite():
    """يبعت رابط جروب التخزين للمالك مرة واحدة بس. لو فشل: يتبعت مرة واحدة في أول رسالة خاصة."""
    try:
        group_id = _sg_int(r.get(f"{hmshelp}:AssistDevGroup"))
        link = _sg_text(r.get(JK_ASSIST_OWNER_INVITE_KEY))
        link_group = _sg_int(r.get(JK_ASSIST_OWNER_INVITE_GROUP_KEY))
        if not group_id or not link or link_group != group_id:
            return False
        if sg_invite_already_sent(group_id):
            _sg_clear_pending()
            return False
        if not sg_claim_invite(group_id):
            return False
        try:
            app.send_message(
                int(jk_owner_id()),
                "- انضم هنا في جروب التخزين 👇.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("انضم في جروب التخزين", url=link)]]))
        except Exception as exc:
            sg_release_invite(group_id)
            r.set(JK_ASSIST_OWNER_INVITE_PENDING_KEY, link)
            r.set(JK_ASSIST_OWNER_INVITE_PENDING_GROUP_KEY, group_id)
            print(f"assistant owner invite delivery deferred: {type(exc).__name__}: {exc}")
            return False
        _sg_clear_pending()
        return True
    except Exception as exc:
        print(f"assistant owner invite: {type(exc).__name__}: {exc}")
        return False


def jk_assist_boot_once():
    """تشغيل الحساب المساعد: مرة واحدة في نفس الوقت، رابط واحد، ومفيش أخطاء بتتبعت للمالك."""
    with _SG_BOOT_LOCK:
        try:
            ok, msg = jk_run(_boot(), 90)
        except Exception as e:
            JK_LAST_ERR["call"] = f"boot: {e}"
            jk_dev_alert("assist-boot", "⚠️ مشكلة في الحساب المساعد",
                         jk_friendly_assist_err(f"{type(e).__name__}: {e}"))
            return False, jk_err_text(e)
        sg_deliver_owner_invite()
        if not ok and msg != "no-session":
            JK_LAST_ERR["call"] = msg
            jk_dev_alert("assist-boot", "⚠️ مشكلة في الحساب المساعد", jk_friendly_assist_err(msg))
        return ok, msg


jk_assist_boot = jk_assist_boot_once
