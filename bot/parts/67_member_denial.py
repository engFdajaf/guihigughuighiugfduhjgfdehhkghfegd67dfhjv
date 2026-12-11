# -*- coding: utf-8 -*-
"""اي عضو عادي يكتب امر ادارة (حظر / طرد / كتم / تقييد / الغاء ...) في الجروب بيشوف:
«انت لا تملك الصلاحيه لفعل هذا ✨» — حتى لو ما ردش على رسالة (او كتب الامر ناقص).

قبل كده الاوامر دي كانت بتتجاهل بصمت لو مفيش رد او مفيش @يوزر/ايدي، لانها مبنية على
`text == "حظر" and m.reply_to_message`. هنا handler مبكر بيرد بالرفض لغير المسموح لهم بس،
ومن عنده الصلاحية الرسالة بتكمل لباقي المعالجات زي ما هي (من غير اي تغيير).

الرسالة بتتحول تلقائي للينك الازرق على البوت من 64_no_permission_link (نفس النص بالظبط).
المستويات زي الاوامر الاصلية: الادمن وفوق (admin_pls)، والحظر/الغاء الحظر/مسح المحظورين = ban_pls (الادمن اللي معاه صلاحية الحظر وفوق).
"""
import re as _d67_re

JK67_TEXT = "انت لا تملك الصلاحيه لفعل هذا ✨"

# الامر ← المستوى المطلوب: "admin" او "mod"
JK67_COMMANDS = {
    "حظر": "ban", "احظر": "ban", "طرد": "admin", "اطرد": "admin",
    "تقييد": "admin", "تقيد": "admin", "قيد": "admin",
    "الغاء الحظر": "ban", "الغاء حظر": "ban", "رفع الحظر": "ban",
    "الغاء التقييد": "admin", "الغاء تقييد": "admin", "رفع القيود": "admin",
    "مسح المحظورين": "ban", "مسح المقيدين": "admin", "طرد البوتات": "admin",
    "كتم": "admin", "اكتم": "admin", "الغاء الكتم": "admin", "رفع الكتم": "admin",
}
_JK67_SORTED = sorted(JK67_COMMANDS, key=len, reverse=True)
_JK67_ARG = _d67_re.compile(r"(?:@[A-Za-z][A-Za-z0-9_]{3,}|\d{5,})")


def jk67_normalize(text):
    t = str(text or "").replace("ـ", "").replace("\u200b", "")
    t = t.translate(str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي"}))
    t = " ".join(t.split())
    try:
        for prefix in (str(get_bot_name() or "").strip(), str(globals().get("botUsername") or "").strip().lstrip("@")):
            for p in (prefix, "@" + prefix):
                if prefix and t.lower().startswith(p.lower() + " "):
                    return t[len(p):].strip()
    except Exception:
        pass
    return t


def jk67_level(text):
    """مستوى الامر ("admin" / "mod") لو النص هو الامر لوحده او الامر + @يوزر/ايدي، والا None."""
    t = jk67_normalize(text)
    for cmd in _JK67_SORTED:
        if t == cmd:
            return JK67_COMMANDS[cmd]
        if t.startswith(cmd + " ") and _JK67_ARG.fullmatch(t[len(cmd) + 1:].strip()):
            return JK67_COMMANDS[cmd]
    return None


def jk67_allowed(uid, cid, level):
    try:
        return bool(ban_pls(uid, cid) if level == "ban" else admin_pls(uid, cid) if level == "admin" else mod_pls(uid, cid))
    except Exception:
        return True            # لو الفحص نفسه فشل مانحجبش حد غلط


@app.on_message(filters.group & filters.text, group=-3955)
def jk67_denial(c, m):
    try:
        if not m.from_user or getattr(m.from_user, "is_bot", False):
            return
        level = jk67_level(m.text)
        if not level or jk67_allowed(m.from_user.id, m.chat.id, level):
            return
        m.reply(JK67_TEXT, quote=True)
        m.stop_propagation()
    except Exception as e:
        if type(e).__name__ == "StopPropagation":
            raise
        print(f"jk67 denial: {type(e).__name__}: {e}", flush=True)
