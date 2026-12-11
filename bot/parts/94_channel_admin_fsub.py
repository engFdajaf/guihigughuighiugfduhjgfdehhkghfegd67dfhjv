# -*- coding: utf-8 -*-
"""الاشتراك الاجباري لادمن القناة: اي ادمن يستخدم البوت في قناة لازم يكون مشترك في قناة السورس الاول.

الفكرة: لما ادمن ينشر في القناة امر للبوت («بوت» / «شغل» / «تشغيل» / «فيد» / «بحث» او اي نظام شغال في القنوات):
  * لو مشترك في قنوات الاشتراك الاجباري -> البوت يشتغل معاه عادي.
  * لو مش مشترك -> البوت مبينفذش الامر، ويرد برسالة الاشتراك (نفس نص النافذة) وتحتها زرار القناة،
    والرسالة بتتمسح لوحدها بعد دقيقة.
اعضاء القناة العاديين (غير الادمنية) مش بيتطلب منهم اشتراك عند ضغط ازرار قائمة التشغيل (شوف 70).

ملحوظة: منشور القناة مش بيبعت ايدي الادمن اللي نشره، فبنعرفه كده:
  1. لو القناة مفعّل فيها «توقيع المنشورات» (author_signature) بنطابق الاسم/اللقب مع ادمنية القناة ونفحص هو بالذات.
  2. غير كده بنفحص مالك القناة.
  3. لو مالك القناة مش ظاهر في قايمة الادمنية: ينفذ لو اي ادمن (غير بوت) مشترك.
المطور / مبرمج السورس معفيين. لو التحقق نفسه فشل (تيليجرام رفض) البوت مبيمنعش حاجة.
ملف مستقل غير محمي بختم الحقوق.
"""
import threading as _c94_th
import time as _c94_tm

CH94_PROMPT_GAP = 10          # ثواني بين رسالتين اشتراك في نفس القناة
CH94_PROMPT_TTL = 60          # الرسالة بتتمسح بعد كام ثانية
CH94_ADMIN_TTL = 60           # كاش قايمة ادمنية القناة

CH94_ADMINS = {}              # chat_id -> (انتهاء الكاش، [(user, status, custom_title)])
CH94_LAST = {}                # chat_id -> وقت اخر رسالة اشتراك
_CH94_LOCK = _c94_th.Lock()


def ch94_admins(c, cid):
    """ادمنية القناة (غير البوتات) بالكاش. None لو تيليجرام رفض."""
    now = _c94_tm.time()
    hit = CH94_ADMINS.get(cid)
    if hit and hit[0] > now:
        return hit[1]
    try:
        out = []
        for mem in c.get_chat_members(cid, filter=_enums.ChatMembersFilter.ADMINISTRATORS):
            u = getattr(mem, "user", None)
            if not u or getattr(u, "is_bot", False):
                continue
            out.append((u, mem.status, (getattr(mem, "custom_title", None) or "").strip()))
    except Exception as e:
        print(f"ch94 admins: {type(e).__name__}: {e}", flush=True)
        return None
    if len(CH94_ADMINS) > 2000:
        CH94_ADMINS.clear()
    CH94_ADMINS[cid] = (now + CH94_ADMIN_TTL, out)
    return out


def ch94_candidates(admins, signature):
    """ايديهات الادمنية اللي لازم يكونوا مشتركين (اي واحد منهم يكفي لو اكتر من واحد)."""
    sig = (signature or "").strip().lower()
    if sig:
        for u, _st, title in admins:
            names = {(u.first_name or "").strip().lower(),
                     f"{u.first_name or ''} {u.last_name or ''}".strip().lower(),
                     title.lower()}
            names.discard("")
            if sig in names:
                return [u.id]
    for u, st, _title in admins:
        if st == _enums.ChatMemberStatus.OWNER:
            return [u.id]
    return [u.id for u, _st, _title in admins]


def ch94_missing(c, m):
    """القنوات الناقصة للادمن اللي نشر. [] = مسموح له (او تعذر التحقق)."""
    cid = m.chat.id
    admins = ch94_admins(c, cid)
    if not admins:
        return []
    ids = ch94_candidates(admins, getattr(m, "author_signature", None))
    first = None
    for uid in ids:
        if fs_exempt(uid):
            return []
        miss = fs_missing(c, uid)
        if not miss:
            return []
        if first is None:
            first = miss
    return first or []


def _ch94_delete_later(c, cid, mid):
    def run():
        _c94_tm.sleep(CH94_PROMPT_TTL)
        try:
            c.delete_messages(cid, mid)
        except Exception:
            pass
    _c94_th.Thread(target=run, daemon=True).start()


def ch94_prompt(c, m, missing):
    cid = m.chat.id
    now = _c94_tm.time()
    with _CH94_LOCK:
        if now - CH94_LAST.get(cid, 0) < CH94_PROMPT_GAP:
            return
        CH94_LAST[cid] = now
    sent = None
    try:
        sent = m.reply(fs_text(missing), quote=True, reply_markup=fs_markup(missing),
                       disable_web_page_preview=True)
    except Exception as e:
        print(f"ch94 prompt: {type(e).__name__}: {e}", flush=True)
        links = "\n".join(str(x.get("link") or "") for x in missing if x.get("link"))
        try:
            sent = m.reply(fs_text(missing) + (("\n" + links) if links else ""), quote=True,
                           disable_web_page_preview=True)
        except Exception as e2:
            print(f"ch94 prompt (plain): {type(e2).__name__}: {e2}", flush=True)
    if sent is not None:
        _ch94_delete_later(c, sent.chat.id, sent.id)


@app.on_message(filters.channel & filters.text, group=-1000000000000000001)
def ch94_channel_guard(c, m):
    block = False
    try:
        if getattr(m, "edit_date", None) or not fs_enabled():
            return
        text = (getattr(m, "text", None) or "").strip()
        if not text or not fs_is_group_command(text, m):
            return                                         # منشور عادي: مبنلمسوش
        missing = ch94_missing(c, m)
        if not missing:
            return
        ch94_prompt(c, m, missing)
        block = True
    except Exception as e:
        if type(e).__name__ == "StopPropagation":
            raise
        print(f"ch94 channel guard: {type(e).__name__}: {e}", flush=True)
        return
    if block:
        m.stop_propagation()
