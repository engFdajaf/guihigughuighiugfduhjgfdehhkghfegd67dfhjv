# -*- coding: utf-8 -*-
"""Mandatory subscription controls and checks. Generated from the supplied bot source; loaded in manifest order."""

def fs_text(missing=None):
    """نفس رسالة النقيب بالظبط: سطر واحد، والقناة في الزرار"""
    return "⌁: عذࢪاً عمࢪي انت غيࢪ مشتࢪك بقناه البوت"

def fs_key():
    return f"fsub:channels:{hmshelp}"

def fs_load_saved():
    try:
        data = _fjson.loads(r.get(fs_key()) or "[]")
        return [x for x in data if isinstance(x, dict) and x.get("id")]
    except Exception:
        return []

def fs_save(chans):
    r.set(fs_key(), _fjson.dumps([x for x in chans if not x.get("legacy")], ensure_ascii=False))

def fs_load():
    """القنوات المحفوظة + القناة القديمة (وضع قناة @) لو موجودة"""
    chans = fs_load_saved()
    legacy = r.get(f"forceChannel:{hmshelp}")
    if legacy:
        un = legacy.replace("@", "").strip()
        if un and not any((x.get("username") or "").lower() == un.lower() for x in chans):
            chans.append({"id": "@" + un, "title": "@" + un, "username": un,
                          "link": "https://t.me/" + un, "legacy": True})
    return chans

def fs_enabled():
    return (not r.get(f"disableSubscribe:{hmshelp}")) and bool(fs_load())

def fs_exempt(uid):
    try:
        return uid == JK_PROG_ID or bool(dev_pls(uid, uid))
    except Exception:
        return False

FS_OK = {}

FS_OK_TTL = 1
FS_MISSING = {}  # (user_id, channel_signature) -> (expiry, missing_channel_ids)
FS_MISSING_TTL = 8

def fs_cache_ok(uid, signature, now):
    if len(FS_OK) >= 5000:
        for key, value in list(FS_OK.items()):
            if (not isinstance(value, tuple) or len(value) != 2
                    or now - value[0] >= FS_OK_TTL):
                FS_OK.pop(key, None)
        if len(FS_OK) >= 10000:
            FS_OK.clear()
    FS_OK[uid] = (now, signature)

def fs_cache_missing(uid, signature, missing_ids, now):
    if len(FS_MISSING) >= 5000:
        for key, value in list(FS_MISSING.items()):
            if value[0] <= now:
                FS_MISSING.pop(key, None)
        if len(FS_MISSING) >= 10000:
            FS_MISSING.clear()
    FS_MISSING[(uid, signature)] = (now + FS_MISSING_TTL, tuple(missing_ids))

FS_MEMBER_ST = {_fen.ChatMemberStatus.OWNER, _fen.ChatMemberStatus.ADMINISTRATOR, _fen.ChatMemberStatus.MEMBER}

def fs_is_member(c, ch, uid):
    """True فقط عند تأكيد العضوية؛ تعذر التحقق يُعامل كعدم اشتراك لمنع تجاوز البوابة."""
    if ch.get("factory"):
        verifier = globals().get("fs_factory_verify_member")
        if not callable(verifier):
            print("fsub factory verifier is not installed", flush=True)
            return False
        try:
            return verifier(ch, uid) is True
        except Exception as e:
            print(f"fsub factory verify ({ch.get('id')}): {type(e).__name__}", flush=True)
            return False
    try:
        mem = c.get_chat_member(ch["id"], uid)
        st = mem.status
        if st in FS_MEMBER_ST:
            return True
        if st == _fen.ChatMemberStatus.RESTRICTED:
            return bool(getattr(mem, "is_member", True))
        return False
    except _FUnp:
        return False
    except _FFlood as e:
        print(f"fsub flood: {e}")
        return False
    except Exception as e:
        if "USER_NOT_PARTICIPANT" in str(e):
            return False
        print(f"fsub check ({ch.get('id')}): {e}")
        return False

def fs_missing(c, uid, use_cache=True):
    chans = fs_load()
    if r.get(f"disableSubscribe:{hmshelp}"):
        # The bot owner may switch off his own channels, but never the channel the factory enforces.
        chans = [ch for ch in chans if ch.get("factory")]
    if not chans:
        return []
    signature = (str(r.get(f"disableSubscribe:{hmshelp}") or ""),
                 tuple(str(ch["id"]) for ch in chans))
    now = _ftm.time()
    if use_cache:
        cached_ok = FS_OK.get(uid)
        if (isinstance(cached_ok, tuple) and len(cached_ok) == 2
                and cached_ok[1] == signature and now - cached_ok[0] < FS_OK_TTL):
            return []
        cached_missing = FS_MISSING.get((uid, signature))
        if cached_missing and cached_missing[0] > now:
            missing_ids = set(cached_missing[1])
            return [ch for ch in chans if str(ch["id"]) in missing_ids]
    missing = []
    for ch in chans:
        # Only an affirmative Telegram membership result grants access.
        if fs_is_member(c, ch, uid) is not True:
            missing.append(ch)
    if missing:
        FS_OK.pop(uid, None)
        if use_cache:
            fs_cache_missing(uid, signature, (str(ch["id"]) for ch in missing), now)
    else:
        FS_MISSING.pop((uid, signature), None)
        fs_cache_ok(uid, signature, now)
    return missing

def fs_strict_fresh_missing(c, uid):
    """Membership check for a command / private message: ignore the 90s "is a member" cache and make the factory
    re-ask Telegram, so somebody who just left the channel is blocked on his very next command."""
    ctx = globals().get("_JK26_FSUB_CTX")
    FS_OK.pop(uid, None)
    if ctx is not None:
        ctx.fresh = True
    try:
        return fs_missing(c, uid)
    finally:
        if ctx is not None:
            ctx.fresh = False

# ---- instant response: a confirmed member is answered at once, the strict re-check runs in the background ----
# JK_FSUB_FAST=0 brings back the old behaviour (a blocking Telegram/factory lookup before EVERY private message and
# group command).  With the fast path, somebody who just left the channel is let through for at most the one command
# sent while the background re-check is running; the command after that is blocked as before.
FS_FAST_ON = str(__import__("os").environ.get("JK_FSUB_FAST", "1")) != "0"
FS_FAST_TTL = int(__import__("os").environ.get("JK_FSUB_FAST_TTL", "900") or 900)
FS_BG_LAST = {}
FS_BG_LOCK = _fth.Lock()

def fs_current_signature():
    chans = fs_load()
    if r.get(f"disableSubscribe:{hmshelp}"):
        chans = [ch for ch in chans if ch.get("factory")]
    if not chans:
        return None
    return (str(r.get(f"disableSubscribe:{hmshelp}") or ""), tuple(str(ch["id"]) for ch in chans))

def fs_fast_ok(c, uid):
    """True when this user was confirmed as a member recently (same channel set): no waiting at all."""
    if not FS_FAST_ON:
        return False
    try:
        cached = FS_OK.get(uid)
        now = _ftm.time()
        if not (isinstance(cached, tuple) and len(cached) == 2 and now - cached[0] < FS_FAST_TTL):
            return False
        if cached[1] != fs_current_signature():
            return False
        with FS_BG_LOCK:
            if now - FS_BG_LAST.get(uid, 0) < 1:
                return True
            FS_BG_LAST[uid] = now
            if len(FS_BG_LAST) > 20000:
                FS_BG_LAST.clear()
        def _bg():
            ctx = globals().get("_JK26_FSUB_CTX")
            try:
                if ctx is not None:
                    ctx.fresh = True
                fs_missing(c, uid, use_cache=False)      # success refreshes FS_OK, a missing channel drops it
            except Exception as e:
                print(f"fsub bg refresh: {type(e).__name__}", flush=True)
            finally:
                if ctx is not None:
                    ctx.fresh = False
        _fth.Thread(target=_bg, daemon=True).start()
        return True
    except Exception:
        return False

def fs_fresh_missing(c, uid):
    if fs_fast_ok(c, uid):
        return []
    return fs_strict_fresh_missing(c, uid)

def fs_markup(missing):
    rows = []
    for ch in missing:
        label = FS_JOIN_BTN
        if len(missing) > 1 and ch.get("title"):
            label += f" ({ch['title']})"
        rows.append([InlineKeyboardButton(label, url=ch["link"])])
    return InlineKeyboardMarkup(rows)

FS_PENDING = {}

FS_LAST_WARN = {}

# Flood guard for group prompts: at most FS_GROUP_PROMPT_MAX per user per FS_GROUP_PROMPT_WINDOW seconds
# (and FS_GROUP_PROMPT_GAP seconds apart). After that the user is ignored until the window passes.
FS_PROMPT_LOG = {}
FS_GROUP_PROMPT_MAX = 1000
FS_GROUP_PROMPT_WINDOW = 60
FS_GROUP_PROMPT_GAP = 1

FS_LOCK = _fth.Lock()

def fs_warn(c, m, missing, is_group):
    """Answer the blocked message with a fresh join prompt (reply at the bottom of the chat, like the classic bots).

    The user's previous prompt in the same chat is removed so only one stays visible; it is never silently
    "refreshed" up in the history (that looked like the bot ignoring the user). If the button message is
    rejected by Telegram a plain-text prompt with the channel link is sent, so the user is never left without
    an answer.
    """
    key = (m.chat.id, m.from_user.id)
    now = _ftm.time()
    sig = tuple(str(x["id"]) for x in missing)
    # /start must always get a response; throttling it made users send it twice.
    is_start = not is_group and (m.text or "").strip().split("@", 1)[0].split()[0:1] == ["/start"]
    interval = FS_GROUP_PROMPT_GAP if is_group else 1
    with FS_LOCK:
        if not is_start and now - FS_LAST_WARN.get(key, 0) < interval:
            return
        if is_group:
            recent = [x for x in FS_PROMPT_LOG.get(key, []) if now - x < FS_GROUP_PROMPT_WINDOW]
            if len(recent) >= FS_GROUP_PROMPT_MAX:
                FS_PROMPT_LOG[key] = recent
                return
            recent.append(now)
            if len(FS_PROMPT_LOG) > 5000:
                FS_PROMPT_LOG.clear()
            FS_PROMPT_LOG[key] = recent
        FS_LAST_WARN[key] = now
        old_keys = [pk for pk, info in FS_PENDING.items()
                    if pk[0] == m.chat.id and info.get("uid") == m.from_user.id
                    and info.get("group") == is_group]
        for pk in old_keys:
            FS_PENDING.pop(pk, None)
    for pk in old_keys:
        try:
            c.delete_messages(pk[0], pk[1])
        except Exception:
            pass
    sent = None
    try:
        sent = m.reply(fs_text(missing), quote=True, reply_markup=fs_markup(missing), disable_web_page_preview=True)
    except Exception as e:
        print(f"fsub warn: {type(e).__name__}: {e}", flush=True)
        links = "\n".join(str(x.get("link") or "") for x in missing if x.get("link"))
        try:
            sent = m.reply(fs_text(missing) + (("\n" + links) if links else ""), quote=True,
                           disable_web_page_preview=True)
        except Exception as e2:
            print(f"fsub warn (plain): {type(e2).__name__}: {e2}", flush=True)
            with FS_LOCK:
                if FS_LAST_WARN.get(key) == now:
                    FS_LAST_WARN.pop(key, None)
            return
    with FS_LOCK:
        FS_PENDING[(sent.chat.id, sent.id)] = {
            "uid": m.from_user.id, "t": now, "next": now + 4, "n": 0,
            "sig": sig, "group": is_group}

def fs_done(c, key, info):
    chat_id, msg_id = key
    try:
        c.edit_message_text(chat_id, msg_id, "تم التحقق الإشتراك ♥")
    except Exception as e:
        print(f"fsub done edit: {e}")
        return
    def _del():
        _ftm.sleep(5)
        try:
            c.delete_messages(chat_id, msg_id)
        except Exception:
            pass
    _fth.Thread(target=_del, daemon=True).start()

def fs_recheck_user(c, uid):
    """بيتحقق من مستخدم عنده رسائل معلقة ويقفل الرسالة لو اشترك"""
    with FS_LOCK:
        keys = [k for k, v in FS_PENDING.items() if v["uid"] == uid]
    if not keys:
        return
    missing = fs_missing(c, uid, use_cache=False)
    if not missing:
        for key in keys:
            with FS_LOCK:
                info = FS_PENDING.pop(key, None)
            if info:
                fs_done(c, key, info)
        return
    sig = tuple(str(x["id"]) for x in missing)
    for key in keys:
        info = FS_PENDING.get(key)
        if info and info["sig"] != sig:
            info["sig"] = sig
            try:
                c.edit_message_reply_markup(key[0], key[1], fs_markup(missing))
            except Exception:
                pass

def fs_poll_loop():
    while True:
        _ftm.sleep(3)
        try:
            now = _ftm.time()
            with FS_LOCK:
                items = list(FS_PENDING.items())
            users = {}
            for key, info in items:
                if now - info["t"] > 900:
                    with FS_LOCK:
                        FS_PENDING.pop(key, None)
                    continue
                if now >= info["next"]:
                    users.setdefault(info["uid"], []).append(info)
            for uid, infos in list(users.items())[:15]:
                for info in infos:
                    info["n"] += 1
                    info["next"] = now + min(4 + info["n"] * 2, 30)
                fs_recheck_user(app, uid)
        except Exception as e:
            print(f"fsub poll: {e}")

_fth.Thread(target=fs_poll_loop, daemon=True).start()

@app.on_chat_member_updated(group=-3300)
def fs_member_update(c, upd):
    try:
        chans = fs_load()
        if not chans:
            return
        ids = {x["id"] for x in chans if isinstance(x["id"], int)}
        names = {(x.get("username") or "").lower() for x in chans if x.get("username")}
        chat = upd.chat
        if not (chat.id in ids or ((chat.username or "").lower() in names)):
            return
        member = upd.new_chat_member or upd.old_chat_member
        if not member or not member.user:
            return
        uid = member.user.id
        FS_OK.pop(uid, None)
        for cache_key in [key for key in FS_MISSING if key[0] == uid]:
            FS_MISSING.pop(cache_key, None)
        if upd.new_chat_member and upd.new_chat_member.status in FS_MEMBER_ST:
            _fth.Thread(target=fs_recheck_user, args=(c, uid), daemon=True).start()
    except Exception as e:
        print(f"fsub member update: {e}")

# ---------------------------------------------------------------------------------------------------
# Which group messages count as "a command to the bot"?  Only those get the join prompt; ordinary chat
# between friends is ignored silently (no prompt, no reply) until the bot's own commands are used.
# ---------------------------------------------------------------------------------------------------
# commands that normally come with arguments (شغل اغنية / كتم @user / قفل الصور ...)
FS_CMD_ARGS = {
    "شغل", "تشغيل", "فيد", "فيديو", "يوت", "بحث", "تحميل", "نزل", "رفع", "تنزيل", "كتم", "حظر", "طرد", "تقييد",
    "قفل", "فتح", "تفعيل", "تعطيل", "اضف", "مسح", "ضع", "وضع", "حذف", "كشف", "زواج", "طلاق", "شراء", "بيع",
    "استثمار", "تحويل", "ارسل", "اذاعه", "تغيير", "منع", "الغاء", "تثبيت", "تحذير", "احسب", "معاني", "انقليزي",
    "وقف", "ايقاف", "انهاء", "استكمال", "تخطي", "اسكت", "مؤقت", "ث", "ثبت",
}
# short commands: used alone or with one/two words (ايدي @user، توب الفلوس، رتبتي ...)
FS_CMD_SHORT = {
    "بوت", "البوت", "اوامر", "الاوامر", "ايدي", "رتبتي", "رسائلي", "نقاطي", "فلوسي", "راتب", "بنج", "سورس",
    "السورس", "المطور", "المطورين", "التالي", "القائمه", "قائمه", "الاغاني", "بنك", "تف", "تفل", "معلوماتي",
    "الاعدادات", "المجموعه", "الرتبه", "العب", "حظ", "بخشيش", "كنز", "زرف", "عجله", "زوجتي", "زوجي", "زواجي",
    "ممتلكاتي", "اسهمي", "ديوني", "سداد", "سيارات", "حسابي", "قرض", "توب", "اعلام", "علم", "اكمل", "جمل",
    "كلمات", "انمي", "روليت", "حجره", "نرد", "تركيب", "تفكيك", "صوره", "افتار", "بايو", "منشن", "تاك", "سجل",
    "مساعده", "رابط", "خواتم", "الردود", "تويت", "صراحه", "نكته", "فزوره", "اسئله", "امثله", "عقاب", "تحدي",
    "المختلف", "معلومات دينيه", "لو خيروك",
}
FS_CMD_MAX_WORDS = 7        # longer messages are conversation, not commands
FS_CMD_SHORT_WORDS = 3

import re as _fs_re

_FS_NORM_DROP = _fs_re.compile(r"[\u064b-\u065f\u0670\u0640]")
_FS_NORM_MAP = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه"})

def fs_norm_cmd(text):
    t = _FS_NORM_DROP.sub("", str(text or "")).translate(_FS_NORM_MAP)
    return " ".join(t.split())

# --- context-aware command detection (v130) ---------------------------------------------------------
# verbs that need a recognisable object / @mention / number (or stand alone as a reply-command)
FS_PLAYBACK_VERBS = {"ايقاف", "وقف", "انهاء", "استكمال", "تخطي", "اسكت", "مؤقت"}
FS_MEDIA_VERBS = {"شغل", "تشغيل", "فيد", "فيديو", "يوت", "بحث", "تحميل", "نزل", "احسب", "معاني", "انقليزي"}
FS_MEDIA_SHORT_VERBS = {"بحث", "نزل", "احسب"}          # these are common words: shorter limit
# the only verbs allowed when the message is a reply to ANOTHER member (they act on that member/message)
FS_REPLY_VERBS = {
    "رفع", "تنزيل", "كتم", "الغاء", "حظر", "طرد", "تقييد", "تحذير", "كشف", "ث", "ثبت", "تثبيت", "مسح", "حذف",
    "ايدي", "زواج", "طلاق", "تف", "تفل", "بخشيش", "زرف", "تحويل", "رتبته", "رسائله", "تاك", "منشن", "ضع", "وضع",
    "تفعيل", "تعطيل", "اضف", "قفل", "فتح", "منع", "تغيير",
}
# words that make "<verb> <word>" a real bot command (normalised: no tashkeel, ا/ي/ه forms, no leading ال)
FS_OBJECTS = {
    "ادمن", "ادمنيه", "مدير", "مديرين", "مميز", "مميزين", "منشئ", "منشئين", "مالك", "مطور", "مطورين", "ثانوي", "مشرف",
    "رتبه", "رتب", "عضو", "كل", "الكل", "جميع", "الجميع", "رساله", "رسائل", "صوره", "صور", "فيديو", "فيديوهات",
    "ملصق", "ملصقات", "رابط", "روابط", "صوت", "توجيه", "بوتات", "ترحيب", "رد", "ردود", "امر", "اوامر", "كلمه", "كلمات",
    "مكتومين", "محظورين", "مقيدين", "قائمه", "حمايه", "تحذيرات", "انذارات", "تثبيت", "العاب", "اغاني", "يوتيوب",
    "اذاعه", "اشتراك", "اجباري", "صلاحيات", "صلاحيه", "اعدادات", "وصف", "اسم", "لقب", "غروب", "مغادره", "دخول",
    "انضمام", "اضافه", "بنك", "فلوس", "منشن", "تاك", "كتم", "حظر", "تقييد", "طرد", "تحذير", "قيد", "قفل", "فتح",
    "تعديل", "تعديلات", "مجموعه", "جروب", "قناه", "ايموجي", "متحركه", "جهات", "موقع", "كونتاكت", "ملفات", "صوتيات",
    "نقاط", "رسائلي", "اغنياء", "متفاعلين", "متفاعل", "اسماء", "ردود", "عامه", "متعدد", "متعدده", "تلقائي", "ذكاء",
    "دردشه", "سب", "اباحي", "اباحيه", "تكرار", "فلود", "كلام", "ستوري", "بصمه", "جيف", "شروط", "بادئه", "امان",
}
FS_OBJECTS_N = frozenset(fs_norm_cmd(x) for x in FS_OBJECTS)

def fs_obj_token(tok):
    """True for @mention, a number, or a known command object (with or without the leading ال)."""
    if tok.startswith("@") or tok.isdigit():
        return True
    if tok in FS_OBJECTS_N:
        return True
    return tok.startswith("ال") and tok[2:] in FS_OBJECTS_N

def fs_obj_rule(words, cap=4):
    """A bare verb (reply-style command) or verb + @mention/number/known object, kept short."""
    if len(words) == 1:
        return True
    rest = words[1:]
    has_arg = any(w.startswith("@") or w.isdigit() for w in rest)
    if len(words) > (cap + 2 if has_arg else cap):
        return False
    try:
        for lock in (globals().get("JK_LOCKS") or {}):
            if fs_norm_cmd(lock) == " ".join(rest):
                return True
    except Exception:
        pass
    return any(fs_obj_token(w) for w in rest)

def fs_reply_kind(message):
    """'none' = not a reply, 'bot' = reply to this bot, 'human' = reply to another member (or another bot)."""
    reply = getattr(message, "reply_to_message", None)
    if reply is None:
        return "none"
    # In forum groups every topic message "replies" to the topic's first message: that is not a real reply.
    if getattr(reply, "forum_topic_created", None) or getattr(reply, "forum_topic_edited", None):
        return "none"
    try:
        thread = getattr(message, "message_thread_id", None)
        if thread and getattr(reply, "id", None) == thread:
            return "none"
    except Exception:
        pass
    who = getattr(reply, "from_user", None)
    if who is None:
        return "human"
    if getattr(who, "is_self", False):
        return "bot"
    try:
        mine = str(globals().get("botUsername") or "").strip().lstrip("@").lower()
        if mine and (getattr(who, "username", None) or "").lower() == mine:
            return "bot"
    except Exception:
        pass
    return "human"

def fs_is_group_command(text, message=None):
    """True only when the message is really addressed to THIS bot.

    Ignored (no join prompt, the bot stays silent): chat between members, replies to another member that are
    not a bot action (كتم / رفع ادمن / ث ...), slash commands meant for another bot (/cmd@other_bot),
    and ordinary sentences that merely start with a command-looking word."""
    t = (text or "").strip()
    if not t:
        return False
    kind = fs_reply_kind(message) if message is not None else "none"
    mine = str(globals().get("botUsername") or "").strip().lstrip("@").lower()
    if t.startswith("/"):
        head = t.split(None, 1)[0]
        if "@" in head:
            target = head.split("@", 1)[1].lower()
            return target == mine
        return True
    # "@my_bot something" / "<bot name> something" = calling the bot directly
    called = False
    if mine and t.lower().startswith("@" + mine):
        called, t = True, t[len(mine) + 1:].strip()
    try:
        name = (get_bot_name() or "").strip()
        if name and (t == name or t.startswith(name + " ")):
            called, t = True, t[len(name):].strip()
    except Exception:
        pass
    if called and kind != "human":
        return True
    if called and not t:
        return False
    if kind == "bot":
        return True                      # answering the bot's own message = talking to the bot
    n = fs_norm_cmd(t).lstrip("!.#")
    words = n.split()
    if not words or len(words) > FS_CMD_MAX_WORDS:
        return False
    first = words[0]
    if kind == "human":
        # replying to somebody else: only actions on that member/message count, never chat
        return first in FS_REPLY_VERBS and len(words) <= 4 and fs_obj_rule(words, cap=3)
    if first in FS_PLAYBACK_VERBS:
        return len(words) <= 3
    if first in FS_MEDIA_VERBS:
        return len(words) <= (5 if first in FS_MEDIA_SHORT_VERBS else FS_CMD_MAX_WORDS)
    if first in FS_CMD_ARGS:
        return fs_obj_rule(words)
    if first in ("بوت", "البوت"):
        return True
    shorts = set(FS_CMD_SHORT)
    shorts.update(fs_norm_cmd(x) for x in (globals().get("JK_CMD_STARTERS") or ()) if x not in FS_CMD_ARGS)
    shorts.update(fs_norm_cmd(x) for x in (globals().get("JK_ENT") or {}))
    if " ".join(words[:2]) in shorts and len(words) <= 2:      # معلومات دينيه / لو خيروك / مطور السورس
        return True
    if first in shorts and len(words) <= FS_CMD_SHORT_WORDS:
        return fs_obj_rule(words, cap=2)
    return False

def fs_prompt_wanted(m):
    """Should this GROUP message from a non-subscriber get the join prompt? Only real commands to the bot."""
    try:
        text = getattr(m, "text", None) or getattr(m, "caption", None) or ""
        if not str(text).strip():
            return False
        fn = globals().get("_jk26_fsub_prompt_requested")      # defined later in 26; same rules
        if callable(fn):
            return bool(fn(m, private=False))
        return bool(fs_is_group_command(text, m))
    except Exception:
        return False

def fs_fail_closed(m, is_group):
    """Block during an unexpected gate error and show a throttled, actionable notice."""
    try:
        m.stop_propagation()
    except Exception:
        pass
    user = getattr(m, "from_user", None)
    if not user:
        return
    now = _ftm.time()
    key = (m.chat.id, user.id)
    with FS_LOCK:
        interval = 8 if is_group else 2
        if now - FS_LAST_WARN.get(key, 0) < interval:
            return
        FS_LAST_WARN[key] = now
    try:
        m.reply("تعذر التحقق من الاشتراك الإجباري الآن. حاول بعد قليل، وإذا استمرّ الخطأ أخبر صاحب البوت.", quote=True)
    except Exception as e:
        print(f"fsub error notice: {type(e).__name__}: {e}", flush=True)

@app.on_message(filters.private, group=-1000000000000000001)
def fs_private_guard(c, m):
    try:
        if not m.from_user or m.from_user.is_bot or not fs_enabled():
            return
        uid = m.from_user.id
        # Use the short-lived local cache.  A direct Telegram lookup on every
        # private message made normal replies wait on the network.
        missing = fs_fresh_missing(c, uid)
        if not missing:
            return
    except Exception as e:
        print(f"fsub private guard: {type(e).__name__}: {e}", flush=True)
        fs_fail_closed(m, False)
        return
    # Pyrogram's stop_propagation() RAISES StopPropagation, so the prompt must be sent first
    # (calling it before fs_warn made the bot silently swallow every non-subscriber message).
    try:
        fs_warn(c, m, missing, False)
    except Exception as e:
        print(f"fsub private warning: {type(e).__name__}: {e}", flush=True)
        fs_fail_closed(m, False)
    m.stop_propagation()

@app.on_message(filters.group, group=-1000000000000000001)
def fs_group_guard(c, m):
    try:
        if not m.from_user or m.from_user.is_bot or not fs_enabled():
            return
        # Service events (member joined/left, join by link/request, pin, video chat ...) are never blocked and
        # never get the prompt: the welcome handlers must see them.
        if (getattr(m, "new_chat_members", None) or getattr(m, "left_chat_member", None)
                or getattr(m, "service", None) or getattr(m, "empty", False)):
            return
        uid = m.from_user.id
        # Decide HERE (not in a wrapper patched in later) whether this message is really a command to the bot.
        # Ordinary chat / media from a non-subscriber is NOT touched: it flows on to the protection (locks,
        # anti-spam ...) and everything else exactly like a subscriber's message; no prompt, no Telegram lookup.
        wanted_fn = globals().get("fs_prompt_wanted")
        wanted = True if not callable(wanted_fn) else bool(wanted_fn(m))
        if not wanted:
            return
        ctx = globals().get("_JK26_FSUB_CTX")
        # The cache is deliberately short (8 seconds for missing users and
        # 90 seconds for confirmed members), avoiding a Telegram API request
        # for every command while still correcting membership quickly.
        missing = fs_fresh_missing(c, uid)
        if not missing:
            return
    except Exception as e:
        print(f"fsub group guard: {type(e).__name__}: {e}", flush=True)
        fs_fail_closed(m, True)
        return
    try:
        fs_warn(c, m, missing, True)
    except Exception as e:
        print(f"fsub group warning: {type(e).__name__}: {e}", flush=True)
        fs_fail_closed(m, True)
    m.stop_propagation()

@app.on_message(filters.group & filters.text, group=-401)
def fs_player_stop_permission(c, m):
    """Give ordinary members the player permission response before its idle-state response."""
    if not m.from_user or not r.get(f"{m.chat.id}:enable:{hmshelp}"):
        return
    text = (m.text or "").strip()
    if text not in {"ايقاف", "إيقاف", "وقف", "انهاء", "اسكت", "ايقاف مؤقت", "مؤقت", "وقف مؤقت",
                    "استكمال", "تشغيل", "تخطي", "التالي", "القائمة", "قائمة التشغيل"}:
        return
    if not admin_pls(m.from_user.id, m.chat.id):
        m.reply("يجب انت تكون ادمن للقيام بذلك", quote=True)
        m.stop_propagation()

@app.on_message(filters.group & (filters.text | filters.caption), group=-1656)
def fs_silent_dev_reply_restrict(c, m):
    """Silently delete and briefly restrict insults sent as replies to the source developer."""
    offender = getattr(m, "from_user", None)
    if not offender or getattr(offender, "is_bot", False):
        return
    text = getattr(m, "text", None) or getattr(m, "caption", None) or ""
    try:
        has_swear = globals().get("jk_has_swear")
        if not callable(has_swear) or not has_swear(text, m.chat.id):
            return
        reply = getattr(m, "reply_to_message", None)
        target = getattr(reply, "from_user", None) if reply else None
        protected_ids = {int(JK_PROG_ID)}
        try:
            protected_ids.update(int(uid) for uid in globals().get("FACTORY_DEVELOPER_IDS", set()))
        except Exception:
            pass
        if not target or int(target.id) not in protected_ids or int(offender.id) in protected_ids:
            # Silence the legacy scolding reply when a profanity mentions the programmer,
            # but restrict only when the user replied to a protected developer's message.
            if "جوكر" in text:
                m.stop_propagation()
            return
        from datetime import datetime, timedelta, timezone
        from pyrogram.types import ChatPermissions
        try:
            c.delete_messages(m.chat.id, m.id)
        except Exception as exc:
            print(f"silent dev insult delete failed: {type(exc).__name__}", flush=True)
        try:
            member = c.get_chat_member(m.chat.id, offender.id)
            status = getattr(member, "status", None)
            if status not in (_fen.ChatMemberStatus.OWNER, _fen.ChatMemberStatus.ADMINISTRATOR):
                c.restrict_chat_member(
                    m.chat.id, offender.id, ChatPermissions(can_send_messages=False),
                    until_date=datetime.now(timezone.utc) + timedelta(minutes=1))
        except Exception as exc:
            print(f"silent dev insult restrict failed: {type(exc).__name__}: {exc}", flush=True)
        m.stop_propagation()
    except Exception as exc:
        print(f"silent dev reply guard: {type(exc).__name__}: {exc}", flush=True)

FS_PURGE_TASKS = {}
FS_PURGE_COMMANDS = {
    "بوت صفي الجروب", "بوت صفي المجموعة", "بوت صفي المجموعه",
    "بوت صفي القناة", "بوت صفي القناه", "صفي الجروب", "صفي المجموعة",
    "صفي المجموعه", "صفي القناة", "صفي القناه", "بوتي صفي الجروب",
    "بوتي صفي المجموعة", "بوتي صفي المجموعه", "بوتي صفي القناة", "بوتي صفي القناه",
}
FS_PURGE_STOP = {"ايقاف التصفيه", "إيقاف التصفيه", "ايقاف التصفية", "إيقاف التصفية", "وقف التصفيه", "وقف التصفية"}

FS_PURGE_WORKERS = 160       # عدد الطرد المتوازي (الهدف: 20 الف في 3-5 دقايق لو تيليجرام سمح)
FS_PURGE_BAN_SECONDS = 0     # 0 = حظر دائم (مفيش فك تلقائي، الفك بامر مسح المحظورين بس)
FS_PURGE_MAX_PASSES = 40     # تيليجرام بيرجع جزء من قايمة الجروبات الكبيرة، فالتصفية بتتكرر لحد ما تخلص

def fs_purge_run(c, cid, stop_event):
    """يطرد كل الاعضاء العاديين بالتوازي. بترجع (المطرود, الفاشل).

    - طلب واحد لكل عضو (حظر مؤقت ينتهي لوحده) وبـ FS_PURGE_WORKERS خيط في نفس الوقت.
    - اول FloodWait من تيليجرام بيوقف كل الخيوط المدة المطلوبة وبعدين بتكمل (مفيش ضغط زيادة).
    - لو القايمة اللي رجعت ناقصة (حد تيليجرام للجروبات الكبيرة) بتعيد المرور لحد ما ميفضلش حد.
    """
    import concurrent.futures as _cf
    from datetime import datetime, timedelta, timezone
    lock = _fth.Lock()
    gate = {"until": 0.0}
    stats = {"removed": 0, "failed": 0}
    slots = _fth.BoundedSemaphore(FS_PURGE_WORKERS * 2)

    def kick(uid):
        try:
            for _ in range(6):
                if stop_event.is_set():
                    return
                wait = gate["until"] - _ftm.time()
                if wait > 0 and stop_event.wait(wait):
                    return
                try:
                    if FS_PURGE_BAN_SECONDS:
                        c.ban_chat_member(cid, uid, until_date=datetime.now(timezone.utc)
                                          + timedelta(seconds=FS_PURGE_BAN_SECONDS))
                    else:
                        c.ban_chat_member(cid, uid)
                    with lock:
                        stats["removed"] += 1
                    return
                except _FFlood as flood:
                    delay = max(1, int(getattr(flood, "value", 1)))
                    with lock:
                        gate["until"] = max(gate["until"], _ftm.time() + delay)
                except Exception:
                    break
            with lock:
                stats["failed"] += 1
        finally:
            slots.release()

    with _cf.ThreadPoolExecutor(max_workers=FS_PURGE_WORKERS, thread_name_prefix="fs-purge") as pool:
        for _pass in range(FS_PURGE_MAX_PASSES):
            if stop_event.is_set():
                break
            before = stats["removed"]
            seen = 0
            try:
                # limit=0 = كل القايمة المتاحة للبوت (تيليجرام بيحدد الحد في الجروبات الكبيرة)
                for member in c.get_chat_members(cid, limit=0):
                    if stop_event.is_set():
                        break
                    if member.status in (_fen.ChatMemberStatus.OWNER, _fen.ChatMemberStatus.ADMINISTRATOR):
                        continue
                    user = getattr(member, "user", None)
                    if not user or getattr(user, "is_bot", False) or int(user.id) == int(JK_PROG_ID):
                        continue
                    seen += 1
                    slots.acquire()
                    pool.submit(kick, int(user.id))
            except _FFlood as flood:
                stop_event.wait(max(1, int(getattr(flood, "value", 1))))
            except Exception as exc:
                print(f"purge listing {cid}: {type(exc).__name__}: {exc}", flush=True)
            for _ in range(FS_PURGE_WORKERS * 2):          # استنى لحد ما كل الطلبات الجارية تخلص
                slots.acquire()
            for _ in range(FS_PURGE_WORKERS * 2):
                slots.release()
            if seen == 0 or stats["removed"] == before:
                break                                        # مفيش حد فاضل (او مفيش تقدم) = خلصنا
    return stats["removed"], stats["failed"]

@app.on_message(filters.group & filters.text, group=-2000000000)
@app.on_message(filters.channel & filters.text, group=-2000000000)
def fs_fast_purge_control(c, m):
    """Source-programmer-only purge. No preview/confirmation; an explicit stop command cancels it."""
    import threading as _purge_threading
    import time as _purge_time
    from pyrogram.enums import ChatMemberStatus as _PurgeStatus
    from pyrogram.errors import FloodWait as _PurgeFloodWait
    if not m.from_user:
        return
    uid, cid = int(m.from_user.id), int(m.chat.id)
    text = " ".join((m.text or "").split())
    if text in FS_PURGE_STOP:
        if uid != int(JK_PROG_ID):
            m.stop_propagation()
            return
        task = FS_PURGE_TASKS.get(cid)
        if task:
            task.set()
            m.reply("تم إيقاف التصفية.", quote=True)
        else:
            m.reply("مافيش تصفية شغالة حاليًا.", quote=True)
        m.stop_propagation()
        return
    if text not in FS_PURGE_COMMANDS:
        return
    if uid != int(JK_PROG_ID):
        m.stop_propagation()
        return
    current = FS_PURGE_TASKS.get(cid)
    if current and not current.is_set():
        m.stop_propagation()
        return
    stop_event = _purge_threading.Event()
    FS_PURGE_TASKS[cid] = stop_event
    # الرد الوحيد عند بدء الأمر حسب طلب مبرمج السورس.
    m.reply("تم مبرمج السورس😎", quote=True)
    m.stop_propagation()

    def purge_worker():
        removed = failed = 0
        _t0 = _purge_time.time()
        try:
            bot_member = c.get_chat_member(cid, "me")
            if bot_member.status != _PurgeStatus.OWNER and not getattr(
                    getattr(bot_member, "privileges", None), "can_restrict_members", False):
                print(f"purge skipped {cid}: bot has no can_restrict_members")
                return
            removed, failed = fs_purge_run(c, cid, stop_event)
        except Exception as exc:
            print(f"purge failed {cid}: {type(exc).__name__}: {exc}", flush=True)
        finally:
            if FS_PURGE_TASKS.get(cid) is stop_event:
                FS_PURGE_TASKS.pop(cid, None)
            print(f"purge finished {cid}: removed={removed}, failed={failed}, stopped={stop_event.is_set()}, seconds={int(_purge_time.time() - _t0)}", flush=True)

    _purge_threading.Thread(target=purge_worker, daemon=True).start()

def dv_has(uid, kind):
    return bool(r.get(f"{uid}:rank{'DEV2' if kind == 'dev2' else 'DEV'}:{hmshelp}"))

def dv_apply(kind, action, tid, requester, cid=None):
    """kind: dev2 = مطور ثانوي | dev = مطور    action: add | del   -> (ok, نص الرد)"""
    verb = "رفع" if action == "add" else "تنزيل"
    label = "مطور ثانوي" if kind == "dev2" else "مطور"
    allowed = devp_pls(requester, requester) if kind == "dev2" else dev2_pls(requester, requester)
    if not allowed:
        return False, fs_fmt(f"ليس لديك صلاحية {verb} {label}")
    try:
        owner = int(r.get(f"{hmshelp}botowner") or owner_id)
    except Exception:
        owner = owner_id
    if tid == int(hmshelp):
        return False, fs_fmt("لا يمكن تعديل رتبة البوت")
    if action == "add" and tid == requester:
        return False, fs_fmt("لا يمكنك رفع نفسك")
    if tid in (JK_PROG_ID, owner):
        return False, fs_fmt("هذا المستخدم رتبته اعلى من ذلك")
    d2, d1 = f"{tid}:rankDEV2:{hmshelp}", f"{tid}:rankDEV:{hmshelp}"
    if action == "add" and kind == "dev2":
        if dv_has(tid, "dev2"):
            return False, fs_fmt("هذا المستخدم مطور ثانوي من قبل")
        r.delete(d1)
        r.srem(f"{hmshelp}DEV", tid)
        r.set(d2, 1)
        r.sadd(f"{hmshelp}DEV2", tid)
        ok_msg = "تم رفع مطور ثانوي بنجاح ✅"
    elif action == "add":
        if dv_has(tid, "dev2"):
            return False, fs_fmt("هذا المستخدم مطور ثانوي (رتبة اعلى)")
        if dv_has(tid, "dev"):
            return False, fs_fmt("هذا المستخدم مطور من قبل")
        r.set(d1, 1)
        r.sadd(f"{hmshelp}DEV", tid)
        ok_msg = "تم رفع مطور بنجاح ✅"
    elif kind == "dev2":
        if not dv_has(tid, "dev2"):
            return False, fs_fmt("هذا المستخدم ليس مطور ثانوي")
        r.delete(d2)
        r.srem(f"{hmshelp}DEV2", tid)
        ok_msg = "تم تنزيل مطور ثانوي بنجاح ✅"
    else:
        if dv_has(tid, "dev2") and not dv_has(tid, "dev"):
            return False, fs_fmt("هذا المستخدم مطور ثانوي، استخدم تنزيل مطور ثانوي")
        if not dv_has(tid, "dev"):
            return False, fs_fmt("هذا المستخدم ليس مطور")
        r.delete(d1)
        r.srem(f"{hmshelp}DEV", tid)
        ok_msg = "تم تنزيل مطور بنجاح ✅"
    if action == "add":
        if r.get(f"{tid}:mute:{hmshelp}"):
            r.delete(f"{tid}:mute:{hmshelp}")
            r.srem(f"listMUTE:{hmshelp}", tid)
        if cid and r.get(f"{tid}:mute:{cid}{hmshelp}"):
            r.delete(f"{tid}:mute:{cid}{hmshelp}")
            r.srem(f"{cid}:listMUTE:{hmshelp}", tid)
    return True, ok_msg

FS_RANK_RE = _fre.compile(r"^(رفع|تنزيل)\s+(مطور\s+ثانوي|مطور\s+ثانوى|ثانوي|مطور)(?:\s+(\S+))?$")

# >>> fs_free_rank  (الوضع المجاني: نظام رفع المطورين مقفول)
# ازرار «اضافة/حذف مطور ثانوي» و«اضافة/حذف مطور» و«عرض المطورين» بتختفي، و«رفع مطور» / «رفع مطور ثانوي» بيطلّعوا اشعار المدفوع.
# مبرمج السورس مستثنى. «تنزيل مطور» بالامر شغال عشان اي مطور قديم يتشال.
FS_FREE_RANK_BTNS = {"اضافة مطور ثانوي", "حذف مطور ثانوي", "اضافة مطور", "حذف مطور", "عرض المطورين"}
FS_FREE_NOTICE = ("رفع المطورين متاح لمالك البوت المدفوع فقط.\n\n"
                  "هاذه الميزة في الوضع المدفوع، اشترك مع مبرمج السورس ♥")


def fs_free_rank_locked(uid):
    """True = نظام رفع المطورين مقفول على المستخدم ده (مجاني + مش مبرمج السورس)."""
    try:
        if str(RUNTIME_CONFIG.get("plan") or "").lower() == "paid":
            return False
        return int(uid) != int(PROGRAMMER_ID)
    except Exception:
        return False


def fs_free_plain(text):
    t = str(text or "").replace("ـ", "").replace("\u200b", "").strip()
    while len(t) >= 2 and t[0] in "•·●▪" and t[-1] in "•·●▪":
        t = t[1:-1].strip()
    return " ".join(t.split())


def fs_free_btn_text(item):
    return fs_free_plain(item if isinstance(item, str) else getattr(item, "text", item))


def fs_free_notice(c, m):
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
        markup = InlineKeyboardMarkup([[InlineKeyboardButton("اشترك مع مبرمج السورس", url=url)]])
        if photo:
            return m.reply_photo(photo, caption=FS_FREE_NOTICE, quote=True, reply_markup=markup)
        return m.reply(FS_FREE_NOTICE, quote=True, reply_markup=markup)
    except Exception:
        return m.reply(FS_FREE_NOTICE, quote=True)


def fs_free_strip_rank_buttons(markup, uid):
    """بيشيل ازرار رفع/حذف المطورين من لوحة المطور في الوضع المجاني."""
    try:
        if not fs_free_rank_locked(uid):
            return markup
        rows = []
        for row in markup.keyboard:
            keep = [b for b in row if fs_free_btn_text(b) not in FS_FREE_RANK_BTNS]
            if keep:
                rows.append(keep)
        return type(markup)(rows, resize_keyboard=True)
    except Exception as _e:
        print(f"fs_free_strip_rank_buttons: {type(_e).__name__}: {_e}", flush=True)
        return markup


@app.on_message(filters.private & filters.text, group=-9999999997000)
def fs_free_private_rank_btn(c, m):
    block = False
    try:
        if (m.from_user and fs_free_rank_locked(m.from_user.id)
                and fs_free_btn_text(m.text) in FS_FREE_RANK_BTNS
                and dev_pls(m.from_user.id, m.from_user.id)):
            fs_free_notice(c, m)
            block = True
    except Exception as e:
        print(f"fs_free_private_rank_btn: {e}", flush=True)
    if block:
        m.stop_propagation()
# <<< fs_free_rank

@app.on_message(filters.group & filters.text, group=-3500)
def dv_group_cmd(c, m):
    if not m.from_user:
        return
    t = (m.text or "").strip()
    try:
        nm = get_bot_name()
        if t.startswith(nm + " "):
            t = t[len(nm) + 1:].strip()
    except Exception:
        pass
    mt = FS_RANK_RE.match(t)
    if not mt:
        return
    action = "add" if mt.group(1) == "رفع" else "del"
    kind = "dev" if mt.group(2) == "مطور" else "dev2"
    arg = mt.group(3)
    requester = m.from_user.id
    label = "مطور" if kind == "dev" else "مطور ثانوي"
    if action == "add" and fs_free_rank_locked(requester) and dev_pls(requester, m.chat.id):
        fs_free_notice(c, m)            # الوضع المجاني: رفع المطورين مدفوع
        m.stop_propagation()
    allowed = devp_pls(requester, requester) if kind == "dev2" else dev2_pls(requester, requester)
    if not allowed:
        m.reply(fs_fmt(f"ليس لديك صلاحية {mt.group(1)} {label}"), quote=True)
        m.stop_propagation()
    tid = None
    if m.reply_to_message and m.reply_to_message.from_user:
        tid = m.reply_to_message.from_user.id
    elif arg:
        try:
            if arg.startswith("@"):
                tid = c.get_chat(arg).id
            elif arg.isdigit():
                tid = int(arg)
            else:
                m.reply(fs_fmt("رد على الشخص او اكتب ايديه او يوزره"), quote=True)
                m.stop_propagation()
        except (_pyro_sp.StopPropagation, _pyro_sp.ContinuePropagation):
            raise
        except Exception:
            m.reply(fs_fmt("ما لقيت العضو ده"), quote=True)
            m.stop_propagation()
    else:
        m.reply(fs_fmt("رد على الشخص او اكتب ايديه او يوزره"), quote=True)
        m.stop_propagation()
    ok, msg = dv_apply(kind, action, tid, requester, m.chat.id)
    m.reply(msg, quote=True)
    m.stop_propagation()

def dv_ids(key):
    out = []
    for x in r.smembers(key):
        try:
            out.append(int(x))
        except Exception:
            pass
    return sorted(set(out))

def dv_list_text():
    try:
        owner = int(r.get(f"{hmshelp}botowner") or owner_id)
    except Exception:
        owner = owner_id
    primary = []
    for x in (owner, JK_PROG_ID):
        if x not in primary:
            primary.append(x)
    sec = [x for x in dv_ids(f"{hmshelp}DEV2") if x not in primary]
    reg = [x for x in dv_ids(f"{hmshelp}DEV") if x not in primary and x not in sec]
    out = ["<b>قائمة المطورين</b>", ""]
    for title, ids in (("المطور الاساسي", primary), ("المطورين الثانويين", sec), ("المطورين", reg)):
        out.append(f"<b>{title} ({len(ids)})</b>")
        if ids:
            body = "\n".join(f"<b>{n}- {jk_umention_id(i)}</b>" for n, i in enumerate(ids, 1))
        else:
            body = "<b>لا يوجد</b>"
        out.append(f"<blockquote>{body}</blockquote>")
        out.append("")
    return "\n".join(out).strip()

@app.on_message(filters.group & filters.text, group=-3499)
def dv_group_list(c, m):
    if not m.from_user:
        return
    t = (m.text or "").strip()
    try:
        nm = get_bot_name()
        if t.startswith(nm + " "):
            t = t[len(nm) + 1:].strip()
    except Exception:
        pass
    if t not in ("المطورين", "قائمه المطورين", "قائمة المطورين"):
        return
    try:
        if not jk_dev_visible(m.from_user.id):
            m.reply(f"{jk_k()} هذا الامر يخص ( المطورين ) بس", quote=True)
        else:
            m.reply(dv_list_text(), quote=True, parse_mode=_enums.ParseMode.HTML,
                    disable_web_page_preview=True)
    except Exception as e:
        print(f"dv_group_list: {e}")
        return
    m.stop_propagation()

FS_ASSIST_BTNS = {"ربط الحساب المساعد", "فصل الحساب المساعد", "حالة الحساب المساعد"}

FS_FSUB_BTNS = {"اضافة قناة اشتراك", "حذف قناة اشتراك", "قنوات الاشتراك", "تفعيل الاشتراك", "تعطيل الاشتراك"}

FS_PROG_BTNS = {"اضافة مطور ثانوي", "حذف مطور ثانوي", "اضافة مطور", "حذف مطور", "عرض المطورين"}

FS_OWNER_ONLY = {
    "الاحصائيات", "تغيير المطور الاساسي", "نسخة الجروبات", "نسخة المستخدمين", "تفعيل البوت الخدمي",
    "تعطيل البوت الخدمي", "تفعيل البوت بصورة", "تعطيل البوت بصورة", "الردود العامه", "الاوامر العامه",
    "المحظورين عام", "المجموعات المحظورة", "اذاعة بالخاص", "اذاعة بالجروبات", "المكتومين عام",
    "المحظورين من الالعاب", "قناة السورس", "اسم البوت", "مسح اسم البوت", "تعيين اسم البوت",
    "مسح قناة السورس", "وضع قناة السورس", "مسح فيديو السورس", "وضع فيديو السورس", "قائمة التسلية",
    "اضافة صور", "عدد الرمزيات", "مسح صور", "معلومات السيرفر", "الملفات", "وضع مجموعة المطور",
    "مسح مجموعة المطور", "مجموعة المطور"}

FS_BOTPIC_ADD = {"اضف صورة البوت", "اضافة صورة البوت", "وضع صورة البوت"}

FS_BOTPIC_BTNS = FS_BOTPIC_ADD | {"مسح صورة البوت"}

FS_ALL_BTNS = FS_ASSIST_BTNS | FS_FSUB_BTNS | FS_PROG_BTNS | FS_OWNER_ONLY | FS_BOTPIC_BTNS

def fs_panel_markup(uid, base):
    """بيرجع الكيبورد المناسب لرتبة اللي كتب /start:
       المبرمج = كله + ادارة المطورين | المطور الاساسي = كله + الاشتراك | المطور الثانوي = حساب مساعد + اشتراك"""
    fsub_rows = [["اضافة قناة اشتراك", "حذف قناة اشتراك"], ["قنوات الاشتراك"], ["تفعيل الاشتراك", "تعطيل الاشتراك"]]
    prog_rows = [["اضافة مطور ثانوي", "حذف مطور ثانوي"], ["اضافة مطور", "حذف مطور"], ["عرض المطورين"]]
    pic_rows = [["وضع صورة البوت", "مسح صورة البوت"]]
    if devp_pls(uid, uid):
        rows = [list(x) for x in base.keyboard]
        cancel = rows[-1:]
        rows = rows[:-1] + pic_rows + fsub_rows
        rows += prog_rows
        return ReplyKeyboardMarkup(rows + cancel, resize_keyboard=True)
    extra_dev_rows = prog_rows[1:] if dev2_pls(uid, uid) else []
    rows = [["ربط الحساب المساعد", "فصل الحساب المساعد"], ["حالة الحساب المساعد"]] + pic_rows + fsub_rows + extra_dev_rows + [["الغاء"]]
    return ReplyKeyboardMarkup(rows, resize_keyboard=True)
