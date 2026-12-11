# -*- coding: utf-8 -*-
"""رسايل التفعيل/التعطيل بنفس شكل بوت حماية سورس نافا.

قبل:  «من「 الاسم 」 / تم عطلت الهمسه»   بعد:  «تم تعطيل الهمسه»
قبل:  «من「 الاسم 」 / تم فعلت الهمسه»   بعد:  «تم فتح الهمسه»   (نافا بترد «تم فتح» على التفعيل)
قبل:  «من「 الاسم 」 / الهمسه معطله من قبل» بعد:  «تم تعطيل الهمسه»  (والمفعل/المفتوح «تم فتح X»، والمقفول «تم قفل X»)
رسالة «X معطل/مفعل من قبل» اتشالت خالص (بهيدر او من غيره) وبقت نفس رسالة النظام الجديد.

الرسايل دي متفرقة في ملفات كتير (منها مختومة)، فبنعترض Message.reply / reply_text مرة واحدة هنا
(نفس اسلوب 68) ونبدّل اي رد قديم شكله «هيدر من「 ... 」 + سطر واحد» (تفعيل/تعطيل، تم مسحت/اضفت/حذفت، «X مفعل من قبل»...)
لشكل نافا القصير من غير الهيدر. الرسايل اللي فيها اكتر من سطر (زي اشعارات المطور) وباقي الرسايل بتعدّي زي ما هي.
"""
import re as _n90_re

JK90_MAX_LEN = 400
JK90_DONE_RE = _n90_re.compile(r"^تم\s+(عطلت|فعلت)\s+(\S.*)$", _n90_re.S)
JK90_STATE_RE = _n90_re.compile(r"^(\S.*?)\s+(معطل|معطله|مفعل|مفعله|مفتوح|مفتوحه|مقفول|مقفوله)\s+(?:هنا\s+)?من قبل[^\w\u0600-\u06FF]*$", _n90_re.S)
JK90_STATE_VERB = {"معطل": "تم تعطيل", "معطله": "تم تعطيل", "مفعل": "تم فتح", "مفعله": "تم فتح",
                   "مفتوح": "تم فتح", "مفتوحه": "تم فتح", "مقفول": "تم قفل", "مقفوله": "تم قفل"}
JK90_AI_RE = _n90_re.compile(r"^«\s*تم\s+(تفعيل|تعطيل)\s+(الذكاء الاصطناعي)$")
JK90_LEAD_RE = _n90_re.compile(r"^[^\w\u0600-\u06FF]+")


JK90_HDR_RE = _n90_re.compile(r"^من\s?「.*」$", _n90_re.S)
JK90_VERB_RE = _n90_re.compile(r"^تم\s+(مسحت|اضفت|حذفت|فتحت|قفلت)\s+(\S.*)$", _n90_re.S)
JK90_VERBS = {"مسحت": "تم مسح", "اضفت": "تم اضافة", "حذفت": "تم حذف", "فتحت": "تم فتح", "قفلت": "تم قفل"}


def jk90_rewrite(text):
    """النص الجديد لو الرسالة بالشكل القديم (هيدر «من「 الاسم 」» + سطر واحد)، والا None."""
    if not isinstance(text, str) or len(text) > JK90_MAX_LEN:
        return None
    t = text.strip()
    ai = JK90_AI_RE.match(t)
    if ai:
        return ("تم فتح " if ai.group(1) == "تفعيل" else "تم تعطيل ") + ai.group(2)
    if "من「" not in t and "من 「" not in t:
        one = JK90_LEAD_RE.sub("", t)
        if "\n" not in one:
            mt = JK90_STATE_RE.match(" ".join(one.split()))
            if mt:
                return f"{JK90_STATE_VERB[mt.group(2)]} {' '.join(mt.group(1).split())}"
        return None
    lines = [ln.strip() for ln in t.split("\n") if ln.strip()]
    if len(lines) != 2 or not JK90_HDR_RE.match(JK90_LEAD_RE.sub("", lines[0])):
        return None
    last = " ".join(JK90_LEAD_RE.sub("", lines[1]).split())
    mt = JK90_DONE_RE.match(last)
    if mt:
        return ("تم تعطيل " if mt.group(1) == "عطلت" else "تم فتح ") + " ".join(mt.group(2).split())
    mt = JK90_VERB_RE.match(last)
    if mt:
        return JK90_VERBS[mt.group(1)] + " " + mt.group(2)
    mt = JK90_STATE_RE.match(last)
    if mt:
        return f"{JK90_STATE_VERB[mt.group(2)]} {' '.join(mt.group(1).split())}"
    return last or None


def jk90_wrap(orig):
    def wrapped(self, *args, **kwargs):
        try:
            if args:
                new = jk90_rewrite(args[0])
                if new:
                    args = (new,) + tuple(args[1:])
            else:
                new = jk90_rewrite(kwargs.get("text"))
                if new:
                    kwargs["text"] = new
        except Exception as e:
            print(f"jk90 rewrite: {type(e).__name__}: {e}", flush=True)
        return orig(self, *args, **kwargs)
    wrapped.__jk90__ = True
    wrapped.__doc__ = getattr(orig, "__doc__", None)
    return wrapped


def jk90_install(cls, names):
    for name in names:
        orig = getattr(cls, name, None)
        if orig is not None and not getattr(orig, "__jk90__", False):
            setattr(cls, name, jk90_wrap(orig))


try:
    from pyrogram.types import Message as _Jk90Message
    jk90_install(_Jk90Message, ("reply_text", "reply"))
except Exception as _e90:
    print(f"jk90 install: {type(_e90).__name__}: {_e90}", flush=True)
