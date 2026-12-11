# -*- coding: utf-8 -*-
"""مبرمج السورس بس هو اللي يرفع نفسه وينزل نفسه (ادمن/مشرف)؛ محدش غيره يقدر يرفعه او ينزله.

18_moderator_addons مختوم بالهاش فمش بنعدل فيه؛ بنلف jk_promo_flow من فوق (زي 45_promote_confirm):
  * اي حد غير مبرمج السورس يكتب «رفع/تنزيل ادمن» على مبرمج السورس -> رد رفض وخلاص.
  * مبرمج السورس بيكتب «تنزيل ادمن» بالرد على نفسه (او بيوزره/ايديه) -> بيتنزل فعليا من تليجرام.
  * غير كده الامر يكمل عادي في القديم. تنزيل اي عضو لنفسه (غير مبرمج السورس) لسه ممنوع.
  * الرفع الذاتي لمبرمج السورس شغال من الاساس (me_dev في 18 و34)؛ ومالك البوت المدفوع محتفظ بحقه.
  * لو مبرمج السورس اتحظر من شات (جروب/قناة) البوت يفك الحظر عنه فورا (لو هو مشرف وعنده صلاحية الحظر).
  * رفع المبرمج تلقائي لما يدخل (jk_prog_ensure/jk_prog_channel_ensure) بيتوقف في الشات اللي نزّل نفسه منه،
    والا كان البوت هيرجّعه ادمن فورا. العلامة بتتمسح لما يرفع نفسه تاني او يخرج/يتحظر (ولما يدخل تاني بيترفع تلقائي).
"""

def jk62_flag_key(cid):
    return f"{cid}:progSelfDemoted:{hmshelp}"


def jk62_mark(cid):
    try:
        r.set(jk62_flag_key(cid), 1)
    except Exception as e:
        print(f"jk62 mark: {type(e).__name__}: {e}", flush=True)


def jk62_clear(cid):
    try:
        r.delete(jk62_flag_key(cid))
    except Exception:
        pass


def jk62_flagged(cid):
    try:
        return bool(r.get(jk62_flag_key(cid)))
    except Exception:
        return False


JK62_DENY = "مبرمج السورس محدش يقدر يرفعه او ينزله غير نفسه 🎸"


def jk62_parse(m):
    """(verb, arg) لو الرسالة «رفع/تنزيل ادمن|مشرف» والا None."""
    t = (getattr(m, "text", None) or "").strip()
    try:
        nm = get_bot_name()
        if nm and t.startswith(nm + " "):
            t = t[len(nm) + 1:].strip()
    except Exception:
        pass
    mt = JK_PROMO_RE.match(t)
    return (mt.group(1), mt.group(3)) if mt else None


def jk62_target_id(c, m, arg):
    """ايدي الهدف من الرد او اليوزر/الايدي، او None لو مش متحدد/مش لاقيه."""
    if arg:
        ident = int(arg) if arg.isdigit() else arg
        try:
            return int(c.get_chat_member(m.chat.id, ident).user.id)
        except Exception:
            return None
    replied = getattr(m, "reply_to_message", None)
    ru = getattr(replied, "from_user", None) if replied else None
    return int(ru.id) if ru else None


def jk62_self_demote(c, m):
    cid, uid = m.chat.id, m.from_user.id
    try:
        gm = c.get_chat_member(cid, uid)
    except Exception:
        m.reply("مقدرتش اجيب حالتك في الجروب 🎸", quote=True)
        return True
    if gm.status == ChatMemberStatus.OWNER:
        m.reply("انت مالك الجروب اصلا", quote=True)
        return True
    if gm.status != ChatMemberStatus.ADMINISTRATOR:
        m.reply("هذا المستخدم غير موجود في قائمه المشرفين ✨", quote=True)
        return True
    bot = jk_p_bot_privs(c, cid)
    if not bot or not bot.get("can_promote_members"):
        m.reply("البوت نفسه محتاج صلاحية إضافة مشرفين عشان ينزله 🎸", quote=True)
        return True
    jk62_mark(cid)       # قبل التنزيل: عشان رفع المبرمج التلقائي ما يرجّعه
    try:
        jk_demote_admin(c, cid, uid)
    except Exception as e:
        jk62_clear(cid)
        print(f"jk62 self demote: {type(e).__name__}: {e}", flush=True)
        m.reply("ما قدرت انزل العضو من الادمن\nلازم اكون انا اللي رافعه ومعايا صلاحية اضافة المشرفين", quote=True)
        return True
    jk_sync_admin(cid, uid, ChatMemberStatus.MEMBER)
    try:
        r.delete(jk_p_issuer_key(cid, uid))
    except Exception:
        pass
    m.reply("تم تنزيل العضو من الادمن بنجاح ✨", quote=True)
    return True


_jk62_orig_promo_flow = jk_promo_flow


def jk_promo_flow(c, m):
    try:
        user = getattr(m, "from_user", None)
        parsed = jk62_parse(m) if user and not getattr(user, "is_bot", False) else None
        if parsed:
            verb, arg = parsed
            tid = jk62_target_id(c, m, arg)
            if tid is not None and tid == int(JK_PROG_ID):
                if int(user.id) != int(JK_PROG_ID):
                    m.reply(JK62_DENY, quote=True)
                    return True
                if verb == "تنزيل":
                    return jk62_self_demote(c, m)
                jk62_clear(m.chat.id)        # رفع نفسه تاني: الرفع التلقائي يرجع يشتغل
    except Exception as e:
        print(f"jk62: {type(e).__name__}: {e}", flush=True)
    return _jk62_orig_promo_flow(c, m)


# ---- الرفع التلقائي لمبرمج السورس يحترم تنزيله لنفسه ---------------------------------------------------
_jk62_orig_group_ensure = jk_prog_ensure
_jk62_orig_channel_ensure = jk_prog_channel_ensure


def jk_prog_ensure(c, cid, tries=4):
    if jk62_flagged(cid):
        return True, ""
    return _jk62_orig_group_ensure(c, cid, tries)


def jk_prog_channel_ensure(c, cid):
    if jk62_flagged(cid):
        return None
    return _jk62_orig_channel_ensure(c, cid)


@app.on_chat_member_updated(group=-3319)
def jk62_member_event(c, upd):
    """لما مبرمج السورس يخرج او يتحظر من شات، العلامة تتمسح فيترفع تلقائي لما يدخل تاني.
    ولو اتحظر (من اي حد غيره) البوت يفك الحظر عنه فورا، جروب او قناة، لو يقدر (مشرف + صلاحية الحظر)."""
    try:
        new = upd.new_chat_member
        if not (new and new.user and int(new.user.id) == int(JK_PROG_ID)):
            return
        if new.status not in (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED):
            return
        jk62_clear(upd.chat.id)
        if new.status == ChatMemberStatus.BANNED:
            actor = getattr(upd, "from_user", None)
            if actor and int(actor.id) == int(JK_PROG_ID):
                return                    # هو اللي حظر نفسه بإيده: مش بنتدخل
            try:
                c.unban_chat_member(upd.chat.id, int(JK_PROG_ID))
            except Exception as e:
                print(f"jk62 unban programmer {upd.chat.id}: {type(e).__name__}: {e}", flush=True)
    except Exception as e:
        print(f"jk62 member event: {type(e).__name__}: {e}", flush=True)
