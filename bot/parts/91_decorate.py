# -*- coding: utf-8 -*-
"""نظام الزخرفة: «زخرفه <نص>» او بالرد على رسالة بكلمة «زخرفه».

- كل زخرفة في سطر <code> فبمجرد لمس السطر في تيليجرام بيتنسخ لوحده.
- بنستخدم بس الخطوط اللي بتظهر سليمة في تيليجرام (من غير مربعات □ زي الحروف المرتفعة الناقصة).
- عزل الازرار: ازرار البوت بتتبعت بنقط «• زر •» وفيه اجزاء (22 / 92 / 16 / 35 / 15) بتشيل النقط من اي نص ملفوف بيها.
  عشان كده: (1) مفيش زخرفة بتطلع بتبدأ او بتخلص بنقطة، (2) امر الزخرفة بيتجاهل ضغطة اي زر،
  (3) الامر بيقبل اسم البوت قبله والنقط حواليه، (4) اي خطأ جوا الزخرفة ما بيوقعش المعالجات التانية.
- الانجليزي: خطوط يونيكود (عريض/مائل/سكربت/فراكتور/دائري/...)، والعربي: تطويل واطارات وزخارف.
"""
import html as _d91_html
import unicodedata as _d91_ud

JK91_WORDS = ("زخرفه", "زخرفة", "زخرف", "زخرفلي")
JK91_MAX = 40


def _d91_map(upper, lower, extra_up=(), extra_low=()):
    """upper/lower: قالب اسم يونيكود فيه {} للحرف. extra_*: قوالب بديلة للحروف الناقصة."""
    out = {}
    for base, tpl, extras in ((65, upper, extra_up), (97, lower, extra_low)):
        for i in range(26):
            ch = chr(base + i)
            for t in (tpl,) + tuple(extras):
                try:
                    out[ch] = _d91_ud.lookup(t.format(ch.upper()))
                    break
                except KeyError:
                    continue
    return out


def _d91_digits(tpl):
    out = {}
    names = "ZERO ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE".split()
    for i, n in enumerate(names):
        try:
            out[str(i)] = _d91_ud.lookup(tpl.format(n))
        except KeyError:
            pass
    return out


def _d91_build():
    M = "MATHEMATICAL "
    st = {}
    st["mono"] = {**_d91_map(M + "MONOSPACE CAPITAL {}", M + "MONOSPACE SMALL {}"), **_d91_digits(M + "MONOSPACE DIGIT {}")}
    st["bold"] = {**_d91_map(M + "BOLD CAPITAL {}", M + "BOLD SMALL {}"), **_d91_digits(M + "BOLD DIGIT {}")}
    st["italic"] = _d91_map(M + "ITALIC CAPITAL {}", M + "ITALIC SMALL {}", (), ("PLANCK",))
    st["italic"]["h"] = "ℎ"
    st["bolditalic"] = _d91_map(M + "BOLD ITALIC CAPITAL {}", M + "BOLD ITALIC SMALL {}")
    st["script"] = _d91_map(M + "SCRIPT CAPITAL {}", M + "SCRIPT SMALL {}", ("SCRIPT CAPITAL {}",), ("SCRIPT SMALL {}",))
    st["boldscript"] = _d91_map(M + "BOLD SCRIPT CAPITAL {}", M + "BOLD SCRIPT SMALL {}")
    st["fraktur"] = _d91_map(M + "FRAKTUR CAPITAL {}", M + "FRAKTUR SMALL {}", ("BLACK-LETTER CAPITAL {}",))
    st["boldfraktur"] = _d91_map(M + "BOLD FRAKTUR CAPITAL {}", M + "BOLD FRAKTUR SMALL {}")
    st["double"] = {**_d91_map(M + "DOUBLE-STRUCK CAPITAL {}", M + "DOUBLE-STRUCK SMALL {}", ("DOUBLE-STRUCK CAPITAL {}",)), **_d91_digits(M + "DOUBLE-STRUCK DIGIT {}")}
    st["sans"] = {**_d91_map(M + "SANS-SERIF CAPITAL {}", M + "SANS-SERIF SMALL {}"), **_d91_digits(M + "SANS-SERIF DIGIT {}")}
    st["sansbold"] = {**_d91_map(M + "SANS-SERIF BOLD CAPITAL {}", M + "SANS-SERIF BOLD SMALL {}"), **_d91_digits(M + "SANS-SERIF BOLD DIGIT {}")}
    st["sansitalic"] = _d91_map(M + "SANS-SERIF ITALIC CAPITAL {}", M + "SANS-SERIF ITALIC SMALL {}")
    st["sansbolditalic"] = _d91_map(M + "SANS-SERIF BOLD ITALIC CAPITAL {}", M + "SANS-SERIF BOLD ITALIC SMALL {}")
    circ = _d91_map("CIRCLED LATIN CAPITAL LETTER {}", "CIRCLED LATIN SMALL LETTER {}")
    st["circled"] = {**circ, **{str(i): chr(0x2460 + i - 1) for i in range(1, 10)}, "0": "⓪"}
    st["circledcaps"] = {**{c.lower(): v for c, v in circ.items() if c.isupper()}, **{c: v for c, v in circ.items() if c.isupper()}}
    st["bubble"] = {**{c: v for c, v in _d91_map("NEGATIVE CIRCLED LATIN CAPITAL LETTER {}", "NEGATIVE CIRCLED LATIN CAPITAL LETTER {}").items()}}
    st["bubble"].update({c.lower(): v for c, v in list(st["bubble"].items())})
    st["fullwidth"] = {chr(c): chr(c + 0xFEE0) for c in range(33, 127)}
    small = "ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡxʏᴢ"
    st["smallcaps"] = {chr(97 + i): small[i] for i in range(26)}
    st["smallcaps"].update({chr(65 + i): small[i] for i in range(26)})
    return st


JK91_STYLES = _d91_build()
JK91_ORDER = ("mono", "double", "bold", "bolditalic", "italic", "sans", "sansbold", "sansitalic", "sansbolditalic",
              "circled", "circledcaps", "bubble", "script", "boldscript", "fraktur", "boldfraktur", "smallcaps", "fullwidth")


def jk91_apply(style, text):
    mp = JK91_STYLES[style]
    return "".join(mp.get(ch, ch) for ch in text)


_D91_AR = "ء-ي"
_D91_NOJOIN = set("ادذرزوآأإؤءةى")                  # حروف مبتتوصلش بالحرف اللي بعدها: التطويل بعدها غلط


def jk91_has_arabic(text):
    return any("؀" <= ch <= "ۿ" for ch in text)


def jk91_tatweel(text, n=1):
    out = []
    chars = list(text)
    for i, ch in enumerate(chars):
        out.append(ch)
        nxt = chars[i + 1] if i + 1 < len(chars) else ""
        if "ء" <= ch <= "ي" and ch not in _D91_NOJOIN and nxt and "ء" <= nxt <= "ي":
            out.append("ـ" * n)
    return "".join(out)


JK91_AR_FRAMES = (
    "{t}", "『{t}』", "【{t}】", "﴿{t}﴾", "「{t}」", "❝ {t} ❞", "⋆ {t} ⋆", "◥ {t} ◤", "⟦ {t} ⟧", "꒰ {t} ꒱",
    "✦ {t} ✦", "❀ {t} ❀", "★彡 {t} 彡★", "☆ {t} ☆", "⌯ {t} ⌯", "ˣ✿ {t} ✿ˣ", "─┈ {t} ┈─", "⊱ {t} ⊰", "𓆩 {t} 𓆪", "✧･ﾟ: {t} :･ﾟ✧",
)
JK91_EN_FRAMES = ("『{t}』", "【{t}】", "꒰ {t} ꒱", "✦ {t} ✦", "★彡 {t} 彡★")


def jk91_variants(text):
    """قايمة زخارف (نصوص) للنص المعطى، من غير تكرار."""
    text = " ".join(text.split())
    outs = []
    if jk91_has_arabic(text):
        t1, t2 = jk91_tatweel(text, 1), jk91_tatweel(text, 2)
        outs += [t1, t2, jk91_tatweel(text, 3)]
        outs += [f.format(t=text) for f in JK91_AR_FRAMES[1:]]
        outs += [f.format(t=t1) for f in JK91_AR_FRAMES[2:8]]
    if any(c.isascii() and c.isalnum() for c in text):
        for s in JK91_ORDER:
            outs.append(jk91_apply(s, text))
        for f in JK91_EN_FRAMES:
            outs.append(f.format(t=jk91_apply("bold", text)))
    seen, res = set(), []
    for o in outs:
        if o and o != text and o not in seen:
            seen.add(o)
            res.append(o)
    return res


def jk91_render(text):
    """رد الزخرفة: كل سطر <code> (لمسة = نسخ). None لو مفيش اي زخرفة ممكنة."""
    v = jk91_variants(text)
    if not v:
        return None
    return "\n".join(f"<code>{_d91_html.escape(x)}</code>" for x in v)


_D91_DOTS = "•·●▪∙◦‧・"                     # نقط الازرار الزخرفية (نفس اللي بتشيله fp_unbullet / fs_free_plain)
_D91_BTN_WORDS = {"السورس", "رجوع", "الغاء", "إلغاء"}


def jk91_is_button_press(text):
    """True لو النص ضغطة زر (ملفوف بنقطتين زي «• زر •») ومش امر زخرفة حقيقي."""
    t = " ".join(str(text or "").replace("ـ", "").split())
    if len(t) < 3 or t[0] not in _D91_DOTS or t[-1] not in _D91_DOTS:
        return False
    inner = t[1:-1].strip(_D91_DOTS + " ")
    return inner.split(" ", 1)[0] not in JK91_WORDS


def jk91_clean_command(text):
    """يشيل النقط حوالين الامر واسم البوت قبله: «جوكر زخرفه X» / «• زخرفه X •» → «زخرفه X»."""
    t = " ".join(str(text or "").split())
    while len(t) >= 2 and t[0] in _D91_DOTS and t[-1] in _D91_DOTS:
        t = t[1:-1].strip()
    try:
        nm = get_bot_name()
        if nm and t.startswith(nm + " "):
            t = t[len(nm) + 1:].strip()
    except Exception:
        pass
    return t


def jk91_extract(m):
    """النص المطلوب زخرفته من الرسالة، او None لو مش امر زخرفة (او لو ضغطة زر)."""
    raw = " ".join((getattr(m, "text", None) or "").split())
    if not raw or jk91_is_button_press(raw):
        return None
    t = jk91_clean_command(raw)
    if not t:
        return None
    parts = t.split(" ", 1)
    if parts[0] not in JK91_WORDS:
        return None
    if len(parts) == 2 and parts[1].strip():
        return parts[1].strip()
    rep = getattr(m, "reply_to_message", None)
    if rep is not None:
        return " ".join(((getattr(rep, "text", None) or getattr(rep, "caption", None) or "")).split()) or ""
    return ""


@app.on_message(filters.text, group=-3962)
def jk91_decorate(c, m):
    try:
        src = jk91_extract(m)
    except Exception as e:
        print(f"jk91 extract: {type(e).__name__}: {e}", flush=True)
        return
    if src is None:
        return
    try:
        if not src:
            m.reply("قم بكتابة ما تريد زخرفته هكذا:\nزخرفه Joker", quote=True)
        elif len(src) > JK91_MAX:
            m.reply(f"النص طويل، الحد الاقصى {JK91_MAX} حرف", quote=True)
        else:
            out = jk91_render(src)
            if not out:
                m.reply("مقدرتش ازخرف النص ده", quote=True)
            else:
                m.reply(out, quote=True, parse_mode=ParseMode.HTML)
    except Exception as e:
        print(f"jk91 decorate: {type(e).__name__}: {e}", flush=True)
    m.stop_propagation()
