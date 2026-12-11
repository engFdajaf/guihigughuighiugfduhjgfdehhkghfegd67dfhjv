# -*- coding: utf-8 -*-
"""Developer panel and bot management. Generated from the supplied bot source; loaded in manifest order."""

def fs_parse_ref(t):
    t = (t or "").strip()
    mt = _fre.search(r"(?:https?://)?t\.me/(?:c/(\d+)|([A-Za-z][A-Za-z0-9_]{3,}))", t)
    if mt:
        if mt.group(1):
            return int("-100" + mt.group(1))
        if mt.group(2).lower() != "joinchat":
            return "@" + mt.group(2)
        return None
    if t.startswith("@") and len(t) > 4:
        return t
    if _fre.fullmatch(r"-?\d+", t):
        return int(t)
    if _fre.fullmatch(r"[A-Za-z][A-Za-z0-9_]{3,}", t):
        return "@" + t
    return None

def fs_channels_text():
    chans = fs_load()
    k = jk_k()
    state = "معطل ❌" if r.get(f"disableSubscribe:{hmshelp}") else "مفعل ✅"
    if not chans:
        return f"{k} الاشتراك الاجباري: {state}\n{k} ما فيه قنوات مضافة"
    lines = [f"{k} الاشتراك الاجباري: {state}", f"{k} القنوات ({len(chans)}):"]
    for i, ch in enumerate(chans, 1):
        lines.append(f"{i}- {ch.get('title') or ch['id']} « {ch.get('link')}")
    return "\n".join(lines)

def fs_resolve_user_ref(c, t):
    t = (t or "").strip()
    if t.startswith("@"):
        return c.get_chat(t).id
    if t.isdigit():
        return int(t)
    return None

def fs_devs_text(c):
    k = jk_k()
    out = []
    for label, key in (("المطورين الثانويين", f"{hmshelp}DEV2"), ("المطورين", f"{hmshelp}DEV")):
        ids = []
        for x in r.smembers(key):
            try:
                ids.append(int(x))
            except Exception:
                pass
        out.append(f"{k} {label} ({len(ids)}):")
        for n, i in enumerate(sorted(ids), 1):
            try:
                nm = c.get_users(i).first_name
            except Exception:
                nm = "—"
            out.append(f"{n}- {nm} « {i}")
        out.append("")
    return "\n".join(out).strip()

def fs_state_input(c, m, uid, t, st):
    k = jk_k()
    skey = f"{uid}:fsstate:{hmshelp}"
    if st == "botpic":
        m.reply(f"{k} ابعت الصورة نفسها (او اكتب: الغاء)", quote=True)
        return True
    if st == "fs_add":
        ref = fs_parse_ref(t)
        if ref is None:
            m.reply(fs_fmt("ابعت معرف القناة (@username) او رابطها او ايديها"), quote=True)
            return True
        try:
            chat = c.get_chat(ref)
        except Exception:
            m.reply(fs_fmt("ما لقيت القناة، اتأكد من المعرف وان البوت مضاف فيها"), quote=True)
            return True
        if chat.type not in (_fen.ChatType.CHANNEL, _fen.ChatType.SUPERGROUP):
            m.reply(fs_fmt("لازم قناة او سوبر جروب"), quote=True)
            return True
        try:
            me = c.get_chat_member(chat.id, "me")
            is_admin = me.status in (_fen.ChatMemberStatus.ADMINISTRATOR, _fen.ChatMemberStatus.OWNER)
        except Exception:
            try:                    # بديل مباشر من Bot API لو بايروجرام مش شايف العضوية
                is_admin = globals()["jk33_member_privs"](chat.id, ()) is not None
            except Exception:
                is_admin = False
        if not is_admin:
            m.reply(fs_fmt("ارفع البوت مشرف في القناة اول عشان يقدر يتحقق من المشتركين وابعت المعرف تاني"), quote=True)
            return True
        link = f"https://t.me/{chat.username}" if chat.username else None
        if not link:
            try:
                link = c.export_chat_invite_link(chat.id)
            except Exception:
                link = getattr(chat, "invite_link", None)
        if not link:
            m.reply(fs_fmt("ما قدرت اجيب رابط القناة، اعطي البوت صلاحية دعوة المستخدمين"), quote=True)
            return True
        chans = fs_load_saved()
        if any(x["id"] == chat.id for x in chans):
            r.delete(skey)
            m.reply(fs_fmt("القناة مضافة من قبل"), quote=True)
            return True
        chans.append({"id": chat.id, "title": chat.title, "username": chat.username, "link": link})
        fs_save(chans)
        r.delete(skey)
        FS_OK.clear()
        FS_MISSING.clear()
        m.reply(f"تم اضافة قناة الاشتراك بنجاح ✅\n{k} {chat.title}", quote=True)
        return True
    if st == "fs_del":
        chans = fs_load()
        idx = None
        if t.isdigit() and 1 <= int(t) <= len(chans):
            idx = int(t) - 1
        else:
            ref = fs_parse_ref(t)
            for i, ch in enumerate(chans):
                if ref is not None and (ch["id"] == ref or (isinstance(ref, str) and ref.lower() == "@" + (ch.get("username") or "").lower())):
                    idx = i
        if idx is None:
            m.reply(fs_fmt("ابعت رقم القناة من القائمة"), quote=True)
            return True
        ch = chans.pop(idx)
        if ch.get("legacy"):
            r.delete(f"forceChannel:{hmshelp}")
        fs_save(chans)
        r.delete(skey)
        FS_OK.clear()
        FS_MISSING.clear()
        m.reply("تم حذف القناة بنجاح ✅", quote=True)
        return True
    if st.startswith("dv:"):
        _, action, kind = st.split(":")
        if kind == "dev2" and not devp_pls(uid, uid):
            r.delete(skey)
            m.reply(fs_fmt("رفع المطور الثانوي أو حذفه لصاحب البوت فقط"), quote=True)
            return True
        if kind == "dev" and not dev2_pls(uid, uid):
            r.delete(skey)
            m.reply(fs_fmt("إدارة المطورين العاديين للمطور الثانوي وصاحب البوت فقط"), quote=True)
            return True
        try:
            tid = fs_resolve_user_ref(c, t)
        except Exception:
            tid = None
        if tid is None:
            m.reply(fs_fmt("ابعت ايدي الشخص (ارقام) او يوزره"), quote=True)
            return True
        ok, msg = dv_apply(kind, action, tid, uid)
        r.delete(skey)
        m.reply(msg, quote=True)
        return True
    r.delete(skey)
    return False

def fs_panel_flow(c, m, uid, t):
    if not dev_pls(uid, uid):
        return False
    k = jk_k()
    skey = f"{uid}:fsstate:{hmshelp}"
    st = r.get(skey)
    is_owner = devp_pls(uid, uid)
    is_dev2 = dev2_pls(uid, uid)
    if st and t in ("الغاء", "/cancel"):
        r.delete(skey)
        m.reply(fs_fmt("تم الالغاء"), quote=True)
        return True
    if t.startswith("/"):
        if st:
            r.delete(skey)
        return False
    if st:
        if t in FS_ALL_BTNS:
            r.delete(skey)
            st = None
        else:
            return fs_state_input(c, m, uid, t, st)
    if t in FS_OWNER_ONLY and not is_owner:
        m.reply(fs_fmt("هذا القسم ليس ضمن صلاحياتك"), quote=True)
        return True
    if t in FS_BOTPIC_BTNS:
        if not is_dev2:
            m.reply(fs_fmt("هذا القسم ليس ضمن صلاحياتك"), quote=True)
            return True
        if t in FS_BOTPIC_ADD:
            r.set(skey, "botpic", ex=600)
            m.reply("ارسل صور البوت الان", quote=True)
        else:
            r.delete(f"{hmshelp}:BotPhoto")
            m.reply(f"{k} تم مسح صورة البوت ✅\n{k} هترجع صورة حسابك (او صورة مبرمج السورس لو ما عندك صورة)", quote=True)
        return True
    if t in FS_ASSIST_BTNS:
        if not is_dev2:
            m.reply(fs_fmt("هذا القسم ليس ضمن صلاحياتك"), quote=True)
            return True
        return False  # بيتنفذ في لوحة الحساب المساعد الاصلية
    if t in FS_FSUB_BTNS:
        if not is_dev2:
            m.reply(fs_fmt("هذا القسم ليس ضمن صلاحياتك"), quote=True)
            return True
        if t == "اضافة قناة اشتراك":
            r.set(skey, "fs_add", ex=600)
            m.reply(f"{k} ابعت معرف القناة (@username) او رابطها او ايديها\n"
                    f"{k} لازم البوت يكون مشرف فيها\n{k} للالغاء اكتب: الغاء", quote=True)
        elif t == "حذف قناة اشتراك":
            if not fs_load():
                m.reply(fs_fmt("ما فيه قنوات مضافة"), quote=True)
            else:
                r.set(skey, "fs_del", ex=600)
                m.reply(fs_channels_text() + f"\n\n{k} ابعت رقم القناة اللي تحذفها", quote=True)
        elif t == "قنوات الاشتراك":
            m.reply(fs_channels_text(), quote=True, disable_web_page_preview=True)
        elif t == "تفعيل الاشتراك":
            r.delete(f"disableSubscribe:{hmshelp}")
            m.reply("تم تفعيل الاشتراك الإجباري بنجاح -🖱️", quote=True)
        else:
            r.set(f"disableSubscribe:{hmshelp}", 1)
            m.reply("تم تعطيل الاشتراك الإجباري بنجاح -🖱️", quote=True)
        return True
    if t in FS_PROG_BTNS:
        if not is_dev2 or (t.endswith("ثانوي") and not is_owner):
            if t.endswith("ثانوي"):
                notice = "رفع المطور الثانوي أو حذفه لصاحب البوت فقط"
            else:
                notice = "إدارة المطورين العاديين للمطور الثانوي وصاحب البوت فقط"
            m.reply(fs_fmt(notice), quote=True)
            return True
        if t == "عرض المطورين":
            m.reply(fs_devs_text(c), quote=True, parse_mode=_fen.ParseMode.DISABLED)
            return True
        action = "add" if t.startswith("اضافة") else "del"
        kind = "dev2" if t.endswith("ثانوي") else "dev"
        r.set(skey, f"dv:{action}:{kind}", ex=600)
        what = "مطور ثانوي" if kind == "dev2" else "مطور"
        m.reply(f"{k} ابعت ايدي الشخص اللي تبي {'ترفعه' if action == 'add' else 'تنزله'} {what}\n"
                f"{k} للالغاء اكتب: الغاء", quote=True)
        return True
    return False

@app.on_message(filters.text & filters.private, group=-1600)
def fs_panel_text(c, m):
    if not m.from_user:
        return
    handled = False
    try:
        handled = fs_panel_flow(c, m, m.from_user.id, (m.text or "").strip())
    except Exception as e:
        print(f"fs_panel_flow: {e}")
    if handled:
        m.stop_propagation()

JK_KICK_LIMIT = 3

JK_KICK_WINDOW = 86400

JK_MOD_RE = re.compile(r"^(طرد|حظر|كتم|تقييد)(?:\s+(@\w{4,}|\d{5,}))?$")

JK_MOD_NOT_FOUND = "لم يتم العثور على المستخدم ✨"

JK_MOD_NF_LAST = {}

def jk_mod_not_found_links(c):
    """«لم يتم العثور على المستخدم ✨» والنص نفسه رابط بيفتح خاص البوت مباشرة (زي النقيب)."""
    import html as _jk_html
    username = str(globals().get("botUsername") or "").strip().lstrip("@")
    if not username:
        try:
            username = str(c.me.username or "").strip().lstrip("@")
        except Exception:
            username = ""
    if username:
        private_url = f"https://t.me/{username}"
    else:
        try:
            private_url = f"tg://user?id={int(c.me.id)}"
        except Exception:
            return JK_MOD_NOT_FOUND
    return f'<a href="{_jk_html.escape(private_url, quote=True)}">{JK_MOD_NOT_FOUND}</a>'

JK_MOD_VERB = {"طرد": "تطرد", "حظر": "تحظر", "كتم": "تكتم", "تقييد": "تقييد"}

JK_MOD_INF = {"طرد": "طرد", "حظر": "حظر", "كتم": "كتم", "تقييد": "تقييد"}

def jk_dev_safe(uid, cid):
    try:
        return bool(dev_pls(uid, cid))
    except Exception:
        return False

def jk_open_perms(c, chat_id):
    """صلاحيات المجموعة الافتراضية (بترجع الكتابة للعضو)"""
    try:
        p = c.get_chat(chat_id).permissions
        if p:
            return p
    except Exception:
        pass
    return ChatPermissions(can_send_messages=True, can_send_media_messages=True, can_send_other_messages=True,
                           can_send_polls=True, can_add_web_page_previews=True, can_invite_users=True)

def jk_lift_restrict(c, chat_id, uid):
    c.restrict_chat_member(chat_id, int(uid), jk_open_perms(c, chat_id))

def jk_no_priv():
    """Explicitly remove the admin rank, not just the visible permissions.
    Only pass fields the installed Pyrogram version supports (2.0.106 has no stories fields,
    passing them raised TypeError and demotion always failed)."""
    import inspect as _insp
    wanted = dict(
        can_manage_chat=False, can_change_info=False, can_delete_messages=False,
        can_restrict_members=False, can_invite_users=False, can_pin_messages=False,
        can_manage_video_chats=False, can_promote_members=False,
        can_post_messages=False, can_edit_messages=False,
        can_post_stories=False, can_edit_stories=False, can_delete_stories=False,
        is_anonymous=False)
    try:
        allowed = set(_insp.signature(ChatPrivileges.__init__).parameters)
        wanted = {k: v for k, v in wanted.items() if k in allowed}
    except Exception:
        pass
    return ChatPrivileges(**wanted)

def jk_demote_admin(c, chat_id, user_id):
    """Demote through Telegram and confirm the user is no longer administrator."""
    c.promote_chat_member(chat_id, int(user_id), privileges=jk_no_priv())
    try:
        after = c.get_chat_member(chat_id, int(user_id))
        if after.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER):
            raise RuntimeError("telegram_kept_admin_rank")
    except AttributeError:
        pass
    return True

def jk_kick_inc(chat_id, admin_id):
    key = f"{chat_id}:kickcnt:{admin_id}{hmshelp}"
    try:
        n = int(r.get(key) or 0) + 1
    except Exception:
        n = 1
    r.set(key, n, ex=JK_KICK_WINDOW)
    return n

def jk_kick_reset(chat_id, admin_id):
    r.delete(f"{chat_id}:kickcnt:{admin_id}{hmshelp}")
    r.delete(f"{chat_id}:rankADMIN:{admin_id}{hmshelp}")
    r.srem(f"{chat_id}:listADMIN:{hmshelp}", admin_id)

def jk_kick_notice(kicked, n):
    left = max(JK_KICK_LIMIT - n, 0)
    return (f"قام احد المشرفين بطرد مستخدم\nUser : {kicked.mention}\nUser id : {kicked.id}\n"
            f"عدد الاشخاص الذي طردهم : {n}\nعدد التحذيرات المتبقيه : {left}")

def jk_punish_text(admin, ok):
    t = f"تنبيه: اساءة استخدام الصلاحيات\nالمشرف : {admin.mention}\nوصل للحد الاقصى من الطرد ({JK_KICK_LIMIT})\n"
    if ok:
        return t + "تم طرده من الجروب تلقائيا"
    return t + "ما قدرت اطرده (لازم البوت يكون هو اللي رافعه ومعاه صلاحية حظر الاعضاء ورفع المشرفين)"

def jk_kick_after(c, chat, admin, kicked):
    """بيتسجل بعد كل طرد/حظر بأمر البوت"""
    try:
        if admin.id == c.me.id or jk_dev_safe(admin.id, chat.id):
            return
        try:
            if c.get_chat_member(chat.id, admin.id).status == ChatMemberStatus.OWNER:
                return
        except Exception:
            pass
        n = jk_kick_inc(chat.id, admin.id)
        c.send_message(chat.id, jk_kick_notice(kicked, n))
        if n >= JK_KICK_LIMIT:
            ok = True
            try:
                try:
                    c.ban_chat_member(chat.id, admin.id)
                except Exception:
                    c.promote_chat_member(chat.id, admin.id, privileges=jk_no_priv())
                    c.ban_chat_member(chat.id, admin.id)
            except Exception as e:
                ok = False
                print(f"ban admin: {e}")
            jk_kick_reset(chat.id, admin.id)
            if not ok:
                jk_sync_admin(chat.id, admin.id, ChatMemberStatus.ADMINISTRATOR)
            jk_purge_alert(c, chat, admin, ok)
    except Exception as e:
        print(f"jk_kick_after: {e}")

def jk_mod_flow(c, m):
    if not m.from_user or m.from_user.is_bot:
        return False
    t = (m.text or "").strip()
    try:
        nm = get_bot_name()
        if nm and t.startswith(nm + " "):
            t = t[len(nm) + 1:].strip()
    except Exception:
        pass
    mt = JK_MOD_RE.match(t)
    if not mt:
        return False
    cmd, arg = mt.group(1), mt.group(2)
    uid, cid = m.from_user.id, m.chat.id
    if r.get(f"{uid}:mute:{cid}{hmshelp}") or r.get(f"{uid}:mute:{hmshelp}"):
        return False
    if not arg and not (m.reply_to_message and m.reply_to_message.from_user):
        # اي حد يكتب (طرد/حظر/كتم/تقييد) من غير ما يحدد حد: نفس رد بوت التقيب (مع حد ادنى بين الردود عشان مايتكررش)
        now = __import__("time").time()
        if now - JK_MOD_NF_LAST.get((cid, uid), 0) >= 5:
            JK_MOD_NF_LAST[(cid, uid)] = now
            if len(JK_MOD_NF_LAST) > 5000:
                JK_MOD_NF_LAST.clear()
            m.reply(jk_mod_not_found_links(c), quote=True, parse_mode="html", disable_web_page_preview=True)
        return True
    k = r.get(f"{hmshelp}:botkey")
    if not mod_pls(uid, cid):
        m.reply(f"{k} هذا الأمر يخص ( المدير وفوق ) بس")
        return True
    try:
        ident = (int(arg) if arg.isdigit() else arg) if arg else m.reply_to_message.from_user.id
        gm = c.get_chat_member(cid, ident)
        target = gm.user
    except Exception:
        m.reply(jk_mod_not_found_links(c), quote=True, parse_mode="html", disable_web_page_preview=True)
        return True
    if target.id == uid:
        m.reply("لا يمكنك تنفيذ هذا الامر على نفسك 🎸")
        return True
    if target.id == c.me.id:
        m.reply(f"{k} ما اقدر اسويها في نفسي")
        return True
    _bp = jk_p_bot_privs(c, cid)
    if not _bp or not _bp.get("can_restrict_members"):      # البوت مش مشرف او معندوش صلاحية حظر الاعضاء
        m.reply("✨ لا املك الصلاحيه لفعل هذا", quote=True)
        return True
    jk_sync_admin(cid, target.id, gm.status)   # لو اتنزل من الاشراف في تيليجرام رتبته تتشال فورا
    if admin_pls(target.id, cid):
        m.reply(f"{k} لا يمكنني {JK_MOD_INF[cmd]} {get_rank(target.id, cid)} 🎸")
        return True
    st, mention = gm.status, target.mention

    def kb(txt, act):
        return InlineKeyboardMarkup([[InlineKeyboardButton(txt, callback_data=f"jkact:{act}:{cid}:{target.id}")]])

    try:
        if cmd in ("طرد", "حظر"):
            if st == ChatMemberStatus.BANNED:
                m.reply(f"المستخدم محظور من قبل")
                return True
            event_key = f"{cid}:kickEventHandled:{target.id}:{uid}{hmshelp}"
            r.set(event_key, 1, ex=30)
            try:
                c.ban_chat_member(cid, target.id)
            except Exception:
                r.delete(event_key)
                raise
            m.reply("تم حظر المستخدم بنجاح ✅", quote=True, reply_markup=kb("الغاء حظر", "unban"))
            jk_kick_after(c, m.chat, m.from_user, target)
        elif cmd == "كتم":
            if r.get(f"{target.id}:mute:{cid}{hmshelp}") and st == ChatMemberStatus.RESTRICTED:
                m.reply(f"المستخدم مكتوم من قبل")
                return True
            c.restrict_chat_member(cid, target.id, ChatPermissions(can_send_messages=False))
            r.set(f"{target.id}:mute:{cid}{hmshelp}", 1)
            r.sadd(f"{cid}:listMUTE:{hmshelp}", target.id)
            m.reply("تم كتم المستخدم بنجاح ✅", quote=True, reply_markup=kb("الغاء كتم", "unmute"))
        else:
            if st == ChatMemberStatus.RESTRICTED:
                m.reply(f"المستخدم مقيد من قبل")
                return True
            c.restrict_chat_member(cid, target.id, ChatPermissions(can_send_messages=False))
            m.reply("تم تقييد المستخدم بنجاح ✅", quote=True, reply_markup=kb("الغاء تقييد", "unrestrict"))
    except Exception as e:
        print(f"jk_mod_flow({cmd}): {e}")
        _es = (type(e).__name__ + " " + str(e)).upper()
        if "ADMIN_REQUIRED" in _es or "NOT ENOUGH RIGHTS" in _es or "RIGHT_FORBIDDEN" in _es or "CHAT_WRITE_FORBIDDEN" in _es:
            m.reply("✨ لا املك الصلاحيه لفعل هذا", quote=True)
        else:
            m.reply(f"{k} ما قدرت انفذ الامر، تأكد ان البوت مشرف وعنده صلاحية حظر المستخدمين وان العضو مو مشرف")
    return True

@app.on_message(filters.text & filters.group, group=-1650)
def jk_mod_text(c, m):
    handled = False
    try:
        handled = jk_mod_flow(c, m)
    except Exception as e:
        print(f"jk_mod_flow: {e}")
    if handled:
        m.stop_propagation()

@app.on_callback_query(filters.regex(r"^jkact:(unban|unmute|unrestrict):(-?\d+):(\d+)$"), group=-1651)
def jk_act_cb(c, cq):
    try:
        act, chat_id, tid = cq.matches[0].group(1), int(cq.matches[0].group(2)), int(cq.matches[0].group(3))
        uid = cq.from_user.id
        allowed = mod_pls(uid, chat_id) if act == "unban" else admin_pls(uid, chat_id)
        if not allowed:
            cq.answer("هذا الزر للادمنية فقط", show_alert=True)
        else:
            if act == "unban":
                c.unban_chat_member(chat_id, tid)
                word = "الحظر"
            elif act == "unmute":
                r.delete(f"{tid}:mute:{chat_id}{hmshelp}")
                r.srem(f"{chat_id}:listMUTE:{hmshelp}", tid)
                jk_lift_restrict(c, chat_id, tid)
                word = "الكتم"
            else:
                jk_lift_restrict(c, chat_id, tid)
                word = "التقييد"
            cq.message.edit_text(f"تم الغاء {word} بواسطة {cq.from_user.mention}")
    except Exception as e:
        print(f"jk_act_cb: {e}")
        try:
            cq.answer("حصل خطأ، جرب تاني", show_alert=True)
        except Exception:
            pass
    cq.stop_propagation()

import re as _jre
