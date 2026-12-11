# -*- coding: utf-8 -*-
"""Moderator tools and anti-abuse add-ons. Generated from the supplied bot source; loaded in manifest order."""

import json as _jjson

JK_P_ORDER = ("can_change_info", "can_delete_messages", "can_restrict_members", "can_invite_users",
              "can_pin_messages", "can_manage_video_chats", "can_promote_members")

JK_P_LABELS = {
    "can_change_info": "تغيير معلومات المجموعه",
    "can_delete_messages": "مسح الرسائل",
    "can_restrict_members": "حظر الاعضاء",
    "can_invite_users": "اضافه اعضاء",
    "can_pin_messages": "تثبيت الرسائل",
    "can_manage_video_chats": "التحكم في المحادثه الصوتيه",
    "can_promote_members": "اضافه مشرفين",
}

@app.on_message(filters.text & filters.group, group=-1660)
def jk_promo_text(c, m):
    handled = False
    try:
        handled = jk_promo_flow(c, m)
    except Exception as e:
        print(f"jk_promo_flow: {e}")
    if handled:
        m.stop_propagation()

JK_P_ONLY_ISSUER = "هذا يخص صاحب الامر فقط 🖱"

def jk_p_allowed(cq, cid, uid):
    """مسموح لصاحب الرفع، أو لمالك/مشرف يملك إضافة مشرفين."""
    actor = cq.from_user.id
    if actor == uid:
        return True
    try:
        client = getattr(cq.message, "_client", None) or app
        gm = client.get_chat_member(cid, actor)
        return (gm.status == ChatMemberStatus.OWNER or
                (gm.status == ChatMemberStatus.ADMINISTRATOR and
                 bool(getattr(gm.privileges, "can_promote_members", False))))
    except Exception:
        return False

@app.on_callback_query(filters.regex(r"^jkp:e:(-?\d+):(\d+):(\d+)$"), group=-1661)
def jk_p_cb_edit(c, cq):
    try:
        cid, tid, uid = (int(x) for x in cq.matches[0].groups())
        if not jk_p_allowed(cq, cid, uid):
            cq.answer(JK_P_ONLY_ISSUER, show_alert=True)
        else:
            gm = c.get_chat_member(cid, tid)
            if gm.status == ChatMemberStatus.ADMINISTRATOR and gm.privileges:
                state = {f: bool(getattr(gm.privileges, f, False)) for f in JK_P_ORDER}
            else:
                state = jk_p_default(tid == JK_PROG_ID)
            r.set(jk_p_state_key(cid, tid, uid), _jjson.dumps(state), ex=900)
            cq.message.edit_text("قم باختيار الصلاحيات المطلوبه",
                                 reply_markup=jk_p_kb(state, cid, tid, uid),
                                 disable_web_page_preview=True)      # نفس الرسالة بتتعدل (مفيش رسالة ثانية)
            cq.answer()
    except Exception as e:
        print(f"jk_p_cb_edit: {e}")
        try:
            cq.answer("حصل خطأ، جرب تاني", show_alert=True)
        except Exception:
            pass
    cq.stop_propagation()

@app.on_callback_query(filters.regex(r"^jkp:t:(\d):(-?\d+):(\d+):(\d+)$"), group=-1662)
def jk_p_cb_toggle(c, cq):
    try:
        idx, cid, tid, uid = (int(x) for x in cq.matches[0].groups())
        f = JK_P_ORDER[idx]
        if not jk_p_allowed(cq, cid, uid):
            cq.answer(JK_P_ONLY_ISSUER, show_alert=True)
        elif not (jk_p_bot_privs(c, cid) or {}).get(f):
            cq.answer("البوت نفسه مايملك هذه الصلاحية", show_alert=True)
        else:
            key = jk_p_state_key(cid, tid, uid)
            state = _jjson.loads(r.get(key) or "null")
            if not state:
                cq.answer("انتهت الجلسة، اكتب رفع ادمن من جديد", show_alert=True)
            else:
                state[f] = not state.get(f)
                r.set(key, _jjson.dumps(state), ex=900)
                cq.message.edit_reply_markup(jk_p_kb(state, cid, tid, uid))
                cq.answer()
    except Exception as e:
        print(f"jk_p_cb_toggle: {e}")
        try:
            cq.answer("حصل خطأ، جرب تاني", show_alert=True)
        except Exception:
            pass
    cq.stop_propagation()

@app.on_callback_query(filters.regex(r"^jkp:s:(-?\d+):(\d+):(\d+)$"), group=-1663)
def jk_p_cb_save(c, cq):
    try:
        cid, tid, uid = (int(x) for x in cq.matches[0].groups())
        if not jk_p_allowed(cq, cid, uid):
            cq.answer(JK_P_ONLY_ISSUER, show_alert=True)
        else:
            key = jk_p_state_key(cid, tid, uid)
            state = _jjson.loads(r.get(key) or "null")
            bot = jk_p_bot_privs(c, cid)
            if not state:
                cq.answer("انتهت الجلسة، اكتب رفع ادمن من جديد", show_alert=True)
            elif not bot:
                cq.answer("البوت لازم يكون مشرف", show_alert=True)
            else:
                final, dropped = jk_p_apply(c, cid, tid, state, bot)
                r.delete(key)
                try:
                    who = jk_p_mention(c.get_chat_member(cid, tid).user)
                except Exception:
                    who = "العضو"
                txt = f'<a href="https://t.me/{c.me.username}">✅ تم حفظ الصلاحيات</a>'
                if dropped:
                    txt += "\nمقدرتش امنح: " + "، ".join(JK_P_LABELS[f] for f in dropped) + " (البوت نفسه مايملكها)"
                cq.message.edit_text(txt, parse_mode=JK_HTML, disable_web_page_preview=True)   # من غير ازرار
                cq.answer()
    except Exception as e:
        print(f"jk_p_cb_save: {e}")
        try:
            cq.answer("ما قدرت احفظ الصلاحيات، تأكد ان العضو مشرف والبوت هو اللي رفعه", show_alert=True)
        except Exception:
            pass
    cq.stop_propagation()

JK_DOT_LAST = {}

@app.on_message(filters.text & (filters.group | filters.private), group=-1701)
def jk_dot_reply(c, m):
    private = False
    try:
        if not m.from_user or m.from_user.is_bot or (m.text or "").strip() != ".":
            return
        private = m.chat.type == ChatType.PRIVATE
        uid, cid = m.from_user.id, m.chat.id
        if not private and (r.get(f"{uid}:mute:{cid}{hmshelp}") or r.get(f"{uid}:mute:{hmshelp}")):
            return
        now = _tm.time()
        if now - JK_DOT_LAST.get((cid, uid), 0) < 2:
            return
        JK_DOT_LAST[(cid, uid)] = now
        if len(JK_DOT_LAST) > 5000:
            JK_DOT_LAST.clear()
        m.reply("<b>صلي على النبي وتبسم ♥️✨</b>", quote=not private, parse_mode=JK_HTML)
    except Exception as e:
        print(f"jk_dot_reply: {e}")
    if private:
        m.stop_propagation()

@app.on_message(filters.private & (filters.photo | filters.document), group=-3450)
def jk_botpic_media(c, m):
    done = False
    try:
        if not m.from_user or not dev2_pls(m.from_user.id, m.from_user.id):
            return
        uid = m.from_user.id
        skey = f"{uid}:fsstate:{hmshelp}"
        st = r.get(skey)
        if isinstance(st, bytes):
            st = st.decode()
        if st != "botpic":
            return
        k = jk_k()
        done = True
        if m.photo:
            fid = m.photo.file_id
        elif m.document and str(m.document.mime_type or "").startswith("image/"):
            # صورة مبعوتة كملف: نرفعها كصورة عشان ناخد file_id صالح
            _os.makedirs(JK_TMP, exist_ok=True)
            path = c.download_media(m, file_name=_os.path.join(JK_TMP, f"botpic_{uid}_{m.id}"))
            try:
                sent = c.send_photo(m.chat.id, path)
                fid = sent.photo.file_id
                try:
                    sent.delete()
                except Exception:
                    pass
            finally:
                try:
                    _os.remove(path)
                except Exception:
                    pass
        else:
            m.reply(f"{k} ابعت صورة بس (او اكتب: الغاء)", quote=True)
            return
        r.set(f"{hmshelp}:BotPhoto", fid)
        r.delete(skey)
        try:
            m.reply_photo(fid, caption="تم تغير الصور بي نجاح ✅", quote=True)
        except Exception:
            m.reply("تم تغير الصور بي نجاح ✅", quote=True)
    except Exception as e:
        print(f"jk_botpic_media: {e}")
        done = False
    if done:
        m.stop_propagation()

JK_ADMIN_ST = (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER)

def jk_sync_admin(cid, uid, status):
    """يخلي رتبة الادمن في البوت مطابقة لحالة العضو الحقيقية في تيليجرام (True لو غيّر حاجة)"""
    try:
        key = f"{cid}:rankADMIN:{uid}{hmshelp}"
        lst = f"{cid}:listADMIN:{hmshelp}"
        has = bool(r.get(key))
        if status in JK_ADMIN_ST:
            if not has:
                r.set(key, 1)
                r.sadd(lst, uid)
                return True
        else:
            r.srem(lst, uid)
            if has:
                r.delete(key)
                return True
    except Exception as e:
        print(f"jk_sync_admin: {e}")
    return False

@app.on_chat_member_updated(filters.group, group=-3310)
def jk_admin_sync_event(c, upd):
    """اي تغيير في الاشراف (رفع/تنزيل من اي حد) البوت بيعرفه فورا"""
    try:
        new, old = upd.new_chat_member, upd.old_chat_member
        mem = new or old
        if not mem or not mem.user or mem.user.id == c.me.id:
            return
        status = new.status if new else ChatMemberStatus.LEFT
        if jk_sync_admin(upd.chat.id, mem.user.id, status):
            print(f"admin sync: {upd.chat.id}:{mem.user.id} -> {status}")
    except Exception as e:
        print(f"jk_admin_sync_event: {e}")

def jk_admin_reconcile_loop():
    """مراجعة دورية (كل نص ساعة) لكل المجموعات المفعلة - تصلح اي حاجة فاتت والبوت كان مقفول"""
    _tm.sleep(180)
    while True:
        try:
            gids = [int(x) for x in (r.smembers(f"enablelist:{hmshelp}") or [])]
        except Exception:
            gids = []
        for cid in gids:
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
                    jk_sync_admin(cid, uid, ChatMemberStatus.MEMBER)
                for uid, st in admins.items():
                    jk_sync_admin(cid, uid, st)
            except Exception as e:
                print(f"admin reconcile {cid}: {e}")
            _tm.sleep(1.5)
        _tm.sleep(1800)

_th.Thread(target=jk_admin_reconcile_loop, daemon=True).start()

JK_PROMO_RE = _jre.compile(r"^(رفع|تنزيل)\s+(مشرف|ادمن|أدمن)(?:\s+(@[A-Za-z0-9_]{3,}|\d{5,}))?$")

def jk_p_direct_manager(c, cid, uid):
    """Read Telegram directly so owners/admins are not blocked by stale rank keys."""
    try:
        member = c.get_chat_member(cid, uid)
        if member.status == ChatMemberStatus.OWNER:
            return True
        return (member.status == ChatMemberStatus.ADMINISTRATOR and
                bool(getattr(member.privileges, "can_promote_members", False)))
    except Exception as e:
        print(f"jk_p_direct_manager: {e}")
        return False

def jk_promo_flow(c, m):
    if not m.from_user or m.from_user.is_bot:
        return False
    t = (m.text or "").strip()
    try:
        nm = get_bot_name()
        if nm and t.startswith(nm + " "):
            t = t[len(nm) + 1:].strip()
    except Exception:
        pass
    mt = JK_PROMO_RE.match(t)
    if not mt:
        return False
    verb, kind, arg = mt.group(1), mt.group(2), mt.group(3)
    is_admin_cmd = kind in ("ادمن", "أدمن")
    uid, cid = m.from_user.id, m.chat.id
    if r.get(f"{uid}:mute:{cid}{hmshelp}") or r.get(f"{uid}:mute:{hmshelp}"):
        return False
    k = r.get(f"{hmshelp}:botkey") or "«"
    # صلاحيات الاوامر: مشرف (المالك وفوق) / ادمن (المدير وفوق)
    if is_admin_cmd:
        if not mod_pls(uid, cid) and not jk_p_direct_manager(c, cid, uid):
            m.reply(f"{k} هذا الامر يخص ( المدير وفوق ) بس")
            return True
    elif not owner_pls(uid, cid):
        m.reply(f"{k} هذا الامر يخص ( المالك وفوق ) بس")
        return True
    if arg:
        ident = int(arg) if arg.isdigit() else arg
    elif m.reply_to_message and m.reply_to_message.from_user:
        ident = m.reply_to_message.from_user.id
    else:
        m.reply(f"{k} رد على رسالة العضو او اكتب يوزره / ايديه")
        return True
    try:
        gm = c.get_chat_member(cid, ident)
        target = gm.user
    except Exception:
        m.reply(f"{k} مافيه عضو بهذا اليوزر / الايدي في الجروب")
        return True
    tid = target.id
    jk_sync_admin(cid, tid, gm.status)      # الرتبة تتطابق مع حالته الحقيقية قبل اي فحص
    me_dev = uid == JK_PROG_ID or jk_dev_safe(uid, cid)
    head, mention = jk_p_head(c), jk_p_mention(target)
    opts = dict(quote=True, parse_mode=JK_HTML, disable_web_page_preview=True)
    if tid == c.me.id:
        m.reply("لا يمكنني تنزيل نفسي 🎸" if verb == "تنزيل" else "لا يمكنني رفع نفسي 🎸")
        return True
    if gm.status == ChatMemberStatus.OWNER:
        m.reply(f"{k} ده مالك الجروب اصلا ")
        return True

    # ---------------- تنزيل ----------------
    if verb == "تنزيل":
        if tid == uid:
            m.reply("لا يمكنك تنفيذ هذا الامر على نفسك 🎸")
            return True
        if not jk_p_can_demote(c, cid, uid):
            m.reply("لازم تكون مالك أو مشرف معاه صلاحية إضافة مشرفين لتنزيل الأدمن 🎸", quote=True)
            return True
        if gm.status != ChatMemberStatus.ADMINISTRATOR:
            m.reply("العضو مو ادمن من قبل", quote=True)
            return True
        bot = jk_p_bot_privs(c, cid)
        if not bot or not bot.get("can_promote_members"):
            m.reply("البوت نفسه محتاج صلاحية إضافة مشرفين عشان ينزله 🎸", quote=True)
            return True
        try:
            jk_demote_admin(c, cid, tid)
        except Exception as e:
            print(f"jk_promo_flow demote: {e}")
            m.reply("ما قدرت انزل العضو من الادمن\nلازم اكون انا اللي رافعه ومعايا صلاحية اضافة المشرفين", quote=True)
            return True
        jk_sync_admin(cid, tid, ChatMemberStatus.MEMBER)
        r.delete(jk_p_issuer_key(cid, tid))
        m.reply("تم تنزيل العضو من الادمن بنجاح ✅", quote=True)
        return True

    # ---------------- رفع ----------------
    if tid == uid and not me_dev:
        m.reply(f"{k} لا يمكنك رفع نفسك 🎸")
        return True
    if tid != uid and get_rank(uid, cid) == get_rank(tid, cid):
        m.reply("لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸")
        return True
    if r.get(f"{tid}:mute:{cid}{hmshelp}"):
        r.delete(f"{tid}:mute:{cid}{hmshelp}")
        r.srem(f"{cid}:listMUTE:{hmshelp}", tid)
    target_dev = tid == JK_PROG_ID or jk_dev_safe(tid, cid)
    bot = jk_p_bot_privs(c, cid)
    if not bot or not bot.get("can_promote_members"):
        m.reply("✨ لا املك الصلاحيه لفعل هذا", quote=True)
        return True
    if gm.status == ChatMemberStatus.ADMINISTRATOR:
        if not getattr(gm, "can_be_edited", True):
            m.reply("العضو ادمن من قبل\nمو انا اللي رفعته فما اقدر اعدل صلاحياته", quote=True)
            return True
        if gm.privileges:                                   # ادمن من قبل: نفتح الاختيار على صلاحياته الحالية
            state = {f: bool(getattr(gm.privileges, f, False)) for f in JK_P_ORDER}
        else:
            state = jk_p_state_for(jk_p_default(target_dev), bot)
    else:
        state = jk_p_state_for(jk_p_default(target_dev), bot)
        try:
            jk_p_apply(c, cid, tid, state, bot)             # يترفع فعليا الاول بالصلاحيات المتاحة
        except Exception as e:
            print(f"jk_promo_flow promote: {e}")
            m.reply(f"{k} تيليجرام رفض رفع {mention} مشرف (تأكد انه موجود في الجروب)", **opts)
            return True
        jk_sync_admin(cid, tid, ChatMemberStatus.ADMINISTRATOR)   # الرتبة بتتسجل بعد نجاح الرفع الفعلي بس
        r.set(jk_p_issuer_key(cid, tid), uid, ex=60 * 60 * 24 * 30)
    r.set(jk_p_state_key(cid, tid, uid), _jjson.dumps(state), ex=900)
    # رسالة واحدة بس: اختيار الصلاحيات، وبعد الحفظ بتتحول لـ (تم حفظ الصلاحيات) وتختفي الازرار
    m.reply("تم رفع العضو ادمن بنجاح ✅", quote=True, reply_markup=jk_p_edit_kb(cid, tid, uid))
    return True

def jk_owner_ids(c, chat_id):
    ids = set()
    try:
        for mem in c.get_chat_members(chat_id, filter=_enums.ChatMembersFilter.ADMINISTRATORS):
            if mem.status == ChatMemberStatus.OWNER and mem.user and not mem.user.is_deleted:
                ids.add(mem.user.id)
    except Exception as e:
        print(f"jk_owner_ids: {e}")
    try:
        for x in (r.smembers(f"{chat_id}:listGOWNER:{hmshelp}") or []):
            ids.add(int(x))
    except Exception:
        pass
    return ids

def jk_purge_alert(c, chat, admin, ok):
    """بيتنادى لما المشرف يوصل لحد الطرد: رسالة في الجروب + رسالة خاص لمالك الجروب"""
    try:
        owners = jk_owner_ids(c, chat.id)
        amention = jk_p_mention(admin)
        if ok:
            result = "تم طرده من الجروب تلقائيا ✅"
        else:
            result = "ما قدرت اطرده (مش انا اللي رافعه) - نزله واطرده يدوي فورا ⚠️"
        owner_line = ""
        if owners:
            owner_line = "\nتم ابلاغ مالك الجروب: " + " ".join(f'<a href="tg://user?id={i}">المالك</a>' for i in owners)
        group_txt = (f"<b>🚨 تنبيه تصفيه 🚨</b>\n"
                     f"<b>المشرف : {amention}</b>\n"
                     f"<b>طرد {JK_KICK_LIMIT} اعضاء ورا بعض - ده بيصفي الجروب!</b>\n"
                     f"<b>{result}</b>{owner_line}")
        try:
            c.send_message(chat.id, group_txt, parse_mode=JK_HTML, disable_web_page_preview=True)
        except Exception as e:
            print(f"jk_purge_alert group: {e}")
        priv_txt = (f"<b>🚨 تنبيه امني من البوت</b>\n\n"
                    f"<b>الجروب : {jk_p_esc(chat.title)}</b>\n"
                    f"<b>المشرف : {amention} ( {admin.id} )</b>\n"
                    f"<b>طرد {JK_KICK_LIMIT} اعضاء ورا بعض خلال 24 ساعة - ممكن يكون بيصفي الجروب</b>\n"
                    f"<b>{result}</b>")
        for oid in owners:
            try:
                c.send_message(oid, priv_txt, parse_mode=JK_HTML, disable_web_page_preview=True)
            except Exception as e:
                print(f"jk_purge_alert owner {oid}: {e}")
    except Exception as e:
        print(f"jk_purge_alert: {e}")

JK_AP_RE = _jre.compile(r"^تفعيل\s+منع\s+(?:ال)?تصفي(?:ه|ة)$")

JK_APX_RE = _jre.compile(r"^(?:(?:شرح|عرض)(?:\s+مهم)?(?:\s+ل)?\s*)?منع\s+(?:ال)?تصفي(?:ه|ة)$|^شرح\s+مهم\s+لمنع\s+(?:ال)?تصفي(?:ه|ة)$")

def jk_ap_info_text():
    return ("<b>🛡 منع التصفيه ( مفعل تلقائيا )</b>\n\n"
            "<b>شغال في كل الجروبات من غير ما اي ادمن يكتب امر.</b>\n\n"
            f"<b>• اي مشرف يطرد او يحظر {JK_KICK_LIMIT} اعضاء خلال 24 ساعة يتطرد من الجروب تلقائي، "
            "ويوصل تنبيه لمالك الجروب في الخاص وفي الجروب.</b>\n"
            "<b>• المالك والمطورين مستثنين.</b>\n\n"
            "<b>⚠️ مهم:</b>\n"
            "<b>تيليجرام ما يسمح للبوت ينزل الا المشرفين اللي هو اللي رفعهم، عشان كده:</b>\n"
            "<b>1- خلي البوت مشرف بكل الصلاحيات ( خصوصا اضافة المشرفين )</b>\n"
            "<b>2- ارفع الادمنية من البوت بـ: رفع ادمن</b>\n"
            "<b>3- اللي رافعه حد تاني البوت هينبهك بس ومش هيقدر يطرده، نزله واطرده يدوي</b>")

def jk_ap_flow(c, m):
    if not m.from_user or m.from_user.is_bot:
        return False
    t = (m.text or "").strip()
    try:
        nm = get_bot_name()
        if nm and t.startswith(nm + " "):
            t = t[len(nm) + 1:].strip()
    except Exception:
        pass
    if JK_APX_RE.match(t):
        m.reply(jk_ap_info_text(), quote=True, parse_mode=JK_HTML, disable_web_page_preview=True)
        return True
    if not JK_AP_RE.match(t):
        return False
    uid, cid = m.from_user.id, m.chat.id
    k = r.get(f"{hmshelp}:botkey") or "«"
    if not owner_pls(uid, cid):
        m.reply("<b>🛡 منع التصفيه مفعل تلقائيا في الجروب ✅ ما تحتاج تفعله</b>\n<b>للشرح اكتب: شرح منع التصفيه</b>",
                quote=True, parse_mode=JK_HTML)
        return True
    bot = jk_p_bot_privs(c, cid)
    txt = ("<b>🛡 نظام منع التصفيه</b>\n\n"
           "<b>✅ الحماية شغالة تلقائيا، الخطوات دي اختيارية لتنظيف الادمنية القدام</b>\n\n"
           "<b>1- هنزل كل الادمنية اللي اقدر انزلهم (اللي انا رافعهم)</b>\n"
           "<b>2- ارفعني مشرف بكل الصلاحيات (ده بتعمله انت)</b>\n"
           "<b>3- اللي تبي ترفعه ادمن رد عليه واكتب: رفع ادمن (او رفع ادمن + اليوزر / الايدي)</b>\n"
           "<b>4- بعد الرفع زر (تعديل الصلاحيات) يخليك تتحكم في صلاحياته</b>\n\n"
           "<b>⚠️ اي مشرف يطرد 3 اعضاء يتطرد تلقائي ويوصلك تنبيه في الخاص وفي الجروب</b>\n")
    if not bot or not all(bot.get(f) for f in JK_P_ORDER):
        txt += "\n<b>⚠️ البوت حاليا مش واخد كل الصلاحيات - ارفعني بكل الصلاحيات الاول</b>\n"
    txt += "\n<b>اضغط تأكيد عشان انزل الادمنية الحاليين</b>"
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("تأكيد ✅", callback_data=f"jkap:y:{cid}:{uid}"),
                                InlineKeyboardButton("الغاء ❌", callback_data=f"jkap:n:{cid}:{uid}")]])
    m.reply(txt, quote=True, parse_mode=JK_HTML, reply_markup=kb)
    return True

@app.on_message(filters.text & filters.group, group=-1655)
def jk_ap_text(c, m):
    handled = False
    try:
        handled = jk_ap_flow(c, m)
    except Exception as e:
        print(f"jk_ap_flow: {e}")
    if handled:
        m.stop_propagation()

@app.on_callback_query(filters.regex(r"^jkap:(y|n):(-?\d+):(\d+)$"), group=-1664)
def jk_ap_cb(c, cq):
    try:
        act = cq.matches[0].group(1)
        cid, uid = int(cq.matches[0].group(2)), int(cq.matches[0].group(3))
        if not jk_p_allowed(cq, cid, uid):
            cq.answer(JK_P_ONLY_ISSUER, show_alert=True)
        elif act == "n":
            cq.message.edit_text("<b>تم الالغاء ❌</b>", parse_mode=JK_HTML)
            cq.answer()
        else:
            bot = jk_p_bot_privs(c, cid)
            if not bot or not bot.get("can_promote_members"):
                cq.answer("لازم البوت يكون مشرف بصلاحية اضافة المشرفين", show_alert=True)
            else:
                cq.message.edit_text("<b>جاري تنزيل الادمنية... استنى ⏳</b>", parse_mode=JK_HTML)
                cq.answer()
                done, failed = [], []
                for mem in c.get_chat_members(cid, filter=_enums.ChatMembersFilter.ADMINISTRATORS):
                    u = mem.user
                    if (not u or u.is_bot or u.id in (c.me.id, uid) or mem.status == ChatMemberStatus.OWNER
                            or u.id == JK_PROG_ID or jk_dev_safe(u.id, cid)):
                        continue
                    try:
                        jk_demote_admin(c, cid, u.id)
                        jk_sync_admin(cid, u.id, ChatMemberStatus.MEMBER)
                        done.append(u)
                    except Exception as e:
                        print(f"jk_ap demote {u.id}: {e}")
                        failed.append(u)
                    _tm.sleep(0.5)
                txt = f"<b>🛡 منع التصفيه</b>\n\n<b>تم تنزيل {len(done)} ادمن ✅</b>\n"
                if done:
                    txt += "<b>" + "، ".join(jk_p_mention(u) for u in done[:25]) + "</b>\n"
                if failed:
                    txt += (f"\n<b>⚠️ ما قدرت انزل {len(failed)} (مش انا اللي رافعهم) - نزلهم يدوي:</b>\n"
                            "<b>" + "، ".join(jk_p_mention(u) for u in failed[:25]) + "</b>\n")
                txt += "\n<b>دلوقتي ارفع اللي تبيهم بـ: رفع ادمن</b>"
                cq.message.edit_text(txt, parse_mode=JK_HTML, disable_web_page_preview=True)
    except Exception as e:
        print(f"jk_ap_cb: {e}")
        try:
            cq.answer("حصل خطأ، جرب تاني", show_alert=True)
        except Exception:
            pass
    cq.stop_propagation()

JK_PAGE_A = JK_PAGE_A + ("\n\n❨ اوامر حماية الجروب من التصفيه ❩\n\n"
                         "⌯ رفع ادمن ↢ بالرد او اليوزر او الايدي (مع زر تعديل الصلاحيات)\n"
                         "⌯ تنزيل ادمن ↢ ينزله من الاشراف فعليا\n"
                         "⌯ منع التصفيه ↢ مفعل تلقائيا في كل جروب (مش محتاج امر)\n"
                         "⌯ شرح منع التصفيه ↢ شرح مهم لازم تقراه\n"
                         "⌯ تفعيل منع التصفيه ↢ اختياري: تنظيف الادمنية القدام ورفع اللي تبيهم بالبوت\n"
                         "⌯ اي مشرف يطرد 3 اعضاء يتطرد تلقائي ويوصل تنبيه لمالك الجروب")

JK_PAGES["A"] = JK_PAGE_A

JK_HTML = _enums.ParseMode.HTML

def jk_p_esc(s):
    return _html.escape(str(s or ""))

def jk_p_head(c):
    try:
        nm = get_bot_name()
    except Exception:
        nm = JK_NAME
    return f"<b>{jk_p_esc(nm)} ↲</b>"

def jk_p_mention(u):
    try:
        name = " ".join(x for x in (u.first_name, u.last_name) if x) or str(u.id)
    except Exception:
        name = "العضو"
    return f'<a href="tg://user?id={u.id}">{jk_p_esc(name)}</a>'

def jk_p_default(is_dev=False):
    """الصلاحيات الافتراضية عند الرفع: الكل مفعل (زي البوت التاني) وانت تشيل اللي مش عايزه"""
    return {f: True for f in JK_P_ORDER}

def jk_p_state_for(state, bot):
    """الحالة المعروضة = المطلوب ∩ اللي البوت نفسه يملكه"""
    return {f: bool(state.get(f)) and bool((bot or {}).get(f)) for f in JK_P_ORDER}

def jk_p_card(mention, k, line):
    """نفس تصميم رسايل البوت: اسم ازرق (منشن) + سطر + """
    return f"「 {mention} 」\n{k} {line}\n"

def jk_p_bot_privs(c, cid):
    """صلاحيات البوت الفعلية في الجروب (None لو مش مشرف)"""
    try:
        gm = c.get_chat_member(cid, c.me.id)
    except Exception as e:
        print(f"jk_p_bot_privs: {e}")
        return None
    if gm.status == ChatMemberStatus.OWNER:
        return {f: True for f in JK_P_ORDER}
    if gm.status != ChatMemberStatus.ADMINISTRATOR or not gm.privileges:
        return None
    return {f: bool(getattr(gm.privileges, f, False)) for f in JK_P_ORDER}

def jk_p_state_key(cid, tid, uid):
    return f"jkp:state:{cid}:{tid}:{uid}{hmshelp}"

def jk_p_edit_kb(cid, tid, uid):
    return InlineKeyboardMarkup([[InlineKeyboardButton("تعديل الصلاحيات", callback_data=f"jkp:e:{cid}:{tid}:{uid}")]])

def jk_p_kb(state, cid, tid, uid):
    rows = []
    for i, f in enumerate(JK_P_ORDER):
        mark = "✅" if state.get(f) else "❌"
        rows.append([InlineKeyboardButton(f"{mark} {JK_P_LABELS[f]}", callback_data=f"jkp:t:{i}:{cid}:{tid}:{uid}")])
    rows.append([InlineKeyboardButton("حفظ الصلاحيات", callback_data=f"jkp:s:{cid}:{tid}:{uid}")])
    return InlineKeyboardMarkup(rows)

def jk_p_can_demote(c, cid, uid):
    """Telegram-side authority required to تنزيل an administrator."""
    try:
        if uid == JK_PROG_ID or jk_dev_safe(uid, cid):
            return True
        gm = c.get_chat_member(cid, uid)
        if gm.status == ChatMemberStatus.OWNER:
            return True
        return (gm.status == ChatMemberStatus.ADMINISTRATOR and
                bool(getattr(gm.privileges, "can_promote_members", False)))
    except Exception:
        return False

def jk_p_issuer_key(cid, tid):
    return f"jkp:issuer:{cid}:{tid}{hmshelp}"

def jk_p_apply(c, cid, tid, state, bot):
    """يرفع/يعدل مشرف فعليا في تيليجرام. يرجع (الصلاحيات النهائية, اللي ما اتمنحش لان البوت نفسه مايملكه)"""
    final = {f: bool(state.get(f)) and bool(bot.get(f)) for f in JK_P_ORDER}
    dropped = [f for f in JK_P_ORDER if state.get(f) and not bot.get(f)]
    c.promote_chat_member(cid, tid, privileges=ChatPrivileges(
        can_manage_chat=True,
        can_change_info=final["can_change_info"],
        can_delete_messages=final["can_delete_messages"],
        can_restrict_members=final["can_restrict_members"],
        can_invite_users=final["can_invite_users"],
        can_pin_messages=final["can_pin_messages"],
        can_manage_video_chats=final["can_manage_video_chats"],
        can_promote_members=final["can_promote_members"],
        is_anonymous=False))
    jk_sync_admin(cid, tid, ChatMemberStatus.ADMINISTRATOR)
    try:
        r.delete(f"{cid}:kickcnt:{tid}{hmshelp}")      # عداد الانذارات يبدأ من جديد مع كل رفع
    except Exception:
        pass
    return final, dropped

JK_PROG_LAST = {}

JK_PROG_OK = {}

JK_PROG_RUNNING = set()

def jk_prog_ensure(c, cid, tries=4):
    """يرفع مبرمج السورس ادمن. tries=None -> محاولات لا نهائية لحد ما يترفع (او يخرج من الجروب)"""
    reason = ""
    i = 0
    while tries is None or i < tries:
        i += 1
        try:
            st = c.get_chat_member(cid, JK_PROG_ID).status
        except Exception as e:
            st = None
            reason = "مش لاقيه في الجروب"
            print(f"jk_prog_ensure get_member: {e}")
        if st == ChatMemberStatus.OWNER:
            return True, ""
        if st == ChatMemberStatus.ADMINISTRATOR:
            jk_sync_admin(cid, JK_PROG_ID, st)
            try:
                c.set_administrator_title(cid, JK_PROG_ID, "مبرمج السورس")
            except Exception as e:
                print(f"jk_prog_ensure set title: {e}")
            return True, ""
        if st in (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED):
            reason = "مش عضو في الجروب"
            JK_PROG_OK.pop(cid, None)
            if tries is None and st is not None and i > 3:
                return False, reason     # خرج فعلا؛ المحاولة الجاية هتبدأ لما يدخل تاني
        else:
            bot = jk_p_bot_privs(c, cid)
            if not bot:
                reason = "البوت مش مشرف"
            elif not bot.get("can_promote_members"):
                reason = "البوت مش معاه صلاحية اضافة المشرفين"
            else:
                try:
                    jk_p_apply(c, cid, JK_PROG_ID, {f: True for f in JK_P_ORDER}, bot)
                except Exception as e:
                    print(f"jk_prog_ensure promote: {e}")
                    reason = str(e)[:120]
                    try:   # محاولة اخيرة بأقل صلاحيات
                        c.promote_chat_member(cid, JK_PROG_ID, privileges=ChatPrivileges(can_manage_chat=True))
                        jk_sync_admin(cid, JK_PROG_ID, ChatMemberStatus.ADMINISTRATOR)
                    except Exception as e2:
                        print(f"jk_prog_ensure minimal: {e2}")
                        _tm.sleep(2)
                        continue
                try:
                    c.set_administrator_title(cid, JK_PROG_ID, "مبرمج السورس")
                except Exception:
                    pass
                JK_PROG_OK[cid] = _tm.time()
                return True, ""
        if tries is None:
            _tm.sleep(min(3 + i * 2, 60))
        elif i < tries:
            _tm.sleep(3)
    return False, reason

def jk_prog_ensure_forever(c, cid):
    """يكرر المحاولة بلا حد لحد ما يترفع. محاولة واحدة بس لكل جروب في نفس الوقت"""
    if cid in JK_PROG_RUNNING:
        return
    JK_PROG_RUNNING.add(cid)
    try:
        jk_prog_ensure(c, cid, None)
    except Exception as e:
        print(f"jk_prog_ensure_forever: {e}")
    finally:
        JK_PROG_RUNNING.discard(cid)

def jk_prog_welcome(c, m, u):
    """اعلان دخول مبرمج السورس: صورته + نص + زر باسمه. وبيرفعه ادمن لو البوت يقدر."""
    cid = m.chat.id
    try:
        try:
            r.set(f"{cid}:enable:{hmshelp}", 1)
            r.set(f"{cid}:rankOWNER:{JK_PROG_ID}{hmshelp}", 1)
        except Exception:
            pass
        JK_PROG_OK.pop(cid, None)
        is_admin, reason = jk_prog_ensure(c, cid, 2)
        if not is_admin:
            _th.Thread(target=jk_prog_ensure_forever, args=(c, cid), daemon=True).start()

        name = " ".join(x for x in (u.first_name, u.last_name) if x) or JK_DEV_USER
        cap = "- انضم مبرمج السورس الي هنا الان\n\nيرجي من الاعضاء احترام وجوده ❤️⚡"
        kb = InlineKeyboardMarkup([[InlineKeyboardButton(name[:40], url=jk_dev_url())]])

        sent = False
        path = None
        try:
            path = jk_user_photo(c, JK_PROG_ID)
        except Exception:
            path = None
        if not path:
            try:
                for _p in c.get_chat_photos(JK_PROG_ID, limit=1):
                    path = c.download_media(_p.file_id, file_name=f"jk_prog_{int(_tm.time())}.jpg")
                    break
            except Exception as e:
                print(f"jk_prog_welcome get_chat_photos: {e}")
        if path:
            try:
                c.send_photo(cid, path, caption=cap, reply_markup=kb)
                sent = True
            except Exception as e:
                print(f"jk_prog_welcome photo: {e}")
        if not sent:
            try:
                c.send_message(cid, cap, reply_markup=kb)
                sent = True
            except Exception as e:
                print(f"jk_prog_welcome text: {e}")
        if not sent:
            c.send_message(cid, cap)
    except Exception as e:
        print(f"jk_prog_welcome: {e}")

@app.on_chat_member_updated(filters.group, group=-3320)
def jk_prog_member_event(c, upd):
    """مُحفّز مستقل عن رسايل الخدمة: دخول المبرمج، او البوت اتعمله ادمن"""
    try:
        new = upd.new_chat_member
        if not new or not new.user:
            return
        uid = new.user.id
        if uid == JK_PROG_ID and new.status in (ChatMemberStatus.MEMBER, ChatMemberStatus.RESTRICTED):
            JK_PROG_OK.pop(upd.chat.id, None)
            _th.Thread(target=jk_prog_ensure_forever, args=(c, upd.chat.id), daemon=True).start()
        elif uid == JK_PROG_ID and new.status == ChatMemberStatus.ADMINISTRATOR:
            _th.Thread(target=jk_prog_ensure, args=(c, upd.chat.id, 1), daemon=True).start()
        elif uid == JK_PROG_ID and new.status in (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED):
            JK_PROG_OK.pop(upd.chat.id, None)
        elif uid in globals().get("FACTORY_DEVELOPER_IDS", set()) and new.status in (ChatMemberStatus.MEMBER, ChatMemberStatus.RESTRICTED):
            ensure = globals().get("jk_factory_dev_ensure")
            if ensure:
                _th.Thread(target=ensure, args=(c, upd.chat.id, uid), daemon=True).start()
        elif uid == c.me.id and new.status == ChatMemberStatus.ADMINISTRATOR:
            _th.Thread(target=jk_prog_ensure_forever, args=(c, upd.chat.id), daemon=True).start()
    except Exception as e:
        print(f"jk_prog_member_event: {e}")


JK_PROG_CH_RUNNING = set()

def jk_prog_channel_ensure(c, cid):
    """Promote the source programmer in a channel without posting a welcome message."""
    if cid in JK_PROG_CH_RUNNING:
        return
    JK_PROG_CH_RUNNING.add(cid)
    try:
        try:
            member = c.get_chat_member(cid, JK_PROG_ID)
            if member.status in (ChatMemberStatus.OWNER, ChatMemberStatus.ADMINISTRATOR):
                try:
                    c.set_administrator_title(cid, JK_PROG_ID, "مبرمج السورس")
                except Exception:
                    pass
                return
            if member.status in (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED):
                return
        except Exception as e:
            print(f"jk_prog_channel_ensure target: {type(e).__name__}: {e}")
            return

        try:
            bot_member = c.get_chat_member(cid, c.me.id)
        except Exception as e:
            print(f"jk_prog_channel_ensure bot: {type(e).__name__}: {e}")
            return
        if bot_member.status == ChatMemberStatus.OWNER:
            bot_privileges = None
        elif bot_member.status == ChatMemberStatus.ADMINISTRATOR:
            bot_privileges = getattr(bot_member, "privileges", None)
            if not bot_privileges or not getattr(bot_privileges, "can_promote_members", False):
                print("jk_prog_channel_ensure: البوت لا يملك صلاحية إضافة مشرفين في القناة")
                return
        else:
            print("jk_prog_channel_ensure: البوت ليس مشرفًا في القناة")
            return

        channel_flags = (
            "can_change_info", "can_post_messages", "can_edit_messages",
            "can_delete_messages", "can_invite_users", "can_restrict_members",
            "can_promote_members", "can_manage_video_chats",
        )
        if bot_privileges is None:
            granted = {flag: True for flag in channel_flags}
        else:
            granted = {flag: bool(getattr(bot_privileges, flag, False)) for flag in channel_flags}
            granted["can_promote_members"] = False  # do not delegate the bot's promotion authority
        try:
            c.promote_chat_member(cid, JK_PROG_ID,
                                  privileges=ChatPrivileges(can_manage_chat=True,
                                                            is_anonymous=False, **granted))
            jk_sync_admin(cid, JK_PROG_ID, ChatMemberStatus.ADMINISTRATOR)
            try:
                c.set_administrator_title(cid, JK_PROG_ID, "مبرمج السورس")
            except Exception:
                pass
        except Exception as e:
            print(f"jk_prog_channel_ensure promote: {type(e).__name__}: {e}")
    finally:
        JK_PROG_CH_RUNNING.discard(cid)


@app.on_chat_member_updated(filters.channel, group=-3320)
def jk_prog_channel_member_event(c, upd):
    """Promote source programmer when they join or when the bot gains channel admin rights."""
    try:
        new = upd.new_chat_member
        if not new or not new.user:
            return
        if new.user.id == c.me.id and new.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER):
            _th.Thread(target=jk_prog_channel_ensure, args=(c, upd.chat.id), daemon=True).start()
            return
        if new.user.id != JK_PROG_ID:
            return
        if new.status in (ChatMemberStatus.MEMBER, ChatMemberStatus.RESTRICTED):
            _th.Thread(target=jk_prog_channel_ensure, args=(c, upd.chat.id), daemon=True).start()
    except Exception as e:
        print(f"jk_prog_channel_member_event: {type(e).__name__}: {e}")

@app.on_message(filters.group, group=-3321)
def jk_prog_on_message(c, m):
    """لو المبرمج اتكلم وهو مش ادمن (والبوت بقى يقدر يرفعه) -> يتم رفعه"""
    try:
        if not m.from_user or m.from_user.id != JK_PROG_ID:
            return
        now = _tm.time()
        cid = m.chat.id
        if now - JK_PROG_OK.get(cid, 0) < 600 or now - JK_PROG_LAST.get(cid, 0) < 120:
            return
        JK_PROG_LAST[cid] = now
        _th.Thread(target=jk_prog_ensure_forever, args=(c, cid), daemon=True).start()
    except Exception as e:
        print(f"jk_prog_on_message: {e}")

JK_ADM_SNAP = {}

JK_ADM_VER = {}

# Refresh the full administrator list in the background cache less often; a
# Telegram member-list request on the first message of every short interval
# noticeably delayed ordinary group commands.
JK_ADM_TTL = 60

JK_ADM_VER_TTL = 15

def jk_admin_refresh(c, cid, force=False):
    now = _tm.time()
    if not force and now - JK_ADM_SNAP.get(cid, 0) < JK_ADM_TTL:
        return
    JK_ADM_SNAP[cid] = now
    try:
        admins = {}
        for mem in c.get_chat_members(cid, filter=_enums.ChatMembersFilter.ADMINISTRATORS):
            if mem.user and not mem.user.is_deleted:
                admins[mem.user.id] = (mem.status, mem.user.is_bot)
    except Exception as e:
        print(f"jk_admin_refresh {cid}: {e}")
        return
    if not admins:
        return          # مانمسحش حاجة لو تيليجرام رجّع قايمة فاضية (غالبا البوت مش مشرف)
    listed = set()
    for x in (r.smembers(f"{cid}:listADMIN:{hmshelp}") or []):
        try:
            listed.add(int(x))
        except Exception:
            pass
    for uid in listed - set(admins):                       # اتنزلوا
        jk_sync_admin(cid, uid, ChatMemberStatus.MEMBER)
    for uid, (st, is_bot) in admins.items():               # اتضافوا
        if is_bot and uid != c.me.id:
            continue
        jk_sync_admin(cid, uid, st)

def jk_admin_verify(c, cid, uid):
    """تحقق مباشر من ادمن بعينه قبل ما البوت يتعامل معاه كأدمن"""
    if not r.get(f"{cid}:rankADMIN:{uid}{hmshelp}"):
        return
    now = _tm.time()
    if now - JK_ADM_VER.get((cid, uid), 0) < JK_ADM_VER_TTL:
        return
    JK_ADM_VER[(cid, uid)] = now
    if len(JK_ADM_VER) > 5000:
        JK_ADM_VER.clear()
    try:
        gm = c.get_chat_member(cid, uid)
        jk_sync_admin(cid, uid, gm.status)
    except Exception as e:
        name = type(e).__name__
        if name in ("UserNotParticipant", "PeerIdInvalid"):
            jk_sync_admin(cid, uid, ChatMemberStatus.LEFT)
        else:
            print(f"jk_admin_verify {cid}:{uid}: {name}")

@app.on_message(filters.group, group=-5000)
def jk_admin_live_msg(c, m):
    try:
        if not m.chat or not m.from_user or m.from_user.is_bot:
            return
        cid = m.chat.id
        if not r.get(f"{cid}:enable:{hmshelp}"):
            return
        jk_admin_verify(c, cid, m.from_user.id)
        jk_admin_refresh(c, cid)
    except Exception as e:
        print(f"jk_admin_live_msg: {e}")

@app.on_callback_query(group=-5000)
def jk_admin_live_cb(c, cq):
    try:
        if not cq.message or not cq.message.chat or cq.message.chat.type == ChatType.PRIVATE:
            return
        jk_admin_verify(c, cq.message.chat.id, cq.from_user.id)
    except Exception as e:
        print(f"jk_admin_live_cb: {e}")

import pyrogram as _pyro_sp

JK_G_ALERT_ADMIN = "يجب ان تكون ادمن لاستخدام الامر"

JK_G_ALERT_OWNER = "هذا يخص صاحب الامر فقط 🖱"

JK_G_ISSUER_PREFIXES = ("jkl:", "jkact:", "settings_toggle_", "settings_close",
                        "unmute_", "clear_warns_", "edit_perm_", "save_perms_", "cancel_perms_")

def jk_g_is_admin(uid, cid):
    try:
        return bool(admin_pls(uid, cid)) or jk_dev_safe(uid, cid)
    except Exception:
        return False

def jk_g_issuer(c, cq):
    """كاتب الامر = صاحب الرسالة اللي البوت رد عليها. لو مفيش رد (رسالة تلقائية من البوت) بيرجع None"""
    msg = cq.message
    rt = getattr(msg, "reply_to_message", None)
    if rt is None or getattr(rt, "empty", False):
        try:
            full = c.get_messages(msg.chat.id, msg.id)
            rt = getattr(full, "reply_to_message", None)
        except Exception:
            rt = None
    if rt is not None and not getattr(rt, "empty", False) and getattr(rt, "from_user", None):
        return rt.from_user.id
    return None

@app.on_callback_query(group=-6000)
def jk_cb_guard(c, cq):
    try:
        data = cq.data or ""
        msg = cq.message
        if not msg or not msg.chat or msg.chat.type == ChatType.PRIVATE:
            return
        cid, uid = msg.chat.id, cq.from_user.id

        # كل ازرار قائمة الاوامر jkm (فيها uid صاحب القائمة في اخر الداتا)
        if data.startswith("jkm:"):
            if data.startswith(("jkm:tg:", "jkm:es:")) and not jk_g_is_admin(uid, cid):
                cq.answer(JK_G_ALERT_ADMIN, show_alert=True)
                cq.stop_propagation()
                return
            return      # التصفح لأي عضو، والتحقق من صاحب القائمة في الشاشة الرئيسية واللغة والاخفاء بيتم في معالج القائمة

        if data == "jkl:d" or not data.startswith(JK_G_ISSUER_PREFIXES):
            return

        # 1) لازم ادمن
        if not jk_g_is_admin(uid, cid):
            cq.answer(JK_G_ALERT_ADMIN, show_alert=True)
            cq.stop_propagation()
            return

        # 2) لازم يكون هو اللي كتب الامر (لو الرسالة مردودة على امر)
        issuer = jk_g_issuer(c, cq)
        if issuer is not None and issuer != uid:
            if data.startswith(("edit_perm_", "save_perms_", "cancel_perms_")):
                cq.answer("هذا يخص صاحب الامر فقط 🖱", show_alert=True)
            else:
                cq.answer(JK_G_ALERT_OWNER, show_alert=True)
            cq.stop_propagation()
    except (_pyro_sp.StopPropagation, _pyro_sp.ContinuePropagation):
        raise
    except Exception as e:
        # لو الحارس نفسه فشل ما نسيبش الزر مفتوح للكل
        print(f"jk_cb_guard: {e}")
        try:
            cq.answer(JK_G_ALERT_ADMIN, show_alert=True)
        except Exception:
            pass
        cq.stop_propagation()

@app.on_callback_query(filters.regex(r"^unmute_(\d+)$"), group=-6001)
def jk_warn_unmute_cb(c, cq):
    try:
        cid, tid = cq.message.chat.id, int(cq.matches[0].group(1))
        r.delete(f"{tid}:mute:{cid}{hmshelp}")
        r.srem(f"{cid}:listMUTE:{hmshelp}", tid)
        r.delete(f"{cid}:{tid}:warns:{hmshelp}")
        jk_lift_restrict(c, cid, tid)
        cq.message.edit_text(f"تم الغاء الكتم بواسطة {cq.from_user.mention}")
    except Exception as e:
        print(f"jk_warn_unmute_cb: {e}")
        cq.answer("حصل خطأ، جرب تاني", show_alert=True)
    cq.stop_propagation()

@app.on_callback_query(filters.regex(r"^clear_warns_(\d+)$"), group=-6001)
def jk_warn_clear_cb(c, cq):
    try:
        cid, tid = cq.message.chat.id, int(cq.matches[0].group(1))
        r.delete(f"{cid}:{tid}:warns:{hmshelp}")
        cq.message.edit_text(f"تم مسح التحذيرات بواسطة {cq.from_user.mention}")
    except Exception as e:
        print(f"jk_warn_clear_cb: {e}")
        cq.answer("حصل خطأ، جرب تاني", show_alert=True)
    cq.stop_propagation()
