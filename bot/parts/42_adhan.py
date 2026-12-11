# -*- coding: utf-8 -*-
"""الاذان: ملصق الصلاة + رسالة «حان الان موعد اذان ...» + صوت الاذان في المكالمة عن طريق الحساب المساعد.

الاوامر (في الجروب، للادمنية):
  تفعيل الاذان / تعطيل الاذان                  تنبيه نصي + ملصق + صوت في الكول
  تفعيل الاذان في الكول / تعطيل الاذان في الكول  صوت الاذان في المكالمة بس
  تجربة الاذان                                  تجربة فورية (للادمن)
  مواقيت الصلاة                                 مواقيت اليوم بتوقيت القاهرة (للجميع)

- المواقيت: bot/adhan_times.py (aladhan بالطريقة المصرية، واحتياطي محلي بدون نت) بتوقيت القاهرة والتوقيت الصيفي.
- بيشتغل في الجروبات والقنوات (في القناة البوت لازم يكون مشرف ويقدر ينشر، والاوامر تتكتب جوه القناة).
- الملصقات (لكل صلاة ملصق) وملفات الصوت بتتحدد من لوحة المصنع «قسم الاذان»، والبوت بيقراها من
  قاعدة المصنع وقت الاذان فمفيش ريستارت ولا تحديث للبوتات.
- لو مفيش صوت اتحدد من المصنع بيتحمل اذان الحرم المكي تلقائي من يوتيوب مرة واحدة ويتخزن.
- لو فيه موسيقى شغالة في الكول: الاذان بيقطعها وبيرجع يكمل الموسيقى بعده.
ملف مستقل غير محمي بختم الحقوق.
"""
import datetime as _jk42_dt
import glob as _jk42_glob
import os as _jk42_os
import re as _jk42_re
import sqlite3 as _jk42_sq
import threading as _jk42_th
import time as _jk42_tm
from concurrent.futures import ThreadPoolExecutor as _jk42_Pool

try:
    from bot import adhan_times as JK42_T
except Exception as _jk42_err:      # pragma: no cover
    JK42_T = None
    print(f"adhan: تعذر تحميل مواقيت الصلاة: {type(_jk42_err).__name__}: {_jk42_err}", flush=True)

JK42_TEXT_SET = f"jk_adhan_text:{hmshelp}"
JK42_CALL_SET = f"jk_adhan_call:{hmshelp}"
JK42_WINDOW = 300                    # اقصى تأخير (ثواني) بعد الموعد لسه نبعت فيه (لو البوت اشتغل متأخر)
JK42_POOL = _jk42_Pool(max_workers=6)
JK42_DEAD = ("ChannelPrivate", "ChatIdInvalid", "PeerIdInvalid", "ChannelInvalid", "UserBannedInChannel")

JK42_QUERIES = {
    "normal": ("اذان الحرم المكي كامل", "اذان مكة المكرمة", "Makkah Adhan full"),
    "fajr": ("اذان الفجر الحرم المكي الصلاة خير من النوم", "اذان فجر مكة المكرمة"),
}
JK42_AUDIO_LOCK = _jk42_th.Lock()
JK42_AUDIO_FAIL = {}                 # kind -> وقت اخر فشل تحميل (بنعيد المحاولة بعد نص ساعة)

JK42_ON_ALL = ("تفعيل الاذان", "تفعيل الاذان في المحادثه", "تفعيل تنبيه الاذان", "تفعيل تنبيهات الاذان", "تفعيل تنبيه الصلاه")
JK42_OFF_ALL = ("تعطيل الاذان", "تعطيل الاذان في المحادثه", "تعطيل تنبيه الاذان", "تعطيل تنبيهات الاذان", "تعطيل تنبيه الصلاه")
JK42_ON_CALL = ("تفعيل الاذان في الكول", "تفعيل الاذان في المكالمه", "تفعيل الاذان في الاتصال", "تفعيل الاذان في المكالمات")
JK42_OFF_CALL = ("تعطيل الاذان في الكول", "تعطيل الاذان في المكالمه", "تعطيل الاذان في الاتصال", "تعطيل الاذان في المكالمات")
JK42_TIMES = ("مواقيت الصلاه", "مواقيت الاذان", "مواقيت الصلوات", "موعد الاذان", "موعد الصلاه", "اوقات الصلاه", "المواقيت")
JK42_TEST = ("تجربه الاذان", "تجربة الاذان", "اختبار الاذان")

JK42_CMDS = {}
for _w in JK42_ON_ALL:
    JK42_CMDS[_w] = "on_all"
for _w in JK42_OFF_ALL:
    JK42_CMDS[_w] = "off_all"
for _w in JK42_ON_CALL:
    JK42_CMDS[_w] = "on_call"
for _w in JK42_OFF_CALL:
    JK42_CMDS[_w] = "off_call"
for _w in JK42_TIMES:
    JK42_CMDS[_w] = "times"
for _w in JK42_TEST:
    JK42_CMDS[_w] = "test"


def jk42_norm(text):
    t = _jk42_re.sub("[ً-ٰـ]", "", (text or "").strip())
    t = t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")
    return " ".join(t.split())


JK42_CMDS = {jk42_norm(k): v for k, v in JK42_CMDS.items()}


def jk42_action(text):
    """اسم الامر لو النص امر اذان، وإلا None (بيشيل اسم البوت من اول الجملة)."""
    t = jk42_norm(text)
    try:
        nm = jk42_norm(get_bot_name() or "")
        if nm and t.startswith(nm + " "):
            t = t[len(nm) + 1:]
    except Exception:
        pass
    return JK42_CMDS.get(t)


# ---------------------------------------------------------------- اعدادات المصنع (ملصقات + صوت)
def jk42_setting(key, default=""):
    """بيقرا اعداد من قاعدة المصنع مباشرة (نفس طريقة البنك المشترك) فالتغيير في المصنع يظهر فورا."""
    try:
        path = str(RUNTIME_CONFIG.get("factory_db_path") or "")
        if not path or not _jk42_os.path.isfile(path):
            return default
        con = _jk42_sq.connect(path, timeout=5)
        try:
            row = con.execute("SELECT v FROM settings WHERE k=?", (key,)).fetchone()
        finally:
            con.close()
        return row[0] if row and row[0] else default
    except Exception:
        return default


def jk42_file_setting(key):
    """مسار ملف محفوظ في المصنع. المصنع بيخزن المسار نسبي لفولدر factory_assets (عشان النسخ الاحتياطي)."""
    p = jk42_setting(key)
    if not p:
        return ""
    if not _jk42_os.path.isabs(p):
        base = _jk42_os.path.join(_jk42_os.path.dirname(str(RUNTIME_CONFIG.get("factory_db_path") or "")), "factory_assets")
        p = _jk42_os.path.join(base, p)
    return p if _jk42_os.path.isfile(p) else ""


# ---------------------------------------------------------------- صوت الاذان
def jk42_cache_dir():
    d = _jk42_os.path.join(_jk42_os.getcwd(), "adhan_cache")
    _jk42_os.makedirs(d, exist_ok=True)
    return d


def jk42_cached(kind):
    for p in sorted(_jk42_glob.glob(_jk42_os.path.join(jk42_cache_dir(), f"{kind}.*"))):
        if not p.endswith((".part", ".ytdl", ".tmp")) and _jk42_os.path.getsize(p) > 100 * 1024:
            return p
    return ""


def jk42_pick_url(query):
    """اول نتيجة يوتيوب مدتها مناسبة لاذان واحد (من دقيقتين لـ 7 دقايق) عشان ما نجيبش ساعة كاملة."""
    import yt_dlp
    opts = {**jk_ydl_base(), "extract_flat": True, "skip_download": True}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(f"ytsearch10:{query}", download=False)
    entries = [e for e in ((info or {}).get("entries") or []) if e]
    link = lambda e: e.get("url") or ("https://www.youtube.com/watch?v=" + str(e.get("id")))
    for e in entries:
        if 100 <= (e.get("duration") or 0) <= 420:
            return link(e)
    for e in entries:       # لو يوتيوب ما رجّعش المدة: ناخد اول نتيجة العنوان بتاعها فيه اذان
        title = str(e.get("title") or "").lower()
        if not e.get("duration") and ("اذان" in title or "أذان" in title or "adhan" in title or "azan" in title):
            return link(e)
    return ""


def jk42_download(kind):
    """بيحمّل صوت الاذان مرة واحدة ويخزنه في adhan_cache. بيرجع المسار او ''."""
    if _jk42_tm.time() - JK42_AUDIO_FAIL.get(kind, 0) < 1800:
        return ""
    with JK42_AUDIO_LOCK:
        hit = jk42_cached(kind)
        if hit:
            return hit
        out = _jk42_os.path.join(jk42_cache_dir(), f"{kind}.%(ext)s")
        for q in JK42_QUERIES[kind]:
            try:
                url = jk42_pick_url(q)
                if not url:
                    continue
                jk_ydl_download(url, ["bestaudio/best", "ba/b", "best"], {"outtmpl": out})
                hit = jk42_cached(kind)
                if hit:
                    return hit
            except Exception as e:
                print(f"adhan audio ({kind}) '{q}': {type(e).__name__}: {str(e)[:120]}", flush=True)
        JK42_AUDIO_FAIL[kind] = _jk42_tm.time()
        return ""


def jk42_audio(key):
    """ملف صوت الاذان: اللي اتحدد من المصنع، وإلا المتحمل تلقائي. الفجر له صوته الخاص لو متاح."""
    if key == "fajr":
        p = jk42_file_setting("adhan_audio_fajr_path")
        if p:
            return p
    p = jk42_file_setting("adhan_audio_path")
    if p:
        return p
    if key == "fajr":
        p = jk42_cached("fajr") or jk42_download("fajr")
        if p:
            return p
    return jk42_cached("normal") or jk42_download("normal")


def jk42_prefetch():
    try:
        for kind, key in (("normal", "dhuhr"), ("fajr", "fajr")):
            jk42_audio(key)
    except Exception as e:
        print(f"adhan prefetch: {type(e).__name__}: {e}", flush=True)


# ---------------------------------------------------------------- الارسال
def jk42_dead(e):
    return type(e).__name__ in JK42_DEAD


def jk42_forget(cid):
    try:
        r.srem(JK42_TEXT_SET, cid)
        r.srem(JK42_CALL_SET, cid)
    except Exception:
        pass


def jk42_send_alert(cid, key):
    """الملصق الاول (لو متحدد للصلاة دي في المصنع) وبعده الرسالة."""
    sticker = jk42_file_setting(f"adhan_sticker_{key}")
    if sticker:
        try:
            app.send_sticker(cid, sticker)
        except Exception as e:
            if jk42_dead(e):
                raise
            print(f"adhan sticker {cid}: {type(e).__name__}: {str(e)[:100]}", flush=True)
    app.send_message(cid, JK42_T.adhan_text(key))


def jk42_notice_once(cid, code, text):
    try:
        if r.set(f"jk_adhan_notice:{code}:{cid}", 1, ex=86400, nx=True):
            app.send_message(cid, text)
    except Exception:
        pass


def jk42_call_adhan(cid, key):
    """بيشغل صوت الاذان في مكالمة الجروب. بيرجع 'ok' او سبب الفشل."""
    if not jk_assist_ready():
        return "no-assist"
    path = jk42_audio(key)
    if not path:
        return "no-audio"
    try:
        un = getattr(app.get_chat(cid), "username", None)
    except Exception:
        un = None
    err = jk_run(_ensure_in_chat(cid, un), 60)
    if err:
        JK_LAST_ERR["call"] = str(err)
        return f"join: {str(err)[:80]}"
    prev = JK_NOW.get(cid)
    if prev and prev.get("adhan"):
        return "already"
    item = {"title": f"اذان {JK42_T.NAMES_AR[key]}", "dur": "", "url": "", "stream": path, "audio": None,
            "headers": None, "thumb": None, "uploader": "", "views": None, "query": None, "video": False,
            "local": True, "tmpfile": None, "by": "الاذان", "adhan": True}
    try:
        jk_play_safe(cid, item, un)
    except JKNeedAdmin:
        return "no-call"
    except Exception as e:
        n = type(e).__name__
        if n in ("NoActiveGroupCall", "ChatAdminRequired"):
            return "no-call"
        return f"play: {n}: {str(e)[:80]}"
    if prev:        # كان فيه موسيقى شغالة: بترجع تكمل بعد الاذان
        JK_Q[cid] = [dict(prev)] + list(JK_Q.get(cid) or [])
    return "ok"


def jk42_fire_chat(cid, key, text=True, call=True):
    try:
        if text:
            jk42_send_alert(cid, key)
    except Exception as e:
        if jk42_dead(e):
            jk42_forget(cid)
            return
        print(f"adhan alert {cid}: {type(e).__name__}: {str(e)[:100]}", flush=True)
    if not call:
        return
    try:
        res = jk42_call_adhan(cid, key)
    except Exception as e:
        res = f"error: {type(e).__name__}: {str(e)[:80]}"
    if res == "no-call":
        jk42_notice_once(cid, "nocall", "⚠️ ما قدرتش اشغل الاذان في المكالمة 🎙\n"
                                        "افتح مكالمة صوتية في الجروب/القناة (او ارفع الحساب المساعد مشرف عشان يفتحها لوحده).")
    elif res not in ("ok", "already", "no-assist"):
        print(f"adhan call {cid}: {res}", flush=True)


def jk42_chats():
    try:
        text = {int(x) for x in r.smembers(JK42_TEXT_SET)}
        call = {int(x) for x in r.smembers(JK42_CALL_SET)}
    except Exception:
        return {}, {}
    return text, call


def jk42_fire(key):
    text, call = jk42_chats()
    for cid in sorted(text | call):
        JK42_POOL.submit(jk42_fire_chat, cid, key, cid in text, cid in call)
        _jk42_tm.sleep(0.15)


# ---------------------------------------------------------------- المجدول
def jk42_tick():
    if JK42_T is None or not getattr(app, "is_connected", False):
        return
    now = JK42_T.now()
    times = JK42_T.get_times(now.date())
    for key in JK42_T.KEYS:
        delta = (now - times[key]).total_seconds()
        if 0 <= delta <= JK42_WINDOW:
            if r.set(f"jk_adhan_fired:{now.date().isoformat()}:{key}", 1, ex=86400, nx=True):
                print(f"adhan: {key} {times[key].strftime('%H:%M')}", flush=True)
                jk42_fire(key)


def jk42_loop():
    _jk42_tm.sleep(60)
    last_prefetch = 0.0
    while True:
        try:
            jk42_tick()
            text, call = jk42_chats()
            if call and _jk42_tm.time() - last_prefetch > 1800:
                last_prefetch = _jk42_tm.time()
                JK42_POOL.submit(jk42_prefetch)
        except Exception as e:
            print(f"adhan loop: {type(e).__name__}: {e}", flush=True)
        _jk42_tm.sleep(15)


# ---------------------------------------------------------------- الاوامر
JK42_ADMIN_ONLY = "يجب انت تكون ادمن للقيام بذلك"


def jk42_is_channel(chat):
    return "CHANNEL" in str(getattr(chat, "type", "")).upper()


def jk42_handle(m, action):
    """بينفذ الامر. True لو اتعامل معاه."""
    cid = m.chat.id
    channel = jk42_is_channel(m.chat)
    sc = getattr(m, "sender_chat", None)
    if not channel and sc and jk42_is_channel(sc):
        return False        # نسخة تلقائية في الجروب المربوط من منشور قناة: الامر بينفذ في القناة نفسها
    if action == "times":
        m.reply(JK42_T.table_text(), quote=True)
        return True
    uid = m.from_user.id if m.from_user else 0
    anon = bool(not uid and sc and sc.id == cid)
    # القناة: مفيش حد ينشر فيها غير الادمنية
    if not (channel or anon or (uid and admin_pls(uid, cid))):
        m.reply(JK42_ADMIN_ONLY, quote=True)
        return True
    in_text = r.sismember(JK42_TEXT_SET, cid)
    in_call = r.sismember(JK42_CALL_SET, cid)
    note = ""
    if action in ("on_all", "on_call", "test") and not r.get(f"{hmshelp}:AssistSession"):
        note = "\nملحوظة: مفيش حساب مساعد مربوط، فالصوت في الكول مش هيشتغل ( التنبيه والملصق شغالين )."
    if action == "on_all":
        if in_text and in_call:
            m.reply("تم تفعيل الاذان في هذه المحادثة بنجاح 🌿❤️", quote=True)
        else:
            r.sadd(JK42_TEXT_SET, cid)
            r.sadd(JK42_CALL_SET, cid)
            m.reply("تم تفعيل الاذان في هذه المحادثة بنجاح 🌿❤️" + note, quote=True)
    elif action == "off_all":
        if not (in_text or in_call):
            m.reply("تم تعطيل الاذان في هذه المحادثة 🌿", quote=True)
        else:
            jk42_forget(cid)
            m.reply("تم تعطيل الاذان في هذه المحادثة 🌿", quote=True)
    elif action == "on_call":
        if in_call:
            m.reply("تم تفعيل الاذان في الكول بنجاح 🌿❤️", quote=True)
        else:
            r.sadd(JK42_CALL_SET, cid)
            m.reply("تم تفعيل الاذان في الكول بنجاح 🌿❤️\nهشغله بالحساب المساعد وقت كل صلاة." + note, quote=True)
    elif action == "off_call":
        if not in_call:
            m.reply("تم تعطيل الاذان في الكول 🌿", quote=True)
        else:
            r.srem(JK42_CALL_SET, cid)
            m.reply("تم تعطيل الاذان في الكول 🌿", quote=True)
    elif action == "test":
        key = JK42_T.next_prayer()[0]
        m.reply(f"جاري تجربة اذان {JK42_T.NAMES_AR[key]} ...🌿" + note, quote=True)
        JK42_POOL.submit(jk42_fire_chat, cid, key, True, True)
    return True


@app.on_message((filters.group | filters.channel) & filters.text, group=-394)
def jk42_cmd(c, m):
    handled = False
    try:
        action = jk42_action(m.text) if JK42_T else None
        if action:
            handled = jk42_handle(m, action)
    except Exception as e:
        print(f"adhan cmd: {type(e).__name__}: {e}", flush=True)
    if handled:
        m.stop_propagation()


# ---------------------------------------------------------------- قوائم الاوامر
try:
    _jk42_cmds = JK_I18N["ar"]["cmds"]
    if "تفعيل الاذان" not in _jk42_cmds:
        JK_I18N["ar"]["cmds"] = _jk42_cmds.replace(
            "» بنج -", "» تفعيل الاذان - تفعيل تنبيهات الصلاة في المحادثه\n» مواقيت الصلاة - مواقيت اليوم بتوقيت القاهرة\n» بنج -", 1)
except Exception as _jk42_err:
    print(f"adhan menu: {type(_jk42_err).__name__}: {_jk42_err}", flush=True)

if JK42_T is not None:
    _jk42_th.Thread(target=jk42_loop, daemon=True, name="jk42-adhan").start()
