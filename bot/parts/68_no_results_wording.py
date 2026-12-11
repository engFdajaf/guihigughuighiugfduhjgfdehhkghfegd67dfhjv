# -*- coding: utf-8 -*-
"""رسايل «مافيه ...» بقت «لا يوجد ...» في كل البوت (من غير رمز « قبلها).

قبل: «« مافيه محظورين» / «« مافيه مقيديين»   بعد: «لا يوجد محظورين» / «لا يوجد مقيدين».
الرسايل دي متفرقة في ملفات كتير (منها ملفات مختومة)، فبنعترض Message.reply / reply_text و CallbackQuery.answer
مرة واحدة هنا (نفس اسلوب 64) ونبدّل الرسالة اللي بتبدأ بـ «مافيه / ما فيه / مافي» بس. باقي الرسايل بتعدّي زي ما هي.
"""
import re as _n68_re

JK68_MAX_LEN = 120
JK68_RE = _n68_re.compile(r"^(?:مافيه|ما فيه|مافي)\s+(\S.*)$", _n68_re.S)


def jk68_rewrite(text):
    """النص الجديد لو الرسالة «مافيه ...» (بعد رمز البوت لو موجود)، والا None."""
    if not isinstance(text, str) or len(text) > JK68_MAX_LEN or "\n" in text.strip():
        return None
    t = text.strip()
    try:
        k = str(jk_k() or "").strip()
    except Exception:
        k = ""
    for lead in {k, "«", "✨", "•"}:
        if lead and t.startswith(lead):
            t = t[len(lead):].strip()
            break
    mt = JK68_RE.match(t)
    if not mt:
        return None
    rest = " ".join(mt.group(1).split()).replace("مقيديين", "مقيدين")
    if rest.startswith("ولا "):
        rest = rest[4:]
    return "لا يوجد " + rest


def jk68_wrap(orig):
    def wrapped(self, *args, **kwargs):
        try:
            if args:
                new = jk68_rewrite(args[0])
                if new:
                    args = (new,) + tuple(args[1:])
            else:
                new = jk68_rewrite(kwargs.get("text"))
                if new:
                    kwargs["text"] = new
        except Exception as e:
            print(f"jk68 rewrite: {type(e).__name__}: {e}", flush=True)
        return orig(self, *args, **kwargs)
    wrapped.__jk68__ = True
    wrapped.__doc__ = getattr(orig, "__doc__", None)
    return wrapped


def jk68_install(cls, names):
    for name in names:
        orig = getattr(cls, name, None)
        if orig is not None and not getattr(orig, "__jk68__", False):
            setattr(cls, name, jk68_wrap(orig))


try:
    from pyrogram.types import Message as _Jk68Message, CallbackQuery as _Jk68Callback
    jk68_install(_Jk68Message, ("reply_text", "reply"))
    jk68_install(_Jk68Callback, ("answer",))
except Exception as _e68:
    print(f"jk68 install: {type(_e68).__name__}: {_e68}", flush=True)
