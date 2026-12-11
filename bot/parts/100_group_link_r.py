# -*- coding: utf-8 -*-
"""«ر» = رابط الجروب (زي البوت التاني).

لما حد يكتب «ر» (او «اسم_البوت ر») في جروب، البوت يرد عليه بالرابط نفسه (من غير تنسيق) فيظهر
بمعاينة الجروب (اسم + وصف + صورة) زي بوت تشغيل الاغاني.

  • جروب عام (ليه يوزر): https://t.me/<اليوزر>
  • جروب خاص: رابط الدعوة الاساسي لو موجود، وإلا البوت بيعمل واحد (لو معاه صلاحية «دعوة المستخدمين»)
  • «تعطيل الرابط» بيقفل الامر زي «الرابط» بالظبط (من غير رد)
  • لو البوت مش قادر يجيب رابط: «لا املك الصلاحيه لفعل هذا ✨» (لينك ازرق على البوت زي رسائل البوت التانية)
الاوامر القديمة («الرابط» / «انشاء رابط» في 03) زي ما هي.
"""

JK100_FAIL_TEXT = "لا املك الصلاحيه لفعل هذا ✨"


def jk100_is_cmd(text):
    t = " ".join(str(text or "").split())
    if not t:
        return False
    try:
        nm = str(get_bot_name() or "").strip()
        if nm and t.startswith(nm + " "):
            t = t[len(nm) + 1:].strip()
    except Exception:
        pass
    return t == "ر"


def jk100_link(c, chat):
    """رابط الجروب او None. (اليوزر العام الاول، بعدين رابط الدعوة الاساسي، بعدين رابط جديد)."""
    username = str(getattr(chat, "username", "") or "").lstrip("@")
    if username:
        return f"https://t.me/{username}"
    link = getattr(chat, "invite_link", None)
    if not link:
        try:
            link = getattr(c.get_chat(chat.id), "invite_link", None)
        except Exception as e:
            print(f"jk100 get_chat: {type(e).__name__}: {e}", flush=True)
    if not link:
        try:
            link = c.export_chat_invite_link(chat.id)
        except Exception as e:
            print(f"jk100 export link: {type(e).__name__}: {e}", flush=True)
    return str(link) if link else None


@app.on_message(filters.group & filters.text, group=-3940)
def jk100_group_link(c, m):
    try:
        if not m.from_user or getattr(m.from_user, "is_bot", False):
            return
        if not jk100_is_cmd(m.text):
            return
        if r.get(f"{m.chat.id}:disableLINK:{hmshelp}"):
            return
        link = jk100_link(c, m.chat)
        if link:
            m.reply(link, quote=True, disable_web_page_preview=False)
        else:
            uname = str(globals().get("botUsername") or "").lstrip("@")
            if uname:
                m.reply(f'<a href="https://t.me/{uname}">{JK100_FAIL_TEXT}</a>', quote=True,
                        parse_mode=_enums.ParseMode.HTML, disable_web_page_preview=True)
            else:
                m.reply(JK100_FAIL_TEXT, quote=True)
        m.stop_propagation()
    except Exception as e:
        if type(e).__name__ == "StopPropagation":
            raise
        print(f"jk100 group link: {type(e).__name__}: {e}", flush=True)
