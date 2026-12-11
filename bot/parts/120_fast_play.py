# -*- coding: utf-8 -*-
"""تشغيل اسرع وما بيعلقش + حالة المساعد من غير «مربوط لكن غير شغال».

المشاكل:
  1) jk_play_safe كان بيستنى لحد 90 ثانية للتشغيل، وبعدها يعيد 60 + 90 تاني = ممكن 4 دقايق شغّال محجوز على worker واحد،
     ولما كذا واحد يطلبوا اغاني مع بعض كل الـworkers بتتحجز والبوت بيعلّق.
  2) المساعد كان ممكن يدخل الكول و`play()` يرجع نجاح لكن الرابط (يوتيوب) ما بيشتغلش = كول من غير صوت. الفولباك
     (تحميل ملف) كان بيشتغل بس لو play طلّعت exception، فالحالة الصامتة ما كانتش بتتصلّح.
  3) كل تشغيل كان بيستخرج رابط يوتيوب من الاول (ثواني) حتى لو نفس الاغنية اتشغلت من دقايق.
  4) جملة «مربوط لكن غير شغال ❌» مش موجودة في اي بوت تاني: المساعد يا شغال يا مش مربوط.

الحل (من غير تعديل الملف المحمي 13_assistant_player.py):
  • مهلة التشغيل 25ث بدل 90، ومحاولة واحدة بعد الانضمام للكول.
  • بعد play بنتأكد ان الصوت فعلا بدأ (played_time > 0 خلال ~5 ثواني)؛ لو لأ → نحمّل الملف ونشغله (بيشتغل دايما).
  • كاش 15 دقيقة لروابط البث (اعادة نفس الاغنية فورية).
  • حالة المساعد: شغال ✅ او «غير مربوط ❌»؛ لو لسه بيقوم بنبدأ تشغيله في الخلفية ونرد «جاري التشغيل ⏳».
"""
import threading as _t120
import time as _tm120

JK120_PLAY_TO = 8             # اقصى انتظار لـ play() (ث)
JK120_JOIN_TO = 10            # اقصى انتظار للانضمام للكول (ث)
JK120_VERIFY_FOR = 2.5        # بنستنى الصوت يبدأ فعلا لحد كام ثانية (في الخلفية، الرد مش بيستناها)
JK120_POLL = 0.1              # فاصل فحص بدء الصوت (ث)
JK120_STATUS_WAIT = 1         # اقصى انتظار لحالة المساعد (ث)
JK120_BG_VERIFY = True        # فحص الصوت + الفولباك في الخلفية: الرد بيطلع بمجرد دخول الكول
JK120_RESOLVE_TTL = 900       # كاش روابط البث (ث)
JK120_CACHE = {}
JK120_CACHE_LOCK = _t120.Lock()


# ------------------------------------------------------------------ كاش الروابط
_jk120_orig_resolve = jk_resolve


def jk_resolve(q, video=False):
    key = (str(q).strip().lower(), bool(video))
    now = _tm120.time()
    with JK120_CACHE_LOCK:
        hit = JK120_CACHE.get(key)
    if hit and now - hit[0] < JK120_RESOLVE_TTL and hit[1].get("stream"):
        return dict(hit[1])
    res = _jk120_orig_resolve(q, video)
    try:
        if res and res.get("stream"):
            with JK120_CACHE_LOCK:
                if len(JK120_CACHE) > 300:
                    for k in [k for k, v in JK120_CACHE.items() if now - v[0] >= JK120_RESOLVE_TTL] or list(JK120_CACHE)[:100]:
                        JK120_CACHE.pop(k, None)
                JK120_CACHE[key] = (now, dict(res))
    except Exception:
        pass
    return res


# ------------------------------------------------------------------ التشغيل
def _jk120_played(cid):
    """True لو الصوت بدأ فعلا، False لو واقف، None لو الدالة مش متاحة في نسخة py-tgcalls."""
    calls = JK_ASSIST.get("calls")
    fn = getattr(calls, "played_time", None)
    if fn is None:
        return None
    end = _tm120.time() + JK120_VERIFY_FOR
    while _tm120.time() < end:
        try:
            if (jk_run(fn(cid), 5) or 0) > 0:
                return True
        except Exception as e:
            if type(e).__name__ in ("AttributeError", "NotImplementedError", "TypeError"):
                return None
            # NoActiveGroupCall وشبهه: نعتبره واقف
            return False
        _tm120.sleep(JK120_POLL)
    return False


def _jk120_start(cid, item, un):
    """play() بمهلة قصيرة، ومحاولة واحدة بعد الانضمام للكول لو لزم."""
    try:
        return jk_run(_play_item(cid, item), JK120_PLAY_TO)
    except Exception as e0:
        n0 = type(e0).__name__
        if n0 not in ("ChatAdminRequired", "TimeoutError"):
            raise
        err = jk_run(_ensure_in_chat(cid, un), JK120_JOIN_TO)
        if err:
            if n0 == "ChatAdminRequired":
                raise JKNeedAdmin(err)
            raise RuntimeError(err)
        return jk_run(_play_item(cid, item), JK120_PLAY_TO)


def _jk120_play_file(cid, item, un):
    """فولباك مضمون: تحميل الملف على السيرفر وتشغيله."""
    item["_fb"] = True
    if item["video"]:
        path = jk_download_local(item["query"])
    else:
        _, path = jk_ydl_download(item["query"], ["bestaudio/best", "b", "best"], {"max_filesize": 150 * 1024 * 1024})
    item.update(stream=path, audio=None, headers=None, local=True, tmpfile=path)
    return _jk120_start(cid, item, un)


_NO_FALLBACK = ("NoActiveGroupCall", "AlreadyJoinedError", "JKNeedAdmin", "GroupcallForbidden")


def _jk120_verify_bg(cid, item, un):
    """بيتأكد في الخلفية ان الصوت بدأ؛ لو واقف يبدّل لملف محلي. الرد على المستخدم مش بيستنّاه."""
    try:
        if _jk120_played(cid) is False:
            print(f"fast-play {cid}: stream silent, falling back to file", flush=True)
            _jk120_play_file(cid, item, un)
    except Exception as e:
        print(f"fast-play bg fallback {cid}: {type(e).__name__}: {e}", flush=True)


def jk_play_safe(cid, item, un):
    last = None
    for attempt in range(3):                      # GROUPCALL_INVALID: مكالمة قديمة في الكاش (زي 47_groupcall_invalid_fix)
        try:
            _jk120_start(cid, item, un)
            if item.get("local") or not item.get("query"):
                return
            if JK120_BG_VERIFY:
                _t120.Thread(target=_jk120_verify_bg, args=(cid, item, un), daemon=True).start()
                return
            if _jk120_played(cid) is not False:
                return
            # دخل الكول لكن الصوت ما بدأش: الرابط مش شغال → ملف محلي
            print(f"fast-play {cid}: stream silent, falling back to file", flush=True)
            _jk120_play_file(cid, item, un)
            return
        except Exception as e:
            last = e
            n = type(e).__name__
            if globals().get("_gc_is_invalid") and _gc_is_invalid(e) and attempt < 2:
                jk_groupcall_reset(cid)
                _tm120.sleep(0.2)
                continue
            if n in _NO_FALLBACK or item.get("local") or item.get("_fb") or not item.get("query"):
                raise
            try:
                _jk120_play_file(cid, item, un)         # فشل/مهلة: ملف محلي بدل ما نرد بخطأ
                return
            except Exception as e2:
                item["query"] = None                    # عشان jk_cmd_play ما يحمّلش تاني بنفس الفولباك
                raise e2 if type(e2).__name__ in _NO_FALLBACK else e
    raise last


# ------------------------------------------------------------------ مهل الانضمام/التشغيل في jk_cmd_play (الملف المحمي بيحط 60/90)
_jk120_orig_run = jk_run


def jk_run(coro, timeout=120):
    try:
        nm = getattr(getattr(coro, "cr_code", None), "co_name", "")
        if nm == "_ensure_in_chat":
            timeout = min(timeout, JK120_JOIN_TO)
        elif nm == "_play_item":
            timeout = min(timeout, JK120_PLAY_TO)
    except Exception:
        pass
    return _jk120_orig_run(coro, timeout)


# ------------------------------------------------------------------ حالة المساعد
_jk120_orig_status = jk_assist_status


def jk_assist_status():
    """3 حالات بس ومفيش «مربوط لكن غير شغال» ولا «جاري التشغيل ⏳» ولا «غير مربوط (استخدم ...)»:
    شغال ✅ (بالتفاصيل) او نفس رسالة البوتات التانية البسيطة. لو لسه بيقوم بنستناه ثانية واحدة بس."""
    if not jk_assist_ready() and r.get(f"{hmshelp}:AssistSession"):
        try:
            jk114_wait_ready(JK120_STATUS_WAIT)
        except Exception:
            pass
    if jk_assist_ready():
        return _jk120_orig_status()
    return "- لا يوجد حساب مساعد في البوت ⚡."


# ------------------------------------------------------------------ رسالة «حدث خطأ اثناء انضمام الحساب المساعد»
# jk_cmd_play كان بيعرضها على اي خطأ تشغيل (مهلة، يوتيوب حاجب، صيغة مش متاحة ...) مع انها خاصة بفشل الانضمام بس.
# الحل: اخطاء التشغيل (اللي جاية من jk_clean_err) بتتعرض بنصها الواضح بس؛ رسالة الدعم بتفضل لفشل الانضمام الحقيقي.
class _JKPlayErr(str):
    pass


_jk120_orig_clean_err = jk_clean_err


def jk_clean_err(e):
    out = _jk120_orig_clean_err(e)
    return _JKPlayErr(str(out or "").strip() or "حصلت مشكلة مؤقتة في التشغيل، جرب تاني بعد شوية")


_jk120_orig_support = jk_support_text


def jk_support_text(extra=""):
    if isinstance(extra, _JKPlayErr):
        return str(extra)
    return _jk120_orig_support(extra)
