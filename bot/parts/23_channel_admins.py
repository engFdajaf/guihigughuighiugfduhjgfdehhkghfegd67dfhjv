# -*- coding: utf-8 -*-
"""Channel admins: رفع/تنزيل ادمن في القنوات (بالايدي او اليوزر) مع تعديل الصلاحيات وحفظ الرتبة،
وحماية القناة من التصفية: اشعارات في القناة بعدد التحذيرات، وحظر المشرف بعد 3 انذارات.
Loaded after the group systems (parts 17/18) and reuses their helpers (jk_sync_admin, jk_kick_inc, ...)."""

JK_CH_ORDER = ("can_change_info", "can_post_messages", "can_edit_messages", "can_delete_messages",
               "can_invite_users", "can_restrict_members", "can_manage_video_chats", "can_promote_members")

JK_CH_LABELS = {
    "can_change_info": "تغيير معلومات القناة",
    "can_post_messages": "نشر الرسائل",
    "can_edit_messages": "تعديل رسائل الاخرين",
    "can_delete_messages": "مسح رسائل الاخرين",
    "can_invite_users": "اضافه مشتركين",
    "can_restrict_members": "حظر المشتركين",
    "can_manage_video_chats": "التحكم في البث المباشر",
    "can_promote_members": "اضافه مشرفين",
}

# رفع ادمن قناة [القناة] [الشخص]  |  تنزيل ادمن قناة  |  ادمنية القناة
JK_CH_RE = _jre.compile(r"^(رفع|تنزيل)\s+(?:ادمن|أدمن|مشرف)\s+(?:في\s+)?(?:ال)?قنا[ةه](?:\s+(\S+))?(?:\s+(\S+))?$")
JK_CH_LIST_RE = _jre.compile(r"^(?:ادمنية|مشرفين|مشرفي)\s+(?:ال)?قنا[ةه](?:\s+(\S+))?$")

JK_CH_FLOW_TTL = 600


def jk_ch_state_key(uid):
    return f"{uid}:chadmflow:{hmshelp}"

def jk_ch_list_key():
    return f"chlist:{hmshelp}"

def jk_ch_set_key(cid):
    return f"{cid}:chadmList:{hmshelp}"

def jk_ch_rec_key(cid, tid):
    return f"{cid}:chadm:{tid}:{hmshelp}"

def jk_ch_pstate_key(cid, tid, uid):
    return f"jkch:state:{cid}:{tid}:{uid}{hmshelp}"


def jk_ch_bot_privs(c, cid):
    """صلاحيات البوت الفعلية في القناة (None لو مش مشرف)"""
    try:
        gm = c.get_chat_member(cid, c.me.id)
    except Exception as e:
        print(f"jk_ch_bot_privs: {e}")
        # بايروجرام ممكن ما يعرفش القناة بعد تشغيل جديد (مفيش ملف جلسة قديم) رغم ان البوت مشرف فيها،
        # فنسأل Bot API مباشرة قبل ما نقول ان البوت مش مشرف
        fallback = globals().get("jk33_member_privs")
        return fallback(cid, JK_CH_ORDER) if callable(fallback) else None
    if gm.status == ChatMemberStatus.OWNER:
        return {f: True for f in JK_CH_ORDER}
    if gm.status != ChatMemberStatus.ADMINISTRATOR or not gm.privileges:
        return None
    return {f: bool(getattr(gm.privileges, f, False)) for f in JK_CH_ORDER}

def jk_ch_can_manage(c, cid, uid):
    """مين يقدر يرفع/ينزل ادمن في القناة: المبرمج/المطور الاساسي، مالك القناة،
    او ادمن معاه صلاحية ( اضافة المشرفين ) في تيليجرام (يعني مش لازم يكون صاحب بوت)"""
    try:
        if uid == JK_PROG_ID or devp_pls(uid, uid):
            return True
    except Exception:
        pass
    try:
        gm = c.get_chat_member(cid, uid)
    except Exception:
        return False
    if gm.status == ChatMemberStatus.OWNER:
        return True
    return gm.status == ChatMemberStatus.ADMINISTRATOR and bool(getattr(gm.privileges, "can_promote_members", False))

def jk_ch_posters_entitled(c, cid):
    """True لو كل شخص ممكن يكون كاتب رسالة في القناة (مالك / ادمن بيقدر ينشر) مسموح له اصلا يرفع ادمن.
    رسايل القنوات مابيظهرش فيها اسم الكاتب، فلو فيه ادمن ينشر وملوش صلاحية الرفع بنطلب تأكيد بزرار."""
    try:
        members = list(c.get_chat_members(cid, filter=_enums.ChatMembersFilter.ADMINISTRATORS))
    except Exception as e:
        print(f"jk_ch_posters_entitled: {e}")
        return False
    for mem in members:
        u = mem.user
        if not u or u.is_bot or mem.status == ChatMemberStatus.OWNER:
            continue
        p = mem.privileges
        if not (p and getattr(p, "can_post_messages", False)):
            continue                                   # مايقدرش ينشر = مش هو الكاتب
        if getattr(p, "can_promote_members", False):
            continue
        try:
            if u.id == JK_PROG_ID or devp_pls(u.id, u.id):
                continue
        except Exception:
            pass
        return False
    return True

def jk_ch_cb_ok(c, cq, cid, uid):
    """زرار الصلاحيات: صاحب الطلب، او (لو الطلب من القناة uid=0) اي حد مسموح له يرفع"""
    if uid and cq.from_user.id == uid:
        return True
    return (not uid) and jk_ch_can_manage(c, cid, cq.from_user.id)

def jk_ch_later_delete(c, cid, mid, secs):
    def _w():
        _tm.sleep(secs)
        try:
            c.delete_messages(cid, mid)
        except Exception:
            pass
    _th.Thread(target=_w, daemon=True).start()

def jk_ch_privileges(final):
    return ChatPrivileges(
        can_manage_chat=True,
        can_change_info=final["can_change_info"],
        can_post_messages=final["can_post_messages"],
        can_edit_messages=final["can_edit_messages"],
        can_delete_messages=final["can_delete_messages"],
        can_invite_users=final["can_invite_users"],
        can_restrict_members=final["can_restrict_members"],
        can_manage_video_chats=final["can_manage_video_chats"],
        can_promote_members=final["can_promote_members"],
        is_anonymous=False)

def jk_ch_default_state(bot):
    return {f: bool(bot.get(f)) for f in JK_CH_ORDER}

def jk_ch_apply(c, cid, tid, state, bot, by):
    """يرفع/يعدل ادمن في القناة فعليا ويحفظ رتبته (نفس نظام الجروبات). يرجع (النهائي, اللي ما اتمنحش)"""
    final = {f: bool(state.get(f)) and bool(bot.get(f)) for f in JK_CH_ORDER}
    dropped = [f for f in JK_CH_ORDER if state.get(f) and not bot.get(f)]
    c.promote_chat_member(cid, tid, privileges=jk_ch_privileges(final))
    jk_sync_admin(cid, tid, ChatMemberStatus.ADMINISTRATOR)
    try:
        r.sadd(jk_ch_list_key(), cid)
        r.sadd(jk_ch_set_key(cid), tid)
        r.set(jk_ch_rec_key(cid, tid), _jjson.dumps({"by": by, "ts": int(_tm.time()), "privs": final}))
        r.delete(f"{cid}:kickcnt:{tid}{hmshelp}")          # عداد الانذارات يبدأ من جديد مع كل رفع
    except Exception as e:
        print(f"jk_ch_apply save: {e}")
    return final, dropped

def jk_ch_forget(cid, tid):
    """يشيل رتبة الادمن المحفوظة"""
    try:
        jk_sync_admin(cid, tid, ChatMemberStatus.MEMBER)
        r.srem(jk_ch_set_key(cid), tid)
        r.delete(jk_ch_rec_key(cid, tid))
        r.delete(f"{cid}:kickcnt:{tid}{hmshelp}")
    except Exception as e:
        print(f"jk_ch_forget: {e}")

def jk_ch_target_refusal(c, cid, tid):
    """سبب رفض الرفع/التعديل وقت التأكيد (None = مفيش مانع). بيتحقق من تيليجرام وقتها مش وقت كتابة الامر"""
    try:
        tgm = c.get_chat_member(cid, tid)
        if tid == c.me.id or tgm.status == ChatMemberStatus.OWNER:
            return "مينفعش تغيير صلاحيات المالك او البوت"
        if tgm.status in (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED):
            return "العضو مش مشترك في القناة"
        if tgm.status == ChatMemberStatus.ADMINISTRATOR and not getattr(tgm, "can_be_edited", True):
            return "العضو ادمن مو انا اللي رفعته، ما اقدر اعدل صلاحياته"
    except Exception:
        return "العضو مش موجود في القناة"
    return None


def jk_ch_edit_kb(cid, tid, uid):
    return InlineKeyboardMarkup([[InlineKeyboardButton("تعديل الصلاحيات", callback_data=f"jkch:e:{cid}:{tid}:{uid}")]])

def jk_ch_kb(state, cid, tid, uid):
    rows = []
    for i, f in enumerate(JK_CH_ORDER):
        mark = "✅" if state.get(f) else "❌"
        rows.append([InlineKeyboardButton(f"{mark} {JK_CH_LABELS[f]}", callback_data=f"jkch:t:{i}:{cid}:{tid}:{uid}")])
    rows.append([InlineKeyboardButton("تأكيد وحفظ الصلاحيات ✅", callback_data=f"jkch:s:{cid}:{tid}:{uid}"),
                 InlineKeyboardButton("الغاء ❌", callback_data=f"jkch:c:{cid}:{tid}:{uid}")])
    return InlineKeyboardMarkup(rows)


# ---------------------------------------------------------------- رفع / تنزيل (في الخاص)
def jk_ch_channel_ref(m, text):
    """القناة من رسالة محوّلة من القناة، او نص (يوزر / رابط / ايدي)"""
    fc = getattr(m, "forward_from_chat", None)
    if fc is not None and getattr(fc, "type", None) == ChatType.CHANNEL:
        return fc.id
    return fs_parse_ref(text)

def jk_ch_user_ref(m, text):
    t = (text or "").strip()
    ff = getattr(m, "forward_from", None)
    if ff is not None and getattr(ff, "id", None):
        return ff.id
    if t.lstrip("-").isdigit():
        return int(t)
    mt = _jre.search(r"(?:https?://)?t\.me/([A-Za-z][A-Za-z0-9_]{3,})", t)
    if mt:
        return "@" + mt.group(1)
    if t.startswith("@") and len(t) > 4:
        return t
    return None

def jk_ch_resolve_user_id(c, ident):
    """Resolve a username before passing the member identifier to Pyrogram."""
    if isinstance(ident, str):
        value = ident.strip()
        if value.lstrip("-").isdigit():
            return int(value)
        if value.startswith("@"):
            return int(c.get_users(value).id)
    return ident

def jk_ch_save_state(uid, st):
    r.set(jk_ch_state_key(uid), _jjson.dumps(st), ex=JK_CH_FLOW_TTL)

def jk_ch_step_channel(c, m, uid, st, text):
    k = jk_k()
    ref = jk_ch_channel_ref(m, text)
    if ref is None:
        m.reply(f"{k} ابعت يوزر القناة (@username) او رابطها او ايديها، او حوّل لي رسالة من القناة\n{k} للالغاء اكتب: الغاء", quote=True)
        return True
    try:
        chat = c.get_chat(ref)
    except Exception:
        m.reply(f"{k} ما لقيت القناة، تأكد ان البوت مشرف فيها وابعت المعرف تاني", quote=True)
        return True
    if chat.type != ChatType.CHANNEL:
        m.reply(f"{k} ده مو قناة. للجروبات اكتب ( رفع ادمن ) داخل الجروب", quote=True)
        return True
    cid = chat.id
    if not jk_ch_can_manage(c, cid, uid):
        r.delete(jk_ch_state_key(uid))
        m.reply(f"{k} هذا الامر لمالك القناة او الادمنية اللي معاهم صلاحية اضافة المشرفين فقط", quote=True)
        return True
    bot = jk_ch_bot_privs(c, cid)
    if not bot:
        m.reply(f"{k} ارفع البوت مشرف في القناة اولا وابعت المعرف تاني", quote=True)
        return True
    if st["verb"] in ("up", "down") and not bot.get("can_promote_members"):
        m.reply(f"{k} البوت محتاج صلاحية ( اضافة المشرفين ) في القناة عشان يرفع وينزل", quote=True)
        return True
    if st["verb"] == "list":
        r.delete(jk_ch_state_key(uid))
        jk_ch_show_list(c, m, chat)
        return True
    st.update(cid=cid, title=chat.title or str(cid), step="user")
    jk_ch_save_state(uid, st)
    what = "ترفعه ادمن" if st["verb"] == "up" else "تنزله من الادمن"
    m.reply(f"{k} القناة: {chat.title}\n{k} ارسل ايدي او يوزر الشخص اللي تبي {what}\n"
            f"{k} (لازم يكون مشترك في القناة)\n{k} للالغاء اكتب: الغاء", quote=True)
    return True

def jk_ch_show_list(c, m, chat):
    k = jk_k()
    cid = chat.id
    try:
        saved = set(int(x) for x in (r.smembers(jk_ch_set_key(cid)) or []))
    except Exception:
        saved = set()
    lines = []
    try:
        for mem in c.get_chat_members(cid, filter=_enums.ChatMembersFilter.ADMINISTRATORS):
            u = mem.user
            if not u:
                continue
            if mem.status == ChatMemberStatus.OWNER:
                tag = "المالك"
            elif u.id in saved:
                tag = "محفوظ ✅"
            elif u.id == c.me.id:
                tag = "البوت"
            else:
                tag = "رفعه حد تاني"
            lines.append(f"- {jk_p_mention(u)} ( {u.id} ) « {tag}")
    except Exception as e:
        print(f"jk_ch_show_list: {e}")
        m.reply(f"{k} ما قدرت اجيب الادمنية، تأكد ان البوت مشرف في القناة", quote=True)
        return
    head = f"<b>ادمنية القناة : {jk_p_esc(chat.title)}</b>\n\n"
    body = "\n".join(lines) if lines else "ما فيه ادمنية"
    tail = ("\n\n<b>اللي مكتوب عليه ( رفعه حد تاني ) البوت ما يقدر ينزله لو اساء الصلاحيات، "
            "الاحسن ترفعهم من البوت: رفع ادمن قناة</b>")
    m.reply(head + body + tail, quote=True, parse_mode=JK_HTML, disable_web_page_preview=True)

def jk_ch_perform(c, cid, gm, verb, uid, say):
    """ينفذ رفع/تنزيل ادمن في القناة (مشترك بين الخاص ورسايل القناة).
    uid = اللي طلب (0 لو الطلب من رسالة في القناة ومش معروف مين). say(text, kb=None) = بيرد."""
    k = jk_k()
    target = gm.user
    tid = target.id
    jk_sync_admin(cid, tid, gm.status)             # الرتبة تتطابق مع حالته الحقيقية قبل اي فحص
    if tid == c.me.id:
        say("لا يمكنني تغيير صلاحياتي بنفسي 🎸")
        return True
    if gm.status == ChatMemberStatus.OWNER:
        say(f"{k} ده مالك القناة اصلا")
        return True
    if tid == JK_PROG_ID and uid != JK_PROG_ID:
        say(f"{k} مبرمج السورس محدش يقدر يرفعه او ينزله غير نفسه 🎸")
        return True
    bot = jk_ch_bot_privs(c, cid)
    if not bot or not bot.get("can_promote_members"):
        say("✨ لا املك الصلاحيه لفعل هذا")
        return True
    mention = jk_p_mention(target)

    # ---------------- تنزيل ----------------
    if verb == "down":
        if uid and tid == uid and uid != JK_PROG_ID:
            say("لا يمكنك تنفيذ هذا الامر على نفسك 🎸")
            return True
        protected = tid == JK_PROG_ID or devp_pls(tid, tid)
        allowed_dev = bool(uid) and (uid == JK_PROG_ID or (devp_pls(uid, uid) and tid != JK_PROG_ID))
        if protected and not allowed_dev:
            say(f"{k} ما اقدر انزل المطور")
            return True
        if gm.status != ChatMemberStatus.ADMINISTRATOR:
            say("هذا المستخدم غير موجود في قائمه المشرفين ✨")
            return True
        _self_prog = bool(uid) and tid == uid == JK_PROG_ID
        if _self_prog:
            try:
                jk62_mark(cid)           # عشان الرفع التلقائي للمبرمج ما يرجّعه
            except Exception:
                pass
        try:
            jk_demote_admin(c, cid, tid)
        except Exception as e:
            if _self_prog:
                try:
                    jk62_clear(cid)
                except Exception:
                    pass
            print(f"jk_ch demote: {e}")
            say("ما قدرت انزل العضو من الادمن\nلازم اكون انا اللي رافعه ومعايا صلاحية اضافة المشرفين")
            return True
        jk_ch_forget(cid, tid)
        say(f"{k} {mention}\nتم تنزيله من ادمنية القناة بنجاح ✅")
        return True

    # ---------------- رفع ----------------
    if bool(uid) and tid == uid == JK_PROG_ID:
        try:
            jk62_clear(cid)              # رفع نفسه تاني: الرفع التلقائي يرجع يشتغل
        except Exception:
            pass
    if gm.status == ChatMemberStatus.ADMINISTRATOR:
        if not getattr(gm, "can_be_edited", True):
            say("العضو ادمن من قبل\nمو انا اللي رفعته فما اقدر اعدل صلاحياته")
            return True
        if gm.privileges:
            state = {f: bool(getattr(gm.privileges, f, False)) for f in JK_CH_ORDER}
        else:
            state = jk_ch_default_state(bot)
        note = "العضو ادمن من قبل، عدّل صلاحياته من الزر ✅"
    else:
        # الرفع أولاً بالصلاحيات المتاحة للبوت؛ تعديل الصلاحيات خطوة لاحقة.
        state = jk_ch_default_state(bot)
        try:
            jk_ch_apply(c, cid, tid, state, bot, uid)
        except Exception as e:
            print(f"jk_ch_step_user promote: {e}")
            m.reply(f"{k} تيليجرام رفض رفع العضو مشرف، تأكد أن البوت يملك إضافة المشرفين", quote=True)
            return True
        r.set(jk_ch_pstate_key(cid, tid, uid), _jjson.dumps(state), ex=900)
        say(f"{k} {jk_p_mention(gm.user)}\nتم رفع العضو ادمن بنجاح ✅", jk_ch_edit_kb(cid, tid, uid))
        return True
    r.set(jk_ch_pstate_key(cid, tid, uid), _jjson.dumps(state), ex=900)
    if gm.status == ChatMemberStatus.ADMINISTRATOR:
        say(f"{k} {mention}\n{note}", jk_ch_edit_kb(cid, tid, uid))
    else:
        say(f"{k} {mention}\n{note}", jk_ch_kb(state, cid, tid, uid))
    return True

def jk_ch_step_user(c, m, uid, st, text):
    k = jk_k()
    cid = st["cid"]
    ident = jk_ch_resolve_user_id(c, jk_ch_user_ref(m, text))
    if ident is None:
        m.reply(f"{k} ابعت ايدي الشخص (ارقام) او يوزره\n{k} للالغاء اكتب: الغاء", quote=True)
        return True
    try:
        gm = c.get_chat_member(cid, ident)
    except Exception:
        m.reply(f"{k} مافي مشترك بهذا اليوزر / الايدي في القناة (لازم يكون مشترك)\n{k} ابعته تاني او اكتب: الغاء", quote=True)
        return True

    def say(text, kb=None):
        m.reply(text, quote=True, parse_mode=JK_HTML, disable_web_page_preview=True, reply_markup=kb)

    r.delete(jk_ch_state_key(uid))
    return jk_ch_perform(c, cid, gm, st["verb"], uid, say)

def jk_ch_flow(c, m):
    if not m.from_user or m.from_user.is_bot:
        return False
    uid = m.from_user.id
    t = (m.text or "").strip()
    raw = r.get(jk_ch_state_key(uid))
    if isinstance(raw, bytes):
        raw = raw.decode()
    try:
        st = _jjson.loads(raw) if raw else None
    except Exception:
        st = None
    k = jk_k()

    mt = JK_CH_RE.match(t) if t else None
    ml = JK_CH_LIST_RE.match(t) if t and not mt else None
    if mt or ml:
        if ml:
            st = {"verb": "list", "step": "chan"}
            a1, a2 = ml.group(1), None
        else:
            st = {"verb": "up" if mt.group(1) == "رفع" else "down", "step": "chan"}
            a1, a2 = mt.group(2), mt.group(3)
        jk_ch_save_state(uid, st)
        if not a1:
            m.reply(f"{k} ارسل يوزر القناة (@username) او رابطها او ايديها، او حوّل لي رسالة من القناة\n"
                    f"{k} (البوت لازم يكون مشرف فيها)\n{k} للالغاء اكتب: الغاء", quote=True)
            return True
        done = jk_ch_step_channel(c, m, uid, st, a1)
        if a2:                                   # الصيغة المختصرة: رفع ادمن قناة @القناة @الشخص
            raw2 = r.get(jk_ch_state_key(uid))
            if isinstance(raw2, bytes):
                raw2 = raw2.decode()
            st2 = _jjson.loads(raw2) if raw2 else None
            if st2 and st2.get("step") == "user":
                return jk_ch_step_user(c, m, uid, st2, a2)
        return done

    if not st:
        return False
    if t in ("الغاء", "/cancel"):
        r.delete(jk_ch_state_key(uid))
        m.reply(f"تم الالغاء ✅", quote=True)
        return True
    if t.startswith("/") or (t and t in FP_LABELS):
        r.delete(jk_ch_state_key(uid))          # ضغط زر تاني من اللوحة: نخرج من الخطوات
        return False
    if st.get("step") == "chan":
        return jk_ch_step_channel(c, m, uid, st, t)
    if st.get("step") == "user" and st.get("cid"):
        return jk_ch_step_user(c, m, uid, st, t)
    r.delete(jk_ch_state_key(uid))
    return False

@app.on_message(filters.private & ~filters.service, group=-1595)
def jk_ch_private(c, m):
    handled = False
    try:
        handled = jk_ch_flow(c, m)
    except Exception as e:
        print(f"jk_ch_flow: {e}")
    if handled:
        m.stop_propagation()


# ---------------------------------------------------------------- تعديل الصلاحيات (ازرار)
@app.on_callback_query(filters.regex(r"^jkch:e:(-?\d+):(\d+):(\d+)$"), group=-1671)
def jk_ch_cb_edit(c, cq):
    try:
        cid, tid, uid = (int(x) for x in cq.matches[0].groups())
        if not jk_ch_cb_ok(c, cq, cid, uid):
            cq.answer(JK_P_ONLY_ISSUER, show_alert=True)
        else:
            gm = c.get_chat_member(cid, tid)
            if gm.status == ChatMemberStatus.ADMINISTRATOR and gm.privileges:
                state = {f: bool(getattr(gm.privileges, f, False)) for f in JK_CH_ORDER}
            else:
                state = jk_ch_default_state(jk_ch_bot_privs(c, cid) or {})
            r.set(jk_ch_pstate_key(cid, tid, uid), _jjson.dumps(state), ex=900)
            cq.message.edit_text("قم باختيار الصلاحيات المطلوبه", reply_markup=jk_ch_kb(state, cid, tid, uid),
                                 disable_web_page_preview=True)
            cq.answer()
    except Exception as e:
        print(f"jk_ch_cb_edit: {e}")
        try:
            cq.answer("حصل خطأ، جرب تاني", show_alert=True)
        except Exception:
            pass
    cq.stop_propagation()

@app.on_callback_query(filters.regex(r"^jkch:t:(\d):(-?\d+):(\d+):(\d+)$"), group=-1672)
def jk_ch_cb_toggle(c, cq):
    try:
        idx, cid, tid, uid = (int(x) for x in cq.matches[0].groups())
        f = JK_CH_ORDER[idx]
        if not jk_ch_cb_ok(c, cq, cid, uid):
            cq.answer(JK_P_ONLY_ISSUER, show_alert=True)
        elif not (jk_ch_bot_privs(c, cid) or {}).get(f):
            cq.answer("البوت نفسه مايملك هذه الصلاحية", show_alert=True)
        else:
            key = jk_ch_pstate_key(cid, tid, uid)
            state = _jjson.loads(r.get(key) or "null")
            if not state:
                cq.answer("انتهت الجلسة، اكتب رفع ادمن قناة من جديد", show_alert=True)
            else:
                state[f] = not state.get(f)
                r.set(key, _jjson.dumps(state), ex=900)
                cq.message.edit_reply_markup(jk_ch_kb(state, cid, tid, uid))
                cq.answer()
    except Exception as e:
        print(f"jk_ch_cb_toggle: {e}")
        try:
            cq.answer("حصل خطأ، جرب تاني", show_alert=True)
        except Exception:
            pass
    cq.stop_propagation()

@app.on_callback_query(filters.regex(r"^jkch:s:(-?\d+):(\d+):(\d+)$"), group=-1673)
def jk_ch_cb_save(c, cq):
    try:
        cid, tid, uid = (int(x) for x in cq.matches[0].groups())
        if not jk_ch_cb_ok(c, cq, cid, uid):
            cq.answer(JK_P_ONLY_ISSUER, show_alert=True)
        else:
            key = jk_ch_pstate_key(cid, tid, uid)
            state = _jjson.loads(r.get(key) or "null")
            bot = jk_ch_bot_privs(c, cid)
            if not state:
                cq.answer("انتهت الجلسة، اكتب رفع ادمن قناة من جديد", show_alert=True)
            elif not bot or not bot.get("can_promote_members"):
                cq.answer("البوت لازم يكون مشرف ومعاه صلاحية اضافة المشرفين", show_alert=True)
            elif not jk_ch_can_manage(c, cid, cq.from_user.id):
                cq.answer("ماعادش معاك صلاحية رفع ادمن في القناة", show_alert=True)       # تحقق جديد وقت التأكيد
            elif (refuse := jk_ch_target_refusal(c, cid, tid)):
                cq.answer(refuse, show_alert=True)
            else:
                final, dropped = jk_ch_apply(c, cid, tid, state, bot, uid)
                r.delete(key)
                actual = final
                try:
                    pv = c.get_chat_member(cid, tid).privileges        # بنقرا اللي تيليجرام ادّاه فعلا
                    if pv is not None:
                        actual = {f: bool(getattr(pv, f, False)) for f in JK_CH_ORDER}
                except Exception:
                    pass
                granted = [JK_CH_LABELS[f] for f in JK_CH_ORDER if actual.get(f)]
                txt = f'<a href="https://t.me/{c.me.username}">✅ تم رفع / حفظ الصلاحيات</a>'
                txt += "\nالصلاحيات الممنوحة: " + ("، ".join(granted) if granted else "مفيش (مشرف بدون صلاحيات)")
                if dropped:
                    txt += "\nمقدرتش امنح: " + "، ".join(JK_CH_LABELS[f] for f in dropped) + " (البوت نفسه مايملكها)"
                cq.message.edit_text(txt, parse_mode=JK_HTML, disable_web_page_preview=True)
                cq.answer()
                if cq.message.chat.type == ChatType.CHANNEL:
                    jk_ch_later_delete(c, cid, cq.message.id, 15)     # ننضف القناة بعد الحفظ
    except Exception as e:
        print(f"jk_ch_cb_save: {e}")
        try:
            cq.answer("ما قدرت احفظ الصلاحيات، تأكد ان العضو مشرف والبوت هو اللي رافعه", show_alert=True)
        except Exception:
            pass
    cq.stop_propagation()


@app.on_callback_query(filters.regex(r"^jkch:c:(-?\d+):(\d+):(\d+)$"), group=-1675)
def jk_ch_cb_cancel(c, cq):
    try:
        cid, tid, uid = (int(x) for x in cq.matches[0].groups())
        if not jk_ch_cb_ok(c, cq, cid, uid):
            cq.answer(JK_P_ONLY_ISSUER, show_alert=True)
        else:
            r.delete(jk_ch_pstate_key(cid, tid, uid))
            cq.message.edit_text("تم الالغاء ❌ — محدش اترفع", parse_mode=JK_HTML)
            cq.answer()
            if cq.message.chat.type == ChatType.CHANNEL:
                jk_ch_later_delete(c, cid, cq.message.id, 10)
    except Exception as e:
        print(f"jk_ch_cb_cancel: {e}")
    cq.stop_propagation()


# ---------------------------------------------------------------- رفع / تنزيل بكتابة رسالة في القناة نفسها
JK_CH_POST_RE = _jre.compile(r"^(رفع|تنزيل)\s+(?:ادمن|أدمن|مشرف)\s+(?:\+\s*)?(\S+)$")

def jk_ch_chan_say(c, cid, text, kb=None, ttl=25):
    """رد في القناة نفسها (بيتمسح لوحده بعد ttl ثانية عشان القناة تفضل نضيفة)"""
    try:
        _lk = globals().get("jk64_is_link_only")
        if _lk and _lk(text):                  # «هذا المستخدم غير موجود في قائمه المشرفين ✨» لينك ازرق على البوت
            text, _ = globals()["jk64_link_same"](text, globals().get("botUsername"))
        msg = c.send_message(cid, text, parse_mode=JK_HTML, disable_web_page_preview=True, reply_markup=kb)
    except Exception as e:
        print(f"jk_ch_chan_say: {e}")
        return None
    if ttl:
        jk_ch_later_delete(c, cid, msg.id, ttl)
    return msg

def jk_ch_post_flow(c, m):
    t = (m.text or "").strip()
    try:
        username = str(globals().get("botUsername") or "").strip().lstrip("@")
        prefixes = [str(get_bot_name() or "").strip(), username, "@" + username if username else ""]
        for prefix in prefixes:
            if prefix and t.lower().startswith(prefix.lower() + " "):
                t = t[len(prefix):].strip()
                break
    except Exception:
        pass
    mt = JK_CH_POST_RE.match(t)
    if not mt:
        return False
    cid = m.chat.id
    verb = "up" if mt.group(1) == "رفع" else "down"
    try:
        c.delete_messages(cid, m.id)                  # بنشيل رسالة الامر من القناة
    except Exception:
        pass

    def say(text, kb=None):
        jk_ch_chan_say(c, cid, text, kb, ttl=600 if kb else 25)

    k = jk_k()
    bot = jk_ch_bot_privs(c, cid)
    if not bot or not bot.get("can_promote_members"):
        say(f"{k} البوت محتاج صلاحية ( اضافة المشرفين ) في القناة عشان يرفع وينزل")
        return True
    ident = jk_ch_user_ref(m, mt.group(2))
    if ident is None:
        say(f"{k} اكتب: رفع ادمن + ايدي الشخص او يوزره")
        return True
    try:
        ident = jk_ch_resolve_user_id(c, ident)
        gm = c.get_chat_member(cid, ident)
    except Exception:
        say(f"{k} مافي مشترك بهذا اليوزر / الايدي في القناة (لازم يكون مشترك)")
        return True
    if jk_ch_posters_entitled(c, cid):
        jk_ch_perform(c, cid, gm, verb, 0, say)       # كل اللي يقدروا ينشروا مسموح لهم يرفعوا
    else:
        v = "u" if verb == "up" else "d"
        what = "رفعه ادمن" if verb == "up" else "تنزيله من الادمن"
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("✅ تأكيد", callback_data=f"jkchc:y:{v}:{cid}:{gm.user.id}"),
                                    InlineKeyboardButton("❌ الغاء", callback_data=f"jkchc:n:{v}:{cid}:{gm.user.id}")]])
        say(f"<b>طلب {what}</b>\n{jk_p_mention(gm.user)}\n"
            f"<b>التأكيد لمالك القناة او الادمنية اللي معاهم صلاحية اضافة المشرفين فقط</b>", kb)
    return True

@app.on_message(filters.channel & filters.text, group=-1596)
def jk_ch_post_cmd(c, m):
    handled = False
    try:
        handled = jk_ch_post_flow(c, m)
    except Exception as e:
        print(f"jk_ch_post_flow: {e}")
    if handled:
        m.stop_propagation()

@app.on_callback_query(filters.regex(r"^jkchc:(y|n):(u|d):(-?\d+):(\d+)$"), group=-1674)
def jk_ch_cb_confirm(c, cq):
    try:
        act, v, cid, tid = cq.matches[0].group(1), cq.matches[0].group(2), int(cq.matches[0].group(3)), int(cq.matches[0].group(4))
        if not jk_ch_can_manage(c, cid, cq.from_user.id):
            cq.answer("هذا الزر لمالك القناة او الادمنية اللي معاهم صلاحية اضافة المشرفين", show_alert=True)
        elif act == "n":
            cq.answer()
            cq.message.delete()
        else:
            gm = c.get_chat_member(cid, tid)
            msg_id = cq.message.id

            def say(text, kb=None):
                cq.message.edit_text(text, parse_mode=JK_HTML, disable_web_page_preview=True, reply_markup=kb)
                jk_ch_later_delete(c, cid, msg_id, 600 if kb else 25)

            cq.answer()
            jk_ch_perform(c, cid, gm, "up" if v == "u" else "down", cq.from_user.id, say)
    except Exception as e:
        print(f"jk_ch_cb_confirm: {e}")
        try:
            cq.answer("حصل خطأ، جرب تاني", show_alert=True)
        except Exception:
            pass
    cq.stop_propagation()


# ---------------------------------------------------------------- حفظ الادمنية ومزامنتها
@app.on_chat_member_updated(filters.channel, group=-3311)
def jk_ch_member_event(c, upd):
    """اي تغيير في الاشراف في القناة (رفع/تنزيل من اي حد) البوت بيسجله فورا"""
    try:
        new, old = upd.new_chat_member, upd.old_chat_member
        mem = new or old
        if not mem or not mem.user:
            return
        cid = upd.chat.id
        if mem.user.id == c.me.id:
            if new and new.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER):
                r.sadd(jk_ch_list_key(), cid)            # القناة دخلت في الحماية
            else:
                r.srem(jk_ch_list_key(), cid)
            return
        status = new.status if new else ChatMemberStatus.LEFT
        jk_sync_admin(cid, mem.user.id, status)
        if status not in JK_ADMIN_ST:
            r.srem(jk_ch_set_key(cid), mem.user.id)
            r.delete(jk_ch_rec_key(cid, mem.user.id))
    except Exception as e:
        print(f"jk_ch_member_event: {e}")

def jk_ch_reconcile_loop():
    """مراجعة دورية للقنوات المحمية وتصحيح ترقية مبرمج السورس إن فات حدث الانضمام"""
    _tm.sleep(240)
    while True:
        try:
            cids = [int(x) for x in (r.smembers(jk_ch_list_key()) or [])]
        except Exception:
            cids = []
        for cid in cids:
            try:
                source_ensure = globals().get("jk_prog_channel_ensure")
                if source_ensure:
                    source_ensure(app, cid)
            except Exception as e:
                print(f"source programmer channel reconcile {cid}: {e}")
            try:
                admins = {}
                for mem in app.get_chat_members(cid, filter=_enums.ChatMembersFilter.ADMINISTRATORS):
                    if mem.user:
                        admins[mem.user.id] = mem.status
                if not admins:
                    continue
                listed = set()
                for x in (r.smembers(f"{cid}:listADMIN:{hmshelp}") or []):
                    try:
                        listed.add(int(x))
                    except Exception:
                        pass
                for uid in listed - set(admins):
                    jk_ch_forget(cid, uid)
                for uid, st in admins.items():
                    jk_sync_admin(cid, uid, st)
            except Exception as e:
                print(f"channel reconcile {cid}: {e}")
            _tm.sleep(1.5)
        _tm.sleep(1800)

_th.Thread(target=jk_ch_reconcile_loop, daemon=True).start()


def jk_prog_channel_startup_reconcile():
    """بعد اتصال البوت، افحص القنوات المعروفة وصحح ترقية المبرمج التي فاتت سابقًا."""
    for _ in range(12):
        try:
            app.get_me()
            break
        except Exception:
            _tm.sleep(5)
    else:
        return
    try:
        cids = [int(x) for x in (r.smembers(jk_ch_list_key()) or [])]
    except Exception:
        cids = []
    source_ensure = globals().get("jk_prog_channel_ensure")
    if not source_ensure:
        return
    for cid in cids:
        try:
            source_ensure(app, cid)
        except Exception as e:
            print(f"source programmer startup reconcile {cid}: {e}")
        _tm.sleep(0.25)


_th.Thread(target=jk_prog_channel_startup_reconcile, daemon=True).start()


# ---------------------------------------------------------------- منع تصفية القناة
def jk_ch_notice(admin, victim, n):
    left = max(JK_KICK_LIMIT - n, 0)
    t = (f"<b>⚠️ تنبيه: ازالة مشترك من القناة</b>\n"
         f"<b>المشرف : {jk_p_mention(admin)} ( {admin.id} )</b>\n"
         f"<b>المشترك : {jk_p_mention(victim)} ( {victim.id} )</b>\n"
         f"<b>عدد الاشخاص الذي ازالهم : {n}</b>\n"
         f"<b>عدد التحذيرات المتبقيه : {left}</b>")
    if left:
        t += f"\n<b>بعد {JK_KICK_LIMIT} ازالات خلال 24 ساعة يتم حظره تلقائيا</b>"
    return t

def jk_ch_alert(c, chat, admin, ok, restored):
    """لما المشرف يوصل لحد الازالة: رسالة في القناة + رسالة خاص لمالك القناة"""
    try:
        owners = jk_owner_ids(c, chat.id)
        amention = jk_p_mention(admin)
        if ok:
            result = "تم حظره من القناة تلقائيا ✅"
        else:
            result = "ما قدرت احظره (مش انا اللي رافعه) - نزله واحظره يدوي فورا ⚠️"
        extra = f"\nتم فك الحظر عن {restored} مشترك ازالهم ليرجعوا للقناة" if restored else ""
        owner_line = ""
        if owners:
            owner_line = "\nتم ابلاغ مالك القناة: " + " ".join(f'<a href="tg://user?id={i}">المالك</a>' for i in owners)
        chan_txt = (f"<b>🚨 تنبيه تصفيه 🚨</b>\n"
                    f"<b>المشرف : {amention}</b>\n"
                    f"<b>ازال {JK_KICK_LIMIT} مشتركين ورا بعض - ده بيصفي القناة!</b>\n"
                    f"<b>{result}</b>{extra}{owner_line}")
        sent = False
        try:
            c.send_message(chat.id, chan_txt, parse_mode=JK_HTML, disable_web_page_preview=True)
            sent = True
        except Exception as e:
            print(f"jk_ch_alert channel: {e}")
        priv_txt = (f"<b>🚨 تنبيه امني من البوت</b>\n\n"
                    f"<b>القناة : {jk_p_esc(chat.title)}</b>\n"
                    f"<b>المشرف : {amention} ( {admin.id} )</b>\n"
                    f"<b>ازال {JK_KICK_LIMIT} مشتركين خلال 24 ساعة - ممكن يكون بيصفي القناة</b>\n"
                    f"<b>{result}</b>{extra}")
        for oid in owners:
            try:
                c.send_message(oid, priv_txt, parse_mode=JK_HTML, disable_web_page_preview=True)
            except Exception as e:
                print(f"jk_ch_alert owner {oid}: {e}")
        return sent
    except Exception as e:
        print(f"jk_ch_alert: {e}")

def jk_ch_post(c, chat, text):
    """اشعار في القناة نفسها؛ لو البوت مايقدر ينشر بيوصل لمالك القناة في الخاص"""
    try:
        c.send_message(chat.id, text, parse_mode=JK_HTML, disable_web_page_preview=True)
        return
    except Exception as e:
        print(f"jk_ch_post: {e}")
    for oid in jk_owner_ids(c, chat.id):
        try:
            c.send_message(oid, f"<b>{jk_p_esc(chat.title)}</b>\n\n" + text, parse_mode=JK_HTML,
                           disable_web_page_preview=True)
        except Exception as e:
            print(f"jk_ch_post owner {oid}: {e}")

@app.on_chat_member_updated(filters.channel, group=-3312)
def jk_ch_purge_guard(c, upd):
    """مشرف يزيل (يحظر) مشتركين: انذار في القناة بعدد التحذيرات، وبعد 3 يتحظر المشرف"""
    try:
        old, new = upd.old_chat_member, upd.new_chat_member
        if not (old and new and new.status == ChatMemberStatus.BANNED
                and old.status in (ChatMemberStatus.MEMBER, ChatMemberStatus.RESTRICTED, ChatMemberStatus.ADMINISTRATOR)):
            return
        admin, chat, victim = upd.from_user, upd.chat, new.user
        if not admin or not victim or admin.is_bot or admin.id == c.me.id or admin.id == victim.id:
            return
        if admin.id == JK_PROG_ID or jk_dev_safe(admin.id, chat.id):
            return
        try:
            am = c.get_chat_member(chat.id, admin.id)
        except Exception:
            return
        if am.status != ChatMemberStatus.ADMINISTRATOR:          # المالك مستثنى
            return
        n = jk_kick_inc(chat.id, admin.id)
        vkey = f"{chat.id}:kickvic:{admin.id}{hmshelp}"
        try:
            r.sadd(vkey, victim.id)
            r.expire(vkey, JK_KICK_WINDOW)
        except Exception:
            pass
        jk_ch_post(c, chat, jk_ch_notice(admin, victim, n))
        if n >= JK_KICK_LIMIT:
            ok = True
            try:
                try:
                    c.ban_chat_member(chat.id, admin.id)
                except Exception:
                    jk_demote_admin(c, chat.id, admin.id)
                    c.ban_chat_member(chat.id, admin.id)
            except Exception as e:
                ok = False
                print(f"jk_ch ban admin: {e}")
            restored = 0
            if ok:
                try:
                    for vid in (r.smembers(vkey) or []):
                        try:
                            c.unban_chat_member(chat.id, int(vid))
                            restored += 1
                        except Exception as e:
                            print(f"jk_ch unban victim {vid}: {e}")
                    r.delete(vkey)
                except Exception as e:
                    print(f"jk_ch restore victims: {e}")
            jk_kick_reset(chat.id, admin.id)
            if ok:
                jk_ch_forget(chat.id, admin.id)
            else:
                jk_sync_admin(chat.id, admin.id, ChatMemberStatus.ADMINISTRATOR)
            _th.Thread(target=jk_ch_alert, args=(c, chat, admin, ok, restored), daemon=True).start()
    except Exception as e:
        print(f"jk_ch_purge_guard: {e}")


JK_PAGE_A = JK_PAGE_A + ("\n\n❨ اوامر ادمنية القنوات ❩\n\n"
                         "⌯ رفع ادمن قناة ↢ في الخاص: القناة ثم الايدي او اليوزر (مع زر تعديل الصلاحيات)\n"
                         "⌯ رفع ادمن قناة @القناة @الشخص ↢ صيغة مختصرة\n"
                         "⌯ رفع ادمن @الشخص ↢ تكتبها داخل القناة نفسها (او الايدي) والبوت يرفعه\n"
                         "⌯ تنزيل ادمن قناة ↢ ينزله من الاشراف فعليا\n"
                         "⌯ ادمنية القناة ↢ قائمة الادمنية ومين رفعه البوت\n"
                         "⌯ اي مشرف يزيل 3 مشتركين خلال 24 ساعة يتحظر تلقائي، والتحذيرات بتظهر في القناة")

JK_PAGES["A"] = JK_PAGE_A


# ---------------------------------------------------------------- رسالة مثبتة: زرار ازرق لاضافة البوت للمجموعات
JK_ADD_BTN_TEXT = "- Add Me To Your Group"

def jk_pin_add_card(c, cid):
    """اول ما البوت يتفعل في جروب: رسالة فيها زرار ازرق (رابط مباشر لاضافة البوت) وتتثبت. مرة واحدة لكل جروب."""
    key = f"{cid}:addCardPinned:{hmshelp}"
    if r.get(key):
        return
    r.set(key, 1)
    text = f"- بوت حماية وميوزك في تيليجرام ✨\n- @{botUsername}"
    res = jk_send(cid, text, rows=[[(JK_ADD_BTN_TEXT, "url", jk_add_url(), "primary")]])
    mid = (res or {}).get("message_id")
    if not mid:
        return
    try:
        c.pin_chat_message(cid, mid, disable_notification=True)
    except Exception as e:
        print(f"jk_pin_add_card pin: {e}")

_jk_orig_activation = jk_activation

def jk_activation(c, m):
    """إبقاء رسالة التفعيل دون نشر بطاقة إضافة مثبتة إضافية في المجموعة."""
    _jk_orig_activation(c, m)
