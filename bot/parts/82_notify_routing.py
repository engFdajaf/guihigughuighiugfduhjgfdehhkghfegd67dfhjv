# -*- coding: utf-8 -*-
"""اشعارات المطور: توصل في جروب التخزين/المطور وفي خاص المالك (الافتراضي الاتنين)، والمطور يختار.

  • جروب التخزين: الاشعار بشكله القديم ومعاه الزر. الخاص: بالشكل الجديد من غير زر.
  • اشعار «تم تفعيل البوت بمجموعة جديدة» في الخاص بالشكل الجديد:
        تم تفعيل محادثة جديدة تلقائياً واصبحت N محادثة
        New Group : اسم المجموعة
        Id : -100...
        By : اسم اللي فعّل
  • مكان الوصول (مفتاح `{bot}:NotifyDest`): both (الافتراضي) / private / group
        اشعارات الخاص    -> الخاص بس
        اشعارات الجروب   -> جروب التخزين/المطور بس
        اشعارات الاثنين  -> الاتنين
    الاوامر لمالك البوت / مبرمج السورس، بتشتغل في الخاص وفي الجروبات.

00_core و07 مختومين بالحقوق فمش بنعدّل فيهم: بنلف jk_dev_notify / jk_dev_notify_async من فوق (نفس مساحة التشغيل).
"""
import re as _nr_re

JK82_DEST_KEY = f"{hmshelp}:NotifyDest"
JK82_DESTS = {"اشعارات الخاص": "private", "اشعارات الجروب": "group", "اشعارات الاثنين": "both"}
JK82_DEST_REPLY = {
    "private": "✅ الاشعارات هتوصلك في الخاص بس",
    "group": "✅ الاشعارات هتوصل في جروب التخزين بس",
    "both": "✅ الاشعارات هتوصل في الخاص وفي جروب التخزين",
}
_JK82_ACT_MARK = "تم تفعيل البوت بمجموعة جديدة"
_JK82_orig_notify = jk_dev_notify
_JK82_orig_notify_async = jk_dev_notify_async


def jk82_dest():
    try:
        v = r.get(JK82_DEST_KEY)
        if isinstance(v, bytes):
            v = v.decode("utf-8", "ignore")
        v = str(v or "").strip()
    except Exception:
        v = ""
    return v if v in ("private", "group", "both") else "both"


def jk82_link(text, markup=None):
    """لينك المجموعة: زر الاشعار (رابط الدعوة) او يوزر المجموعة العام. وإلا ""."""
    try:
        for row in getattr(markup, "inline_keyboard", None) or []:
            for b in row:
                if getattr(b, "url", None):
                    return str(b.url)
    except Exception:
        pass
    mt = _nr_re.search(r"يوزر المجموعة\s*:\s*@([A-Za-z][A-Za-z0-9_]{3,})", text or "")
    return f"https://t.me/{mt.group(1)}" if mt else ""


def jk82_format(text, markup=None):
    """يحوّل نص اشعار التفعيل القديم للشكل الجديد (اسم المجموعة لينك ازرق). اي نص تاني يرجع زي ما هو."""
    try:
        if _JK82_ACT_MARK not in (text or ""):
            return text
        by = _nr_re.search(r"من「\s*(.+?)\s*」", text)
        title = _nr_re.search(r"اسم المجموعة\s*:\s*(.*)", text)
        cid = _nr_re.search(r"ايدي المجموعة\s*:\s*`?(-?\d+)`?", text)
        count = _nr_re.search(r"عدد المجموعات الآن\s*:\s*(\d+)", text)
        if not (by and title and cid):
            return text
        n = count.group(1) if count else "1"
        name = title.group(1).strip()
        url = jk82_link(text, markup)
        if url:
            name = "[" + name.replace("[", "(").replace("]", ")") + f"]({url})"
        return (f"تم تفعيل محادثة جديدة تلقائياً واصبحت {n} محادثة\n"
                f"New Group : {name}\n"
                f"Id : `{cid.group(1)}`\n"
                f"By : {by.group(1)}")
    except Exception as e:
        print(f"jk82 format: {type(e).__name__}: {e}", flush=True)
        return text


def _jk82_private_id():
    try:
        return int(jk_owner_id())
    except Exception:
        return 0


def jk_dev_notify(c, text, **kw):
    dest = jk82_dest()
    ok = False
    if dest in ("group", "both"):
        ok = bool(_JK82_orig_notify(c, text, **kw))
    if dest in ("private", "both"):
        uid = _jk82_private_id()
        if uid:
            try:
                pkw = {k: v for k, v in kw.items() if k != "reply_markup"}
                pkw.setdefault("disable_web_page_preview", True)
                c.send_message(uid, jk82_format(text, kw.get("reply_markup")), **pkw)
                ok = True
            except Exception as e:
                print(f"jk82 private notify: {type(e).__name__}: {str(e)[:120]}", flush=True)
    return ok


async def jk_dev_notify_async(c, text, **kw):
    dest = jk82_dest()
    ok = False
    if dest in ("group", "both"):
        ok = bool(await _JK82_orig_notify_async(c, text, **kw))
    if dest in ("private", "both"):
        uid = _jk82_private_id()
        if uid:
            try:
                pkw = {k: v for k, v in kw.items() if k != "reply_markup"}
                pkw.setdefault("disable_web_page_preview", True)
                await c.send_message(uid, jk82_format(text, kw.get("reply_markup")), **pkw)
                ok = True
            except Exception as e:
                print(f"jk82 private notify: {type(e).__name__}: {str(e)[:120]}", flush=True)
    return ok


@app.on_message(filters.text, group=-1700)
def jk82_set_dest(c, m):
    try:
        t = (m.text or "").strip()
        if t not in JK82_DESTS or not m.from_user:
            return
        if not devp_pls(m.from_user.id, m.chat.id):
            return
        r.set(JK82_DEST_KEY, JK82_DESTS[t])
        m.reply(JK82_DEST_REPLY[JK82_DESTS[t]], quote=True)
        m.stop_propagation()
    except Exception as e:
        if type(e).__name__ == "StopPropagation":
            raise
        print(f"jk82 set dest: {type(e).__name__}: {e}", flush=True)
