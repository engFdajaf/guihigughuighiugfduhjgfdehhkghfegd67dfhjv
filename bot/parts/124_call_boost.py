# -*- coding: utf-8 -*-
"""اصلاح بطء الدخول للكول + «كارت التشغيل بيظهر لكن مفيش صوت».

الاسباب اللي اتلاقت في الكود (من غير ما نلمس الملفات المحمية، بنعيد تعريف الدوال بالاسم لأن كل حاجة بتتقرا وقت التشغيل):

  1) فحص بدء الصوت (120) كان بيستنى 2.5 ثانية بس. ستريم يوتيوب بياخد عادة 3-8 ثواني عشان ffmpeg يبدأ، فالفحص كان
     بيحكم غلط «الصوت واقف» ويبدأ يحمّل الملف كله من اول وجديد (بطيء جدا) ويقطع/يعيد الاغنية، ولو التحميل فشل
     الخطأ كان بيتبلع في الخلفية والكارت يفضل ظاهر من غير صوت.
  2) مهلة play() كانت 8 ثواني ومهلة الانضمام 10: اول انضمام للكول ممكن ياخد اكتر، والمهلة بتلغي الـcoroutine في نص
     الانضمام وتسيب الكول نص منضم، فالمحاولة التانية بتفشل او تشتغل من غير صوت.
  3) JK_NOW (الحاجة اللي بتقول «فيه اغنية شغالة») كانت بتفضل مليانة لو الستريم وقف من غير ما تيليجرام يبعت StreamEnded،
     فكل طلب بعد كده كان بيتحط «في القائمة» ويظهر كارت من غير ما يشتغل ابدا.
  4) كل تشغيل كان بيعمل: بحث/استخراج الرابط ثم (بعده) انضمام الحساب المساعد للجروب + get_chat_member كل مرة؛ يعني
     الوقتين ورا بعض.

الحل:
  • الانضمام للجروب بيبدأ في الخلفية في نفس لحظة استخراج الرابط (بالتوازي) + كاش «المساعد جوه الجروب» 10 دقايق.
  • مهلة play() 20ث والانضمام 15ث (بدل 8 / 10) عشان ما نقطعش الانضمام في النص.
  • فحص الصوت لحد 10 ثواني بفحص كل ربع ثانية؛ الصوت لو بدأ في اي لحظة بنسيبه يكمّل من غير ما نلمسه.
  • لو الصوت فعلا ما بدأش بعد المهلة: نحمّل الملف ونشغله، وبنتأكد تاني؛ ولو فشل بنبعت رسالة واضحة ونكمل للتالي بدل الصمت.
  • لو المستخدم ضغط ايقاف/تخطي اثناء الفحص ما بنعيدش تشغيل حاجة.
  • تنظيف تلقائي لحالة «شغالة» العالقة قبل اي طلب تشغيل جديد.
الرجوع للسلوك القديم: JK_CALL_BOOST=0
"""
import os as _o124
import threading as _th124
import time as _tm124
import asyncio as _aio124

JK124_ON = _o124.environ.get("JK_CALL_BOOST", "1") != "0"
JK124_JOIN_TTL = 600           # «المساعد جوه الجروب» (ث)
JK124_VERIFY_FOR = 10.0        # اقصى انتظار لبدء الصوت على الستريم (ث)
JK124_VERIFY_FILE = 8.0        # اقصى انتظار لبدء الصوت بعد التحويل لملف (ث)
JK124_POLL = 0.25
JK124_STALE_AFTER = 25         # الاغنية دي اقدم من كده ولو الكول مش موجود = عالقة (ث)
JK124_FAIL_TEXT = "<b>تعذر تشغيل المقطع ده، جرب اسم تاني او رابط تاني 🚦</b>"

_JK124_ORIG = (_jk120_played, _jk120_verify_bg, _jk120_start)   # للرجوع للسلوك القديم لو JK_CALL_BOOST=0
JK124_JOINED = {}              # cid -> وقت اخر تأكيد ان المساعد جوه الجروب
JK124_STOP = {}                # cid -> وقت اخر ايقاف/تخطي من مستخدم
_JK124_NOT_IN_CALL = ("NotInCall", "NoActive", "GroupCallNotFound", "GroupcallForbidden")

if JK124_ON:
    JK120_PLAY_TO = 20
    JK120_JOIN_TO = 15
    JK120_VERIFY_FOR = JK124_VERIFY_FOR
    JK120_POLL = JK124_POLL


# ------------------------------------------------------------------ كاش الانضمام + انضمام مسبق
_jk124_orig_ensure = _ensure_in_chat


async def _ensure_in_chat(cid, username):
    if JK124_ON:
        t = JK124_JOINED.get(cid)
        if t and _tm124.time() - t < JK124_JOIN_TTL:
            return None
    err = await _jk124_orig_ensure(cid, username)
    if JK124_ON and not err:
        JK124_JOINED[cid] = _tm124.time()
    return err


def jk124_prewarm(cid, username):
    """يبدأ انضمام المساعد للجروب دلوقتي (في الخلفية) عشان يخلص وقت ما الرابط يكون جاهز."""
    try:
        t = JK124_JOINED.get(cid)
        if (t and _tm124.time() - t < JK124_JOIN_TTL) or JK_LOOP is None:
            return False
        _aio124.run_coroutine_threadsafe(_ensure_in_chat(cid, username), JK_LOOP)
        return True
    except Exception as e:
        print(f"jk124 prewarm: {type(e).__name__}: {e}", flush=True)
        return False


# ------------------------------------------------------------------ تسجيل بداية التشغيل + ايقاف المستخدم
_jk124_orig_play_item = _play_item


async def _play_item(cid, item):
    await _jk124_orig_play_item(cid, item)
    try:
        item["_t124"] = _tm124.time()
    except Exception:
        pass


_jk124_prev_control = jk_control


def jk_control(cid, action):
    if action in ("stop", "skip"):
        JK124_STOP[cid] = _tm124.time()
    return _jk124_prev_control(cid, action)


# ------------------------------------------------------------------ فحص بدء الصوت
def _jk124_wait_audio(cid, item, window):
    """'ok' الصوت بدأ | 'silent' واقف | 'stopped' المستخدم وقّفه او اتغيرت الاغنية | 'unknown' مفيش طريقة نتأكد."""
    calls = JK_ASSIST.get("calls")
    fn = getattr(calls, "played_time", None)
    if fn is None:
        return "unknown"
    t0 = _tm124.time()
    end = t0 + window
    while _tm124.time() < end:
        if JK124_STOP.get(cid, 0) >= t0 - 0.05:
            return "stopped"
        cur = JK_NOW.get(cid)
        if item is not None and cur is not item:
            return "silent" if cur is None else "stopped"
        try:
            if (jk_run(fn(cid), 5) or 0) > 0:
                return "ok"
        except Exception as e:
            if type(e).__name__ in ("AttributeError", "NotImplementedError", "TypeError"):
                return "unknown"
        _tm124.sleep(JK124_POLL)
    return "ok" if (item is None or JK_NOW.get(cid) is item) and _jk124_played_once(fn, cid) else "silent"


def _jk124_played_once(fn, cid):
    try:
        return (jk_run(fn(cid), 5) or 0) > 0
    except Exception:
        return False


def _jk120_played(cid):
    """نفس عقد 120: True/False/None، بس بالمهلة الاطول."""
    r_ = _jk124_wait_audio(cid, JK_NOW.get(cid), JK120_VERIFY_FOR)
    return {"ok": True, "silent": False}.get(r_)


def _jk124_fail(cid, item):
    print(f"call-boost {cid}: playback failed, skipping", flush=True)
    try:
        app.send_message(cid, JK124_FAIL_TEXT, parse_mode=_enums.ParseMode.HTML)
    except Exception as e:
        print(f"call-boost notify {cid}: {type(e).__name__}: {e}", flush=True)
    try:
        if JK_NOW.get(cid) is item or JK_NOW.get(cid) is None:
            JK_NOW.pop(cid, None)
            jk_cleanup_item(item)
            if JK_Q.get(cid):
                jk_run(_next(cid), 60)
            else:
                jk_run(_stop_chat(cid), 30)
    except Exception as e:
        print(f"call-boost cleanup {cid}: {type(e).__name__}: {e}", flush=True)


def _jk120_verify_bg(cid, item, un):
    """بيتأكد في الخلفية ان الصوت بدأ. لو بدأ في اي وقت جوه المهلة مبنلمسوش. لو واقف: ملف محلي وتاكيد تاني."""
    t0 = _tm124.time()
    try:
        state = _jk124_wait_audio(cid, item, JK120_VERIFY_FOR)
        if state != "silent":
            return
        if JK124_STOP.get(cid, 0) >= t0 - 0.05 or JK_NOW.get(cid) not in (None, item):
            return
        print(f"call-boost {cid}: stream silent after {JK120_VERIFY_FOR:.0f}s, falling back to file", flush=True)
        _jk120_play_file(cid, item, un)
        if _jk124_wait_audio(cid, item, JK124_VERIFY_FILE) == "silent":
            _jk124_fail(cid, item)
    except Exception as e:
        print(f"call-boost bg {cid}: {type(e).__name__}: {e}", flush=True)
        if JK124_STOP.get(cid, 0) < t0 - 0.05:
            _jk124_fail(cid, item)


def _jk120_start(cid, item, un):
    """play() بمهلة كافية، ومحاولة واحدة بعد الانضمام للجروب لو لزم (كاش الانضمام بيتمسح قبلها)."""
    try:
        return jk_run(_play_item(cid, item), JK120_PLAY_TO)
    except Exception as e0:
        n0 = type(e0).__name__
        if n0 not in ("ChatAdminRequired", "TimeoutError"):
            raise
        JK124_JOINED.pop(cid, None)
        err = jk_run(_ensure_in_chat(cid, un), JK120_JOIN_TO)
        if err:
            if n0 == "ChatAdminRequired":
                raise JKNeedAdmin(err)
            raise RuntimeError(err)
        return jk_run(_play_item(cid, item), JK120_PLAY_TO)


_jk124_prev_play_safe = jk_play_safe


def jk_play_safe(cid, item, un):
    try:
        return _jk124_prev_play_safe(cid, item, un)
    except Exception:
        JK124_JOINED.pop(cid, None)
        raise


# ------------------------------------------------------------------ تنظيف حالة «شغالة» العالقة
def jk124_sanitize(cid):
    """لو JK_NOW مليانة بس المساعد مش في كول فعلا (الستريم وقف من غير StreamEnded) نفضّيها عشان الطلب الجاي يشتغل."""
    try:
        item = JK_NOW.get(cid)
        if not item or _tm124.time() - (item.get("_t124") or _tm124.time()) < JK124_STALE_AFTER:
            return False
        fn = getattr(JK_ASSIST.get("calls"), "played_time", None)
        if fn is None:
            return False
        try:
            jk_run(fn(cid), 5)
            return False
        except Exception as e:
            if not any(k in type(e).__name__ for k in _JK124_NOT_IN_CALL):
                return False
        print(f"call-boost {cid}: clearing stale now-playing state", flush=True)
        JK_NOW.pop(cid, None)
        jk_cleanup_item(item)
        for it in (JK_Q.pop(cid, None) or []):
            jk_cleanup_item(it)
        globals().get("JK119_REPEAT", set()).discard(cid)
        return True
    except Exception as e:
        print(f"call-boost sanitize: {type(e).__name__}: {e}", flush=True)
        return False


_jk124_prev_cmd_play = jk_cmd_play


def jk_cmd_play(c, m, query, video, tgt=None):
    if JK124_ON:
        try:
            cid = tgt.id if tgt else m.chat.id
            if jk_assist_ready():
                jk124_sanitize(cid)
                if not jk_is_nsfw(query or "") and not jk_is_nsfw(getattr(m, "text", None) or ""):
                    jk124_prewarm(cid, getattr(tgt or m.chat, "username", None))
        except Exception as e:
            print(f"jk124 pre-play: {type(e).__name__}: {e}", flush=True)
    return _jk124_prev_cmd_play(c, m, query, video, tgt=tgt)


if not JK124_ON:
    _jk120_played, _jk120_verify_bg, _jk120_start = _JK124_ORIG
