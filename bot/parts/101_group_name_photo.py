# -*- coding: utf-8 -*-
"""تعيين اسم / تعيين صوره للمجموعة — بنفس خطوات البوت التاني (كوبرا).

  تعيين صوره    بالرد على صورة  -> البوت يغيّر صورة المجموعة       «تم تعيين الصورة بنجاح ✨»
                من غير رد      -> «قم بالرد علي صورة»
  تعيين اسم                     -> «ارسل الاسم الجديد» ، والرسالة الجاية من نفس الشخص هي الاسم الجديد
                                   «تم تعيين الاسم بنجاح ✨»   (الغاء = يلغي)

  • الصلاحيات: أي ادمن وفوق (مبرمج السورس والمطورين كمان). العضو العادي: «انت لا تملك الصلاحيه لفعل هذا ✨».
  • البوت لازم يكون واخد صلاحية «تغيير معلومات المجموعة» (can_change_info)، وإلا هو اللي يرد على نفسه:
    «انا لا امتلك الصلاحيات الكافيه للقيام بذلك ✨» (لينك ازرق على البوت).
  • اسم البوت قبل الامر شغال («لولا تعيين اسم»). المحادثة لازم تكمل في خلال دقيقتين.
"""
import os as _g101_os
import time as _g101_time
import re as _g101_re
import tempfile as _g101_tmp
import threading as _g101_th

JK101_STATE_TTL = 120
JK101_MAX_TITLE = 128
JK101_NEED_PHOTO = "قم بالرد علي صورة"
JK101_ASK_NAME = "ارسل الاسم الجديد"
JK101_NAME_OK = "تم تعيين الاسم بنجاح ✨"
JK101_PHOTO_OK = "تم تعيين الصورة بنجاح ✨"
JK101_CANCELLED = "تم الالغاء"
JK101_TOO_LONG = f"الاسم طويل، لازم يكون اقل من {JK101_MAX_TITLE} حرف ✨"
JK101_FAILED = "حصل خطأ مؤقت وانا بغير الاسم، جرب تاني ✨"
JK101_USER_DENY = "انت لا تملك الصلاحيه لفعل هذا ✨"
JK101_BOT_DENY = "انا لا امتلك الصلاحيات الكافيه للقيام بذلك ✨"

JK101_NAME_CMDS = {"تعيين اسم", "تعين اسم", "تعيين اسم المجموعه", "تعيين اسم المجموعة", "تعين اسم المجموعه"}
JK101_PHOTO_CMDS = {"تعيين صوره", "تعيين صورة", "تعين صوره", "تعين صورة", "تعيين صوره المجموعه",
                    "تعيين صورة المجموعة", "تعيين صورة المجموعه"}


def jk101_clean(text):
    """النص بعد شيل اسم البوت من الاول وتوحيد المسافات."""
    t = " ".join(str(text or "").replace("ـ", "").split())
    try:
        nm = str(get_bot_name() or "").strip()
        if nm and t.startswith(nm + " "):
            t = t[len(nm) + 1:].strip()
    except Exception:
        pass
    return t


def jk101_kind(text):
    t = jk101_clean(text)
    if t in JK101_NAME_CMDS:
        return "name"
    if t in JK101_PHOTO_CMDS:
        return "photo"
    return None


def jk101_state_key(cid, uid):
    return f"{cid}:setTitle:{uid}:{hmshelp}"


def jk101_bot_can_change_info(c, cid):
    """True / False، او None لو تيليجرام ما ردش (مش بنحجب)."""
    try:
        gm = c.get_chat_member(cid, c.me.id)
    except Exception as e:
        print(f"jk101 bot rights: {type(e).__name__}: {e}", flush=True)
        return None
    if gm.status == ChatMemberStatus.OWNER:
        return True
    if gm.status == ChatMemberStatus.ADMINISTRATOR:
        return bool(getattr(getattr(gm, "privileges", None), "can_change_info", False))
    return False


JK101_PERM_NAMES = ("chatadminrequired", "chatwriteforbidden", "chatadmininviterequired", "usernotparticipant",
                    "channelprivate", "chatrestricted", "rightforbidden", "forbidden")
JK101_PERM_WORDS = ("not enough rights", "need to be an administrator", "administrator rights", "chat_admin_required",
                    "right_forbidden", "have no rights", "not an administrator", "bot is not a member", "kicked",
                    "can't be changed", "not_participant")
JK101_SAME_WORDS = ("not modified", "not_modified", "chat_not_modified", "title is not modified")


def jk101_classify(e):
    """«ok» (الاسم اصلا نفس الاسم) / «perm» (مفيش صلاحية فعلا) / «flood» / «other» — ما بنقولش «لا املك الصلاحيه» على اي خطأ."""
    name = type(e).__name__.lower()
    text = (name + " " + str(e)).lower()
    if any(w in text for w in JK101_SAME_WORDS) or "notmodified" in name:
        return "ok"
    if name == "floodwait" or "flood" in name:
        return "flood"
    if any(n in name for n in JK101_PERM_NAMES) or any(w in text for w in JK101_PERM_WORDS):
        return "perm"
    return "other"


def jk101_bot_fail(m, kind):
    """kind == perm -> «لا املك الصلاحيه»، غير كده رسالة خطأ مؤقت (من غير ما نكدّب ونقول مفيش صلاحية)."""
    if kind == "perm":
        return jk101_bot_deny(m)
    return m.reply(JK101_FAILED, quote=True)


def jk101_api_title(cid, title):
    """محاولة تانية بـ Bot API مباشرة (من غير كاش بيرز بايروجرام) وبترجّع (kind, تفاصيل)."""
    fn = globals().get("jk_promo_api")
    if not fn:
        return "other", "no api helper"
    res, err = fn("setChatTitle", {"chat_id": cid, "title": title}, tries=2)
    if err is None:
        return "ok", ""
    low = str(err).lower()
    if any(w in low for w in JK101_SAME_WORDS):
        return "ok", ""
    if any(w in low for w in JK101_PERM_WORDS):
        return "perm", str(err)
    return "other", str(err)


def jk101_bot_deny(m):
    uname = str(globals().get("botUsername") or "").lstrip("@")
    if uname:
        return m.reply(f'<a href="https://t.me/{uname}">{JK101_BOT_DENY}</a>', quote=True,
                       parse_mode=_enums.ParseMode.HTML, disable_web_page_preview=True)
    return m.reply(JK101_BOT_DENY, quote=True)


def jk101_is_admin_fast(uid, cid):
    """الادمن المسجّل عندنا بيعدّي فورا من غير سؤال تيليجرام (تنزيله بيتعرف من حدث تغيير الاشراف ومن التحقق الخلفي)؛
    اللي مش مسجّل بنسأل عنه فعلا (ادمن اتعمل لسه ومش مسجّل)."""
    orig = globals().get("_jk49_orig_admin_pls")
    if orig:
        try:
            if orig(uid, cid):
                return True
        except Exception:
            pass
    return admin_pls(uid, cid)


def jk101_gate(c, m):
    """True لو لازم نوقف (اترد على اللي كتب الامر)، False لو يكمل."""
    if not jk101_is_admin_fast(m.from_user.id, m.chat.id):
        m.reply(JK101_USER_DENY, quote=True)            # 64 بيحوّلها للينك ازرق على البوت
        return True
    return False


# سرعة الرد: صلاحية البوت «تغيير المعلومات» بتتخزن، والرد بيمشي فورا على المخزّن (من غير رحلة لتيليجرام قبل الرد).
# المخزّن «موجود» بس هو اللي بيتصدّق (والتحديث بيتم في الخلفية)؛ لو مفيش صلاحية بنسأل تيليجرام فعلا
# عشان لو الادمن لسه رفع البوت وجرب تاني ما يتعطلش. وفشل التنفيذ الفعلي لسه بيرجّع «لا املك الصلاحيه».
JK101_RIGHTS_TTL = 300      # اقصى عمر للمخزّن
JK101_RIGHTS_FRESH = 20     # اقدم من كده بيتجدد في الخلفية
_JK101_RIGHTS = {}
_JK101_RIGHTS_BUSY = set()


def jk101_rights_refresh(c, cid):
    try:
        val = jk101_bot_can_change_info(c, cid)
        if val is None:
            return
        _JK101_RIGHTS[cid] = (val, _g101_time.time())
    finally:
        _JK101_RIGHTS_BUSY.discard(cid)


def jk101_bot_can_fast(c, cid):
    """True/False/None زي jk101_bot_can_change_info لكن من غير انتظار لما نعرف انه عنده الصلاحية."""
    hit = _JK101_RIGHTS.get(cid)
    now = _g101_time.time()
    if hit and hit[0] is True and now - hit[1] < JK101_RIGHTS_TTL:
        if now - hit[1] >= JK101_RIGHTS_FRESH and cid not in _JK101_RIGHTS_BUSY:
            _JK101_RIGHTS_BUSY.add(cid)
            _g101_th.Thread(target=jk101_rights_refresh, args=(c, cid), daemon=True).start()
        return True
    val = jk101_bot_can_change_info(c, cid)
    if val is not None:
        _JK101_RIGHTS[cid] = (val, now)
    return val


def jk101_bot_gate(c, m):
    if jk101_bot_can_fast(c, m.chat.id) is False:
        jk101_bot_deny(m)
        return True
    return False


def jk101_set_photo(c, m):
    rep = m.reply_to_message
    if not rep or not getattr(rep, "photo", None):
        m.reply(JK101_NEED_PHOTO, quote=True)
        return
    if jk101_bot_gate(c, m):
        return
    path = None
    try:
        path = c.download_media(rep.photo.file_id, file_name=_g101_os.path.join(_g101_tmp.gettempdir(), f"jk101_{m.chat.id}_{m.id}.jpg"))
        c.set_chat_photo(m.chat.id, photo=path)
        m.reply(JK101_PHOTO_OK, quote=True)
    except Exception as e:
        kind = jk101_classify(e)
        if kind == "perm":
            _JK101_RIGHTS.pop(m.chat.id, None)
        print(f"jk101 set photo: {type(e).__name__}: {e} -> {kind}", flush=True)
        jk101_bot_fail(m, "perm" if kind == "perm" else "other")
    finally:
        if path:
            try:
                _g101_os.remove(path)
            except Exception:
                pass


def jk101_apply_title(c, m, title):
    title = str(title or "").strip()
    if not title:
        return False
    if len(title) > JK101_MAX_TITLE:
        m.reply(JK101_TOO_LONG, quote=True)
        return True
    if jk101_bot_gate(c, m):
        return True
    kind = "ok"
    try:
        c.set_chat_title(m.chat.id, title)
    except Exception as e:
        kind = jk101_classify(e)
        if kind == "perm":
            _JK101_RIGHTS.pop(m.chat.id, None)
        print(f"jk101 set title: {type(e).__name__}: {e} -> {kind}", flush=True)
        if kind == "flood":
            try:
                _g101_time.sleep(min(int(getattr(e, "value", 3) or 3), 20) + 1)
                c.set_chat_title(m.chat.id, title)
                kind = "ok"
            except Exception as e2:
                kind = jk101_classify(e2)
                print(f"jk101 set title retry: {type(e2).__name__}: {e2} -> {kind}", flush=True)
        if kind in ("other", "flood"):               # بايروجرام فشل بسبب غير الصلاحيات: نجرب Bot API ونشوف السبب الحقيقي
            kind, detail = jk101_api_title(m.chat.id, title)
            print(f"jk101 set title via Bot API: {kind} {detail}", flush=True)
    if kind == "ok":
        m.reply(JK101_NAME_OK, quote=True)
    else:
        jk101_bot_fail(m, kind)
    return True


@app.on_message(filters.group & filters.text, group=-3945)
def jk101_group(c, m):
    try:
        if not m.from_user or getattr(m.from_user, "is_bot", False):
            return
        cid, uid = m.chat.id, m.from_user.id
        key = jk101_state_key(cid, uid)

        # الخطوة التانية: الرسالة اللي بعد «تعيين اسم» هي الاسم الجديد
        if r.get(key):
            r.delete(key)
            text = " ".join(str(m.text or "").split())
            if jk101_clean(text) == "الغاء":
                m.reply(JK101_CANCELLED, quote=True)
            else:
                jk101_apply_title(c, m, str(m.text or ""))
            m.stop_propagation()
            return

        kind = jk101_kind(m.text)
        if not kind:
            return
        if jk101_gate(c, m):
            m.stop_propagation()
            return
        if kind == "photo":
            jk101_set_photo(c, m)
        else:
            if jk101_bot_gate(c, m):
                m.stop_propagation()
                return
            r.set(key, 1, ex=JK101_STATE_TTL)
            m.reply(JK101_ASK_NAME, quote=True)
        m.stop_propagation()
    except Exception as e:
        if type(e).__name__ == "StopPropagation":
            raise
        print(f"jk101 group name/photo: {type(e).__name__}: {e}", flush=True)
