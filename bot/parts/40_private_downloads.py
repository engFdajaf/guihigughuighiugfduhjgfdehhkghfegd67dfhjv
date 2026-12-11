# -*- coding: utf-8 -*-
"""تحميل اغنية / فيديو من يوتيوب في الخاص بنفس نظام بوتات الموسيقى الجاهزة:

- قائمة اوامر البوت (زر القائمة جنب الكتابة): /start بدء البوت، /song تحميل اغنيه من يوتيوب،
  /video تحميل فيديو من اليوتيوب. بتتسجل تلقائي عند تشغيل كل بوت (البوتات الفرعية كمان) في الخاص بس.
- /song : البوت يسأل «ابعت اسم الاغنية أو الرابط» وبعدها ينزل الاغنية mp3.
- /video : البوت يسأل «ابعت اسم الفيديو أو الرابط» وبعدها ينزل الفيديو ومعاه زر «تحويل إلى صوت».
- /song اسم الاغنية او /video رابط : تحميل مباشر من غير سؤال.
- «الغاء» او /cancel يلغي الطلب.
- بيحترم: الاشتراك الاجباري، تعطيل اليوتيوب من لوحة المطور، وفلتر المحتوى المخالف.
ملف مستقل غير محمي بختم الحقوق.
"""

import html as _jkdl_html
import os as _jkdl_os
import re as _jkdl_re
import time as _jkdl_time

JKDL_COMMANDS = [
    {"command": "start", "description": "بدء البوت"},
    {"command": "song", "description": "تحميل اغنيه من يوتيوب"},
    {"command": "video", "description": "تحميل فيديو من اليوتيوب"},
]
JKDL_PROMPT = {
    "song": "ابعت اسم الاغنية أو الرابط: 🎵\n(أرسل الغاء أو /cancel للإلغاء)",
    "video": "ابعت اسم الفيديو أو الرابط: 🎬\n(أرسل الغاء أو /cancel للإلغاء)",
}
JKDL_CANCEL_WORDS = ("الغاء", "إلغاء", "الغاء الامر", "cancel")
JKDL_PENDING_TTL = 300
JKDL_THREADED = True
JKDL_SRC = {}          # (chat_id, message_id) -> رابط الفيديو الاصلي، لزر «تحويل إلى صوت»
JKDL_BUSY = set()


def _jkdl_pending_key(uid):
    return f"{uid}:dlask:{hmshelp}"


def _jkdl_pending(uid):
    v = r.get(_jkdl_pending_key(uid))
    if isinstance(v, bytes):
        v = v.decode()
    return v if v in ("song", "video") else None


def _jkdl_clear(uid):
    try:
        r.delete(_jkdl_pending_key(uid))
    except Exception:
        pass


def jkdl_parse(text):
    """(song|video|cancel, باقي النص) او (None, '')."""
    t = " ".join(str(text or "").split())
    mt = _jkdl_re.match(r"^/(song|video|cancel)(?:@\w+)?(?:\s+(.*))?$", t, _jkdl_re.IGNORECASE)
    if mt:
        return mt.group(1).lower(), (mt.group(2) or "").strip()
    return None, ""


def jkdl_dur(seconds):
    try:
        s = int(float(seconds))
    except Exception:
        return "00:00"
    h, rem = divmod(max(s, 0), 3600)
    mi, sec = divmod(rem, 60)
    return f"{h}:{mi:02d}:{sec:02d}" if h else f"{mi:02d}:{sec:02d}"


def jkdl_caption(c, info):
    try:
        un = jk_bot_username(c)
    except Exception:
        un = ""
    title = _jkdl_html.escape(str(info.get("title") or ""))
    by = f"@{_jkdl_html.escape(un)}" if un else ""
    body = f"- music by : {by}\n- info : {title}\n- duration : {jkdl_dur(info.get('duration'))}"
    return f"<blockquote>{body}</blockquote>"


def _jkdl_plain(caption):
    return _jkdl_re.sub(r"</?blockquote>", "", caption)


def _jkdl_run(fn, *args):
    if JKDL_THREADED:
        Thread(target=fn, args=args, daemon=True).start()
    else:
        fn(*args)


def _jkdl_send(send, path, caption, **kw):
    """يبعت بالكابشن HTML، ولو فشل التنسيق يبعتها نص عادي."""
    try:
        return send(path, caption=caption, parse_mode=_enums.ParseMode.HTML, **kw)
    except Exception as e:
        if "caption" not in str(e).lower() and "entit" not in str(e).lower() and "parse" not in str(e).lower():
            raise
        return send(path, caption=_jkdl_plain(caption), **kw)


def _jkdl_process(c, m, kind, query):
    """m = الرسالة اللي هنرد عليها. kind: song / video. بيشتغل في Thread."""
    k = jk_k()
    _H = _enums.ParseMode.HTML
    path = None
    wait = None
    try:
        wait = m.reply("<b>جاري البحث انتظر قليلاً .🚦</b>", quote=True, parse_mode=_H)
        if kind == "video":
            fmts = ["best[height<=480][ext=mp4]", "best[height<=480]", "bv*[height<=480]+ba/b[height<=480]",
                    "b", "best"]
            extra = {"max_filesize": 150 * 1024 * 1024, "merge_output_format": "mp4"}
        else:
            fmts = ["bestaudio/best", "b", "best", "worst"]
            extra = {"max_filesize": 150 * 1024 * 1024,
                     "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3",
                                         "preferredquality": "128"}]}
        info, path = jk_ydl_download(query, fmts, extra)
        if kind == "song":
            mp3 = _jkdl_os.path.splitext(path)[0] + ".mp3"
            if _jkdl_os.path.exists(mp3):
                path = mp3
        if jk_is_nsfw(info.get("title")):
            return wait.edit_text(f"<b>{JK_NSFW_MSG}</b>", parse_mode=_H)
        if not _jkdl_os.path.exists(path):
            return wait.edit_text(f"{k} الملف كبير او ما اتحملش")
        cap = jkdl_caption(c, info)
        duration = int(info.get("duration") or 0)
        if kind == "video":
            kb = InlineKeyboardMarkup([[InlineKeyboardButton("تحويل إلى صوت", callback_data="jkdl:a")]])
            sent = _jkdl_send(m.reply_video, path, cap, duration=duration, supports_streaming=True,
                              quote=True, reply_markup=kb)
            JKDL_SRC[(sent.chat.id, sent.id)] = (info.get("webpage_url") or info.get("original_url")
                                                  or (query if str(query).startswith("http") else ""))
            if len(JKDL_SRC) > 500:
                for old in list(JKDL_SRC)[:100]:
                    JKDL_SRC.pop(old, None)
            try:    # زر ازرق زي باقي ازرار السورس (بايروجرام مايدعمش الالوان فنعدله بـ Bot API)
                jk_api("editMessageReplyMarkup", {
                    "chat_id": sent.chat.id, "message_id": sent.id,
                    "reply_markup": _json.dumps(jk_kb([[("تحويل إلى صوت", "cb", "jkdl:a", "primary")]]))})
            except Exception as e:
                print(f"jkdl blue button: {e}", flush=True)
        else:
            _jkdl_send(m.reply_audio, path, cap, title=info.get("title"),
                       performer=info.get("uploader") or info.get("channel"), duration=duration, quote=True)
        try:
            wait.delete()
        except Exception:
            pass
    except Exception as e:
        print(f"jkdl process [{kind}]: {type(e).__name__}: {e}", flush=True)
        try:
            text = f"{k} حصل خطأ في التحميل: {jk_clean_err(e)}"
            if wait is not None:
                wait.edit_text(text)
            else:
                m.reply(text, quote=True)
        except Exception:
            pass
    finally:
        if path and _jkdl_os.path.exists(path):
            try:
                _jkdl_os.remove(path)
            except Exception:
                pass


def _jkdl_start(c, m, kind, query):
    blocked = globals().get("_fp_blocked")
    try:
        if callable(blocked) and blocked(m, "yt"):
            return
    except Exception:
        pass
    if jk_is_nsfw(query):
        return m.reply(f"<b>{JK_NSFW_MSG}</b>", quote=True, parse_mode=_enums.ParseMode.HTML)
    _jkdl_run(_jkdl_process, c, m, kind, query)


@app.on_message(filters.private & filters.text, group=-1650)
def jkdl_private(c, m):
    try:
        if not m.from_user or m.from_user.is_bot:
            return
        uid = m.from_user.id
        text = (m.text or "").strip()
        cmd, rest = jkdl_parse(text)
        # In private chat users commonly write the same Arabic commands used
        # in groups.  Previously only /song and /video reached this handler.
        if cmd is None and text:
            head, _, tail = text.partition(" ")
            head = head.strip().lower()
            if head in ("تحميل", "فيديو"):
                cmd, rest = "video", tail.strip()
            elif head in ("نزل", "اغنية", "أغنية", "صوت"):
                cmd, rest = "song", tail.strip()
        pending = _jkdl_pending(uid)

        if cmd == "cancel":
            if not pending:
                return
            _jkdl_clear(uid)
            m.reply("تم الالغاء ✅", quote=True)
            m.stop_propagation()
            return
        if cmd in ("song", "video"):
            _jkdl_clear(uid)
            if rest:
                _jkdl_start(c, m, cmd, rest)
            else:
                r.set(_jkdl_pending_key(uid), cmd, ex=JKDL_PENDING_TTL)
                m.reply(JKDL_PROMPT[cmd], quote=True)
            m.stop_propagation()
            return
        if not pending:
            return
        dv_state = globals().get("_dv_state_key")
        if callable(dv_state) and r.get(dv_state(uid)):
            return      # المطور في نص ادخال داخل لوحة التحكم، نسيب الطلب لحاله
        if text.startswith("/"):
            _jkdl_clear(uid)    # امر تاني (زي /start) يلغي الطلب ويكمل طبيعي
            return
        _jkdl_clear(uid)
        if text.lower() in JKDL_CANCEL_WORDS:
            m.reply("تم الالغاء ✅", quote=True)
            m.stop_propagation()
            return
        _jkdl_start(c, m, pending, text)
        m.stop_propagation()
    except Exception as exc:
        if type(exc).__name__ == "StopPropagation":
            raise
        print(f"jkdl private: {type(exc).__name__}: {exc}", flush=True)


@app.on_callback_query(filters.regex(r"^jkdl:a$"), group=-48)
def jkdl_to_audio_cb(c, cq):
    try:
        msg = cq.message
        key = (msg.chat.id, msg.id)
        src = JKDL_SRC.get(key)
        if not src:
            cq.answer("انتهت صلاحية الزر، ابعت /song وجرب تاني", show_alert=True)
        elif key in JKDL_BUSY:
            cq.answer("جاري التحويل، استنى شوية ⏳")
        else:
            cq.answer("جاري التحويل إلى صوت ⏳")
            JKDL_BUSY.add(key)

            def _job():
                try:
                    _jkdl_process(c, msg, "song", src)
                finally:
                    JKDL_BUSY.discard(key)
            _jkdl_run(_job)
        cq.stop_propagation()
    except Exception as exc:
        if type(exc).__name__ == "StopPropagation":
            raise
        print(f"jkdl audio cb: {type(exc).__name__}: {exc}", flush=True)


def jkdl_register_commands(retries=3):
    """يسجل قائمة الاوامر في الخاص بس (الجروبات ما بتتأثرش). بتتكرر لو النت وقع لحظة التشغيل."""
    for attempt in range(retries):
        try:
            res = jk_api("setMyCommands", {
                "commands": _json.dumps(JKDL_COMMANDS, ensure_ascii=False),
                "scope": _json.dumps({"type": "all_private_chats"}),
            })
            if res.get("ok"):
                return True
            print(f"jkdl setMyCommands: {res.get('description')}", flush=True)
        except Exception as e:
            print(f"jkdl setMyCommands: {type(e).__name__}: {e}", flush=True)
        _jkdl_time.sleep(5 * (attempt + 1))
    return False


try:
    Thread(target=lambda: (_jkdl_time.sleep(8), jkdl_register_commands()), daemon=True).start()
except Exception as _e:
    print(f"jkdl commands thread: {_e}", flush=True)
