# -*- coding: utf-8 -*-
"""مطور البوت المدفوع (صاحب البوت لما الباقة مدفوعة) = نفس معاملة مبرمج السورس لما يدخل:

  * جروب: كارت ترحيب (صورته + «انضم مطور البوت الي هنا الان» + زر باسمه) + رفع ادمن تلقائي.
  * قناة: رفع ادمن تلقائي (من غير رسالة، زي مبرمج السورس).
  * لما البوت نفسه يتعمله ادمن في شات المطور فيه، المطور يترفع (لو كان دخل قبل البوت).
  * البوت المجاني: الملف ده مابيعملش حاجة.

ملفات 18/15/hooks مختومة فمش بنعدل فيها: بنعرّف هنا handlers جديدة، ونلف jk_welcome_member
(بتتنده بالاسم وقت التشغيل) عشان المطور المدفوع ماياخدش ترحيب العضو العادي فوق كارت المطور (يعني مفيش ترحيب مزدوج).
jk45_trusted_target بيتعاد تعريفها عشان jk_p_apply يسمح برفعه بدون خطوة التأكيد (زي مبرمج السورس).
الرفع بيحصل بصلاحيات البوت الفعلية (البوت مايقدرش يدّي اكتر من اللي معاه).
"""

JK63_TITLE = "مطور البوت"
JK63_CAPTION = "- انضم مطور البوت الي هنا الان\n\nيرجي من الاعضاء احترام وجوده ❤️⚡"
JK63_CH_FLAGS = ("can_change_info", "can_post_messages", "can_edit_messages", "can_delete_messages",
                 "can_invite_users", "can_restrict_members", "can_manage_video_chats")

JK63_CARD = {}
JK63_RUNNING = set()
_JK63_LOCK = _th.Lock()


def jk63_dev_id():
    """ايدي المطور لو البوت مدفوع، والا None (مبرمج السورس ومطورين المصنع ليهم معاملتهم الخاصة)."""
    try:
        if str(RUNTIME_CONFIG.get("plan") or "").lower() != "paid":
            return None
        uid = int(jk_owner_id())
    except Exception:
        return None
    if uid == int(JK_PROG_ID):
        return None
    try:
        if uid in {int(x) for x in (globals().get("FACTORY_DEVELOPER_IDS") or ())}:
            return None
    except Exception:
        pass
    return uid


def jk63_is_dev(uid):
    dev = jk63_dev_id()
    try:
        return dev is not None and int(uid) == dev
    except Exception:
        return False


# ---- مايتبعتلوش ترحيب العضو العادي (كارت المطور بدله) ---------------------------------------------------
_jk63_orig_welcome_member = jk_welcome_member


def jk_welcome_member(c, chat, me, reply_to=None):
    if jk63_is_dev(getattr(me, "id", None)):
        return False
    return _jk63_orig_welcome_member(c, chat, me, reply_to)


# ---- مايحتاجش خطوة التأكيد عشان يترفع ------------------------------------------------------------------
# 45_promote_confirm مش في المانيفست دلوقتي (مش بيتحمل)، فالتعريف هنا بيشتغل بس لو الملف ده اتفعّل بعدين.
if "jk45_trusted_target" in globals():
    _jk63_orig_trusted = jk45_trusted_target

    def jk45_trusted_target(tid):
        return jk63_is_dev(tid) or _jk63_orig_trusted(tid)


# ---- الرفع في الجروب -----------------------------------------------------------------------------------
def jk63_group_ensure(c, cid, uid, tries=3):
    """يرفع المطور ادمن في جروب بكل صلاحيات البوت. بيرجع True لو بقى ادمن/مالك."""
    for i in range(tries):
        try:
            st = c.get_chat_member(cid, uid).status
        except Exception as e:
            print(f"jk63 get_member {cid}: {type(e).__name__}: {e}", flush=True)
            return False
        if st == ChatMemberStatus.OWNER:
            return True
        if st == ChatMemberStatus.ADMINISTRATOR:
            jk_sync_admin(cid, uid, st)
            return True
        if st in (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED):
            return False
        bot = jk_p_bot_privs(c, cid)
        if not bot or not bot.get("can_promote_members"):
            return False
        try:
            jk_p_apply(c, cid, uid, {f: True for f in JK_P_ORDER}, bot)
        except Exception as e:
            print(f"jk63 promote {cid}: {type(e).__name__}: {e}", flush=True)
            try:    # محاولة اخيرة بأقل صلاحيات
                c.promote_chat_member(cid, uid, privileges=ChatPrivileges(can_manage_chat=True))
                jk_sync_admin(cid, uid, ChatMemberStatus.ADMINISTRATOR)
            except Exception as e2:
                print(f"jk63 minimal {cid}: {type(e2).__name__}: {e2}", flush=True)
                if i < tries - 1:
                    _tm.sleep(2)
                continue
        try:
            c.set_administrator_title(cid, uid, JK63_TITLE)
        except Exception:
            pass
        return True
    return False


# ---- الرفع في القناة (من غير رسالة، ومن غير ما نفوّضه صلاحية اضافة مشرفين زي مبرمج السورس) --------------
def jk63_channel_ensure(c, cid, uid):
    try:
        st = c.get_chat_member(cid, uid).status
    except Exception as e:
        print(f"jk63 channel target {cid}: {type(e).__name__}: {e}", flush=True)
        return False
    if st in (ChatMemberStatus.OWNER, ChatMemberStatus.ADMINISTRATOR):
        return True
    if st in (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED):
        return False
    try:
        bm = c.get_chat_member(cid, c.me.id)
    except Exception as e:
        print(f"jk63 channel bot {cid}: {type(e).__name__}: {e}", flush=True)
        return False
    if bm.status == ChatMemberStatus.OWNER:
        granted = {f: True for f in JK63_CH_FLAGS}
    elif bm.status == ChatMemberStatus.ADMINISTRATOR:
        pv = getattr(bm, "privileges", None)
        if not pv or not getattr(pv, "can_promote_members", False):
            return False
        granted = {f: bool(getattr(pv, f, False)) for f in JK63_CH_FLAGS}
    else:
        return False
    try:
        c.promote_chat_member(cid, uid, privileges=ChatPrivileges(
            can_manage_chat=True, is_anonymous=False, can_promote_members=False, **granted))
        jk_sync_admin(cid, uid, ChatMemberStatus.ADMINISTRATOR)
        return True
    except Exception as e:
        print(f"jk63 channel promote {cid}: {type(e).__name__}: {e}", flush=True)
        return False


def jk63_ensure(c, chat, uid):
    """مدخل واحد للجروب والقناة؛ محاولة واحدة لكل شات في نفس الوقت."""
    cid = chat.id
    if cid in JK63_RUNNING:
        return
    JK63_RUNNING.add(cid)
    try:
        if getattr(getattr(chat, "type", None), "name", "") == "CHANNEL":
            jk63_channel_ensure(c, cid, uid)
        else:
            jk63_group_ensure(c, cid, uid)
    except Exception as e:
        print(f"jk63 ensure: {type(e).__name__}: {e}", flush=True)
    finally:
        JK63_RUNNING.discard(cid)


# ---- كارت الترحيب (جروبات بس) --------------------------------------------------------------------------
def jk63_welcome(c, cid, user):
    now = _tm.time()
    with _JK63_LOCK:
        if now - JK63_CARD.get(cid, 0) < 15:       # رسالة الخدمة وتحديث العضوية لنفس الانضمام = كارت واحد
            return False
        JK63_CARD[cid] = now
        if len(JK63_CARD) > 500:
            for k, ts in list(JK63_CARD.items()):
                if now - ts > 3600:
                    JK63_CARD.pop(k, None)
    uid = int(user.id)
    name = " ".join(x for x in (getattr(user, "first_name", None), getattr(user, "last_name", None)) if x).strip() or str(uid)
    username = getattr(user, "username", None)
    url = f"https://t.me/{username}" if username else f"tg://user?id={uid}"
    kb = InlineKeyboardMarkup([[InlineKeyboardButton(name[:40], url=url)]])
    try:
        r.set(f"{cid}:enable:{hmshelp}", 1)
    except Exception:
        pass
    path = None
    try:
        path = jk_user_photo(c, uid)
    except Exception:
        path = None
    if path:
        try:
            c.send_photo(cid, path, caption=JK63_CAPTION, reply_markup=kb)
            return True
        except Exception as e:
            print(f"jk63 welcome photo: {type(e).__name__}: {e}", flush=True)
    try:
        c.send_message(cid, JK63_CAPTION, reply_markup=kb)
        return True
    except Exception as e:
        print(f"jk63 welcome text: {type(e).__name__}: {e}", flush=True)
        return False


def jk63_on_join(c, chat, user):
    if chat.type.name != "CHANNEL":
        jk63_welcome(c, chat.id, user)
    jk63_ensure(c, chat, int(user.id))


@app.on_message(filters.new_chat_members & filters.group, group=-3337)
def jk63_joined_message(c, m):
    try:
        for u in (m.new_chat_members or []):
            if jk63_is_dev(u.id):
                _th.Thread(target=jk63_on_join, args=(c, m.chat, u), daemon=True).start()
                break
    except Exception as e:
        print(f"jk63 joined message: {type(e).__name__}: {e}", flush=True)


@app.on_chat_member_updated(group=-3338)
def jk63_member_event(c, upd):
    """انضمام (جروب/قناة) كتحديث عضوية، او البوت اتعمله ادمن -> نرفع المطور لو هو موجود."""
    try:
        new, old = upd.new_chat_member, upd.old_chat_member
        user = getattr(new, "user", None)
        if not user:
            return
        joined = (ChatMemberStatus.MEMBER, ChatMemberStatus.RESTRICTED)
        if jk63_is_dev(user.id):
            old_status = getattr(old, "status", None)
            if new.status in joined and (old_status is None or old_status in (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED)):
                if new.status == ChatMemberStatus.RESTRICTED and not getattr(new, "is_member", True):
                    return
                _th.Thread(target=jk63_on_join, args=(c, upd.chat, user), daemon=True).start()
        elif user.id == c.me.id and new.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER):
            dev = jk63_dev_id()
            if dev is not None:
                _th.Thread(target=jk63_ensure, args=(c, upd.chat, dev), daemon=True).start()
    except Exception as e:
        print(f"jk63 member event: {type(e).__name__}: {e}", flush=True)
