# -*- coding: utf-8 -*-
"""«شغل» لوحدها (من غير اسم اغنية ومن غير رد على ملف) → البوت يرد «الرجاء كتابة اسم الاغنيه لتشغيلها»
زي بوت النقيب، بدل ما يسكت. نفس الشي لـ «تشغيل» / «فيد» / «فيديو».

- بيشتغل في الجروبات اللي الموسيقى فيها شغالة بس (نفس شرط أوامر التشغيل).
- لو «شغل» جت بالرد على ملف صوتي/فيديو: الامر القديم بيشغل الملف زي ما هو (مفيش تغيير).
- رسالة الاشتراك الاجباري لغير المشترك بتيجي قبل كده (حارس الاشتراك اسبق).
ملف مستقل غير محمي بختم الحقوق.
"""

JK37_WORDS = ("شغل", "تشغيل", "فيد", "فيديو")
JK37_ASK = "الرجاء كتابة اسم الاغنيه لتشغيلها"


def jk37_has_media(reply):
    return bool(reply and (getattr(reply, "audio", None) or getattr(reply, "voice", None)
                           or getattr(reply, "video", None) or getattr(reply, "document", None)
                           or getattr(reply, "video_note", None)))


JK37_SEARCH_ASK = "بحث اكتب شيئ للبحث .🚦"


def jk37_bare_text(text, reply, music_on):
    """The answer for a bare «شغل» / «بحث» (nothing to play / search), or None when it is not such a message."""
    if not music_on:
        return None
    t = " ".join(str(text or "").split())
    try:
        nm = get_bot_name()
        if nm and t.startswith(nm + " "):
            t = t[len(nm) + 1:].strip()
    except Exception:
        pass
    if t in JK37_WORDS and not jk37_has_media(reply):
        return JK37_ASK
    if t == "بحث":
        return JK37_SEARCH_ASK
    return None


def jk37_should_ask(text, reply, music_on):
    """True when the text is a bare play word and there is nothing to play."""
    return jk37_bare_text(text, reply, music_on) == JK37_ASK


@app.on_message(filters.text & filters.group, group=-402)
def jk37_bare_play(c, m):
    try:
        if not m.from_user or m.from_user.is_bot:
            return
        cid = m.chat.id
        on = bool(r.get(f"{cid}:enable:{hmshelp}")) and not r.get(f"{cid}:musicOff:{hmshelp}")
        answer = jk37_bare_text(m.text, getattr(m, "reply_to_message", None), on)
        if not answer:
            return
        m.reply(answer, quote=True)
        jk37_set_pending(cid, m.from_user.id, answer, m.text)
    except Exception as e:
        print(f"jk37 bare play: {type(e).__name__}: {e}", flush=True)
        return
    m.stop_propagation()


# ---------------------------------------------------------------------------------------------------
# بعد «شغل» لوحدها او «بحث» لوحدها: البوت بيفتكر ان المستخدم ده مستني، واول رسالة نص منه
# (في نفس الجروب خلال دقيقتين) = اسم الاغنية / كلمة البحث، فتتشغل مباشرة زي «شغل <الاسم>».
# ---------------------------------------------------------------------------------------------------
JK37_PENDING = {}          # (chat_id, user_id) -> (kind, video, ts)
JK37_PENDING_TTL = 120
JK37_MAX_NAME = 100


def jk37_set_pending(cid, uid, answer, text):
    t = " ".join(str(text or "").split())
    try:
        nm = get_bot_name()
        if nm and t.startswith(nm + " "):
            t = t[len(nm) + 1:].strip()
    except Exception:
        pass
    now = _tm.time()
    if len(JK37_PENDING) > 1000:
        for k, v in list(JK37_PENDING.items()):
            if now - v[2] > JK37_PENDING_TTL:
                JK37_PENDING.pop(k, None)
    JK37_PENDING[(cid, uid)] = ("search" if answer == JK37_SEARCH_ASK else "play", t in ("فيد", "فيديو"), now)


def jk37_take_pending(cid, uid, text):
    """(kind, video, query) لو الرسالة دي هي الجواب المنتظر، والا None. أي امر تاني/الغاء بيلغي الانتظار."""
    key = (cid, uid)
    pend = JK37_PENDING.get(key)
    if not pend:
        return None
    if _tm.time() - pend[2] > JK37_PENDING_TTL:
        JK37_PENDING.pop(key, None)
        return None
    t = " ".join(str(text or "").split())
    first = t.split(" ")[0] if t else ""
    controls = set(globals().get("JK_PAUSE", ())) | set(globals().get("JK_RESUME", ())) \
        | set(globals().get("JK_SKIP", ())) | set(globals().get("JK_STOP", ())) | {"الغاء", "إلغاء", "القائمة"}
    if (not t or t.startswith("/") or t in controls or first in globals().get("JK_CMD_STARTERS", set())
            or len(t) > JK37_MAX_NAME):
        JK37_PENDING.pop(key, None)
        return None
    JK37_PENDING.pop(key, None)
    return pend[0], pend[1], t


@app.on_message(filters.text & filters.group, group=-3950)
def jk37_pending_answer(c, m):
    try:
        if not m.from_user or m.from_user.is_bot:
            return
        cid = m.chat.id
        got = jk37_take_pending(cid, m.from_user.id, m.text)
        if not got:
            return
        if not r.get(f"{cid}:enable:{hmshelp}") or r.get(f"{cid}:musicOff:{hmshelp}"):
            return
        kind, video, query = got
        if kind == "search":
            _th.Thread(target=jk_cmd_search, args=(m, query), daemon=True).start()
        else:
            _th.Thread(target=jk_cmd_play, args=(c, m, query, video, None), daemon=True).start()
    except Exception as e:
        print(f"jk37 pending answer: {type(e).__name__}: {e}", flush=True)
        return
    m.stop_propagation()


# ---------------------------------------------------------------------------------------------------
# رسالة الانتظار زي النقيب: تظهر «جاري التشغيل انتظر قليلاً ..⚡» وفي نفس الثانية بتتعدّل لنفس الرسالة
# «جاري التشغيل انتظر قليلاً ..🚦» وبعدها النتيجة (تشغيل / مافيش حساب مساعد / قم بتشغيل المكالمة ...).
# ---------------------------------------------------------------------------------------------------
JK37_WAIT = "<b>جاري التشغيل انتظر قليلاً ..🚦</b>"
JK37_FAST = "<b>جاري التشغيل انتظر قليلاً ..⚡</b>"


def jk37_send_wait(m, *args, **kwargs):
    """يبعت رسالة ⚡ وبعدها بنفس اللحظة يعدّلها لـ 🚦 ويرجّع الرسالة (تكمل تتعدّل للنتيجة)."""
    msg = m.reply(JK37_FAST, *args, **kwargs)
    try:
        edited = msg.edit_text(JK37_WAIT, parse_mode=_enums.ParseMode.HTML)
        return edited or msg
    except Exception as e:
        print(f"jk37 wait edit: {type(e).__name__}: {e}", flush=True)
        return msg


class Jk37Msg:
    """غلاف حوالين الرسالة: أول رد «جاري التشغيل» من مشغّل الاغاني يعدّي على ⚡ → 🚦، وباقي كل حاجة زي ما هي."""

    def __init__(self, message):
        object.__setattr__(self, "_jk37_m", message)

    def __getattr__(self, name):
        return getattr(object.__getattribute__(self, "_jk37_m"), name)

    def __setattr__(self, name, value):
        setattr(object.__getattribute__(self, "_jk37_m"), name, value)

    def reply(self, text, *args, **kwargs):
        inner = object.__getattribute__(self, "_jk37_m")
        if text == JK37_WAIT:
            return jk37_send_wait(inner, *args, **kwargs)
        return inner.reply(text, *args, **kwargs)


_jk37_orig_play = jk_cmd_play


def jk_cmd_play(c, m, query, video, tgt=None):
    blocked = globals().get("_fp_blocked")
    try:
        if callable(blocked) and blocked(m, "play", query):
            return
    except Exception:
        pass
    try:
        ready = jk_assist_ready()
    except Exception:
        ready = True
    if ready:
        return _jk37_orig_play(c, Jk37Msg(m), query, video, tgt=tgt)
    text = jk_assist_unavailable_text()
    try:
        wait = jk37_send_wait(m, quote=True)
    except Exception:
        return m.reply(text, quote=True)
    try:
        wait.edit_text(text)
    except Exception as e:
        print(f"jk37 edit wait: {type(e).__name__}: {e}", flush=True)
        try:
            m.reply(text, quote=True)
        except Exception:
            pass


# ---------------------------------------------------------------------------------------------------
# نتائج البحث بنفس شكل النقيب:  عنوان - .. / المدة - .. / المشاهدات - .. / القناة - .. / الرابط
# ---------------------------------------------------------------------------------------------------
JK37_SEARCH_MAX = 5


def jk37_views(n):
    try:
        return f"{int(n):,}".replace(",", ".")
    except Exception:
        return ""


def jk37_search_blocks(entries):
    blocks = []
    for e in (entries or []):
        if not isinstance(e, dict):
            continue
        title = e.get("title")
        url = e.get("url") or e.get("webpage_url")
        if not title or not url:
            continue
        try:
            dur = jk_fmt_dur(e.get("duration"))
        except Exception:
            dur = ""
        lines = [f"عنوان - {title}"]
        if dur:
            lines.append(f"المدة - {dur}")
        views = jk37_views(e.get("view_count"))
        if views:
            lines.append(f"المشاهدات - {views}")
        channel = e.get("channel") or e.get("uploader")
        if channel:
            lines.append(f"القناة - {channel}")
        lines.append(str(url))
        blocks.append("\n".join(lines))
        if len(blocks) >= JK37_SEARCH_MAX:
            break
    return blocks


_jk37_orig_search = jk_cmd_search


def jk_cmd_search(m, q):
    blocked = globals().get("_fp_blocked")
    try:
        if callable(blocked) and blocked(m, "yt"):
            return
    except Exception:
        pass
    try:
        nsfw = globals().get("jk_is_nsfw")
        if callable(nsfw) and nsfw(q):
            return m.reply(f"<b>{JK_NSFW_MSG}</b>", quote=True, parse_mode=_enums.ParseMode.HTML)
    except Exception:
        pass
    try:
        import yt_dlp
        with yt_dlp.YoutubeDL({"quiet": True, "extract_flat": True, "skip_download": True}) as ydl:
            info = ydl.extract_info(f"ytsearch{JK37_SEARCH_MAX}:{q}", download=False)
        blocks = jk37_search_blocks((info or {}).get("entries"))
        if not blocks:
            return m.reply(f"{jk_k()} مفيش نتائج", quote=True)
        return m.reply("\n\n".join(blocks), quote=True, disable_web_page_preview=True)
    except Exception as e:
        return m.reply(f"{jk_k()} خطأ في البحث: {str(e)[:120]}", quote=True)
