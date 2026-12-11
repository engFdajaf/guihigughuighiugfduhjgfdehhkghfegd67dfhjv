# -*- coding: utf-8 -*-
"""حماية القنوات: حذف المنشور المخالف فقط + قفل الشات + قفل الصور (القنوات بس، الجروبات ما بتتأثرش).

- القفل بيشتغل على منشورات القناة (توجيه / سب / اباحي / روابط / صور) والبوت بيحذف المنشور بس من غير اي عقوبة.
- «قفل الشات»: اي منشور من اي ادمن بيتحذف على طول. «فتح الشات» بيرجّع الوضع.
- الاوامر بنفس شكل المجموعات (منع X / فتح X): رسالة «تم تفعيل ...» وزرار الحذف، والزرار للادمن او المالك بس. وبيتعرف مين نشر من توقيع المنشور (فعّل «توقيع الرسائل» Sign messages في القناة عشان منشوراته ما تتحذفش).
- الاعدادات بتتخزن في قاعدة البيانات: لو البوت وقع او اتفصل، اول ما يرجع القفل بيشتغل تاني.
- لو البوت مش قادر يحذف (ناقص صلاحية حذف الرسائل) بيبلّغ مالك القناة في الخاص (مرة كل 6 ساعات).
"""

JK_CHP_CHAT_WORDS = {"الشات", "الدردشه", "الدردشة", "المحادثه", "المحادثة", "القناه", "القناة"}
JK_CHP_PHOTO_WORDS = {"الصور", "الصوره", "الصورة"}
JK_CHP_OWNER_CACHE = {}          # cid -> (وقت, ايدي المالك, اسمه)
JK_CHP_WARNED = {}               # cid -> وقت اخر تبليغ بنقص الصلاحية
JK_CHP_TTL_OWNER = 600
JK_CHP_TTL_WARN = 6 * 3600


def jk_chp_key(cid, name):
    return f"{cid}:chp:{name}:{hmshelp}"


def jk_chp_is_on(cid, name):
    v = r.get(jk_chp_key(cid, name))
    if isinstance(v, bytes):
        v = v.decode()
    return bool(v)


def jk_chp_norm_name(s):
    return " ".join(str(s or "").replace("‏", "").replace("‎", "").split()).casefold()


def jk_chp_owner(c, cid):
    """(ايدي, اسم) مالك القناة، مع كاش 10 دقايق. (None, '') لو مش معروف."""
    now = _tm.time()
    hit = JK_CHP_OWNER_CACHE.get(cid)
    if hit and now - hit[0] < JK_CHP_TTL_OWNER:
        return hit[1], hit[2]
    try:
        for gm in c.get_chat_members(cid, filter=ChatMembersFilter.ADMINISTRATORS):
            if gm.status == ChatMemberStatus.OWNER and gm.user:
                name = jk_chp_norm_name(f"{gm.user.first_name or ''} {gm.user.last_name or ''}")
                JK_CHP_OWNER_CACHE[cid] = (now, gm.user.id, name)
                return gm.user.id, name
    except Exception as e:
        print(f"jk_chp_owner: {type(e).__name__}: {e}")
    return None, ""


JK_CHP_CTL_CACHE = {}            # cid -> (وقت, ايدي المتحكم, اسمه)
JK_CHP_TTL_CTL = 60


def jk_chp_ctl_key(cid):
    return f"{cid}:chpCtl:{hmshelp}"


def jk_chp_controller(c, cid):
    """(ايدي, اسم) اللي بيتحكم في حماية القناة: الادمن اللي ضاف البوت للقناة (طول ما هو لسه ادمن)،
    ولو مش معروف او اتنزل من الادمن بيرجع لمالك القناة. كاش دقيقة."""
    now = _tm.time()
    hit = JK_CHP_CTL_CACHE.get(cid)
    if hit and now - hit[0] < JK_CHP_TTL_CTL:
        return hit[1], hit[2]
    res = None
    try:
        raw = r.get(jk_chp_ctl_key(cid))
        if isinstance(raw, bytes):
            raw = raw.decode()
        if raw:
            uid_s, _, name = str(raw).partition("|")
            uid = int(uid_s)
            try:
                gm = c.get_chat_member(cid, uid)
                if gm.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER):
                    res = (uid, name)
            except Exception as e:
                if type(e).__name__ not in ("UserNotParticipant", "PeerIdInvalid", "UserIdInvalid"):
                    res = (uid, name)        # تليجرام مردش: نفضل على المسجل بدل ما نديها لمالك القناة بالغلط
    except Exception as e:
        print(f"jk_chp_controller: {type(e).__name__}: {e}")
    if res is None:
        res = jk_chp_owner(c, cid)
    JK_CHP_CTL_CACHE[cid] = (now, res[0], res[1])
    return res


def jk_chp_is_owner_post(c, m):
    """المنشور ده من مالك القناة؟ (من توقيع المنشور فقط؛ من غير توقيع مفيش طريقة نعرف)"""
    sig = jk_chp_norm_name(getattr(m, "author_signature", None))
    if not sig:
        return False
    _oid, name = jk_chp_owner(c, m.chat.id)
    if name and sig == name:
        return True
    _cid, cname = jk_chp_controller(c, m.chat.id)           # منشورات الادمن اللي ضاف البوت برضو مابتتحذفش
    return bool(cname) and sig == cname


def jk_chp_warn_owner(c, cid, why):
    now = _tm.time()
    if now - JK_CHP_WARNED.get(cid, 0) < JK_CHP_TTL_WARN:
        return
    JK_CHP_WARNED[cid] = now
    targets = []
    for getter in (jk_chp_controller, jk_chp_owner):
        try:
            oid = getter(c, cid)[0]
        except Exception:
            oid = None
        if oid and oid not in targets:
            targets.append(oid)
    if not targets:
        return
    try:
        title = c.get_chat(cid).title
    except Exception:
        title = str(cid)
    for oid in targets:
        try:
            c.send_message(oid, f"تنبيه: حماية قناة ( {title} ) مش شغالة تمام.\n{why}\n"
                                "اعطي البوت صلاحية ( حذف الرسائل ) في القناة عشان يحذف المخالفات.")
            return
        except Exception:
            continue


def jk_chp_delete(c, m):
    """حذف المنشور فورا. بيرجّع True لو اتحذف."""
    try:
        c.delete_messages(m.chat.id, m.id)
        return True
    except Exception as e:
        print(f"jk_chp_delete: {type(e).__name__}: {e}")
        jk_chp_warn_owner(c, m.chat.id, "البوت مش قادر يحذف المنشورات.")
        return False


def jk_chp_nsfw(c, m):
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
            jk_chp_delete(c, m)
    except Exception as e:
        print(f"jk_chp_nsfw: {type(e).__name__}: {e}")


def jk_chp_violates(c, m):
    """True لو المنشور لازم يتحذف دلوقتي (الفحص السريع؛ الاباحي بيتفحص في ثريد لوحده)"""
    cid = m.chat.id
    if jk_chp_is_on(cid, "chat"):
        return True
    if jk_chp_is_on(cid, "photo") and m.photo:
        return True
    for kind in ("sb", "url", "fwd"):
        if jk_lock_cfg(cid, kind) and jk_lock_violation(m, kind):
            return True
    return False


def jk_chp_parse(t):
    """(verb, target, title) او None. target: chat | photo | kind من JK_LOCKS"""
    t = " ".join((t or "").split())
    nm = get_bot_name()
    if nm and t.startswith(nm + " "):
        t = t[len(nm) + 1:].strip()
    if t.startswith("منع "):
        t = "قفل " + t[4:]
    verb, _, what = t.partition(" ")
    what = what.strip()
    if verb not in ("قفل", "فتح") or not what:
        return None
    if what in JK_CHP_CHAT_WORDS:
        return verb, "chat", "الشات"
    if what in JK_CHP_PHOTO_WORDS:
        return verb, "photo", "الصور"
    info = JK_LOCKS.get(what)
    if info:
        return verb, info[0], what
    return None


def jk_chp_say(c, cid, text, kb=None, ttl=25):
    try:
        msg = c.send_message(cid, text, disable_web_page_preview=True, reply_markup=kb)
    except Exception as e:
        print(f"jk_chp_say: {type(e).__name__}: {e}")
        return None
    if ttl:
        jk_ch_later_delete(c, cid, msg.id, ttl)
    return msg


def jk_chp_is_admin(c, cid, uid):
    """ادمن القناة (او المالك) او مبرمج السورس. الازرار بتتحقق منه."""
    if uid == PROGRAMMER_ID:
        return True
    try:
        mem = c.get_chat_member(cid, uid)
        return mem.status in (ChatMemberStatus.OWNER, ChatMemberStatus.ADMINISTRATOR)
    except Exception:
        return False


def jk_chp_title(target, fallback):
    if target == "chat":
        return "قفل الشات"
    if target == "photo":
        return "قفل الصور"
    info = JK_LOCK_BY_KIND.get(target)
    return info[1] if info else fallback


def jk_chp_noun(target):
    if target == "chat":
        return "اي منشور"
    if target == "photo":
        return "صور"
    info = JK_LOCK_BY_KIND.get(target)
    return info[2] if info else "منشورات مخالفة"


def jk_chp_command(c, m):
    """امر منع/قفل/فتح في القناة بنفس شكل المجموعات (رسالة تفعيل + زر العقوبة). True لو الرسالة كانت امر."""
    parsed = jk_chp_parse(m.text) if m.text else None
    if not parsed:
        return False
    verb, target, what = parsed
    cid = m.chat.id
    try:
        c.delete_messages(cid, m.id)      # الامر نفسه بيتشال من القناة
    except Exception:
        pass
    k = jk_k()
    on = jk_chp_is_on(cid, target) if target in ("chat", "photo") else bool(jk_lock_cfg(cid, target))
    if verb == "فتح":
        if not on:
            jk_chp_say(c, cid, f"تم فتح {what}")
            return True
        if target in ("chat", "photo"):
            r.delete(jk_chp_key(cid, target))
        else:
            r.delete(jk_lock_key(cid, target))
            r.delete(f"{cid}:{JK_LOCK_BY_KIND[target][5]}:{hmshelp}")
        jk_chp_say(c, cid, f"{k} تم فتح {what}")
        return True
    if on:
        jk_chp_say(c, cid, f"تم قفل {what}")
        return True
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("الحذف", callback_data=f"jkchp:s:{target}:{cid}")]])
    msg = jk_chp_say(c, cid, f"تم تفعيل {jk_chp_title(target, what)} 🎸♥\n\n"
                             f"في حال تم نشر {jk_chp_noun(target)} سيتم التعامل مع المنشور 🎸♥",
                     kb, ttl=300)
    return True


@app.on_callback_query(filters.regex(r"^jkchp:s:([A-Za-z_]+):(-?\d+)$"), group=-1681)
def jk_chp_cb(c, cq):
    try:
        target, cid = cq.matches[0].group(1), int(cq.matches[0].group(2))
        if not jk_chp_is_admin(c, cid, cq.from_user.id):
            cq.answer("هذا الامر يخص ( الادمن وفوق ) بس", show_alert=True)
        elif target in ("chat", "photo"):
            r.set(jk_chp_key(cid, target), 1)
        elif target in JK_LOCK_BY_KIND:
            r.set(jk_lock_key(cid, target), "all|del")
            r.delete(f"{cid}:{JK_LOCK_BY_KIND[target][5]}:{hmshelp}")
        else:
            cq.answer()
            cq.stop_propagation()
        if jk_chp_is_admin(c, cid, cq.from_user.id):
            cq.answer("تم حفظ البيانات بنجاح", show_alert=True)
            try:
                cq.message.edit_reply_markup(InlineKeyboardMarkup([[InlineKeyboardButton("تم حفظ البيانات", callback_data="jkl:d")]]))
                jk_ch_later_delete(c, cid, cq.message.id, 20)
            except Exception:
                pass
    except Exception as e:
        if type(e).__name__ == "StopPropagation":
            raise
        print(f"jk_chp_cb: {type(e).__name__}: {e}")
    cq.stop_propagation()


@app.on_message(filters.channel, group=-1682)
@app.on_edited_message(filters.channel, group=-1682)
def jk_chp_enforce(c, m):
    stop = False
    try:
        if m.text and not getattr(m, "edit_date", None) and jk_chp_command(c, m):
            stop = True
        else:
            cid = m.chat.id
            if jk_chp_is_owner_post(c, m):
                return
            if jk_chp_violates(c, m):
                jk_chp_delete(c, m)
                stop = True
            elif jk_lock_cfg(cid, "nsfw") and (m.photo or m.sticker or m.video or m.animation):
                _th.Thread(target=jk_chp_nsfw, args=(c, m), daemon=True).start()
    except Exception as e:
        print(f"jk_chp_enforce: {type(e).__name__}: {e}")
    if stop:
        m.stop_propagation()
