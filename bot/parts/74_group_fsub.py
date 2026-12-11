# -*- coding: utf-8 -*-
"""الاشتراك الاجباري لكل جروب + رسايل الصلاحيات — على نفس سلوك البوت التاني (Spotify / COBRA).

الاوامر في الجروب (شغال على المجاني والمدفوع (JK_GROUP_FSUB_FREE=0 يرجّعه للمدفوع بس)):
  تفعيل الاشتراك   -> «ارسل رابط القناة الان» (رد على الرسالة) ثم العضو يبعت رابط القناة / @يوزر / ايدي.
                      * لازم البوت يكون ادمن في الجروب وعنده حذف الرسائل، والا: «انا لا امتلك الصلاحيات الكافيه للقيام بذلك ✨»
                      * لازم البوت يكون مشرف في القناة، والا: «يجب ان تقوم بترقيه البوت مشرف في القناه»
                      * نجاح: «تم تفعيل الاشتراك الاجباري بنجاح .»
  تعطيل الاشتراك   -> «تم تعطيل الاشتراك الاجباري بنجاح .»
  قناة الاشتراك    -> بيعرض قناة الجروب (لو متفعل)
  اللي ينفذ الاوامر: اي ادمن حقيقي في تليجرام او رتبة ادمن وفوق في البوت او المطورين او الحساب المساعد (admin_pls، وهي بتتحقق
  من تليجرام لحظيا من 49)؛ العضو العادي بياخد «انت لا تملك الصلاحيه لفعل هذا ✨».

العضو الغير مشترك (مش ادمن ولا مطور ولا بوت): رسالته بتتمسح وبيتبعت:
      🚦 يجب ان تشترك في القناة :
      « <رابط القناة> »          [ 🚦 اضغط هنا للأشتراك القناة ]
وبرضه بيتبعت له نفس التنبيه لما بينضم للجروب. لو تيليجرام مقدرش يتحقق (البوت اتشال من القناة مثلا) البوت مبيمسحش حاجة
(fail-open) وبيبعت مرة كل ساعة «يجب ان تقوم بترقيه البوت مشرف في القناه».
لما العضو يشترك في القناة، رسالة التنبيه بتتمسح لوحدها.

الاشتراك الاجباري العام (قنوات لوحة المطور في الخاص) متغيرش وشغال زي ما هو؛ ده اشتراك مستقل لكل جروب.

رسايل فشل «تنزيل / رفع ادمن» (18/62/17 مختومة او متفرقة فبنعدل Message.reply مرة واحدة، نفس اسلوب 64 و 68):
  - البوت مش ادمن او مفيش معاه «اضافة مشرفين»  -> «انا لا امتلك الصلاحيات الكافيه للقيام بذلك ✨»
  - البوت معاه الصلاحية بس العضو رافعه حد تاني / المالك -> «لا يمكنني تنزيل هذا المستخدم من قائمه المشرفين ✨»
"""
import json as _g74_json
import os as _g74_os
import re as _g74_re
import threading as _g74_th
import time as _g74_tm

JK74_ASK = "ارسل رابط القناة الان"
JK74_NEED_CH_ADMIN = "يجب ان تقوم بترقيه البوت مشرف في القناه"
JK74_ON_OK = "تم تفعيل الاشتراك الاجباري بنجاح ."
JK74_OFF_OK = "تم تعطيل الاشتراك الاجباري بنجاح ."
JK74_OFF_ALREADY = "تم تعطيل الاشتراك الاجباري بنجاح ."
JK74_NO_PERM_BOT = "انا لا امتلك الصلاحيات الكافيه للقيام بذلك ✨"
JK74_CANT_DEMOTE = "لا يمكنني تنزيل هذا المستخدم من قائمه المشرفين ✨"
JK74_DENY = "انت لا تملك الصلاحيه لفعل هذا ✨"
JK74_BAD_LINK = "الرابط غير صحيح ✨ ارسل رابط القناة الان"
JK74_NOT_FOUND = "لم يتم العثور على القناة ✨ تأكد من الرابط"
JK74_NOT_CHANNEL = "هذا حساب عضو وليس قناة ✨ ارسل رابط القناة الان"
JK74_SAME_CHAT = "لا يمكن ربط الجروب بنفسه ✨"
JK74_NEED_INVITE = "القناة خاصة ✨ ارسل رابط الدعوة الخاص بها (t.me/+...)"
JK74_CANCELLED = "تم الالغاء"
JK74_PROMPT_HEAD = "🚦 يجب ان تشترك في القناة :"
JK74_BTN = "🚦 اضغط هنا للأشتراك القناة"

JK74_WAIT_SEC = 180            # كام ثانية البوت مستني رابط القناة بعد «تفعيل الاشتراك»
JK74_OK_TTL = 60               # العضو المؤكد اشتراكه ما بنسألش عنه تيليجرام قبل كده
JK74_EXEMPT_TTL = 30
JK74_CFG_TTL = 5
JK74_PROMPT_GAP = 8            # ثواني بين تنبيهين لنفس العضو في نفس الجروب
JK74_NOTICE_GAP = 3600         # تنبيه «رقّي البوت في القناة» مرة كل ساعة لكل جروب

JK74_MEMBER_STATUS = {"OWNER", "ADMINISTRATOR", "MEMBER"}

JK74_WAIT = {}                 # (chat_id, user_id) -> (انتهاء الانتظار، ايدي رسالة «ارسل رابط القناة الان»)
JK74_OK = {}                   # (channel_id, user_id) -> وقت اخر تأكيد اشتراك
JK74_EXEMPT = {}               # (chat_id, user_id) -> وقت اخر تأكيد انه ادمن/مطور
JK74_LAST_PROMPT = {}          # (chat_id, user_id) -> (وقت، ايدي رسالة التنبيه)
JK74_PENDING = {}              # (channel_id, user_id) -> [(chat_id, msg_id)] تنبيهات تتمسح لما يشترك
JK74_NOTICE = {}               # chat_id -> وقت اخر تنبيه «رقّي البوت»
JK74_CHANNEL_IDS = set()       # القنوات المستخدمة (عشان حدث الانضمام/المغادرة)
_JK74_CFG = {}                 # chat_id -> (انتهاء الكاش، اعدادات او None)
_JK74_LOCK = _g74_th.Lock()


# ---------------------------------------------------------------------------------------------------
# اعدادات الجروب
# ---------------------------------------------------------------------------------------------------
def jk74_key(cid):
    return f"{cid}:gfsub:{hmshelp}"


def jk74_paid():
    """النظام شغال على المجاني والمدفوع. JK_GROUP_FSUB_FREE=0 يرجّعه للمدفوع بس."""
    try:
        if _g74_os.environ.get("JK_GROUP_FSUB_FREE", "1") != "0":
            return True
        return str((globals().get("RUNTIME_CONFIG") or {}).get("plan") or "").lower() == "paid"
    except Exception:
        return False


def jk74_cfg(cid):
    """اعدادات الاشتراك الاجباري للجروب (dict فيه id/link/title...) او None. كاش 5 ثواني."""
    now = _g74_tm.time()
    hit = _JK74_CFG.get(cid)
    if hit and hit[0] > now:
        return hit[1]
    cfg = None
    try:
        raw = r.get(jk74_key(cid))
        if raw:
            data = _g74_json.loads(raw)
            if isinstance(data, dict) and data.get("id") and data.get("link"):
                cfg = data
    except Exception as e:
        print(f"jk74 cfg: {type(e).__name__}: {e}", flush=True)
        cfg = None
    if len(_JK74_CFG) > 5000:
        _JK74_CFG.clear()
    _JK74_CFG[cid] = (now + JK74_CFG_TTL, cfg)
    if cfg:
        JK74_CHANNEL_IDS.add(cfg["id"])
    return cfg


def jk74_save(cid, cfg):
    if cfg:
        r.set(jk74_key(cid), _g74_json.dumps(cfg, ensure_ascii=False))
        JK74_CHANNEL_IDS.add(cfg["id"])
    else:
        r.delete(jk74_key(cid))
    _JK74_CFG[cid] = (_g74_tm.time() + JK74_CFG_TTL, cfg or None)


# ---------------------------------------------------------------------------------------------------
# مساعدات
# ---------------------------------------------------------------------------------------------------
_JK74_DROP = _g74_re.compile(r"[ً-ٰٟـ​]")
_JK74_MAP = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه"})

JK74_ON_CMDS = {"تفعيل الاشتراك", "تفعيل الاشتراك الاجباري"}
JK74_OFF_CMDS = {"تعطيل الاشتراك", "تعطيل الاشتراك الاجباري"}
JK74_SHOW_CMDS = {"قناه الاشتراك"}


def jk74_norm(text):
    t = _JK74_DROP.sub("", str(text or "")).translate(_JK74_MAP)
    t = " ".join(t.split())
    try:
        prefixes = [str(get_bot_name() or "").strip(), str(globals().get("botUsername") or "").strip().lstrip("@")]
    except Exception:
        prefixes = []
    for prefix in prefixes:
        prefix = " ".join(_JK74_DROP.sub("", prefix).translate(_JK74_MAP).split())      # نفس تطبيع النص (ة->ه ...)
        for p in (prefix, "@" + prefix):
            if prefix and t.lower().startswith(p.lower() + " "):
                return t[len(p):].strip()
    return t


def jk74_cmd(text):
    """'on' / 'off' / 'show' لو النص امر من اوامر الاشتراك، والا None."""
    t = jk74_norm(text)
    if t in JK74_ON_CMDS:
        return "on"
    if t in JK74_OFF_CMDS:
        return "off"
    if t in JK74_SHOW_CMDS:
        return "show"
    return None


def _jk74_status(member):
    st = getattr(member, "status", None)
    return str(getattr(st, "name", st) or "").upper()


def _jk74_type(chat):
    t = getattr(chat, "type", None)
    return str(getattr(t, "name", t) or "").upper()


def jk74_allowed(uid, cid):
    try:
        return bool(admin_pls(uid, cid))
    except Exception as e:
        print(f"jk74 allowed: {type(e).__name__}: {e}", flush=True)
        return False


def jk74_bot_privs(c, cid):
    """{'can_delete_messages': bool} لو البوت ادمن/مالك في الشات، او None لو مش ادمن (او تعذر السؤال)."""
    try:
        gm = c.get_chat_member(cid, c.me.id)
    except Exception as e:
        print(f"jk74 bot privs: {type(e).__name__}: {e}", flush=True)
        return None
    st = _jk74_status(gm)
    if st == "OWNER":
        return {"can_delete_messages": True}
    if st != "ADMINISTRATOR":
        return None
    privileges = getattr(gm, "privileges", None)
    return {"can_delete_messages": bool(getattr(privileges, "can_delete_messages", False))}


_JK74_REF = _g74_re.compile(
    r"(?:https?://)?(?:www\.)?(?:t|telegram)\.me/(\+[\w-]+|joinchat/[\w-]+|c/\d+|[A-Za-z][\w]{3,})", _g74_re.I)


def jk74_parse_ref(text):
    """('name', 'user') / ('id', -100...) / ('invite', 'https://t.me/+...') او None."""
    t = str(text or "").strip()
    mt = _JK74_REF.search(t)
    if mt:
        part = mt.group(1)
        if part.startswith("+") or part.lower().startswith("joinchat/"):
            return ("invite", "https://t.me/" + part)
        if part.lower().startswith("c/"):
            return ("id", int("-100" + part.split("/")[1]))
        return ("name", part)
    mt = _g74_re.fullmatch(r"@([A-Za-z][\w]{3,})", t)
    if mt:
        return ("name", mt.group(1))
    if _g74_re.fullmatch(r"-100\d{5,}", t):
        return ("id", int(t))
    return None


def jk74_stop(m):
    try:
        m.stop_propagation()
    except Exception as e:
        if type(e).__name__ == "StopPropagation":
            raise
        print(f"jk74 stop: {type(e).__name__}: {e}", flush=True)


# ---------------------------------------------------------------------------------------------------
# الاوامر: تفعيل / تعطيل / قناة الاشتراك + استقبال رابط القناة
# ---------------------------------------------------------------------------------------------------
def jk74_start_enable(c, m, cid, uid):
    if not jk74_allowed(uid, cid):
        m.reply(JK74_DENY, quote=True)
        return
    privs = jk74_bot_privs(c, cid)
    if not privs or not privs.get("can_delete_messages"):
        m.reply(JK74_NO_PERM_BOT, quote=True)
        return
    sent = m.reply(JK74_ASK, quote=True)
    JK74_WAIT[(cid, uid)] = (_g74_tm.time() + JK74_WAIT_SEC, getattr(sent, "id", None))


def jk74_disable(c, m, cid, uid):
    if not jk74_allowed(uid, cid):
        m.reply(JK74_DENY, quote=True)
        return
    JK74_WAIT.pop((cid, uid), None)
    if not jk74_cfg(cid):
        m.reply(JK74_OFF_ALREADY, quote=True)
        return
    jk74_save(cid, None)
    m.reply(JK74_OFF_OK, quote=True)


def jk74_show(c, m, cid, uid):
    cfg = jk74_cfg(cid)
    if not cfg:
        return False                       # مفيش اشتراك للجروب: الامر القديم (03) يرد زي ما كان
    if not jk74_allowed(uid, cid):
        m.reply(JK74_DENY, quote=True)
        return True
    m.reply(f"قناة الاشتراك هي ( {cfg['link']} )", quote=True, disable_web_page_preview=True)
    return True


def jk74_resolve_channel(c, cid, kind, value):
    """(cfg, رسالة_خطأ). cfg جاهز للحفظ لو القناة سليمة والبوت مشرف فيها."""
    target = value if kind in ("id", "invite") else "@" + value
    try:
        chat = c.get_chat(target)
    except Exception as e:
        print(f"jk74 get_chat({kind}): {type(e).__name__}: {e}", flush=True)
        return None, (JK74_NOT_FOUND if kind == "name" else JK74_NEED_CH_ADMIN)
    chat_id = getattr(chat, "id", None)
    if chat_id is None:                                   # معاينة رابط دعوة: البوت مش عضو في القناة اصلا
        return None, JK74_NEED_CH_ADMIN
    if _jk74_type(chat) in ("PRIVATE", "BOT"):
        return None, JK74_NOT_CHANNEL
    if int(chat_id) == int(cid):
        return None, JK74_SAME_CHAT
    privs = jk74_bot_privs(c, chat_id)
    if privs is None:
        return None, JK74_NEED_CH_ADMIN
    _jk74_remember(chat_id)
    username = getattr(chat, "username", None)
    if username:
        link = f"https://t.me/{username}"
    elif kind == "invite":
        link = value
    else:
        link = getattr(chat, "invite_link", None) or ""
    if not link:
        return None, JK74_NEED_INVITE
    return {"id": int(chat_id), "title": getattr(chat, "title", None) or "", "username": username or "",
            "link": link, "t": int(_g74_tm.time())}, None


def jk74_take_link(c, m, cid, uid, wait):
    """رسالة العضو اللي فعّل الاشتراك وبعدها بعت (او مفروض يبعت) رابط القناة. بترجع True لو الرسالة اتستهلكت."""
    text = (m.text or "").strip()
    rt = getattr(m, "reply_to_message", None)
    to_prompt = bool(rt is not None and wait[1] is not None and getattr(rt, "id", None) == wait[1])
    if text in ("الغاء", "إلغاء", "الغاء الامر", "/cancel"):
        JK74_WAIT.pop((cid, uid), None)
        m.reply(JK74_CANCELLED, quote=True)
        return True
    ref = jk74_parse_ref(text)
    if ref is None:
        if to_prompt:                                     # رد على السؤال برد غلط: يعيد المحاولة
            m.reply(JK74_BAD_LINK, quote=True)
            return True
        JK74_WAIT.pop((cid, uid), None)                   # كلام تاني (امر مثلا): ننسى الانتظار ونسيب الرسالة تعدي
        return False
    JK74_WAIT.pop((cid, uid), None)
    if not jk74_allowed(uid, cid):                        # اتنزّل من الادمنية وهو مستني
        m.reply(JK74_DENY, quote=True)
        return True
    cfg, err = jk74_resolve_channel(c, cid, ref[0], ref[1])
    if err:
        if err == JK74_NEED_INVITE:                       # قناة خاصة: نكمل انتظار رابط الدعوة
            sent = m.reply(err, quote=True)
            JK74_WAIT[(cid, uid)] = (_g74_tm.time() + JK74_WAIT_SEC, getattr(sent, "id", None))
        else:
            m.reply(err, quote=True)
        return True
    cfg["by"] = uid
    jk74_save(cid, cfg)
    for key in [k for k in JK74_OK if k[0] == cfg["id"]]:
        JK74_OK.pop(key, None)
    m.reply(JK74_ON_OK, quote=True)
    return True


@app.on_message(filters.group & filters.text, group=-3958)
def jk74_group_cmd(c, m):
    try:
        if not jk74_paid():
            return                                         # المجاني: رسالة المدفوع من 03/hooks زي ما هي
        user = getattr(m, "from_user", None)
        if not user or getattr(user, "is_bot", False):
            return
        cid, uid = m.chat.id, user.id
        cmd = jk74_cmd(m.text)
        wait = JK74_WAIT.get((cid, uid))
        if wait and wait[0] <= _g74_tm.time():
            JK74_WAIT.pop((cid, uid), None)
            wait = None
        if cmd == "on":
            jk74_start_enable(c, m, cid, uid)
        elif cmd == "off":
            jk74_disable(c, m, cid, uid)
        elif cmd == "show":
            if not jk74_show(c, m, cid, uid):
                return
        elif wait:
            if not jk74_take_link(c, m, cid, uid, wait):
                return
        else:
            return
    except Exception as e:
        if type(e).__name__ == "StopPropagation":
            raise
        print(f"jk74 group cmd: {type(e).__name__}: {e}", flush=True)
        return
    jk74_stop(m)


# ---------------------------------------------------------------------------------------------------
# بوابة الاعضاء
# ---------------------------------------------------------------------------------------------------
def jk74_member_state(c, cfg, uid):
    """(True|False|None, سبب). None = تيليجرام مردش بإجابة مؤكدة (السبب 'admin' لو البوت مش مشرف في القناة)."""
    key = (cfg["id"], uid)
    now = _g74_tm.time()
    if now - JK74_OK.get(key, 0) < JK74_OK_TTL:
        return True, ""
    try:
        mem = c.get_chat_member(cfg["id"], uid)
        st = _jk74_status(mem)
        if st in JK74_MEMBER_STATUS:
            ok = True
        elif st == "RESTRICTED":
            ok = bool(getattr(mem, "is_member", True))
        else:
            ok = False
    except Exception as e:
        text = f"{type(e).__name__} {e}"
        if "USER_NOT_PARTICIPANT" in text or "UserNotParticipant" in text:
            ok = False
        elif any(x in text for x in ("PEER_ID_INVALID", "PeerIdInvalid", "CHANNEL_INVALID", "ChannelInvalid",
                                     "Peer id invalid", "ID not found")):
            # كاش بايروجرام فقد القناة (ريستارت / جلسة اتمسحت) — ده مش معناه ان البوت اتشال من القناة.
            heal = globals().get("jk115_member_after_peer_error")
            fixed = None
            if callable(heal):
                try:
                    fixed = heal(c, cfg["id"], uid)
                except Exception as e2:
                    print(f"jk74 peer heal: {type(e2).__name__}", flush=True)
            if fixed is None:
                print(f"jk74 verify ({cfg['id']}): channel unknown to the session, could not verify", flush=True)
                return None, "error"
            ok = bool(fixed)
        elif any(x in text for x in ("CHAT_ADMIN_REQUIRED", "ChatAdminRequired", "CHANNEL_PRIVATE", "ChannelPrivate",
                                     "CHAT_NOT_FOUND")):
            print(f"jk74 verify ({cfg['id']}): bot is not admin there", flush=True)
            return None, "admin"
        else:
            print(f"jk74 verify ({cfg['id']}): {type(e).__name__}: {e}", flush=True)
            return None, "error"
    if ok:
        if len(JK74_OK) > 20000:
            JK74_OK.clear()
        JK74_OK[key] = now
        _jk74_remember(cfg["id"])
    else:
        JK74_OK.pop(key, None)
    return ok, ""


def _jk74_remember(chat_id):
    """يحفظ بيانات القناة في قاعدة البيانات عشان تتعرف تلقائي بعد اي ريستارت (115)."""
    fn = globals().get("jk115_remember")
    if callable(fn):
        try:
            fn(chat_id)
        except Exception:
            pass


def jk74_exempt(cid, uid):
    """ادمن / مطور / مساعد: مش بنطلب منه اشتراك."""
    now = _g74_tm.time()
    if now - JK74_EXEMPT.get((cid, uid), 0) < JK74_EXEMPT_TTL:
        return True
    try:
        if int(uid) == int(PROGRAMMER_ID) or admin_pls(uid, cid):
            if len(JK74_EXEMPT) > 20000:
                JK74_EXEMPT.clear()
            JK74_EXEMPT[(cid, uid)] = now
            return True
    except Exception as e:
        print(f"jk74 exempt: {type(e).__name__}: {e}", flush=True)
    return False


def jk74_prompt_text(cfg):
    return f"{JK74_PROMPT_HEAD}\n« {cfg['link']} »"


def jk74_prompt_markup(cfg):
    return InlineKeyboardMarkup([[InlineKeyboardButton(JK74_BTN, url=cfg["link"])]])


def jk74_send_prompt(c, cid, uid, cfg):
    now = _g74_tm.time()
    key = (cid, uid)
    with _JK74_LOCK:
        last = JK74_LAST_PROMPT.get(key)
        if last and now - last[0] < JK74_PROMPT_GAP:
            return
        JK74_LAST_PROMPT[key] = (now, None)
        if len(JK74_LAST_PROMPT) > 20000:
            JK74_LAST_PROMPT.clear()
    if last and last[1]:
        try:
            c.delete_messages(cid, last[1])
        except Exception:
            pass
    try:
        sent = c.send_message(cid, jk74_prompt_text(cfg), reply_markup=jk74_prompt_markup(cfg),
                              disable_web_page_preview=True)
    except Exception as e:
        print(f"jk74 prompt: {type(e).__name__}: {e}", flush=True)
        return
    msg_id = getattr(sent, "id", None)
    if msg_id:
        with _JK74_LOCK:
            JK74_LAST_PROMPT[key] = (now, msg_id)
            JK74_PENDING.setdefault((cfg["id"], uid), []).append((cid, msg_id))


def jk74_notice_broken(c, cid):
    now = _g74_tm.time()
    if now - JK74_NOTICE.get(cid, 0) < JK74_NOTICE_GAP:
        return
    notice_key = f"{hmshelp}:gfsub_notice:{cid}"
    try:                                       # الوقت محفوظ في قاعدة البيانات: الريستارت مايكررش التنبيه
        raw = r.get(notice_key)
        if isinstance(raw, bytes):
            raw = raw.decode("utf-8", "ignore")
        saved = float(raw) if raw else 0.0
        if now - saved < JK74_NOTICE_GAP:
            JK74_NOTICE[cid] = saved
            return
    except Exception:
        pass
    JK74_NOTICE[cid] = now
    try:
        r.set(notice_key, str(now))
    except Exception:
        pass
    try:                                       # تأكيد من تيليجرام نفسه: لو البوت مشرف فعلا ما نبعتش حاجة
        cfg = jk74_cfg(cid)
        check = globals().get("jk115_bot_is_admin")
        if cfg and callable(check) and check(cfg["id"]) is True:
            print(f"jk74 notice skipped ({cid}): Telegram says the bot is admin in the channel", flush=True)
            return
    except Exception as e:
        print(f"jk74 notice check: {type(e).__name__}", flush=True)
    try:
        c.send_message(cid, JK74_NEED_CH_ADMIN)
    except Exception as e:
        print(f"jk74 notice: {type(e).__name__}: {e}", flush=True)


@app.on_message(filters.group, group=-1000000000000000004)
def jk74_gate(c, m):
    block = False
    try:
        if not jk74_paid():
            return
        cid = m.chat.id
        cfg = jk74_cfg(cid)
        if not cfg:
            return
        joined = [u for u in (getattr(m, "new_chat_members", None) or []) if not getattr(u, "is_bot", False)]
        if joined:                                         # انضمام: تنبيه بس، من غير مسح
            for u in joined:
                if jk74_exempt(cid, u.id):
                    continue
                state, reason = jk74_member_state(c, cfg, u.id)
                if state is False:
                    jk74_send_prompt(c, cid, u.id, cfg)
                elif state is None and reason == "admin":
                    jk74_notice_broken(c, cid)
            return
        if getattr(m, "service", None) or getattr(m, "empty", False) or getattr(m, "left_chat_member", None):
            return
        user = getattr(m, "from_user", None)
        if not user or getattr(user, "is_bot", False):
            return
        uid = user.id
        if _g74_tm.time() - JK74_EXEMPT.get((cid, uid), 0) < JK74_EXEMPT_TTL:
            return                                         # ادمن/مطور اتأكد قريب: من غير اي سؤال لتليجرام
        state, reason = jk74_member_state(c, cfg, uid)
        if state is True:
            return
        if jk74_exempt(cid, uid):
            return
        if state is None:                                  # تعذر التحقق: مبنمسحش حاجة
            if reason == "admin":
                jk74_notice_broken(c, cid)
            return
        try:
            m.delete()
        except Exception as e:
            print(f"jk74 delete: {type(e).__name__}: {e}", flush=True)
        jk74_send_prompt(c, cid, uid, cfg)
        block = True
    except Exception as e:
        if type(e).__name__ == "StopPropagation":
            raise
        print(f"jk74 gate: {type(e).__name__}: {e}", flush=True)
        return
    if block:
        jk74_stop(m)


@app.on_chat_member_updated(group=-3340)
def jk74_member_event(c, upd):
    """اشترك في القناة: التنبيهات اللي اتبعتتله تتمسح. غادر: نمسح تأكيد الاشتراك فورا."""
    try:
        chat_id = upd.chat.id
        if chat_id not in JK74_CHANNEL_IDS:
            return
        member = upd.new_chat_member or upd.old_chat_member
        if not member or not member.user:
            return
        uid = member.user.id
        key = (chat_id, uid)
        new = upd.new_chat_member
        now_member = bool(new and (_jk74_status(new) in JK74_MEMBER_STATUS
                                   or (_jk74_status(new) == "RESTRICTED" and getattr(new, "is_member", True))))
        if now_member:
            JK74_OK[key] = _g74_tm.time()
            with _JK74_LOCK:
                pending = JK74_PENDING.pop(key, [])
            for pcid, mid in pending:
                try:
                    c.delete_messages(pcid, mid)
                except Exception:
                    pass
        else:
            JK74_OK.pop(key, None)
    except Exception as e:
        print(f"jk74 member event: {type(e).__name__}: {e}", flush=True)


# ---------------------------------------------------------------------------------------------------
# رسايل الصلاحيات (نفس صياغة البوت التاني)
# ---------------------------------------------------------------------------------------------------
JK74_REWRITE = {
    "البوت نفسه محتاج صلاحية إضافة مشرفين عشان ينزله 🎸": JK74_NO_PERM_BOT,
    "✨ لا املك الصلاحيه لفعل هذا": JK74_NO_PERM_BOT,
    "ما قدرت انزل العضو من الادمن\nلازم اكون انا اللي رافعه ومعايا صلاحية اضافة المشرفين": JK74_CANT_DEMOTE,
}


def jk74_rewrite(text):
    """النص الجديد لو الرسالة من رسايل فشل الصلاحيات المعروفة (مطابقة تامة)، والا None."""
    if not isinstance(text, str):
        return None
    return JK74_REWRITE.get(text.strip())


def jk74_wrap(orig):
    def wrapped(self, *args, **kwargs):
        try:
            if args:
                new = jk74_rewrite(args[0])
                if new:
                    args = (new,) + tuple(args[1:])
            else:
                new = jk74_rewrite(kwargs.get("text"))
                if new:
                    kwargs["text"] = new
        except Exception as e:
            print(f"jk74 rewrite: {type(e).__name__}: {e}", flush=True)
        return orig(self, *args, **kwargs)
    wrapped.__jk74__ = True
    wrapped.__doc__ = getattr(orig, "__doc__", None)
    return wrapped


def jk74_install(cls):
    for name in ("reply_text", "reply"):
        orig = getattr(cls, name, None)
        if orig is not None and not getattr(orig, "__jk74__", False):
            setattr(cls, name, jk74_wrap(orig))


try:
    from pyrogram.types import Message as _Jk74Message
    jk74_install(_Jk74Message)
except Exception as _e74:
    print(f"jk74 install: {type(_e74).__name__}: {_e74}", flush=True)
