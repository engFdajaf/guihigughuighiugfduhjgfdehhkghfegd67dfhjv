# -*- coding: utf-8 -*-
"""فتح / قفل / تفعيل / تعطيل — الاربعة شغالين بنفس شكل البوت التاني (كوبرا / نافا).

قبل: «تفعيل الهمسه» و«تعطيل الهمسه» بس شغالين، و«فتح الهمسه» و«قفل الهمسه» مفيش حد بيرد عليهم.
بعد (لكل خاصية قابلة للتشغيل/الايقاف: الهمسه، التحذير، التيك، شازام، الالعاب، الترجمه ... الخ):

    فتح  X   = تفعيل X   -> «تم فتح X»
    تفعيل X              -> «تم فتح X»      (البوت التاني بيرد «تم فتح» على التفعيل)
    قفل  X   = تعطيل X   -> «تم قفل X»
    تعطيل X              -> «تم تعطيل X»

  * الرد بدون هيدر «من「 الاسم 」» وبنفس الصيغة القصيرة.
  * لو الخاصية متفتحة/متقفلة قبل كده بيرد نفس الرد برضه (من غير رسالة الحالة القديمة).
  * بيقبل «ة» و«ه» (الهمسة = الهمسه) وبيقبل اسم البوت قبل الامر («لولا فتح الهمسه»).
  * اقفال الروابط/الاسائه/الاباحي/التوجيه (فتح/قفل/منع الروابط ...) ليها نظامها بالازرار ومش بتتغير.

الاوامر الاصلية في 03 مش بتتلمس: هنا handler مبكر بيحوّل النص لـ «تفعيل/تعطيل X» (زي 65)
وبيعدّل صيغة الرد على نفس الرسالة بس (بعد ما 90 يشيل الهيدر).
"""
import re as _t99_re

JK99_FEATURES = (
    "اطردني", "افتاري", "الالعاب", "الايدي", "الايدي بالصوره", "الايموجي", "البايو", "البوت الخدمي",
    "البوت بصورة", "التحذير", "التحقق", "الترجمه", "التسليه", "التنظيف", "التيك", "الذكاء الاصطناعي",
    "الرابط", "الردود", "الرفع", "المنشن", "الهمسه", "انطق", "انطقي", "ردود الاعضاء", "ردود المطور", "شازام",
)
# الكتابات البديلة في الكود الاصلي (بعض الخصائص متسجلة بالتاء المربوطة)
JK99_SPELLINGS = {"الترجمه": ("الترجمه", "الترجمة"), "التسليه": ("التسليه", "التسلية")}

JK99_VERB_RE = _t99_re.compile(r"^(فتح|قفل|تفعيل|تعطيل)\s+(\S.*)$", _t99_re.S)
JK99_REPLY_RE = _t99_re.compile(r"^تم\s+(فتح|قفل|تعطيل)\s+(\S.*)$", _t99_re.S)
JK99_WORD = {"فتح": "فتح", "تفعيل": "فتح", "قفل": "قفل", "تعطيل": "تعطيل"}      # الكلمة اللي بتظهر في الرد
JK99_TARGET = {"فتح": "تفعيل", "تفعيل": "تفعيل", "قفل": "تعطيل", "تعطيل": "تعطيل"}  # الامر الاصلي في 03


def jk99_norm(s):
    return " ".join(str(s or "").replace("ـ", "").replace("ة", "ه").split())


JK99_INDEX = {jk99_norm(n): n for n in JK99_FEATURES}


def jk99_is_lock_name(name):
    """اقفال الروابط/الاسائه/... ليها نظام القفل بالازرار (jk_lock_cmd في 14)، منلمسهاش."""
    try:
        locks = JK_LOCKS
    except NameError:
        return False
    return name in locks or jk99_norm(name) in {jk99_norm(x) for x in locks}


def jk99_parse(text):
    """(prefix, verb, feature_as_in_code) لو النص امر فتح/قفل/تفعيل/تعطيل لخاصية معروفة، والا None."""
    t = " ".join(str(text or "").split())
    if not t:
        return None
    prefix = ""
    try:
        nm = get_bot_name()
        if nm and t.startswith(nm + " "):
            prefix, t = nm + " ", t[len(nm) + 1:].strip()
    except Exception:
        pass
    mt = JK99_VERB_RE.match(t)
    if not mt:
        return None
    verb, what = mt.group(1), mt.group(2).strip()
    feature = JK99_INDEX.get(jk99_norm(what))
    if not feature:
        return None
    if verb in ("فتح", "قفل") and jk99_is_lock_name(what):
        return None
    return prefix, verb, feature


def jk99_command(text):
    """النص الجديد اللي المعالجات الاصلية تفهمه + الفعل الاصلي، او None."""
    p = jk99_parse(text)
    if not p:
        return None
    prefix, verb, feature = p
    spell = JK99_SPELLINGS.get(jk99_norm(feature), (feature,))
    return prefix + JK99_TARGET[verb] + " " + spell[0], verb, feature


def jk99_reply_text(text, verb, feature):
    """صيغة الرد بنفس البوت التاني: «تم فتح X» / «تم قفل X» / «تم تعطيل X» (من غير هيدر)."""
    if not isinstance(text, str):
        return None
    new = None
    try:
        new = jk90_rewrite(text)
    except Exception:
        new = None
    t = " ".join((new or text).split())
    mt = JK99_REPLY_RE.match(t)
    if not mt or jk99_norm(mt.group(2)) != jk99_norm(feature):
        return None
    out = f"تم {JK99_WORD[verb]} {mt.group(2).strip()}"
    return out if out != text else None


@app.on_message(filters.group & filters.text, group=-3950)
def jk99_alias(c, m):
    try:
        res = jk99_command(m.text)
        if not res:
            return
        new, verb, feature = res
        m._jk99_verb = verb
        m._jk99_feature = feature
        if new != " ".join(str(m.text).split()):
            m.text = new
    except Exception as e:
        print(f"jk99 alias: {type(e).__name__}: {e}", flush=True)


def jk99_wrap(orig):
    def wrapped(self, *args, **kwargs):
        try:
            verb = getattr(self, "_jk99_verb", None)
            if verb:
                feature = self._jk99_feature
                if args:
                    new = jk99_reply_text(args[0], verb, feature)
                    if new:
                        args = (new,) + tuple(args[1:])
                else:
                    new = jk99_reply_text(kwargs.get("text"), verb, feature)
                    if new:
                        kwargs["text"] = new
        except Exception as e:
            print(f"jk99 reply: {type(e).__name__}: {e}", flush=True)
        return orig(self, *args, **kwargs)
    wrapped.__jk99__ = True
    wrapped.__doc__ = getattr(orig, "__doc__", None)
    return wrapped


def jk99_install(cls, names):
    for name in names:
        orig = getattr(cls, name, None)
        if orig is not None and not getattr(orig, "__jk99__", False):
            setattr(cls, name, jk99_wrap(orig))


try:
    from pyrogram.types import Message as _Jk99Message
    jk99_install(_Jk99Message, ("reply_text", "reply"))
except Exception as _e99:
    print(f"jk99 install: {type(_e99).__name__}: {_e99}", flush=True)
