# -*- coding: utf-8 -*-
"""تنفيذ حدود رتبة المدير وفحوص صلاحيات Telegram قبل أوامر التقييد."""

import html as _rp_html
import re as _rp_re
import threading as _rp_threading
import time as _rp_time

_RP_TTL = 15.0
_RP_MEMBER_CACHE = {}
_RP_CACHE_LOCK = _rp_threading.RLock()
_RP_NOTICE_AT = {}
_RP_NOTICE_LOCK = _rp_threading.RLock()
_RP_HANDLER_GROUP = -2000000000000000000

# الكتم (كتم / الغاء الكتم / رفع الكتم / مسح المكتومين) مش هنا: الكتم بيشتغل لأي ادمن
# بأي صلاحيات (علامة داخلية + مسح الرسائل، من غير تقييد تليجرام).
# الحظر والطرد والتقييد وفكهم بس هما اللي محتاجين صلاحية «حظر الأعضاء» (can_restrict_members).
_RP_RESTRICT_COMMANDS = (
    "مسح المحظورين", "مسح المقيدين",
    "الغاء الحظر", "إلغاء الحظر", "رفع الحظر",
    "الغاء التقييد", "إلغاء التقييد", "رفع القيود",
    "طرد البوتات", "اطردني", "اطرد", "احظر",
    "طرد", "حظر", "تقييد",
)

_RP_ADMIN_PREFIXES = (
    "رفع", "تنزيل", "ترقية", "انزال", "طرد", "اطرد", "احظر", "حظر", "تقييد", "كتم",
    "الغاء", "إلغاء", "رفع القيود", "قفل", "اقفل", "غلق", "فتح", "افتح", "تفعيل", "تعطيل",
    "منع", "مسح", "حذف", "اضافة", "إضافة", "ضيف", "تعديل", "تعيين", "وضع",
    "تحذير", "مسح التحذيرات", "تصفية", "كتم عام", "حظر عام", "ردود السورس",
    "تفعيل ردود السورس", "تعطيل ردود السورس", "تفعيل الذكاء الاصطناعي", "تعطيل الذكاء الاصطناعي",
    "تفعيل الموسيقى", "تعطيل الموسيقى",
    "ايقاف التاك", "إيقاف التاك", "رفع مطور", "تنزيل مطور", "رفع ادمن", "تنزيل ادمن",
    "تشغيل مخصص", "شغل مخصص", "تاك", "@all", "نقل", "تنظيف",
)

_RP_MUSIC_WORDS = {
    "ايقاف مؤقت", "مؤقت", "وقف مؤقت", "استكمال", "كمل", "استمرار",
    "تخطي", "التالي", "ايقاف", "انهاء", "وقف", "اسكت", "القائمة", "قائمة التشغيل",
}
_RP_MUSIC_SETTINGS = {"تشغيل مخصص", "تفعيل الموسيقى", "تعطيل الموسيقى", "المكالمات النشطه"}


def _rp_normalize(value):
    text = str(value or "").replace("ـ", "").replace("\u200b", "").strip()
    text = text.translate(str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي"}))
    text = " ".join(text.split())
    candidates = []
    try:
        candidates.append(str(get_bot_name() or "").strip())
    except Exception:
        pass
    candidates.append(str(globals().get("botUsername", "") or "").strip())
    for candidate in candidates:
        if not candidate:
            continue
        for prefix in (candidate, "@" + candidate.lstrip("@")):
            if text.lower().startswith(prefix.lower() + " "):
                text = text[len(prefix):].strip()
                break
    if text.startswith("/"):
        command, _, rest = text[1:].partition(" ")
        command = command.split("@", 1)[0]
        text = (command + (" " + rest if rest else "")).strip()
    return text


def _rp_status_is(member, wanted):
    status = getattr(member, "status", None)
    status_enum = globals().get("ChatMemberStatus")
    try:
        if status_enum is not None and status == getattr(status_enum, wanted):
            return True
    except Exception:
        pass
    return str(status or "").lower().split(".")[-1] == wanted.lower()


def _rp_member(c, chat_id, user_id):
    key = (int(chat_id), int(user_id))
    now = _rp_time.monotonic()
    with _RP_CACHE_LOCK:
        cached = _RP_MEMBER_CACHE.get(key)
        if cached and now - cached[0] < _RP_TTL:
            return cached[1], None
    try:
        member = c.get_chat_member(int(chat_id), int(user_id))
    except Exception as exc:
        return None, exc
    with _RP_CACHE_LOCK:
        _RP_MEMBER_CACHE[key] = (_rp_time.monotonic(), member)
    return member, None


def _rp_has_restrict(member):
    if _rp_status_is(member, "OWNER"):
        return True
    if not _rp_status_is(member, "ADMINISTRATOR"):
        return None
    privileges = getattr(member, "privileges", None)
    return bool(getattr(privileges, "can_restrict_members", False))


def _rp_manager_only(user_id, chat_id):
    try:
        if not r.get(f"{chat_id}:rankMOD:{user_id}{hmshelp}"):
            return False
        # لا نقيّد المالك والمطورين الأعلى إذا وُجد لهم مفتاح رتبة قديم.
        return not bool(owner_pls(user_id, chat_id))
    except Exception:
        return False


def _rp_self_promo_attempt(c, message, text):
    """True only when a raise-admin command targets its own sender."""
    normalized = _rp_normalize(text)
    match = _rp_re.fullmatch(r"رفع\s+(?:ادمن|مشرف)(?:\s+(@[A-Za-z0-9_]{3,}|\d{5,}))?", normalized,
                             flags=_rp_re.IGNORECASE)
    if not match or not getattr(message, "from_user", None):
        return False
    uid = int(message.from_user.id)
    target = match.group(1)
    if target:
        if target.isdigit():
            return int(target) == uid
        username = str(getattr(message.from_user, "username", "") or "").lstrip("@").lower()
        if username and target.lstrip("@").lower() == username:
            return True
        try:
            return int(c.get_chat(target).id) == uid
        except Exception:
            return False
    replied = getattr(message, "reply_to_message", None)
    replied_user = getattr(replied, "from_user", None)
    return bool(replied_user and int(replied_user.id) == uid)


def _rp_self_promo_allowed(user_id):
    """Only the source programmer or the owner of a paid bot can self-promote."""
    try:
        if int(user_id) == int(globals().get("PROGRAMMER_ID") or 0):
            return True
        config = globals().get("RUNTIME_CONFIG") or {}
        return (str(config.get("plan") or "").lower() == "paid"
                and int(user_id) == int(config.get("owner_id") or 0))
    except Exception:
        return False

def _rp_is_bot_developer(user_id):
    """True only for the owner (developer) of this bot."""
    try:
        cfg = globals().get("RUNTIME_CONFIG") or {}
        owner = int(cfg.get("owner_id") or 0) or _rp_bot_owner_id()
        return bool(owner and int(user_id) == int(owner))
    except Exception:
        return False


def _rp_free_dev_self_promo_notice(c, message):
    """Show the paid-plan notice only to a bot developer, never to regular users."""
    text = ("الترقية الذاتية إلى ادمن متاحة لمالك البوت المدفوع فقط.\n\n"
            "هاذه الميزة في الوضع المدفوع، اشترك مع مبرمج السورس ♥")
    try:
        photo_fn = globals().get("jk_user_photo")
        photo = photo_fn(c, PROGRAMMER_ID) if callable(photo_fn) else None
    except Exception:
        photo = None
    try:
        url = jk_dev_url() if callable(globals().get("jk_dev_url")) else SOURCE_DEV_URL
    except Exception:
        url = str(globals().get("SOURCE_DEV_URL") or "https://t.me/T4_4C")
    try:
        markup = InlineKeyboardMarkup([[InlineKeyboardButton(
            "اشترك مع مبرمج السورس", url=url)]])
        if photo:
            return message.reply_photo(photo, caption=text, quote=True, reply_markup=markup)
        return message.reply(text, quote=True, reply_markup=markup)
    except Exception:
        return message.reply(text, quote=True)


def _rp_is_music_command(text, message):
    t = _rp_normalize(text)
    if t in _RP_MUSIC_SETTINGS:
        return False
    if t in _RP_MUSIC_WORDS:
        return True
    first, sep, rest = t.partition(" ")
    if first in ("شغل", "تشغيل", "فيد", "فيديو"):
        return bool(rest.strip()) or bool(getattr(message, "reply_to_message", None))
    return False


def _rp_is_local_mute(text, message):
    t = _rp_normalize(text)
    if t == "كتم":
        return True
    return bool(_rp_re.fullmatch(r"كتم\s+(?:@\w{4,}|\d{5,})", t))


def _rp_is_admin_command(text):
    t = _rp_normalize(text)
    if not t:
        return False
    if t.startswith("/"):
        return True
    first = t.split(" ", 1)[0]
    for prefix in _RP_ADMIN_PREFIXES:
        if t == prefix or t.startswith(prefix + " "):
            return True
    return first in {"رفع", "تنزيل", "ترقية", "انزال", "اطرد", "احظر", "طرد", "حظر", "تقييد", "كتم",
                     "الغاء", "إلغاء", "قفل", "اقفل", "غلق", "فتح", "افتح", "تفعيل", "تعطيل", "منع",
                     "مسح", "حذف", "اضافة", "إضافة", "ضيف", "تعديل", "تعيين", "وضع", "تحذير", "تصفية"}


def _rp_is_programmer(user_id):
    """True only for the source programmer (full control over everyone)."""
    try:
        programmer = int(globals().get("PROGRAMMER_ID") or globals().get("JK_PROG_ID") or 0)
        return bool(programmer and int(user_id) == programmer)
    except Exception:
        return False


def _rp_bot_owner_id():
    try:
        configured = (r.get(f"{hmshelp}botowner") or globals().get("owner_id")
                      or (globals().get("RUNTIME_CONFIG") or {}).get("owner_id"))
        return int(configured) if configured else 0
    except Exception:
        return 0


def _rp_is_owner_action(text):
    t = _rp_normalize(text)
    if not t:
        return False
    target = r"(?:@[A-Za-z0-9_]{4,}|\d{5,})"

    # الإهانات والأوامر المؤذية فقط؛ لا نحجب ألعاب المجموعة ولا أوامر الإعدادات.
    insult = r"(?:تف|تفل|سب|سبه|شتم|اشتم|لعن|اهانه|اهين|إهانة)"
    if _rp_re.fullmatch(rf"{insult}(?:\s+{target})?", t):
        return True

    moderation = r"(?:طرد|اطرد|حظر|احظر|كتم|اكتم|تقييد|قيد|kick|ban|mute|restrict)"
    if _rp_re.fullmatch(rf"{moderation}(?:\s+{target})?", t, flags=_rp_re.IGNORECASE):
        return True

    # رتب الإهانة فقط. «كيكه» و«عسل» وباقي الرتب والألعاب تظل متاحة لصاحب البوت.
    abusive_ranks = r"(?:زق|نصاب|حمار|بقره|بقرة|كلب|قرد|تيس|ثور|دجاجه|دجاجة|خروف|خاروف)"
    return bool(_rp_re.fullmatch(rf"(?:رفع|ارفع)\s+{abusive_ranks}(?:\s+{target})?", t))


def _rp_targets_id(c, message, text, protected_id):
    if not protected_id:
        return False
    replied = getattr(message, "reply_to_message", None)
    replied_user = getattr(replied, "from_user", None) if replied else None
    if replied_user and int(getattr(replied_user, "id", 0) or 0) == protected_id:
        return True
    normalized = _rp_normalize(text)
    if _rp_re.search(rf"(?<!\d){protected_id}(?!\d)", normalized):
        return True
    for entity in getattr(message, "entities", None) or ():
        try:
            mentioned = getattr(entity, "user", None)
            if mentioned and int(mentioned.id) == protected_id:
                return True
        except Exception:
            pass
    for username in set(_rp_re.findall(r"(?<![\w])@[A-Za-z0-9_]{4,}", normalized)):
        try:
            target = c.get_chat(username)
            if int(getattr(target, "id", 0) or 0) == protected_id:
                return True
        except Exception:
            continue
    return False


def _rp_targets_bot_owner(c, message, text):
    owner = _rp_bot_owner_id()
    return bool(owner and _rp_is_owner_action(text)
                and _rp_targets_id(c, message, text, owner))


def _rp_targets_source_programmer(c, message, text):
    try:
        programmer = int(globals().get("PROGRAMMER_ID") or globals().get("JK_PROG_ID") or 0)
    except Exception:
        programmer = 0
    return bool(programmer and _rp_is_owner_action(text)
                and _rp_targets_id(c, message, text, programmer))


def _rp_callback_targets_bot_owner(data):
    owner = _rp_bot_owner_id()
    value = str(data or "")
    if not owner:
        return False
    # هذه الأزرار تحمل هوية الهدف صراحةً. لا تفحص أزرار لوحة المالك
    # مثل admin+<uid> وjkm:* لأن uid فيها هو صاحب الزر لا هدف الإجراء.
    target_id = None
    match = _rp_re.fullmatch(r"(?:noVER|yesVER):(\d+)", value)
    if match:
        target_id = int(match.group(1))
    else:
        match = _rp_re.fullmatch(r"jkact:(?:unban|unmute|unrestrict):(-?\d+):(\d+)", value)
        if match:
            target_id = int(match.group(2))
    return target_id == owner


def _rp_restrict_action(text):
    t = _rp_normalize(text)
    for action in sorted(_RP_RESTRICT_COMMANDS, key=len, reverse=True):
        if t == action or t.startswith(action + " "):
            return action
    return None


def _rp_is_admin_callback(data):
    value = str(data or "")
    blocked_prefixes = (
        "jkact:", "noVER:", "yesVER:", "jkp:e:", "jkp:t:", "jkp:s:", "jkap:",
        "jkch:e:", "jkch:t:", "jkch:s:", "jkchc:", "unmute_", "clear_warns_",
        "admin+", "gowner+", "mod+", "owner+", "pre+", "settings", "create", "delAdminMSG",
    )
    if value.startswith(blocked_prefixes):
        return True
    if value.startswith("jkm:"):
        action = value.split(":", 2)[1:2]
        return bool(action and action[0] in {"tg", "es"})
    return False


def _rp_actor_notice(message, action, reason):
    try:
        user = getattr(message, "from_user", None)
        if user:
            name = _rp_html.escape(str(getattr(user, "first_name", "") or getattr(user, "id", "مستخدم")))
            mention = f'<a href="tg://user?id={int(user.id)}">{name}</a>'
        else:
            mention = "مستخدم"
        # رسالتين قصيرتين بس (زي بوت النقيب): البوت مش واخد صلاحية / العضو (الادمن) مش واخد صلاحية
        parse_mode = None
        if "البوت" in reason:
            uname = str(globals().get("botUsername") or "")
            if not uname:
                try:
                    uname = message._client.me.username or ""
                except Exception:
                    uname = ""
            uname = uname.lstrip("@")
            if uname:
                text = f'<a href="https://t.me/{uname}">لا املك الصلاحيه لفعل هذا ✨</a>'
                parse_mode = "html"
            else:
                text = "لا املك الصلاحيه لفعل هذا ✨"
        else:
            text = "انت لا تملك الصلاحيه لفعل هذا ✨"
        key = (int(message.chat.id), int(getattr(user, "id", 0) or 0), action, reason)
        now = _rp_time.monotonic()
        with _RP_NOTICE_LOCK:
            if now - _RP_NOTICE_AT.get(key, 0) < 3.0:
                return
            _RP_NOTICE_AT[key] = now
        if parse_mode:
            message.reply(text, quote=True, parse_mode=parse_mode, disable_web_page_preview=True)
        else:
            message.reply(text, quote=True)
    except Exception as exc:
        print(f"role policy notice failed: {type(exc).__name__}: {exc}", flush=True)


def _rp_deny_callback_notice(callback, text):
    try:
        callback.answer(text, show_alert=True)
    except Exception:
        pass
    try:
        if getattr(callback, "message", None):
            callback.message.reply(text, quote=True)
    except Exception:
        pass


def _rp_check_restrict_command(c, message, action):
    """تحديث صلاحية صاحب الأمر والبوت عند كل عملية حساسة، بحد كاش 15 ثانية.

    الترتيب (زي البوت التاني): البوت الاول — لو البوت مش واخد صلاحية «حظر الاعضاء» هو اللي يرد على نفسه
    «لا املك الصلاحيه لفعل هذا ✨» (مش يلوم اللي كتب الامر). بعدها بس بنفحص صلاحية الادمن اللي كتب الامر.
    مبرمج السورس بيتحكم في كل حاجة: مفيش فحص على صلاحياته (حتى لو ادمن عادي في الجروب)، وفحص البوت بس هو اللي ممكن يرد.
    """
    uid = getattr(getattr(message, "from_user", None), "id", None)
    cid = getattr(getattr(message, "chat", None), "id", None)
    if not uid or not cid:
        return False

    try:
        bot_id = int(c.me.id)
    except Exception:
        bot_id = 0
    if not bot_id:
        _rp_actor_notice(message, action, "تعذر التحقق من صلاحيات البوت")
        return True
    bot_member, bot_error = _rp_member(c, cid, bot_id)
    if bot_error or bot_member is None or _rp_has_restrict(bot_member) is not True:
        _rp_actor_notice(message, action, "البوت لا يملك حاليًا صلاحية حظر وتقييد الأعضاء")
        return True

    if _rp_is_programmer(uid):
        return False
    actor, actor_error = _rp_member(c, cid, uid)
    if actor_error or actor is None:
        _rp_actor_notice(message, action, "تعذر التحقق من صلاحيات منفذ الأمر")
        return True
    actor_restrict = _rp_has_restrict(actor)
    if actor_restrict is False:
        _rp_actor_notice(message, action, "صلاحياته الحالية لا تتضمن حظر أو تقييد الأعضاء")
        return True
    return False


@app.on_message(filters.group & (filters.text | filters.caption), group=_RP_HANDLER_GROUP)
def _rp_group_message_guard(c, m):
    try:
        if not m.from_user or getattr(m.from_user, "is_bot", False):
            return
        text = getattr(m, "text", None) or getattr(m, "caption", None) or ""
        # مبرمج السورس يتحكم في أي حد، فحماية صاحب البوت ما بتسري عليه.
        if not _rp_is_programmer(m.from_user.id):
            if _rp_targets_source_programmer(c, m, text):
                m.reply("خخخخ انت هتهزر ده مبرمج السورس ممكن يركبنا 😭", quote=True)
                m.stop_propagation()
                return
            if _rp_targets_bot_owner(c, m, text):
                m.reply("بسكخ ده مطور البوت روح العب بعيد 😂😂", quote=True)
                m.stop_propagation()
                return
        if (_rp_self_promo_attempt(c, m, text)
                and not _rp_self_promo_allowed(m.from_user.id)):
            # الاشعار لمطور (مالك) البوت فقط؛ اي عضو تاني يتجاهله البوت تماما بدون اي رد.
            if _rp_is_bot_developer(m.from_user.id):
                _rp_free_dev_self_promo_notice(c, m)
            m.stop_propagation()
            return
        action = _rp_restrict_action(text)
        if (action and not (_rp_is_programmer(m.from_user.id)
                            and _rp_normalize(text).startswith("كتم ادمن"))
                and _rp_check_restrict_command(c, m, action)):
            m.stop_propagation()
            return

        if _rp_manager_only(m.from_user.id, m.chat.id):
            pending_key = f"{m.chat.id}:jkWelcomeSet:{m.from_user.id}:{hmshelp}"
            if r.get(pending_key):
                r.delete(pending_key)
                m.reply("تم إلغاء إعداد الترحيب المعلق؛ رتبة المدير لا تسمح بتعديل الترحيب.", quote=True)
                m.stop_propagation()
                return
            if _rp_is_music_command(text, m) or _rp_is_local_mute(text, m):
                return
            if _rp_is_admin_command(text):
                m.reply("صلاحية المدير محدودة بأوامر تشغيل الموسيقى وإيقافها والتحكم بها، وبكتم أعضاء المجموعة فقط.", quote=True)
                m.stop_propagation()
                return
    except Exception as exc:
        if type(exc).__name__ == "StopPropagation":
            raise
        print(f"role policy message guard: {type(exc).__name__}: {exc}", flush=True)


@app.on_callback_query(group=_RP_HANDLER_GROUP)
def _rp_callback_guard(c, cq):
    try:
        data = str(getattr(cq, "data", "") or "")
        message = getattr(cq, "message", None)
        chat_id = getattr(getattr(message, "chat", None), "id", None)
        user_id = getattr(getattr(cq, "from_user", None), "id", None)
        if not chat_id or not user_id:
            return
        if not _rp_is_programmer(user_id) and _rp_callback_targets_bot_owner(data):
            _rp_deny_callback_notice(cq, "بسكخ ده مطور البوت روح العب بعيد 😂😂")
            cq.stop_propagation()
            return

        # يظل المدير قادرًا على فتح قوائم المساعدة والألعاب، لكن لا يغيّر إعدادات أو رتبًا.
        if _rp_manager_only(user_id, chat_id):
            if data.startswith(("jkc:", "jkyt:p")):
                return
            if _rp_is_admin_callback(data):
                _rp_deny_callback_notice(cq, "صلاحية المدير محدودة بالموسيقى وكتم أعضاء المجموعة فقط.")
                cq.stop_propagation()
                return

        action = None
        if data.startswith("noVER:"):
            action = "طرد"
        else:
            match = _rp_re.match(r"^jkact:(unban|unrestrict):", data)
            if match:
                action = {"unban": "رفع الحظر", "unrestrict": "الغاء التقييد"}[match.group(1)]
        if action:
            try:
                bot_member, bot_error = _rp_member(c, chat_id, int(c.me.id))
            except Exception as exc:
                bot_member, bot_error = None, exc
            if bot_error or bot_member is None or _rp_has_restrict(bot_member) is not True:
                _rp_deny_callback_notice(cq, "لا املك الصلاحيه لفعل هذا ✨")
                cq.stop_propagation()
                return
            if not _rp_is_programmer(user_id):
                actor, actor_error = _rp_member(c, chat_id, user_id)
                if actor_error or actor is None:
                    _rp_deny_callback_notice(cq, "تعذر التحقق من صلاحياتك؛ لم ينفذ البوت الإجراء.")
                    cq.stop_propagation()
                    return
                if _rp_has_restrict(actor) is False:
                    _rp_deny_callback_notice(cq, "تم رفض الإجراء: صلاحياتك لا تتضمن حظر أو تقييد الأعضاء.")
                    cq.stop_propagation()
                    return
    except Exception as exc:
        if type(exc).__name__ == "StopPropagation":
            raise
        print(f"role policy callback guard: {type(exc).__name__}: {exc}", flush=True)


@app.on_chat_member_updated(group=_RP_HANDLER_GROUP)
def _rp_invalidate_member_rights(c, update):
    try:
        chat_id = int(update.chat.id)
        with _RP_CACHE_LOCK:
            for key in list(_RP_MEMBER_CACHE):
                if key[0] == chat_id:
                    _RP_MEMBER_CACHE.pop(key, None)
    except Exception:
        pass
