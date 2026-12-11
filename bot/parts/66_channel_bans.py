# -*- coding: utf-8 -*-
"""حظر / الغاء الحظر / المحظورين / مسح المحظورين داخل القنوات (بالايدي او اليوزر).

الاوامر بتتكتب كرسالة في القناة نفسها (رسايل القنوات مابيظهرش فيها اسم الكاتب):
    حظر 123456789            حظر @username
    الغاء حظر 123456789      الغاء الحظر @username      رفع الحظر @username
    المحظورين                مسح المحظورين

نفس منهج رفع/تنزيل ادمن القناة (23_channel_admins):
- البوت لازم يكون مشرف في القناة ومعاه صلاحية ( حظر المشتركين ).
- لو كل اللي يقدروا ينشروا في القناة معاهم صلاحية الحظر (او مالك / مطور) الامر بيتنفذ على طول،
  والا بيظهر زر تأكيد ومايضغطوش عليه غير مالك القناة / ادمن معاه صلاحية الحظر / المطور.
- رسالة الامر بتتمسح من القناة، والرد بيتمسح لوحده بعد ثواني عشان القناة تفضل نضيفة.
- مالك القناة والبوت ومبرمج السورس ومطورين البوت والادمنية مايتحظروش.
"""
import re as _b66_re
import time as _b66_tm

JK66_BAN_RE = _b66_re.compile(r"^حظر\s+(?:\+\s*)?(\S+)$")
JK66_UNBAN_RE = _b66_re.compile(r"^(?:الغاء|إلغاء|رفع)\s+(?:ال)?حظر\s+(?:\+\s*)?(\S+)$")
JK66_LIST_RE = _b66_re.compile(r"^(?:ال)?محظورين(?:\s+(?:ال)?قنا[ةه])?$")
JK66_CLEAR_RE = _b66_re.compile(r"^مسح\s+(?:ال)?محظورين(?:\s+(?:ال)?قنا[ةه])?$")

JK66_LIST_MAX_CHARS = 3600
JK66_CLEAR_MAX = 100000


def jk66_clean(text):
    """النص بعد شيل التطويل واسم البوت من اول الامر."""
    t = " ".join(str(text or "").replace("ـ", "").split())
    try:
        username = str(globals().get("botUsername") or "").strip().lstrip("@")
        prefixes = [str(get_bot_name() or "").strip(), username, "@" + username if username else ""]
        for prefix in prefixes:
            if prefix and t.lower().startswith(prefix.lower() + " "):
                t = t[len(prefix):].strip()
                break
    except Exception:
        pass
    return t


def jk66_ref(token):
    """ايدي (ارقام) او يوزر (@name او رابط t.me/name). None لو مش مفهوم."""
    t = str(token or "").strip()
    if t.isdigit():
        return int(t)
    mt = _b66_re.search(r"(?:https?://)?t\.me/([A-Za-z][A-Za-z0-9_]{3,})", t)
    if mt:
        return "@" + mt.group(1)
    if t.startswith("@") and _b66_re.fullmatch(r"@[A-Za-z][A-Za-z0-9_]{3,}", t):
        return t
    return None


def jk66_parse(text):
    """(action, token) او None. action: b حظر | u الغاء حظر | l قائمة | c مسح الكل"""
    t = jk66_clean(text)
    if not t:
        return None
    if JK66_CLEAR_RE.match(t):
        return ("c", None)
    if JK66_LIST_RE.match(t):
        return ("l", None)
    mt = JK66_UNBAN_RE.match(t)
    if mt:
        return ("u", mt.group(1))
    mt = JK66_BAN_RE.match(t)
    if mt:
        return ("b", mt.group(1))
    return None


# ---------------------------------------------------------------- صلاحيات
def jk66_is_dev(uid):
    try:
        return bool(uid) and (uid == JK_PROG_ID or bool(devp_pls(uid, uid)))
    except Exception:
        return False


def jk66_can_restrict(c, cid, uid):
    """مين يقدر يحظر في القناة: المبرمج/المطور، مالك القناة، او ادمن معاه صلاحية حظر المشتركين."""
    if jk66_is_dev(uid):
        return True
    try:
        gm = c.get_chat_member(cid, uid)
    except Exception:
        return False
    if gm.status == ChatMemberStatus.OWNER:
        return True
    return gm.status == ChatMemberStatus.ADMINISTRATOR and bool(getattr(gm.privileges, "can_restrict_members", False))


def jk66_posters_entitled(c, cid):
    """True لو كل شخص ممكن يكون كاتب الرسالة في القناة مسموح له اصلا يحظر.
    لو فيه ادمن ينشر وملوش صلاحية الحظر بنطلب تأكيد بزرار."""
    try:
        members = list(c.get_chat_members(cid, filter=_enums.ChatMembersFilter.ADMINISTRATORS))
    except Exception as e:
        print(f"jk66_posters_entitled: {type(e).__name__}: {e}", flush=True)
        return False
    for mem in members:
        u = mem.user
        if not u or u.is_bot or mem.status == ChatMemberStatus.OWNER:
            continue
        p = mem.privileges
        if not (p and getattr(p, "can_post_messages", False)):
            continue                                   # مايقدرش ينشر = مش هو الكاتب
        if getattr(p, "can_restrict_members", False) or jk66_is_dev(u.id):
            continue
        return False
    return True


# ---------------------------------------------------------------- مساعدات
def jk66_say(c, cid, text, kb=None, ttl=25):
    return jk_ch_chan_say(c, cid, text, kb, ttl=600 if kb else ttl)


def jk66_lookup(c, cid, ref):
    """(user, member|None). member = None لو مش مشترك. بيرمي استثناء لو الحساب مش معروف."""
    uid = ref
    if isinstance(ref, str):
        uid = int(c.get_users(ref).id)
    member = None
    user = None
    try:
        member = c.get_chat_member(cid, uid)
        user = member.user
    except Exception:
        member = None
    if user is None:
        user = c.get_users(uid)
    return user, member


def jk66_flood(c_call, *args):
    """ينفذ الاستدعاء ويستنى لو تيليجرام قال FloodWait (مرة واحدة)."""
    try:
        return c_call(*args)
    except FloodWait as e:
        _b66_tm.sleep(min(int(getattr(e, "value", 1) or 1) + 1, 60))
        return c_call(*args)


def jk66_unban_kb(cid, tid):
    return InlineKeyboardMarkup([[InlineKeyboardButton("الغاء الحظر", callback_data=f"jkchb:x:{cid}:{tid}")]])


def jk66_refusal(c, cid, user, member, uid):
    """سبب رفض الحظر (None = مفيش مانع)."""
    tid = user.id
    if tid == c.me.id:
        return "لا يمكنني حظر نفسي 🎸"
    if member is not None and member.status == ChatMemberStatus.OWNER:
        return "ما اقدر احظر مالك القناة 🎸"
    if uid and tid == uid:
        return "لا يمكنك تنفيذ هذا الامر على نفسك 🎸"
    protected = jk66_is_dev(tid)
    allowed = bool(uid) and (uid == JK_PROG_ID or (jk66_is_dev(uid) and tid != JK_PROG_ID))
    if protected and not allowed:
        return "ما اقدر احظر المطور 🎸"
    if member is not None and member.status == ChatMemberStatus.ADMINISTRATOR:
        return "العضو ادمن في القناة، نزله من الادمنية الاول وبعدين احظره"
    if member is not None and member.status == ChatMemberStatus.BANNED:
        return "المشترك محظور من قبل"
    return None


# ---------------------------------------------------------------- التنفيذ
def jk66_ban(c, cid, user, member, uid, say):
    k = jk_k()
    why = jk66_refusal(c, cid, user, member, uid)
    if why:
        say(f"{k} {why}")
        return True
    try:
        jk66_flood(c.ban_chat_member, cid, user.id)
    except Exception as e:
        print(f"jk66 ban: {type(e).__name__}: {e}", flush=True)
        say(f"{k} ما قدرت احظره، تأكد ان البوت معاه صلاحية ( حظر المشتركين )")
        return True
    say(f"{k} {jk_p_mention(user)}\nتم حظر المشترك من القناة بنجاح ✅", jk66_unban_kb(cid, user.id))
    return True


def jk66_unban(c, cid, user, member, uid, say):
    k = jk_k()
    if member is None or member.status != ChatMemberStatus.BANNED:
        say(f"{k} المشترك مو محظور")
        return True
    try:
        jk66_flood(c.unban_chat_member, cid, user.id)
    except Exception as e:
        print(f"jk66 unban: {type(e).__name__}: {e}", flush=True)
        say(f"{k} ما قدرت الغي الحظر، تأكد ان البوت معاه صلاحية ( حظر المشتركين )")
        return True
    say(f"{k} {jk_p_mention(user)}\nتم الغاء حظر المشترك بنجاح ✅")
    return True


def jk66_list(c, cid, say):
    k = jk_k()
    lines, total, cut = [], 0, False
    size = 0
    try:
        for mem in c.get_chat_members(cid, filter=_enums.ChatMembersFilter.BANNED):
            if mem.user:
                if getattr(mem.user, "is_deleted", False):
                    continue
                label = f"{jk_p_mention(mem.user)} ( {mem.user.id} )"
            elif mem.chat:
                label = f"{jk_p_esc(getattr(mem.chat, 'title', '') or mem.chat.id)} ( {mem.chat.id} )"
            else:
                continue
            total += 1
            line = f"{total}- {label}"
            if size + len(line) > JK66_LIST_MAX_CHARS:
                cut = True
                break
            lines.append(line)
            size += len(line) + 1
    except Exception as e:
        print(f"jk66 list: {type(e).__name__}: {e}", flush=True)
        say(f"{k} ما قدرت اجيب المحظورين، تأكد ان البوت مشرف ومعاه صلاحية ( حظر المشتركين )")
        return True
    if not lines:
        say("لا يوجد محظورين")
        return True
    tail = "\n\n... وفيه محظورين اكتر من كده" if cut else ""
    say(f"<b>المحظورين من القناة :</b>\n\n" + "\n".join(lines) + tail, ttl=120)
    return True


def jk66_clear(c, cid, say):
    k = jk_k()
    done = 0
    try:
        for mem in c.get_chat_members(cid, filter=_enums.ChatMembersFilter.BANNED):
            if done >= JK66_CLEAR_MAX:
                break
            target = mem.user.id if mem.user else (mem.chat.id if mem.chat else None)
            if target is None:
                continue
            try:
                jk66_flood(c.unban_chat_member, cid, target)
                done += 1
            except Exception as e:
                print(f"jk66 clear {target}: {type(e).__name__}: {e}", flush=True)
    except Exception as e:
        print(f"jk66 clear list: {type(e).__name__}: {e}", flush=True)
        if not done:
            say(f"{k} ما قدرت اجيب المحظورين، تأكد ان البوت مشرف ومعاه صلاحية ( حظر المشتركين )")
            return True
    if not done:
        say("لا يوجد محظورين")
    else:
        say(f"{k} تم مسحت ( {done} ) من المحظورين ✅")
    return True


def jk66_perform(c, cid, act, user, member, uid, say):
    """ينفذ بعد التحقق من صلاحية البوت. act: b / u / l / c."""
    k = jk_k()
    bot = jk_ch_bot_privs(c, cid)
    if not bot or not bot.get("can_restrict_members"):
        say(f"{k} البوت محتاج صلاحية ( حظر المشتركين ) في القناة عشان يحظر ويلغي الحظر")
        return True
    if act == "b":
        return jk66_ban(c, cid, user, member, uid, say)
    if act == "u":
        return jk66_unban(c, cid, user, member, uid, say)
    if act == "l":
        return jk66_list(c, cid, say)
    return jk66_clear(c, cid, say)


# ---------------------------------------------------------------- رسايل القناة
JK66_WHAT = {
    "b": "حظر مشترك",
    "u": "الغاء حظر مشترك",
    "l": "عرض المحظورين",
    "c": "مسح كل المحظورين",
}


def jk66_post_flow(c, m):
    parsed = jk66_parse(m.text)
    if not parsed:
        return False
    act, token = parsed
    cid = m.chat.id
    try:
        c.delete_messages(cid, m.id)                  # بنشيل رسالة الامر من القناة
    except Exception:
        pass

    def say(text, kb=None, ttl=25):
        jk66_say(c, cid, text, kb, ttl)

    k = jk_k()
    bot = jk_ch_bot_privs(c, cid)
    if not bot or not bot.get("can_restrict_members"):
        say(f"{k} البوت محتاج صلاحية ( حظر المشتركين ) في القناة عشان يحظر ويلغي الحظر")
        return True

    user = member = None
    tid = 0
    if act in ("b", "u"):
        ref = jk66_ref(token)
        if ref is None:
            say(f"{k} اكتب: {'حظر' if act == 'b' else 'الغاء حظر'} + ايدي الشخص او يوزره")
            return True
        try:
            user, member = jk66_lookup(c, cid, ref)
        except Exception as e:
            print(f"jk66 lookup {ref}: {type(e).__name__}: {e}", flush=True)
            say(f"{k} ما قدرت اتعرف على الحساب بهذا اليوزر / الايدي")
            return True
        tid = user.id

    if jk66_posters_entitled(c, cid):
        jk66_perform(c, cid, act, user, member, 0, say)
        return True

    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ تأكيد", callback_data=f"jkchb:y:{act}:{cid}:{tid}"),
        InlineKeyboardButton("❌ الغاء", callback_data=f"jkchb:n:{act}:{cid}:{tid}"),
    ]])
    who = f"\n{jk_p_mention(user)}" if user else ""
    say(f"<b>طلب {JK66_WHAT[act]}</b>{who}\n"
        f"<b>التأكيد لمالك القناة او الادمنية اللي معاهم صلاحية حظر المشتركين فقط</b>", kb)
    return True


@app.on_message(filters.channel & filters.text, group=-1597)
def jk66_post_cmd(c, m):
    handled = False
    try:
        handled = jk66_post_flow(c, m)
    except Exception as e:
        print(f"jk66_post_flow: {type(e).__name__}: {e}", flush=True)
    if handled:
        m.stop_propagation()


# ---------------------------------------------------------------- ازرار التأكيد / الغاء الحظر
@app.on_callback_query(filters.regex(r"^jkchb:(y|n):(b|u|l|c):(-?\d+):(\d+)$"), group=-1676)
def jk66_cb_confirm(c, cq):
    try:
        mt = cq.matches[0]
        ans, act, cid, tid = mt.group(1), mt.group(2), int(mt.group(3)), int(mt.group(4))
        if not jk66_can_restrict(c, cid, cq.from_user.id):
            cq.answer("هذا الزر لمالك القناة او الادمنية اللي معاهم صلاحية حظر المشتركين", show_alert=True)
        elif ans == "n":
            cq.answer()
            cq.message.delete()
        else:
            msg_id = cq.message.id

            def say(text, kb=None, ttl=25):
                cq.message.edit_text(text, parse_mode=JK_HTML, disable_web_page_preview=True, reply_markup=kb)
                jk_ch_later_delete(c, cid, msg_id, 600 if kb else ttl)

            cq.answer()
            user = member = None
            if act in ("b", "u"):
                user, member = jk66_lookup(c, cid, tid)
            jk66_perform(c, cid, act, user, member, cq.from_user.id, say)
    except Exception as e:
        print(f"jk66_cb_confirm: {type(e).__name__}: {e}", flush=True)
        try:
            cq.answer("حصل خطأ، جرب تاني", show_alert=True)
        except Exception:
            pass
    cq.stop_propagation()


@app.on_callback_query(filters.regex(r"^jkchb:x:(-?\d+):(\d+)$"), group=-1677)
def jk66_cb_unban(c, cq):
    try:
        cid, tid = int(cq.matches[0].group(1)), int(cq.matches[0].group(2))
        if not jk66_can_restrict(c, cid, cq.from_user.id):
            cq.answer("هذا الزر لمالك القناة او الادمنية اللي معاهم صلاحية حظر المشتركين", show_alert=True)
        else:
            msg_id = cq.message.id

            def say(text, kb=None, ttl=25):
                cq.message.edit_text(text, parse_mode=JK_HTML, disable_web_page_preview=True, reply_markup=kb)
                jk_ch_later_delete(c, cid, msg_id, 600 if kb else ttl)

            cq.answer()
            user, member = jk66_lookup(c, cid, tid)
            jk66_perform(c, cid, "u", user, member, cq.from_user.id, say)
    except Exception as e:
        print(f"jk66_cb_unban: {type(e).__name__}: {e}", flush=True)
        try:
            cq.answer("حصل خطأ، جرب تاني", show_alert=True)
        except Exception:
            pass
    cq.stop_propagation()
