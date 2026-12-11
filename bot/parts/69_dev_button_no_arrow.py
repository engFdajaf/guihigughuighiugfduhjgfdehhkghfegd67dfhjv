# -*- coding: utf-8 -*-
"""زر «المطور / مطور / مبرمج السورس / مطور السورس» بدون سهم ↗.

تليجرام بيحط سهم ↗ تلقائي على اي زر رابط https://t.me/... ، لكن روابط tg://user?id= بتفتح البروفايل
مباشر من غير سهم. فالكارت دلوقتي بيستخدم tg://user?id= .
لو تليجرام رفض الرابط (البوت ما شافش الشخص قبل كده) بنرجع تلقائي لرابط t.me الخاص بنفس الشخص
(مش صاحب البوت) عشان الزر يفضل شغال.
ملفات 07/12/13 مختومة فمش بتتعدل: الدوال بتتعرف تاني هنا.
"""

_JK69_LINKS = {}


def _jk69_username_link(uid):
    """https://t.me/<username> للـ uid (كاش ساعة) او None لو ملوش يوزر."""
    try:
        uid = int(uid)
    except Exception:
        return None
    now = _tm.time()
    hit = _JK69_LINKS.get(uid)
    if hit and now - hit[0] < 3600:
        return hit[1]
    url = None
    try:
        if uid == PROGRAMMER_ID:
            url = SOURCE_DEV_URL
        else:
            un = getattr(app.get_chat(uid), "username", None)
            if un:
                url = f"https://t.me/{un}"
    except Exception:
        pass
    _JK69_LINKS[uid] = (now, url)
    return url


def _jk29_safe_rows(rows):
    """لو tg://user?id=N اترفض: نحوله لرابط t.me بتاع N نفسه (مش صاحب البوت)، ولو ملوش يوزر زر callback."""
    out = []
    for row in rows or []:
        line = []
        for b in row:
            if b[1] == "url" and str(b[2]).startswith("tg://user"):
                try:
                    uid = int(str(b[2]).split("id=", 1)[1].split("&", 1)[0])
                except Exception:
                    uid = None
                link = _jk69_username_link(uid) if uid else None
                if link:
                    b = (b[0], "url", link) + tuple(b[3:])
                else:
                    b = (b[0], "cb", "jkp:dev") + tuple(b[3:])
            line.append(b)
        out.append(line)
    return out


def jk_dev_card(c, m, uid=None, source_programmer=None):
    if source_programmer is None:
        source_programmer = uid == PROGRAMMER_ID
    if source_programmer:
        target_id = PROGRAMMER_ID
        display_name = SOURCE_DEV_NAME
        username = SOURCE_DEV_URL.rstrip("/").rsplit("/", 1)[-1]
    else:
        try:
            target_id = int(jk_owner_id())
        except Exception:
            target_id = owner_id
        display_name, username = "مطور البوت", None
        try:
            profile = c.get_chat(target_id)
            display_name = getattr(profile, "first_name", None) or display_name
            username = getattr(profile, "username", None)
        except Exception:
            pass
    caption = f"Developer Name : {display_name}"
    if username:
        caption += f"\nDeveloper Username : @{username}"
    bio = jk_dev_bio(c, target_id)
    if bio:
        caption += "\n" + bio
    photo = jk_user_photo(c, target_id)
    btn_text = SOURCE_DEV_NAME if source_programmer else display_name
    # tg://user?id= = زر مباشر من غير سهم ↗ (jk_send بيحوله لـ t.me لو تليجرام رفضه)
    jk_send(m.chat.id, caption, rows=[[(btn_text, "url", f"tg://user?id={target_id}", "primary")]],
            photo=photo, reply_to=m.id)


# ---- تصحيح إملائي: «الاعدادت» -> «الاعدادات» في صفحة اوامر رؤية الاعدادات (12_source_identity مختوم) ----
def _jk69_fix_typo():
    for _k, _v in list(JK_PAGES.items()):
        if isinstance(_v, str) and "الاعدادت" in _v:
            JK_PAGES[_k] = _v.replace("الاعدادت", "الاعدادات")
    for _name in ("JK_PAGE_A", "JK_PAGE_B", "JK_PAGE_C", "JK_PAGE_D", "JK_PAGE_E", "JK_PAGE_F", "JK_PAGE_G"):
        _v = globals().get(_name)
        if isinstance(_v, str) and "الاعدادت" in _v:
            globals()[_name] = _v.replace("الاعدادت", "الاعدادات")


_jk69_fix_typo()


# ---- «المجموعه» : معلومات المجموعة (القديم كان بيفشل بصمت في الجروبات العادية وبيبعت t.me/username كصورة) ----
from pyrogram.raw.functions.messages import GetFullChat as _Jk69GetFullChat
from pyrogram.raw.types import InputPeerChannel as _Jk69InputPeerChannel


def _jk69_group_info(c, chat):
    """(members, admins, banned, link) لسوبر جروب او جروب عادي."""
    link = None
    peer = c.resolve_peer(chat.id)
    if isinstance(peer, _Jk69InputPeerChannel):
        full = c.invoke(GetFullChannel(channel=peer)).full_chat
        inv = getattr(full, "exported_invite", None)
        link = getattr(inv, "link", None) if inv else None
        return (getattr(full, "participants_count", None), getattr(full, "admins_count", None),
                getattr(full, "kicked_count", None), link)
    full = c.invoke(_Jk69GetFullChat(chat_id=-int(chat.id))).full_chat
    inv = getattr(full, "exported_invite", None)
    link = getattr(inv, "link", None) if inv else None
    parts = getattr(getattr(full, "participants", None), "participants", None) or []
    admins = sum(1 for p in parts if type(p).__name__ in ("ChatParticipantAdmin", "ChatParticipantCreator"))
    return len(parts), admins, 0, link


@app.on_message(filters.text & filters.group, group=-404)
def jk69_group_info(c, m):
    if not m.from_user:
        return
    if (m.text or "").strip() not in ("المجموعه", "المجموعة"):
        return
    cid, uid = m.chat.id, m.from_user.id
    try:
        if r.get(f"{uid}:mute:{cid}{hmshelp}") or r.get(f"{uid}:mute:{hmshelp}") \
                or (r.get(f"{cid}:mute:{hmshelp}") and not admin_pls(uid, cid)):
            return
    except Exception:
        pass
    k = jk_k()
    count = admins = kicked = None
    link = None
    try:
        count, admins, kicked, link = _jk69_group_info(c, m.chat)
    except Exception as e:
        print(f"jk69 group info: {type(e).__name__}: {e}", flush=True)
        try:
            count = c.get_chat_members_count(cid)
        except Exception:
            pass
    if not link:
        un = getattr(m.chat, "username", None)
        link = f"https://t.me/{un}" if un else (getattr(m.chat, "invite_link", None) or "لا يوجد رابط")
    na = lambda v: "غير معروف" if v is None else v
    text = (f"معلومات المجموعة:\n\n{k} الاسم ↢ {m.chat.title}\n{k} الايدي ↢ {cid}\n"
            f"{k} عدد الاعضاء ↢ ( {na(count)} )\n{k} عدد المشرفين ↢ ( {na(admins)} )\n"
            f"{k} عدد المحظورين ↢ ( {na(kicked)} )\n{k} الرابط ↢ {link} ")
    path = None
    try:
        if m.chat.photo:
            path = c.download_media(m.chat.photo.big_file_id)
    except Exception as e:
        print(f"jk69 group photo: {type(e).__name__}: {e}", flush=True)
    try:
        if path:
            m.reply_photo(path, caption=text)
        else:
            m.reply(text, disable_web_page_preview=True)
    except Exception as e:
        print(f"jk69 group reply: {type(e).__name__}: {e}", flush=True)
        try:
            m.reply(text, disable_web_page_preview=True)
        except Exception:
            pass
    finally:
        if path:
            try:
                _os.remove(path)
            except Exception:
                pass
    m.stop_propagation()


# ---- اسماء الاوامر في القائمة = اسماء الاوامر في الكود ----
# القائمة مكتوب فيها «المالكيين» و«المالكيين الاساسيين» والكود (07/05 مختومين) بيقارن بـ «المالكين».
# handler مبكر بيحوّل النص للصيغة الاصلية وبيسيب الرسالة تكمل (من غير stop_propagation).
_JK69_ALIASES = {
    "المالكيين الاساسيين": "المالكين الاساسيين",
    "المالكيين الأساسيين": "المالكين الاساسيين",
    "المالكين الأساسيين": "المالكين الاساسيين",
    "المالكيين": "المالكين",
    "مسح المالكيين الاساسيين": "مسح المالكين الاساسيين",
    "مسح المالكيين": "مسح المالكين",
    "الادمنية": "الادمنيه",
    "الإدمنيه": "الادمنيه",
    "الإدمنية": "الادمنيه",
    "قائمة المنع": "قائمه المنع",
    "تغيير رتبة": "تغيير رتبه",
    "المجموعة": "المجموعه",
    "الساعة": "الساعه",
}


def jk69_canonical(text):
    t = " ".join(str(text or "").replace("ـ", "").split())
    prefix = ""
    try:
        nm = get_bot_name()
        if nm and t.startswith(nm + " "):
            prefix, t = nm + " ", t[len(nm) + 1:].strip()
    except Exception:
        pass
    new = _JK69_ALIASES.get(t)
    return (prefix + new) if new else None


@app.on_message(filters.text & filters.group, group=-3961)
def jk69_alias(c, m):
    try:
        new = jk69_canonical(m.text)
        if new:
            m.text = new
    except Exception as e:
        print(f"jk69 alias: {type(e).__name__}: {e}", flush=True)


# ---- «معلوماتي» : النسخة القديمة (08_menus) كانت بتفشل لو مفيش عداد رسايل، وبتكتب «تفاعل صفر» دايما،
#      وبتكتب «مافي يوزر» حتى لو العضو عنده يوزر ----
def _jk69_int(key):
    try:
        v = r.get(key)
        return int(v) if v else 0
    except Exception:
        return 0


def _jk69_tier(n):
    for limit, label in ((10000, "كنق التلي"), (5000, "اسطورة التفاعل"), (2500, "متفاعل"),
                         (750, "تفاعل متوسط"), (500, "يجي منك"), (50, "شد حيلك")):
        if n > limit:
            return label
    return "تفاعل صفر"


@app.on_message(filters.text & filters.group, group=-406)
def jk69_my_info(c, m):
    if not m.from_user:
        return
    t = (m.text or "").strip()
    try:
        nm = get_bot_name()
        if nm and t.startswith(nm + " "):
            t = t[len(nm) + 1:].strip()
    except Exception:
        pass
    if t != "معلوماتي":
        return
    cid, uid = m.chat.id, m.from_user.id
    try:
        if r.get(f"{uid}:mute:{cid}{hmshelp}") or r.get(f"{uid}:mute:{hmshelp}") \
                or (r.get(f"{cid}:mute:{hmshelp}") and not admin_pls(uid, cid)):
            return
        if isLockCommand(uid, cid, t):
            return
    except Exception:
        pass
    k = jk_k()
    msgs = _jk69_int(f"{hmshelp}{cid}:TotalMsgs:{uid}")
    edits = _jk69_int(f"{cid}:TotalEDMsgs:{uid}{hmshelp}")
    names = []
    if getattr(m.from_user, "username", None):
        names.append(f"@{m.from_user.username}")
    for u in (getattr(m.from_user, "usernames", None) or []):
        un = getattr(u, "username", None)
        if un and f"@{un}" not in names:
            names.append(f"@{un}")
    username = " ".join(names) if names else "مافي يوزر"
    try:
        rank = get_rank(uid, cid)
    except Exception:
        rank = "عضو"
    text = (f"⚘ المعلومات\n❁ الاسم ↼ {m.from_user.mention}\n❁ اليوزر ↼ {username}\n❁ الايدي  ↼ {uid}\n"
            f"❁ الرتبه ↼ {rank}\n┄─┅═ـ═┅─┄\n⚘ احصائيات الرسايل\n❁ الرسايل ↼ {msgs}\n"
            f"❁ التعديل ↼ {edits}\n❁ التفاعل ↼ {_jk69_tier(msgs)}\n")
    try:
        m.reply(text)
    except Exception as e:
        print(f"jk69 my info: {type(e).__name__}: {e}", flush=True)
    m.stop_propagation()


# ---- رسالة «مفيش حساب مساعد» (13_assistant_player مختوم فالدالة بتتعرف تاني هنا) ----
def jk_assist_unavailable_text():
    """رسالة دقيقة: الحساب غير مضاف، أو مضاف لكن تعذر تشغيله."""
    return "- لا يوجد حساب مساعد في البوت ⚡."


# ---- كارت التشغيل: زر الاسم الازرق يفتح بروفايل مبرمج السورس مباشر من غير سهم ↗ ----
# (13_assistant_player مختوم فالدالة بتتعرف تاني هنا. لو تليجرام رفض tg://user بيتحول تلقائي لـ t.me/V_SA0)
def jk_player_rows(cid):
    # الالوان: primary = ازرق ، danger = احمر ، success = اخضر
    return [
        [("▷", "cb", f"jkc:resume:{cid}", "primary"), ("II", "cb", f"jkc:pause:{cid}", "primary"),
         ("↻", "cb", f"jkc:replay:{cid}", "danger"),
         ("▷I", "cb", f"jkc:skip:{cid}", "primary"), ("▢", "cb", f"jkc:stop:{cid}", "primary")],
        [("- SoURCe .", "url", jk_chan_url(), "danger"), ("- Group .", "url", jk_group_url(), "danger")],
        [(SOURCE_DEV_NAME, "url", f"tg://user?id={PROGRAMMER_ID}", "primary")],
        [(", aDd Me To Your Group .", "url", jk_add_url(), "success")],
    ]


# ---- كارت التشغيل: اسم الطالب (Requested by) أزرق ويفتح شات الشخص اللي شغّل ----
# jk_sender_name بترجّع نفس النص العادي زي الاول (فالسجلات والرسايل التانية ما تتأثرش) لكن معاه uid،
# و jk_announce بتحوّل الاسم لرابط tg://user?id= وقت عرض الكارت بس.
class _Jk69By(str):
    uid = None


def jk_sender_name(m):
    """اسم الطالب (نص عادي مهروب) ومعاه ايدي صاحبه لو شخص."""
    try:
        if m.from_user:
            u = m.from_user
            nm = " ".join(x for x in (u.first_name, u.last_name) if x) or u.username or str(u.id)
            out = _Jk69By(_html.escape(nm))
            out.uid = int(u.id)
            return out
        if m.sender_chat:
            return _html.escape(m.sender_chat.title or "Channel")
    except Exception:
        pass
    return _html.escape(m.chat.title or "Channel")


def jk_announce(cid, item, reply_to=None, to=None):
    by = item.get("by")
    uid = getattr(by, "uid", None)
    shown = False
    if uid:
        item["by"] = f'<a href="tg://user?id={int(uid)}">{str(by)}</a>'
        shown = True
    try:
        res = _dv_orig_announce(cid, item, reply_to=reply_to, to=to)
    finally:
        if shown:
            item["by"] = by
    try:
        if _dv_val(f"{hmshelp}:PlayLog"):
            Thread(target=_dv_log_play, args=(cid, item), daemon=True).start()
    except Exception:
        pass
    return res
