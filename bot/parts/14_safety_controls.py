# -*- coding: utf-8 -*-
"""Chat locks, privacy and developer flows. Generated from the supplied bot source; loaded in manifest order."""

def jk_lock_cfg(cid, kind):
    v = r.get(jk_lock_key(cid, kind))
    if isinstance(v, bytes):
        v = v.decode()
    return v or None

def jk_lock_allowed(uid, cid, perm):
    return admin_pls(uid, cid)      # اي ادمن وفوق يقدر يقفل ويفتح (السب / الاباحي / الروابط / التوجيه)

def jk_lock_perm_msg(perm):
    return "هذا الامر يخص ( الادمن وفوق ) بس"

def jk_lock_action_kb(kind):
    """الخطوة 1: اختيار العقوبة (الطرد / الكتم / الحذف)"""
    B = InlineKeyboardButton
    return InlineKeyboardMarkup([[B("الطرد", callback_data=f"jkl:a:{kind}:kick")],
                                 [B("بالكتم", callback_data=f"jkl:a:{kind}:mute")],
                                 [B("التقييد", callback_data=f"jkl:a:{kind}:restrict")],
                                 [B("الحذف", callback_data=f"jkl:a:{kind}:del")]])

def jk_lock_scope_kb(kind, action):
    """الخطوة 2: تحديد المستخدمين (الكل / الاعضاء فقط)"""
    B = InlineKeyboardButton
    return InlineKeyboardMarkup([[B("لكل المستخدمين", callback_data=f"jkl:s:{kind}:{action}:all")],
                                 [B("للاعضاء فقط", callback_data=f"jkl:s:{kind}:{action}:mem")]])

@app.on_message(filters.group & filters.text, group=-410)
def jk_lock_cmd(c, m):
    if not m.from_user:
        return
    t = (m.text or "").strip()
    nm = get_bot_name()
    if nm and t.startswith(nm + " "):
        t = t[len(nm) + 1:].strip()
    if t.startswith("منع "):                       # منع الروابط = قفل الروابط (منع الكلمة بيعدي لحاله)
        t = "قفل " + t[4:]
    if not (t.startswith("قفل ") or t.startswith("فتح ")):
        return
    verb, _, what = t.partition(" ")
    info = JK_LOCKS.get(what.strip())
    if not info:
        return
    kind, title, noun, _reason, perm, oldkey = info
    cid = m.chat.id
    k = jk_k()
    if not jk_lock_allowed(m.from_user.id, cid, perm):
        m.reply(f"{k} {jk_lock_perm_msg(perm)}")
        m.stop_propagation()
    if verb == "فتح":
        if not jk_lock_cfg(cid, kind) and not r.get(f"{cid}:{oldkey}:{hmshelp}"):
            m.reply(f"تم فتح {what.strip()}", quote=True)
        else:
            r.delete(jk_lock_key(cid, kind))
            r.delete(f"{cid}:{oldkey}:{hmshelp}")
            m.reply(f"{k} تم فتح {what.strip()}", quote=True)
        m.stop_propagation()
    m.reply(f"تم تفعيل {title} 🎸♥\n\nفي حال قام احد المستخدمين بإرسال {noun} سيتم التعامل مع المستخدم 🎸♥",
            quote=True, reply_markup=jk_lock_action_kb(kind))
    m.stop_propagation()

@app.on_callback_query(filters.regex(r"^jkl:"), group=-47)
def jk_lock_cb(c, m):
    parts = m.data.split(":")
    act = parts[1] if len(parts) > 1 else ""
    if act == "d":
        m.answer()
        m.stop_propagation()
    try:
        kind = parts[2]
        info = JK_LOCK_BY_KIND[kind]
    except Exception:
        m.answer()
        m.stop_propagation()
    cid = m.message.chat.id
    if not jk_lock_allowed(m.from_user.id, cid, info[4]):
        m.answer(jk_lock_perm_msg(info[4]), show_alert=True)
        m.stop_propagation()
    try:
        if act == "a" and len(parts) == 4 and parts[3] in ("kick", "mute", "restrict", "del"):
            # بعد اختيار العقوبة نعرض تحديد المستخدمين
            m.message.edit_reply_markup(jk_lock_scope_kb(kind, parts[3]))
            m.answer()
        elif act == "s" and len(parts) == 5 and parts[3] in ("kick", "mute", "restrict", "del") and parts[4] in ("all", "mem"):
            # اخر خطوة: الحفظ
            r.set(jk_lock_key(cid, kind), f"{parts[4]}|{parts[3]}")
            r.delete(f"{cid}:{info[5]}:{hmshelp}")   # عشان النظام القديم ما يتكرر
            m.answer("تم حفظ البيانات بنجاح", show_alert=True)
            m.message.edit_reply_markup(InlineKeyboardMarkup([[InlineKeyboardButton("تم حفظ البيانات", callback_data="jkl:d")]]))
        else:
            m.answer()
    except Exception as e:
        print(f"jk_lock_cb: {e}")
    m.stop_propagation()

def jk_lock_violation(m, kind):
    if kind == "sb":
        txt = m.text or m.caption or ""
        return bool(txt) and jk_has_swear(txt, m.chat.id)
    if kind == "url":
        txt = m.text or m.caption or ""
        if txt and Find(txt):
            return True
        ents = m.entities or m.caption_entities or []
        return any(e.type in (_enums.MessageEntityType.URL, _enums.MessageEntityType.TEXT_LINK) for e in ents)
    if kind == "fwd":
        return bool(getattr(m, "forward_date", None) or getattr(m, "forward_origin", None))
    return False

def jk_lock_punish(c, m, kind, action):
    """عقوبة القفل: نفس نظام كتم/حظر/تقييد الجديد (رسالة نجاح + زر الغاء)"""
    cid, uid = m.chat.id, m.from_user.id
    k = jk_k()
    reason = JK_LOCK_BY_KIND[kind][3]
    mention = m.from_user.mention
    try:
        m.delete()
    except Exception:
        pass
    done_txt, btn = None, None
    try:
        if action == "mute":
            c.restrict_chat_member(cid, uid, ChatPermissions(can_send_messages=False))
            r.set(f"{uid}:mute:{cid}{hmshelp}", 1)
            r.sadd(f"{cid}:listMUTE:{hmshelp}", uid)
            done_txt, btn = "تم كتم المستخدم بنجاح ✅", ("الغاء كتم", "unmute")
        elif action == "kick":
            c.ban_chat_member(cid, uid)
            done_txt, btn = "تم حظر المستخدم بنجاح ✅", ("الغاء حظر", "unban")
        elif action == "restrict":
            c.restrict_chat_member(cid, uid, ChatPermissions(can_send_messages=False))
            done_txt, btn = "تم تقييد المستخدم بنجاح ✅", ("الغاء تقييد", "unrestrict")
    except Exception as e:
        print(f"jk_lock {action}: {e}")
        done_txt = btn = None
        if action == "mute":                      # الكتم بالبوت شغال حتى لو تيليجرام رفض التقييد
            done_txt, btn = "تم كتم المستخدم بنجاح ✅", ("الغاء كتم", "unmute")
    if r.get(f"{cid}:disableWarn:{hmshelp}"):
        return
    try:
        if btn:
            kb = InlineKeyboardMarkup([[InlineKeyboardButton(btn[0], callback_data=f"jkact:{btn[1]}:{cid}:{uid}")]])
            c.send_message(cid, f"{mention}\n{done_txt}\nالسبب: ممنوع {reason}", reply_markup=kb,
                           disable_web_page_preview=True)
        elif not r.get(f"{hmshelp}:inWARN:{uid}{cid}"):          # الحذف بس: تنبيه عادي مرة كل دقيقة
            r.set(f"{hmshelp}:inWARN:{uid}{cid}", 1, ex=60)
            c.send_message(cid, f"{mention}\n{k} ممنوع {reason}\n{k} تم حذف رسالتك", disable_web_page_preview=True)
    except Exception as e:
        print(f"jk_lock notice: {e}")

async def jk_nsfw_scan(file):
    session = ClientSession()
    try:
        arq = ARQ(ARQ_API_URL, ARQ_API_KEY, session)
        resp = await arq.nsfw_scan(file=file)
        return bool(resp.result.is_nsfw)
    finally:
        await session.close()

def jk_nsfw_check(c, m, action):
    try:
        fid = None
        if m.photo:
            fid = m.photo.file_id
        else:
            obj = m.sticker or m.video or m.animation
            if obj and getattr(obj, "thumbs", None):
                fid = obj.thumbs[0].file_id
        if not fid:
            return
        path = c.download_media(fid)
        if not path:
            return
        try:
            bad = RUN(jk_nsfw_scan(path))
        finally:
            try:
                _os.remove(path)
            except Exception:
                pass
        if bad:
            jk_lock_punish(c, m, "nsfw", action)
    except Exception as e:
        print(f"jk_nsfw_check: {e}")

@app.on_message(filters.group, group=-415)
@app.on_edited_message(filters.group, group=-415)
def jk_lock_enforce(c, m):
    try:
        if not m.from_user:
            return
        cid, uid = m.chat.id, m.from_user.id
        if uid == jk_bot_id():
            return
        # المكتوم: نحذف رسايله مباشرة (كتم حقيقي حتى لو معالج الكتم القديم ما اشتغل)
        if (r.get(f"{uid}:mute:{cid}{hmshelp}") or r.get(f"{uid}:mute:{hmshelp}")) and not dev_pls(uid, cid):
            try:
                m.delete()
            except Exception:
                pass
            return
        for kind in JK_LOCK_ORDER:
            cfg = jk_lock_cfg(cid, kind)
            if not cfg:
                continue
            scope, _, action = cfg.partition("|")
            if action not in ("kick", "mute", "restrict", "del"):
                action = "del"
            if scope == "mem" and admin_pls(uid, cid):
                continue          # للاعضاء فقط: الادمنية وفوق مستثنون، والمميز يعامل كعضو
            if scope != "mem" and gowner_pls(uid, cid):
                continue          # لكل المستخدمين: المطورين والمالك الاساسي بس مستثنين
            if kind == "nsfw":
                if m.photo or m.sticker or m.video or m.animation:
                    _th.Thread(target=jk_nsfw_check, args=(c, m, action), daemon=True).start()
                continue
            if jk_lock_violation(m, kind):
                jk_lock_punish(c, m, kind, action)
                return
    except Exception as e:
        print(f"jk_lock_enforce: {e}")

def jk_del(m):
    try:
        m.delete()
    except Exception:
        pass

def jk_cancel_login_attempt(uid):
    """إغلاق عميل تسجيل الدخول المؤقت وإزالة المحاولة المعلقة لهذا المستخدم."""
    old = JK_LOGIN.pop(uid, None)
    if old:
        try:
            jk_run(old["cli"].disconnect(), 20)
        except Exception:
            pass

def jk_ai_test():
    out = jk_ai([{"role": "user", "content": "قول مرحبا بجملة قصيرة خفيفة"}], system=jk_persona(), max_tokens=40)
    return out

async def _jk_validate_assist_session(session):
    session = str(session or "").strip()
    if not session:
        raise ValueError("empty_session")
    cli = Client(f"jk_session_check_{hmshelp}", api_id=app.api_id, api_hash=app.api_hash,
                 session_string=session, in_memory=True)
    try:
        await cli.start()
        me = await cli.get_me()
        if not me or getattr(me, "is_bot", False):
            raise ValueError("session_is_bot")
    finally:
        try:
            await cli.stop()
        except Exception:
            pass
    return session

def _jk14_panel(m):
    """لوحة المطور الاصلية: بترجع بعد ما تخلص خطوات ربط الحساب المساعد (والا كيبورد الربط بيفضل ظاهر)."""
    try:
        return fs_panel_markup(m.from_user.id, jk_dev_base_markup())
    except Exception:
        return None

def _jk_link_assist_session(m, skey, session):
    k = jk_k()
    try:
        session = jk_run(_jk_validate_assist_session(session), 60)
        r.set(f"{hmshelp}:AssistSession", session)
        r.delete(skey)
        m.reply(f"{k} تم التحقق من الجلسة وربط الحساب المساعد، جاري تشغيله ...", quote=True)
        ok, bmsg = jk_assist_boot()
        m.reply(f"{k} {jk_assist_status() if ok else 'الحساب اتربط لكن التشغيل فشل: ' + jk_friendly_assist_err(bmsg)}", quote=True,
                reply_markup=_jk14_panel(m))
    except Exception as e:
        m.reply(f"{k} الجلسة غير صالحة أو انتهت ({type(e).__name__}). ابعت جلسة Pyrogram صحيحة أو اكتب الغاء.", quote=True)
    return True

def jk_state_input(c, m, t, st):
    uid = m.from_user.id
    k = jk_k()
    skey = f"{uid}:jkstate:{hmshelp}"
    if st == "as_session":
        jk_del(m)
        return _jk_link_assist_session(m, skey, t)
    if st == "as_phone":
        phone = jk_normalize_phone(t)      # اي دولة؛ 01xxxxxxxxx المصري بيتحول +20 تلقائي
        m.reply(f"{k} جاري ارسال الكود ...", quote=True)
        ok, msg = jk_login_start(uid, phone)
        if not ok:
            r.delete(skey)
            m.reply(f"{k} {msg}", quote=True)
            return True
        r.set(skey, "as_code", ex=600)
        m.reply(f"{k} تم إرسال الكود، ابعت الكود اللي وصلك.", quote=True)
        return True
    if st == "as_code":
        if jk_is_resend(t):
            ok, msg = jk_login_resend(uid)
            m.reply(f"{k} {msg}", quote=True)
            return True
        code = "".join(ch for ch in t if ch.isdigit())
        jk_del(m)
        res, msg = jk_login_code(uid, code)
        return jk_finish_login(m, skey, res, msg)
    if st == "as_pass":
        jk_del(m)
        res, msg = jk_login_pass(uid, t)
        return jk_finish_login(m, skey, res, msg)
    r.delete(skey)
    return False

def jk_finish_login(m, skey, res, msg):
    k = jk_k()
    if res == "password":
        r.set(skey, "as_pass", ex=600)
        m.reply(f"{k} الحساب عليه تحقق بخطوتين، ابعت كلمة السر (هتتمسح رسالتك بعد القراءة)", quote=True)
    elif res == "ok":
        r.delete(skey)
        m.reply(f"{k} تم ربط الحساب المساعد، جاري تشغيله ...", quote=True)
        ok, bmsg = jk_assist_boot()
        m.reply(f"{k} {jk_assist_status() if ok else 'الحساب اتربط لكن التشغيل فشل: ' + jk_friendly_assist_err(bmsg)}", quote=True,
                reply_markup=_jk14_panel(m))
    elif res == "expired":
        r.delete(skey)
        m.reply(f"{k} انتهت الجلسة، ابدأ من جديد بـ ربط الحساب المساعد", quote=True, reply_markup=_jk14_panel(m))
    else:
        if "انتهت صلاحيته" in msg or "ابدأ من جديد" in msg:
            r.delete(skey)
        if "الكود غير صحيح" in msg:
            msg += "\nتقدر تعيد إرسال الكود، أو اضغط «فصل الحساب المساعد» لإلغاء المحاولة ثم ابدأ الربط من جديد."
        m.reply(f"{k} {msg}", quote=True)
    return True

def jk_dev_flow(c, m, t):
    uid = m.from_user.id
    k = jk_k()
    skey = f"{uid}:jkstate:{hmshelp}"
    st = r.get(skey)
    if st and t in ("الغاء", "إلغاء", "/cancel"):
        r.delete(skey)
        jk_cancel_login_attempt(uid)
        m.reply(f"تم الالغاء ✅", quote=True, reply_markup=_jk14_panel(m))
        return True
    if not st and t in ("الغاء", "إلغاء"):
        m.reply("تم الالغاء ✅", quote=True, reply_markup=_jk14_panel(m))      # كيبورد الربط كان بيفضل ظاهر من غير رد
        return True
    if st in ("as_choice", "as_phone", "as_code", "as_pass", "as_session") and t.startswith("/"):
        r.delete(skey)                       # امر (/start ...) بيلغي خطوة الربط بدل ما يتبلع من غير رد
        jk_cancel_login_attempt(uid)
        return False
    if st in ("as_phone", "as_code", "as_pass", "as_session") and t == "ربط الحساب المساعد":
        jk_cancel_login_attempt(uid)
        r.set(skey, "as_choice", ex=600)
        m.reply(f"{k} ألغيت المحاولة السابقة. اختار طريقة ربط الحساب المساعد:", quote=True,
                reply_markup=_fp_markup([["ربط الحساب عبر جلسة"], ["ربط الحساب عبر رقم"], ["الغاء"]]))
        return True
    if st in ("as_phone", "as_code", "as_pass") and t == "فصل الحساب المساعد":
        r.delete(skey)
        jk_cancel_login_attempt(uid)
        jk_assist_stop(clear=True)
        m.reply(f"{k} تم إلغاء محاولة الربط وفصل الحساب المساعد. تقدر تبدأ ربط حساب جديد الآن.", quote=True, reply_markup=_jk14_panel(m))
        return True
    if st == "as_choice":
        if t == "ربط الحساب عبر جلسة":
            r.set(skey, "as_session", ex=600)
            m.reply(f"{k} ابعت جلسة Pyrogram في الخاص فقط.\n{k} استخدم حساب احتياطي، والجلسة حساسة لا ترسلها في جروب.\n{k} للإلغاء اكتب: الغاء", quote=True)
            return True
        if t == "ربط الحساب عبر رقم":
            r.set(skey, "as_phone", ex=600)
            m.reply("« ابعت رقم الحساب المساعد مع كود الدولة (مثال: +201234567890)\n"
                    "« استخدم حساب احتياطي مش حسابك الاساسي\n"
                    "« للالغاء اكتب: الغاء", quote=True)
            return True
        m.reply(f"{k} اختار طريقة الربط من الازرار، او اكتب: الغاء", quote=True)    # قبل كده كانت بتتبلع من غير اي رد
        return True
    if st:
        if str(st).startswith("pool:"):
            if t in ("تم", "انهاء") or not t.startswith(("اضافة", "مسح", "عدد", "وضع", "ربط", "فصل", "حالة", "قائمة")):
                return jk_pool_state_input(c, m, t, st)
            r.delete(skey)
        else:
            return jk_state_input(c, m, t, st)
    if t == "اضافة صور":
        r.set(skey, "pool:pics", ex=1800)
        m.reply(f"{k} تمام، ابعت الصور دلوقتي (رمزيات وصور) وهتتحفظ تلقائي\n"
                f"{k} تقدر تحول الصور كلها من قناتك مرة واحدة، او تبعتها كملفات لاعلى جودة\n"
                f"{k} لما تخلص اكتب: تم", quote=True)
        return True
    if t == "عدد الرمزيات":
        m.reply(jk_pool_counts_text(), quote=True)
        return True
    if t == "مسح صور":
        for _kind in JK_POOL_KINDS + JK_POOL_LEGACY:
            r.delete(jk_pool_key(_kind))
        m.reply(f"{k} تم مسحت كل الصور والرمزيات", quote=True)
        return True
    if t == "حالة الذكاء":
        out = jk_ai_test()
        m.reply(f"{k} الذكاء الاصطناعي: مفعل ✅\n"
                f"{k} المصدر: {JK_AI_SRC['s'] if out else 'فشل الاتصال'}\n"
                f"{k} تجربة: {out or '—'}\n"
                f"{k} آخر خطأ: {JK_LAST_ERR['ai'] or 'لا يوجد'}", quote=True)
        return True
    if t == "ربط الحساب المساعد":
        r.set(skey, "as_choice", ex=600)
        m.reply(f"{k} اختار طريقة ربط الحساب المساعد:", quote=True,
                reply_markup=_fp_markup([["ربط الحساب عبر جلسة"], ["ربط الحساب عبر رقم"], ["الغاء"]]))
        return True
    if t == "فصل الحساب المساعد":
        jk_assist_stop(clear=True)
        m.reply(f"{k} تم فصل الحساب المساعد", quote=True)
        return True
    if t == "حالة الحساب المساعد":
        m.reply(f"{k} الحساب المساعد:\n{jk_assist_status()}", quote=True)
        return True
    if t == "قائمة التسلية":
        jk_send_ent_kb(m.chat.id, f"{k} تفضل قائمة التسلية", m.id)
        return True
    return False

@app.on_message(filters.text & filters.private, group=-1500)
def jk_private_text(c, m):
    if not m.from_user:
        return
    uid = m.from_user.id
    t = (m.text or "").strip()
    handled = False
    if jk_is_dev(uid):
        try:
            handled = jk_dev_flow(c, m, t)
        except Exception as e:
            print(f"jk_dev_flow: {e}")
            handled = False
    if not handled:
        _ek = jk_ent_resolve(t)
        fn = JK_ENT.get(_ek) if _ek else None
        if fn:
            try:
                fn(c, m)
            except Exception as e:
                print(f"jk_ent: {e}")
            handled = True
        elif not t.startswith("/"):
            try:
                handled = jk_answer_check(c, m, t, True)
            except Exception as e:
                print(f"jk_answer_check: {e}")
                handled = False
    if handled:
        m.stop_propagation()

JK_ASSIST_OWNER_INVITE_KEY = f"{hmshelp}:AssistOwnerInviteLink"
JK_ASSIST_OWNER_INVITE_GROUP_KEY = f"{hmshelp}:AssistOwnerInviteGroup"
JK_ASSIST_OWNER_INVITE_PENDING_KEY = f"{hmshelp}:AssistOwnerInvitePending"
JK_ASSIST_OWNER_INVITE_PENDING_GROUP_KEY = f"{hmshelp}:AssistOwnerInvitePendingGroup"

_jk_assist_ensure_original = jk_ensure_assist_dev_group


def _jk_assist_text(value):
    if isinstance(value, bytes):
        value = value.decode("utf-8", "ignore")
    return str(value or "").strip()


async def jk_ensure_assist_dev_group_with_owner_invite(cli, assistant_id):
    """تأكد من وجود رابط دائم نسبيًا للمجموعة حتى يصل للمالك في الخاص."""
    global JK_ASSIST_GROUP_NOTICE
    result = await _jk_assist_ensure_original(cli, assistant_id)
    try:
        group_id = int(r.get(f"{hmshelp}:AssistDevGroup") or 0)
    except Exception:
        return result
    if not group_id:
        return result

    invite = _jk_assist_text(JK_ASSIST_OWNER_INVITE.get("link"))
    try:
        invite_group = int(JK_ASSIST_OWNER_INVITE.get("group") or 0)
    except Exception:
        invite_group = 0
    if invite and invite_group == group_id:
        r.set(JK_ASSIST_OWNER_INVITE_KEY, invite)
        r.set(JK_ASSIST_OWNER_INVITE_GROUP_KEY, group_id)
    else:
        saved_link = _jk_assist_text(r.get(JK_ASSIST_OWNER_INVITE_KEY))
        try:
            saved_group = int(r.get(JK_ASSIST_OWNER_INVITE_GROUP_KEY) or 0)
        except Exception:
            saved_group = 0
        if saved_link and saved_group == group_id:
            invite = saved_link
        else:
            invite = ""
            try:
                link_obj = await cli.create_chat_invite_link(group_id, name="مالك البوت")
                invite = _jk_assist_text(getattr(link_obj, "invite_link", ""))
            except Exception:
                try:
                    invite = _jk_assist_text(await cli.export_chat_invite_link(group_id))
                except Exception as exc:
                    print(f"assistant owner invite creation: {type(exc).__name__}: {exc}")
            if invite:
                r.set(JK_ASSIST_OWNER_INVITE_KEY, invite)
                r.set(JK_ASSIST_OWNER_INVITE_GROUP_KEY, group_id)
        if invite:
            JK_ASSIST_OWNER_INVITE.update(link=invite, group=group_id)

    if not invite and not JK_ASSIST_GROUP_NOTICE:
        JK_ASSIST_GROUP_NOTICE = "تعذر إنشاء رابط دعوة مجموعة المساعد؛ تحقق من صلاحيات الحساب المساعد."
    return result


jk_ensure_assist_dev_group = jk_ensure_assist_dev_group_with_owner_invite
_jk_assist_boot_original = jk_assist_boot


def jk_assist_boot_with_invite_retry():
    result = _jk_assist_boot_original()
    try:
        invite = _jk_assist_text(JK_ASSIST_OWNER_INVITE.get("link"))
        group_id = int(JK_ASSIST_OWNER_INVITE.get("group") or 0)
        sent_key = f"{hmshelp}:AssistOwnerInviteSent:{group_id}"
        if invite and group_id and not r.get(sent_key):
            r.set(JK_ASSIST_OWNER_INVITE_PENDING_KEY, invite)
            r.set(JK_ASSIST_OWNER_INVITE_PENDING_GROUP_KEY, group_id)
    except Exception as exc:
        print(f"assistant owner invite queue: {type(exc).__name__}: {exc}")
    return result


jk_assist_boot = jk_assist_boot_with_invite_retry


@app.on_message(filters.private, group=-1750)
def jk_assist_send_pending_owner_invite(c, m):
    """إعادة محاولة إرسال رابط المجموعة في أول رسالة خاصة يرسلها المالك للبوت."""
    if not getattr(m, "from_user", None):
        return
    try:
        if int(m.from_user.id) != int(jk_owner_id()):
            return
        invite = _jk_assist_text(r.get(JK_ASSIST_OWNER_INVITE_PENDING_KEY))
        group_id = int(r.get(JK_ASSIST_OWNER_INVITE_PENDING_GROUP_KEY) or 0)
        if not invite or not group_id:
            return
        # الرابط بيتبعت مرة واحدة بس: حجز ذري مشترك مع مسار التشغيل (46_storage_group_once).
        if not sg_claim_invite(group_id):
            r.delete(JK_ASSIST_OWNER_INVITE_PENDING_KEY)
            r.delete(JK_ASSIST_OWNER_INVITE_PENDING_GROUP_KEY)
            return
        try:
            c.send_message(
                m.from_user.id,
                "- انضم هنا في جروب التخزين 👇.",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("انضم في جروب التخزين", url=invite)]
                ]),
            )
        except Exception:
            sg_release_invite(group_id)
            raise
        r.delete(JK_ASSIST_OWNER_INVITE_PENDING_KEY)
        r.delete(JK_ASSIST_OWNER_INVITE_PENDING_GROUP_KEY)
    except Exception as exc:
        print(f"assistant owner invite retry: {type(exc).__name__}: {exc}")


JK_PROG_USERNAMES = {JK_DEV_USER.lower()}

# اوامر الاذى بس. «رفع» (رفع ادمن / رفع كيكه...) والبنك والالعاب مش محمية: مبرمج السورس يلعب مع الناس عادي.
JK_PROT_WORDS = {"كتم", "حظر", "طرد", "تقيد", "تقييد", "تحذير", "تنزيل", "اطرد", "اكتم", "احظر", "قيد"}
JK_PROT_HARM_ACTIONS = {"انزل", "انزال", "اطرد", "احظر", "اكتم", "قيد", "حظر", "طرد", "كتم"}
JK_PROT_FUN_RANKS = {"كيكه", "كيكة", "عسل", "زق", "حمار", "بقره", "بقرة", "كلب", "قرد", "تيس", "ثور", "هكر",
                     "دجاجه", "دجاجة", "ملكه", "ملكة", "صياد", "خاروف", "خروف", "لقلبي", "من"}


def jk_prog_command_is_harmful(normalized):
    """True لو الرسالة امر اذى (كتم/حظر/طرد/تقييد/تحذير/تنزيل ادمن) مش لعبة ولا بنك ولا رفع."""
    words = normalized.split()
    if not words:
        return False
    first = words[0].lstrip("/!.#")
    if first.startswith("ال"):
        first = first[2:]
    if normalized.startswith(JK_PROT_IGNORE):
        return False
    if first == "تنزيل" and len(words) > 1 and words[1] in JK_PROT_FUN_RANKS:
        return False                              # تنزيل كيكه/عسل... لعبة مش اذى
    return bool(first in JK_PROT_WORDS or set(words) & JK_PROT_HARM_ACTIONS)

JK_PROT_IGNORE = ("رفع القيود", "رفع الكتم", "رفع الحظر", "الغاء")

def jk_targets_programmer(m):
    t = m.text or ""
    rm = m.reply_to_message
    if rm and rm.from_user and rm.from_user.id == JK_PROG_ID:
        return True
    if str(JK_PROG_ID) in t:
        return True
    low = t.lower()
    for u in JK_PROG_USERNAMES:
        if "@" + u in low:
            return True
    for e in (m.entities or []):
        try:
            if e.type == _enums.MessageEntityType.TEXT_MENTION and e.user and e.user.id == JK_PROG_ID:
                return True
        except Exception:
            pass
    normalized = t.lower().replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    if _re.search(r"(?:مبرمج|مطور)\s+السورس", normalized):
        return True
    return False

@app.on_message(filters.text & filters.group, group=-100000)
def jk_prog_universal_guard(c, m):
    """يحمي مبرمج السورس قبل تشغيل أوامر الإدارة والردود الأخرى."""
    if not m.from_user or m.from_user.is_bot or m.from_user.id == JK_PROG_ID:
        return
    text = (m.text or "").strip()
    if not text or not jk_targets_programmer(m):
        return
    normalized = text.lower().replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    name = (get_bot_name() or "").strip()
    if name and normalized.startswith(name.lower() + " "):
        normalized = normalized[len(name) + 1:].strip()
    is_command = jk_prog_command_is_harmful(normalized)
    is_abuse = bool(_re.search(r"(?:^|\s)(?:تف(?:و)?|سب|شتم|اشتم|لعن)(?:\s|$)", normalized))
    try:
        is_abuse = is_abuse or bool(jk_has_swear(text, m.chat.id))
    except Exception:
        pass
    if not (is_command or is_abuse):
        return
    try:
        m.reply("لا يمكن تنفيذ أي أمر أو إساءة على مبرمج السورس.", quote=True)
    except Exception as e:
        print(f"jk_prog_universal_guard: {e}")
    m.stop_propagation()

@app.on_message(filters.text & filters.group, group=-901)
def jk_prog_guard(c, m):
    if not m.from_user or m.from_user.id == JK_PROG_ID:
        return
    t = (m.text or "").strip()
    nm = get_bot_name()
    if nm and t.startswith(nm + " "):
        t = t[len(nm) + 1:].strip()
    first = t.split(" ")[0] if t else ""
    if first not in JK_PROT_WORDS or t.startswith(JK_PROT_IGNORE) or not jk_prog_command_is_harmful(t):
        return
    if not jk_targets_programmer(m):
        return
    mention = jk_mention(m.from_user)
    cmd = t[:40]

    def worker():
        try:
            m.reply(jk_prog_reply(mention, cmd), quote=True)
        except Exception as e:
            print(f"jk_prog_guard: {e}")

    _th.Thread(target=worker, daemon=True).start()
    m.stop_propagation()

JK_REPLIES = {
    "salam": ["وعليكم السلام ورحمة الله وبركاته", "وعليكم السلام، اهلا بيك", "وعليكم السلام ورحمة الله"],
    "morning": ["صباح النور", "صباح الخير، يوم سعيد ان شاء الله", "صباح الفل"],
    "evening": ["مساء النور", "مساء الخير", "مساء الفل"],
    "night": ["تصبح على خير", "تصبح على خير، احلام سعيدة", "نوم العافية"],
    "hello": ["اهلا بيك", "اهلا وسهلا", "هلا، نورت", "اهلا، ازيك؟"],
    "how": ["الحمد لله تمام، وانت عامل ايه؟", "الحمد لله بخير، وانت؟", "كله تمام الحمد لله، وانت اخبارك ايه؟"],
    "bot": ["ايوه، تحت امرك", "ايوه موجود، محتاج حاجة؟", "اتفضل، سامعك"],
    "sad": ["معلش، ان شاء الله الامور تتحسن. حابب تحكي؟", "ربنا يصبرك ويفرجها عليك", "متزعلش، كل حاجة بتعدي بإذن الله",
            "خد نفس وارتاح شوية، وانا موجود لو حبيت تحكي"],
    "happy": ["حلو، فرحتلك! إيه أحلى حاجة حصلت؟", "مبسوط إنك فرحان، احكيلي أكتر."],
    "love": ["ربنا يخليك، وانت كمان غالي", "تسلم يا رب", "الله يكرمك"],
    "thanks": ["العفو", "ولا يهمك", "الله يسلمك، في اي وقت"],
    "apology": [
        "حصل خير ولا يهمك ♥",
        "ولا يهمك يا صاحبي، حصل خير ❤️",
        "عادي يا حبيبي، مفيش زعل بينا 😊",
        "ولا يهمك، اعتذارك مقبول يا جميل 🤍",
        "حصل خير يا غالي، كلنا بنغلط ♥",
        "متشغلش بالك، الموضوع بسيط 😊",
    ],
    "hungry": ["بالهنا والشفا، كل حاجة تحبها", "روح كل وارتاح", "ربنا يسهلها عليك، اطلب اكل حلو"],
    "sleepy": ["روح ارتاح وخد قسط من النوم", "نوم العافية، الصحة اهم", "نام شوية وهتبقى احسن"],
    "congrats": ["الف مبروك", "مبروك، ربنا يتمم على خير", "مبروك عليك، عقبال كل الفرحات"],
    "birthday": ["كل سنة وانت طيب", "عيد ميلاد سعيد، عقبال مليون سنة", "كل عام وانت بخير"],
    "laugh": ["ربنا يضحكك دايما", "ضحكتك حلوة"],
    "fight": ["ان شاء الله الموضوع يتحل، حصل ايه بالظبط؟", "اهدا شوية وبعدين نتكلم، حصل ايه؟",
              "الخناقات مش بتفيد، حاول تهدى وتتفاهم"],
    "yaam": ["ايوه، سامعك", "اتفضل", "قول، محتاج حاجة؟"],
    "angry": ["اهدا شوية وخد نفس عميق", "الغضب مش هيفيد، حاول تهدى", "اهدا وقولي ايه اللي حصل"],
    "surprise": ["بجد؟ احكيلي اكتر", "اوه، مكنتش اعرف", "ايه الحكاية؟"],
    "generic": ["ايوه، سامعك", "اتفضل", "قول، محتاج ايه؟", "تحت امرك"],
}

JK_SPONT_KEYS = {"salam", "morning", "evening", "night", "hello"}

JK_PATTERNS = [
    ("salam", _re.compile(r"^(السلام عليكم|سلام عليكم|سلام)")),
    ("morning", _re.compile(r"صباح (الخير|الفل|النور|الورد|القشطه|القشطة)")),
    ("evening", _re.compile(r"مساء (الخير|الفل|النور|الورد)")),
    ("night", _re.compile(r"(تصبح|تصبحوا|تصبحون) على خير|هروح انام|هنام دلوقتي")),
    ("hello", _re.compile(r"^(هاي|هلا|اهلا|هلو|ازيكم|ازيك|الو|يا جماعه|يا جماعة)(\s|$)")),
    ("how", _re.compile(r"(عامل ايه|عاملين ايه|اخبارك|كيفك|كيف حالك|شلونك|ايه الاخبار)")),
    ("apology", _re.compile(r"(اسف|آسف|اسفه|آسفه|معلش|حقك علي|سامحني|سامحيني|اعتذر|انا غلطان|انا غلطانه)")),
    ("bot", _re.compile(r"^(بوت|يا بوت)$")),
    ("sad", _re.compile(r"(زعلان|زعلانه|مخنوق|مخنوقه|حزين|حزينه|متضايق|متضايقه|زهقان|زهقانه|طفشان|مكتئب|سابتني|سابني|قالتلي خلينا)")),
    ("happy", _re.compile(r"(مبسوط|مبسوطة|فرحان|فرحانة|سعيد|سعيدة|متحمس|متحمسة|انبسطت|فرحت|فرحتي)")),
    ("love", _re.compile(r"(بحبك|بحبكم|وحشتوني|وحشتني)")),
    ("thanks", _re.compile(r"^(شكرا|شكراً|تسلم|متشكر|ميرسي|مرسي)")),
    ("hungry", _re.compile(r"(جعان|جعانه|عايز اكل|عايزه اكل)")),
    ("sleepy", _re.compile(r"(نعسان|نعسانه|عايز انام|هموت من النوم)")),
    ("congrats", _re.compile(r"(مبروك|الف مبروك)")),
    ("birthday", _re.compile(r"(عيد ميلاد|كل سنه وانت طيب|كل سنة وانت طيب)")),
    ("laugh", _re.compile(r"^(ه{3,}|😂+|🤣+)$")),
    ("fight", _re.compile(r"(خناقتني|خانقتني|خناقه|خناقة|اتخانقت|متخانق|اتخانقنا|زعقلي|زعق فيا|ضربني|ضايقني)")),
    ("yaam", _re.compile(r"^(يعم|يا عم|ياعم|يعمم+)(\s|$)|(\s)(يعم|يا عم)$")),
    ("angry", _re.compile(r"(معصب|متعصب|عصبي|اتنرفزت|مقهور|قرفان|قرفانه)")),
    ("surprise", _re.compile(r"(يا نهار|يالهوي|يا لهوي|معقول|ايه ده|اي ده|مش مصدق|بجد؟)")),
]

JK_CMD_STARTERS = {
    "رفع", "تنزيل", "كتم", "حظر", "طرد", "تقييد", "قفل", "فتح", "تفعيل", "تعطيل", "مسح", "وضع", "اضف", "ايدي", "رتبتي",
    "فلوسي", "زواج", "طلاق", "شغل", "تشغيل", "فيد", "فيديو", "بحث", "تحميل", "نزل", "يوت", "ايقاف", "تخطي", "استكمال",
    "بنج", "سورس", "السورس", "الاوامر", "اذاعة", "الردود", "اضف", "حذف", "مسح", "تغيير", "ضع", "كشف", "رابط",
}
JK_CMD_STARTERS.update({
    "معلوماتي", "الاعدادات", "المجموعه", "المجموعة", "المطورين", "المطور", "الرتبة", "رتبتي", "العب", "حظ",
    "شراء", "بيع", "استثمار", "راتب", "بخشيش", "كنز", "زرف", "عجلة", "عجله", "زوج", "زواجي", "زوجتي", "زوجي",
    "ممتلكاتي", "اسهمي", "ديوني", "سداد", "سيارات", "حسابي", "قرض", "توب", "اعلام", "علم", "اكمل",
    "جمل", "كلمات", "انمي", "روليت", "حجره", "حجرة", "نرد", "تركيب", "تفكيك", "صوره", "افتار", "بايو",
    "منشن", "تاك", "سجل", "مساعده", "مساعدة", "ارسل", "قائمه", "قائمة", "احسب", "خواتم", "انقليزي", "معاني",
})

def jk_ai_on():
    """يقرأ مفتاح الذكاء الاصطناعي الفعلي مع إبقائه مفعلاً افتراضياً للنسخ القديمة."""
    try:
        value = r.get(f"{hmshelp}:ai_enabled")
        if value is None:
            return True
        if isinstance(value, bytes):
            value = value.decode("utf-8", "ignore")
        return str(value).strip().lower() not in {"0", "false", "off", "no", "disabled", ""}
    except Exception:
        return True

def jk_natural_persona():
    name = get_bot_name() or "البوت"
    return (
        f"أنت {name}، عضو ودود في مجموعة تيليجرام. تحدث بالعامية المصرية الطبيعية وبأسلوب محادثة عادي. "
        "افهم معنى آخر رسالة وسياقها ومشاعر صاحبها قبل الرد. شارك الشخص فرحته ببساطة، وتعاطف مع الحزين أو المتضايق "
        "من غير مبالغة أو مزاح، وإذا كان غاضباً اسأله بهدوء ما الذي حدث. أجب عن السؤال مباشرة، ويمكنك طرح سؤال متابعة واحد. "
        "اجعل الرد قصيراً ومفيداً، ولا تخترع معلومات. استخدم حروفاً عربية عادية بلا تشكيل أو تطويل أو زخرفة، "
        "ولا تستخدم Markdown أو HTML أو عناوين أو رموزاً تزيينية. لا تستخدم إيموجي إلا عند الضرورة وبحد أقصى واحد. "
        "لا تسب ولا تسخر ولا تُهِن أحداً. إذا سُئلت هل أنت بوت فأجب بصدق أنك بوت."
    )

def jk_clean_chat_reply(text):
    import unicodedata as _jk_ud
    text = _jk_ud.normalize("NFKC", str(text or ""))
    text = text.replace("ـ", "")
    text = _re.sub(r"[\u064B-\u065F\u0670]", "", text)
    text = text.replace("**", "").replace("__", "").replace("```", "").replace("`", "")
    text = _re.sub(r"(?m)^\s{0,3}#{1,6}\s*", "", text)
    text = _re.sub(r"[ \t]+\n", "\n", text)
    return text.strip().strip('"')[:350]

JK_CHAT_CLAIMS = {}
JK_CHAT_CLAIMS_LOCK = _th.Lock()

def jk_claim_chat_reply(cid, mid):
    now = _tm.time()
    key = (int(cid), int(mid))
    with JK_CHAT_CLAIMS_LOCK:
        if now - JK_CHAT_CLAIMS.get(key, 0) < 30:
            return False
        JK_CHAT_CLAIMS[key] = now
        if len(JK_CHAT_CLAIMS) > 4000:
            for old_key, ts in list(JK_CHAT_CLAIMS.items()):
                if now - ts > 60:
                    JK_CHAT_CLAIMS.pop(old_key, None)
    return True

JK_MEM = {}

JK_LAST_SPONT = {}

JK_MY_MSGS = {}

def jk_note_my_msg(cid, mid):
    JK_MY_MSGS[(cid, mid)] = _tm.time()
    if len(JK_MY_MSGS) > 600:
        for k in sorted(JK_MY_MSGS, key=JK_MY_MSGS.get)[:200]:
            JK_MY_MSGS.pop(k, None)

def jk_chat_worker(c, m, key, use_ai):
    cid = m.chat.id
    out = None
    try:
        if use_ai and jk_ai_on():
            try:
                c.send_chat_action(cid, _enums.ChatAction.TYPING)
            except Exception:
                pass
            ctx = "\n".join(f"{n}: {t}" for n, t in list(JK_MEM.get(cid, []))[-6:])
            out = jk_ai([{"role": "user", "content": f"آخر رسائل المجموعة:\n{ctx}\n\n"
                                                        f"التصنيف العاطفي المحتمل للرسالة الأخيرة: {key}. "
                                                        "افهم الرسالة الأخيرة ورد عليها فقط."}],
                        system=jk_natural_persona(), max_tokens=120, temperature=0.55)
            if out:
                out = jk_clean_chat_reply(out)
        if not out and key:
            out = jk_pick(JK_REPLIES.get(key) or JK_REPLIES["generic"], f"chat{cid}{key}")
        if (r.get(f"{cid}:srcRepliesOff:{hmshelp}") or
                not r.get(f"{cid}:enable:{hmshelp}")):
            return
        if out:
            sent = m.reply(out, quote=True)
            jk_note_my_msg(cid, sent.id)
    except Exception as e:
        print(f"jk_chat_worker: {e}")

@app.on_message(filters.text & filters.group, group=2500)
def jk_chat_handler(c, m):
    if not m.from_user or m.from_user.is_bot:
        return
    cid = m.chat.id
    if r.get(f"{cid}:srcRepliesOff:{hmshelp}") or not r.get(f"{cid}:enable:{hmshelp}"):
        return
    t = (m.text or "").strip()
    if not t or t[0] in "/.!#":
        return
    if jk_is_name_call(t, get_bot_name()):
        return  # نداء الاسم لوحده (بوت / لوله / اسم البوت) بيتعامل معاه رد الاسم بالرابط بس
    nm = (get_bot_name() or "").strip()
    name_called = False
    if nm and (t == nm or t.startswith(nm + " ")):
        rest = t[len(nm):].strip()
        if rest and rest.split(" ")[0] in JK_CMD_STARTERS:
            return  # امر باسم البوت
        name_called = True
    first = t.split(" ")[0]
    if first in JK_CMD_STARTERS:
        return
    mem = JK_MEM.setdefault(cid, _dq(maxlen=10))
    mem.append((m.from_user.first_name or "عضو", t[:200]))

    try:
        if jk_has_swear(t):
            return       # شتيمة: ردّ الآية بتاع نظام الحماية كفاية، مفيش رد دردشة تاني («تحت امرك»)
    except Exception:
        pass
    addressed = False
    rm = m.reply_to_message
    # Allow natural follow-up conversation in reply to any message from this bot,
    # including moderation/Quran replies that were sent outside jk_chat_worker.
    if rm and rm.from_user and rm.from_user.id == jk_bot_id():
        addressed = True
    if botUsername and f"@{botUsername}".lower() in t.lower():
        addressed = True
    # The name inside a sentence is a call to the bot only when the message is not a reply to ANOTHER member
    # (people talking to each other about the bot must not be answered).
    to_other_member = bool(rm and rm.from_user and rm.from_user.id != jk_bot_id())
    if name_called or (nm and len(nm) >= 3 and nm in t and not to_other_member):
        addressed = True

    key = None
    for k, rx in JK_PATTERNS:
        if rx.search(t):
            key = k
            break
    now = _tm.time()
    if addressed:
        if not jk_claim_chat_reply(cid, m.id):
            m.stop_propagation()
            return
        _th.Thread(target=jk_chat_worker, args=(c, m, key or "generic", True), daemon=True).start()
        m.stop_propagation()
        return
    # Unprompted greetings (سلام / صباح الخير ...) are OFF unless the group explicitly turned them on:
    # the bot answers commands and direct calls only, so members are not annoyed by it butting in.
    if key and key in JK_SPONT_KEYS and r.get(f"{cid}:spontOn:{hmshelp}"):
        if now - JK_LAST_SPONT.get(cid, 0) < 6 or _rnd.random() > 0.9:
            return
        JK_LAST_SPONT[cid] = now
        if not jk_claim_chat_reply(cid, m.id):
            m.stop_propagation()
            return
        _th.Thread(target=jk_chat_worker, args=(c, m, key, True), daemon=True).start()
        m.stop_propagation()

JK_AI_TOGGLE_WORDS = (
    "تفعيل الذكاء الاصطناعي", "تعطيل الذكاء الاصطناعي",
    "تفعيل ردود السورس", "تعطيل ردود السورس",       # الاسم القديم لنفس الامر (لسه شغال)
)

@app.on_message(filters.text & filters.group, group=-902)
def jk_src_replies_toggle(c, m):
    if not m.from_user:
        return
    t = (m.text or "").strip()
    if t not in JK_AI_TOGGLE_WORDS + ("تفعيل الموسيقى", "تعطيل الموسيقى"):
        return
    k = jk_k()
    if not admin_pls(m.from_user.id, m.chat.id):
        m.reply(f"{k} هذا الامر يخص ( الادمن وفوق ) بس")
        m.stop_propagation()
        return
    if t in JK_AI_TOGGLE_WORDS:
        key, on, label = "srcRepliesOff", t.startswith("تفعيل"), "الذكاء الاصطناعي"
        if on:
            r.delete(f"{m.chat.id}:{key}:{hmshelp}")
        else:
            r.set(f"{m.chat.id}:{key}:{hmshelp}", 1)
    else:
        key, on, label = "musicOff", t.startswith("تفعيل"), "الموسيقى"
        if on:
            r.delete(f"{m.chat.id}:{key}:{hmshelp}")
        else:
            r.set(f"{m.chat.id}:{key}:{hmshelp}", 1)
    extra = ""
    if label == "الذكاء الاصطناعي" and on and not jk_ai_on():
        extra = "\n◂ (الذكاء الاصطناعي متوقف من المطور، البوت هيرد بردود جاهزة)"
    m.reply(f"{k} تم {'فعلت' if on else 'عطلت'} {label}{extra}", quote=True)
    m.stop_propagation()

JK_WELCOME_DEFAULT = (
    "لا تُسِئ اللفظ وإن ضَاق عليك الرَّد\n\n"
    "ɴᴀᴍᴇ ⌯ {الاسم}\n"
    "ᴜѕᴇʀɴᴀᴍᴇ ⌯ {يوزر}\n"
    "𝖣𝖺𝗍𝖾 ⌯ {التاريخ}"
)

def _jk_wp(var, desc):
    return f"<b>•</b> <code>{var}</code> <b>= {desc}</b>"
