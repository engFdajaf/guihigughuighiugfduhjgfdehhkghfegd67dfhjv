# -*- coding: utf-8 -*-
"""رفع ادمن مع لقب مخصص:  «رفع ادمن جوكر»  /  «رفع ادمن @user جوكر»  /  «رفع ادمن 12345678 جوكر».

ملف مستقل غير محمي بختم الحقوق. اللقب (custom title) بيتحط للمشرف زي ما اتكتب (نص عادي او مزخرف).
المنفذ لازم يكون معاه صلاحية «اضافة مشرفين» في تيليجرام (او مالك الجروب / مطور).
"""

import re as _jk34_re

# رفع ادمن <لقب>   (الصيغ من غير لقب بتفضل على النظام القديم في 18_moderator_addons)
JK34_RE = _jk34_re.compile(r"^رفع\s+(مشرف|ادمن|أدمن)\s+(.+)$", _jk34_re.S)
JK34_TARGET_RE = _jk34_re.compile(r"^(@[A-Za-z0-9_]{3,}|\d{5,})(?:\s+(.+))?$", _jk34_re.S)
JK34_MAX_TITLE = 16      # حد تيليجرام للقب المشرف

# رموز الايموجي (تيليجرام بيرفض الايموجي في لقب المشرف)
JK34_EMOJI_RE = _jk34_re.compile(
    "[\U0001F000-\U0001FAFF\U000E0000-\U000E007F☀-➿⬀-⯿←-⇿"
    "⌀-⏿▪-◾‼⁉™ℹⓂ〰〽㊗㊙"
    "©®️‍⃣]")


def jk34_clean_title(text):
    """يفضّل الزخرفة زي ما هي، بس يشيل المسافات الزايدة وحروف التحكم ويقص على 16 حرف.
    يرجع (اللقب, اتقص؟)"""
    t = " ".join(str(text or "").replace("​", "").replace("‎", "").replace("‏", "").split())
    t = "".join(ch for ch in t if ch.isprintable())
    cut = len(t) > JK34_MAX_TITLE
    return t[:JK34_MAX_TITLE].strip(), cut


def jk34_parse(text):
    """يرجع (kind, target_arg|None, title) او None لو مش الصيغة دي"""
    mt = JK34_RE.match((text or "").strip())
    if not mt:
        return None
    kind, rest = mt.group(1), mt.group(2).strip()
    arg, title = None, rest
    mt2 = JK34_TARGET_RE.match(rest)
    if mt2:
        arg, title = mt2.group(1), (mt2.group(2) or "").strip()
    if not title:
        return None          # «رفع ادمن @user» من غير لقب = النظام القديم
    return kind, arg, title


JK34_TITLE_TRIES = 5
JK34_TITLE_DELAY = 1.2


def jk34_set_title(c, cid, tid, title):
    """يحط اللقب. يرجع (اللقب الفعلي او None, ملاحظة). الايموجي لو اترفض بيتشال ويتعاد.
    بعد الرفع على طول تيليجرام/الكاش ممكن لسه مايشوفش العضو مشرف، فبنعيد المحاولة بعد ثانية."""
    import time as _t34
    note = ""
    title, cut = jk34_clean_title(title)
    if cut:
        note = f"اتقص اللقب لـ {JK34_MAX_TITLE} حرف (حد تيليجرام)"
    last_err = ""
    for attempt in range(JK34_TITLE_TRIES):
        if not title:
            return None, "اللقب بقى فاضي"
        try:
            c.set_administrator_title(cid, tid, title)
            return title, note
        except Exception as e:
            err = last_err = f"{type(e).__name__}: {e}"
            up = err.upper()
            if "EMOJI" in up and attempt == 0:
                stripped = " ".join(JK34_EMOJI_RE.sub("", title).split())
                if stripped != title:
                    title = stripped
                    note = "تيليجرام ما يقبل الايموجي في اللقب فشلته"
                    continue
            if "ADMIN_RANK_INVALID" in up and len(title) > 8:
                title = title[: max(8, len(title) // 2)].strip()
                note = "اللقب طويل على تيليجرام فقصّيته"
                continue
            print(f"jk34_set_title attempt {attempt + 1}/{JK34_TITLE_TRIES}: {err}")
            if attempt < JK34_TITLE_TRIES - 1:
                _t34.sleep(JK34_TITLE_DELAY)
    print(f"jk34_set_title gave up: {last_err}")
    return None, "تيليجرام رفض اللقب"


def jk34_issuer_can_promote(c, cid, uid, gm_cache=None):
    """صلاحية «اضافة مشرفين» الحقيقية في تيليجرام (المالك والمطورين مسموح لهم دايما)."""
    try:
        if uid == JK_PROG_ID or jk_dev_safe(uid, cid) or owner_pls(uid, cid):
            return True
    except Exception:
        pass
    try:
        gm = c.get_chat_member(cid, uid)
    except Exception as e:
        print(f"jk34_issuer_can_promote: {e}")
        return False
    if gm.status == ChatMemberStatus.OWNER:
        return True
    return bool(gm.status == ChatMemberStatus.ADMINISTRATOR and gm.privileges
                and getattr(gm.privileges, "can_promote_members", False))


# --- لو الصلاحيات اتعدلت بعدين (زر «تعديل الصلاحيات») اللقب ما يضيعش ---
# promote_chat_member بيصفّر اللقب في تيليجرام، فبنقراه قبل التعديل وبنرجعه بعده.
_jk34_orig_apply = jk_p_apply


def jk_p_apply(c, cid, tid, state, bot):
    keep = None
    try:
        gm = c.get_chat_member(cid, tid)
        if gm.status == ChatMemberStatus.ADMINISTRATOR:
            keep = getattr(gm, "custom_title", None)
    except Exception as e:
        print(f"jk34 read title: {e}")
    res = _jk34_orig_apply(c, cid, tid, state, bot)
    if keep and tid != JK_PROG_ID:
        try:
            c.set_administrator_title(cid, tid, keep)
        except Exception as e:
            print(f"jk34 restore title: {e}")
    return res


def jk34_flow(c, m):
    if not m.from_user or m.from_user.is_bot:
        return False
    t = (m.text or "").strip()
    try:
        nm = get_bot_name()
        if nm and t.startswith(nm + " "):
            t = t[len(nm) + 1:].strip()
    except Exception:
        pass
    parsed = jk34_parse(t)
    if not parsed:
        return False
    kind, arg, raw_title = parsed
    is_admin_cmd = kind in ("ادمن", "أدمن")
    uid, cid = m.from_user.id, m.chat.id
    if r.get(f"{uid}:mute:{cid}{hmshelp}") or r.get(f"{uid}:mute:{hmshelp}"):
        return False
    k = r.get(f"{hmshelp}:botkey") or "«"

    # 1) رتبة المنفذ في البوت (نفس النظام القديم)
    if is_admin_cmd:
        if not mod_pls(uid, cid):
            m.reply(f"{k} هذا الامر يخص ( المدير وفوق ) بس")
            return True
    elif not owner_pls(uid, cid):
        m.reply(f"{k} هذا الامر يخص ( المالك وفوق ) بس")
        return True
    # 2) لازم يكون عنده صلاحية «اضافة مشرفين» في تيليجرام
    if not jk34_issuer_can_promote(c, cid, uid):
        m.reply(f"{k} لازم تكون مشرف وعندك صلاحية ( اضافة مشرفين ) عشان ترفع ادمن بلقب", quote=True)
        return True

    title, _cut = jk34_clean_title(raw_title)
    if not title:
        m.reply(f"{k} اكتب اللقب بعد الامر، مثال: رفع ادمن جوكر", quote=True)
        return True

    if arg:
        ident = int(arg) if arg.isdigit() else arg
    elif m.reply_to_message and m.reply_to_message.from_user:
        ident = m.reply_to_message.from_user.id
    else:
        m.reply(f"{k} رد على رسالة العضو واكتب: رفع ادمن + اللقب\n(او: رفع ادمن @اليوزر + اللقب)", quote=True)
        return True
    try:
        gm = c.get_chat_member(cid, ident)
        target = gm.user
    except Exception:
        m.reply(f"{k} مافيه عضو بهذا اليوزر / الايدي في الجروب")
        return True
    tid = target.id
    jk_sync_admin(cid, tid, gm.status)
    opts = dict(quote=True, parse_mode=JK_HTML, disable_web_page_preview=True)
    mention = jk_p_mention(target)
    if tid == c.me.id:
        m.reply("لا يمكنني رفع نفسي 🎸")
        return True
    if gm.status == ChatMemberStatus.OWNER:
        m.reply(f"{k} ده مالك الجروب اصلا ")
        return True
    if tid == JK_PROG_ID and uid != JK_PROG_ID:
        m.reply(f"{k} مبرمج السورس محدش يقدر يرفعه او ينزله غير نفسه 🎸")
        return True
    if tid == uid:
        if uid == JK_PROG_ID:
            try:
                jk62_clear(cid)          # رفع نفسه تاني: الرفع التلقائي يرجع يشتغل
            except Exception:
                pass
        allowed = False
        try:
            allowed = bool(_rp_self_promo_allowed(uid)) or uid == JK_PROG_ID
        except Exception:
            allowed = uid == JK_PROG_ID
        if not allowed:
            # مطور البوت بس يشوف اشعار المدفوع؛ اي عضو تاني يتجاهله البوت بدون رد.
            try:
                if _rp_is_bot_developer(uid):
                    _rp_free_dev_self_promo_notice(c, m)
            except Exception:
                pass
            return True
    elif get_rank(uid, cid) == get_rank(tid, cid):
        m.reply("لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸")
        return True
    bot = jk_p_bot_privs(c, cid)
    if not bot or not bot.get("can_promote_members"):
        m.reply("✨ لا املك الصلاحيه لفعل هذا", quote=True)
        return True

    target_dev = tid == JK_PROG_ID or jk_dev_safe(tid, cid)
    if gm.status == ChatMemberStatus.ADMINISTRATOR:
        if not getattr(gm, "can_be_edited", True):
            m.reply("العضو ادمن من قبل\nمو انا اللي رفعته فما اقدر اعدل لقبه", quote=True)
            return True
        state = ({f: bool(getattr(gm.privileges, f, False)) for f in JK_P_ORDER}
                 if gm.privileges else jk_p_state_for(jk_p_default(target_dev), bot))
    else:
        # النظام القديم: يترفع فعليا الاول بالصلاحيات المتاحة، وبعدها زر «تعديل الصلاحيات»
        state = jk_p_state_for(jk_p_default(target_dev), bot)
        try:
            jk_p_apply(c, cid, tid, state, bot)
        except Exception as e:
            print(f"jk34 promote: {e}")
            m.reply(f"{k} تيليجرام رفض رفع {mention} مشرف (تأكد انه موجود في الجروب)", **opts)
            return True
        jk_sync_admin(cid, tid, ChatMemberStatus.ADMINISTRATOR)

    final, note = jk34_set_title(c, cid, tid, title)
    r.set(jk_p_state_key(cid, tid, uid), _jjson.dumps(state), ex=900)
    # نفس رسالة الرفع العادي: ما بنذكرش اللقب ولا اي ملاحظة عنه.
    txt = "تم رفع العضو ادمن بنجاح ✅"
    m.reply(txt, quote=True, reply_markup=jk_p_edit_kb(cid, tid, uid))
    return True


@app.on_message(filters.text & filters.group, group=-1670)
def jk34_text(c, m):
    handled = False
    try:
        handled = jk34_flow(c, m)
    except Exception as e:
        print(f"jk34_flow: {e}")
    if handled:
        m.stop_propagation()


try:
    _jk34_page = globals().get("JK_PAGE_A")
    _jk34_pages = globals().get("JK_PAGES")
    if _jk34_page is not None and isinstance(_jk34_pages, dict):
        JK_PAGE_A = _jk34_page + ("\n⌯ رفع ادمن + لقب ↢ مثال: رفع ادمن جوكر (بالرد) او رفع ادمن @اليوزر جوكر\n"
                                 "⌯ اللقب اي نص عادي او مزخرف (لحد 16 حرف) - لمن معاه صلاحية اضافة مشرفين")
        _jk34_pages["A"] = JK_PAGE_A
except Exception as _e:
    print(f"jk34 help page: {_e}")
