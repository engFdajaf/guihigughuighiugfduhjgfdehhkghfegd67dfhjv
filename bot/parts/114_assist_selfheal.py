# -*- coding: utf-8 -*-
"""اصلاح «الحساب المساعد مربوط لكن غير شغال حالياً».

الحساب المساعد كان بيتشغّل محاولة واحدة بس بعد بدء البوت بـ 8 ثواني؛ لو فشلت (نت / ضغط تليجرام / عطل لحظي)
بيفضل واقف لحد ما حد يعيد الربط يدوي. هنا:
  1) حارس بيحاول يشغّله تاني تلقائي (كل ثانية في اول 5 محاولات، بعدها كل 5 ثواني، وبعد 10 محاولات كل 15 ثانية عشان تليجرام ما يعملش FloodWait) طول ما الجلسة محفوظة وهو واقف.
  2) لو حد كتب «تشغيل» والمساعد واقف، بنحاول نشغّله مرة قبل ما نرد بالخطأ.
جلسة منتهية/ملغية (AUTH_KEY / SESSION_REVOKED ...) مبتتكررش محاولتها: لازم اعادة ربط.
"""
import threading as _t114
import time as _tm114

_JK114_LOCK = _t114.Lock()
_JK114_STATE = {"last": 0.0, "fails": 0, "dead": False}
_JK114_BOOT_LOCK = _t114.Lock()
_JK114_BOOTING = {"on": False, "sess": None}
_JK114_FATAL = ("AUTH_KEY", "SESSION_REVOKED", "SESSION_EXPIRED", "USER_DEACTIVATED", "تالفة")


def jk114_heal(force=False):
    """بيحاول يشغّل المساعد لو واقف. بيرجع True لو شغال بعدها."""
    try:
        if jk_assist_ready():
            _JK114_STATE.update(fails=0, dead=False)
            return True
        if not r.get(f"{hmshelp}:AssistSession"):
            return False
        if _JK114_STATE["dead"]:
            return False
        if _JK114_BOOTING["on"]:
            return False          # فيه تشغيل شغال دلوقتي: ما نبدأش تاني فوقه (كان بيقفل التشغيل الاول ويفضل يقع ويقوم)
        if not _JK114_LOCK.acquire(blocking=False):
            return False
        try:
            now = _tm114.time()
            wait = 1 if _JK114_STATE["fails"] < 5 else (5 if _JK114_STATE["fails"] < 10 else 15)
            if not force and now - _JK114_STATE["last"] < wait:
                return False
            _JK114_STATE["last"] = now
            ok, msg = jk_assist_boot()
            if ok and jk_assist_ready():
                _JK114_STATE.update(fails=0, dead=False)
                print("assistant self-heal: started", flush=True)
                return True
            _JK114_STATE["fails"] = min(_JK114_STATE["fails"] + 1, 10)
            if any(x in str(msg or "") for x in _JK114_FATAL):
                _JK114_STATE["dead"] = True
            print(f"assistant self-heal: failed ({str(msg)[:120]})", flush=True)
            return False
        finally:
            _JK114_LOCK.release()
    except Exception as e:
        print(f"assistant self-heal: {type(e).__name__}: {e}", flush=True)
        return False


def _jk114_watch():
    _tm114.sleep(12)
    while True:
        try:
            jk114_heal()
        except Exception:
            pass
        _tm114.sleep(1)


try:
    _t114.Thread(target=_jk114_watch, daemon=True).start()
except Exception as _e114:
    print(f"assistant self-heal thread: {_e114}", flush=True)


_jk114_inner_boot = jk_assist_boot


def jk_assist_boot():
    """تشغيل المساعد مرة واحدة في كل وقت: اي نداء تاني (الريستارت، الحارس، الربط اليدوي) بيستنى الاول يخلص
    بدل ما يقفله بـ _shutdown ويعمل ازدواج؛ ولو المساعد شغال بنفس الجلسة مفيش اعادة تشغيل."""
    with _JK114_BOOT_LOCK:
        try:
            sess = r.get(f"{hmshelp}:AssistSession")
        except Exception:
            sess = None
        if sess is not None and jk_assist_ready() and sess == _JK114_BOOTING.get("sess"):
            return True, ""
        _JK114_BOOTING["on"] = True
        try:
            res = _jk114_inner_boot()
        finally:
            _JK114_BOOTING["on"] = False
        try:
            if res and res[0]:
                _JK114_BOOTING["sess"] = sess
                _JK114_STATE.update(fails=0, dead=False)
        except Exception:
            pass
        return res


def jk114_wait_ready(timeout=25):
    """لو المساعد بيشتغل دلوقتي نستناه، ولو واقف نحاول نشغله مرة؛ بيرجع True لو بقى شغال."""
    end = _tm114.time() + timeout
    tried = False
    while _tm114.time() < end:
        if jk_assist_ready():
            return True
        if _JK114_BOOTING["on"]:
            _tm114.sleep(0.5)
            continue
        if _JK114_STATE["dead"] or tried:
            return False
        tried = True
        jk114_heal(force=True)
    return jk_assist_ready()


def jk_assist_unavailable_text():
    """اي حالة المساعد فيها مش شغال = نفس الرسالة البسيطة (من غير «مربوط لكن غير شغال»)."""
    return "- لا يوجد حساب مساعد في البوت ⚡."


_jk114_orig_play = jk_cmd_play


def jk_cmd_play(c, m, query, video, tgt=None):
    if not jk_assist_ready() and r.get(f"{hmshelp}:AssistSession"):
        jk114_wait_ready(1)
    return _jk114_orig_play(c, m, query, video, tgt)
