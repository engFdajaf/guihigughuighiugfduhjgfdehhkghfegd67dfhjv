# -*- coding: utf-8 -*-
"""ذاكرة دائمة لقنوات الاشتراك الاجباري: البوت مابقاش يقول «ارفعني مشرف في القناة» بعد كل ريستارت.

المشكلة: بعد ايقاف السيرفر وتشغيله (او مسح ملفات الجلسة) بايروجرام بيفقد access_hash القناة، فاول
get_chat_member برقم القناة بيرجّع PEER_ID_INVALID. الكود القديم كان بيفهمها «البوت مش مشرف في القناة»
ويبعت التنبيه تاني بعد كل تشغيل، وكمان بيعامل المشتركين الحقيقيين كأنهم مش مشتركين.

الحل (من غير ما نلمس ملف مختوم):
  1. اي قناة البوت يشوفها بنجاح بنحفظ الـ access_hash بتاعها في قاعدة البيانات (r)، وعند التشغيل بنرجّعها
     لكاش بايروجرام تلقائي.
  2. لو القناة لسه مش معروفة: نرجّع المحفوظ ونجرب get_chat، وبعدها نسأل Bot API مباشرة (من غير access_hash)
     عن اشتراك العضو. يعني التحقق شغال حتى لو الجلسة اتمسحت.
  3. تنبيه «رقّي البوت مشرف» مابيتبعتش الا لو Bot API نفسه أكد ان البوت مش مشرف فعلا، ومرة كل ساعة
     حتى بعد الريستارت (الوقت بيتحفظ في قاعدة البيانات).
"""
import asyncio as _aio115
import inspect as _insp115
import json as _j115
import threading as _th115
import time as _t115

JK115_KEY = f"fsub_peers:{hmshelp}"
JK115_REMEMBER_GAP = 600                       # ثواني بين محاولتين لحفظ نفس القناة
JK115_MEMBER_ST = {"OWNER", "ADMINISTRATOR", "MEMBER", "CREATOR"}
_JK115_NOT_MEMBER = ("user not found", "participant_id_invalid", "user_not_participant",
                     "wrong user_id", "user_id_invalid", "invalid user_id")
_JK115_SEEN = {}                               # chat_id -> وقت اخر حفظ ناجح
JK115_NEG_TTL = 120                            # قناة فشل استرجاعها: ماتتحاولش تاني قبل كده (مفيش تعليق)
JK115_UNKNOWN_TTL = 30                         # نتيجة «مش مؤكد»: نفس الاجابة من غير ما نسأل تاني
_JK115_HEAL_FAIL = {}                          # chat_id -> وقت اخر فشل استرجاع
_JK115_UNKNOWN = {}                            # chat_id -> وقت اخر نتيجة «مش مؤكد»
_JK115_LOCK = _th115.Lock()


def _jk115_text(value):
    if isinstance(value, bytes):
        value = value.decode("utf-8", "ignore")
    return str(value or "")


def _jk115_load():
    try:
        raw = r.get(JK115_KEY)
        data = _j115.loads(_jk115_text(raw)) if raw else {}
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _jk115_is_channel(chat_id):
    try:
        return int(chat_id) < -1000000000000
    except (TypeError, ValueError):
        return False


def jk115_remember(chat_id):
    """يحفظ access_hash القناة (لو موجود في كاش بايروجرام) في قاعدة البيانات. True لو اتحفظ."""
    try:
        chat_id = int(chat_id)
    except (TypeError, ValueError):
        return False
    if not _jk115_is_channel(chat_id):
        return False
    now = _t115.time()
    with _JK115_LOCK:
        if now - _JK115_SEEN.get(chat_id, 0) < JK115_REMEMBER_GAP:
            return True
    try:
        row = app.storage.conn.execute(
            "SELECT access_hash, type, username FROM peers WHERE id=?", (chat_id,)).fetchone()
        if not row or not row[0]:
            return False
        value = [int(row[0]), str(row[1] or "channel"), row[2] or None]
        with _JK115_LOCK:
            data = _jk115_load()
            if data.get(str(chat_id)) != value:
                data[str(chat_id)] = value
                r.set(JK115_KEY, _j115.dumps(data, ensure_ascii=False, separators=(",", ":")))
            if len(_JK115_SEEN) > 5000:
                _JK115_SEEN.clear()
            _JK115_SEEN[chat_id] = now
        return True
    except Exception as e:
        print(f"jk115 remember: {type(e).__name__}", flush=True)
        return False


def jk115_restore():
    """يرجّع القنوات المحفوظة في كاش بايروجرام. بيرجع عددها."""
    data = _jk115_load()
    peers = []
    for cid, value in data.items():
        try:
            access_hash, ptype, username = value
            peers.append((int(cid), int(access_hash), ptype or "channel", username, None))
        except Exception:
            continue
    if not peers:
        return 0
    res = app.storage.update_peers(peers)
    if _insp115.isawaitable(res):
        loop = getattr(app, "loop", None)
        try:
            _aio115.get_running_loop()
            in_loop = True
        except RuntimeError:
            in_loop = False
        if in_loop:                                   # جوه اللوب نفسه: نجدول من غير ما نستنى (منع deadlock)
            _aio115.ensure_future(res)
        elif loop is not None:
            _aio115.run_coroutine_threadsafe(res, loop).result(10)
        else:
            res.close()
            return 0
    return len(peers)


def jk115_heal(c, chat_id):
    """يحاول يخلّي بايروجرام يعرف القناة تاني. True لو get_chat نجح. الفشل بيتحفظ دقيقتين عشان مفيش تعليق."""
    now = _t115.time()
    if now - _JK115_HEAL_FAIL.get(chat_id, 0) < JK115_NEG_TTL:
        return False
    try:
        jk115_restore()
    except Exception as e:
        print(f"jk115 restore: {type(e).__name__}", flush=True)
    try:
        c.get_chat(chat_id)
        _JK115_HEAL_FAIL.pop(chat_id, None)
        return True
    except Exception as e:
        if len(_JK115_HEAL_FAIL) > 2000:
            _JK115_HEAL_FAIL.clear()
        _JK115_HEAL_FAIL[chat_id] = now
        print(f"jk115 heal ({chat_id}): {type(e).__name__}", flush=True)
        return False


def jk115_botapi(method, params, timeout=3.0):
    """استدعاء Bot API مباشرة. بيرجع الـ dict او None. مابيطبعش التوكن في اي رسالة خطأ."""
    try:
        import requests as _rq115
        resp = _rq115.post(f"https://api.telegram.org/bot{token}/{method}", data=params, timeout=timeout)
        data = resp.json()
        if isinstance(data, dict):
            return data
    except Exception as e:
        print(f"jk115 botapi {method}: {type(e).__name__}", flush=True)
    return None


def jk115_botapi_member(chat_id, uid):
    """اشتراك العضو عن طريق Bot API: True / False / None (None = مش مؤكد)."""
    data = jk115_botapi("getChatMember", {"chat_id": chat_id, "user_id": int(uid)})
    if not data:
        return None
    if data.get("ok"):
        member = data.get("result") or {}
        status = member.get("status")
        if status in ("creator", "administrator", "member"):
            return True
        if status == "restricted":
            return bool(member.get("is_member"))
        return False
    desc = str(data.get("description") or "").lower()
    if any(hint in desc for hint in _JK115_NOT_MEMBER):
        return False
    return None


def jk115_bot_is_admin(chat_id):
    """البوت نفسه مشرف في القناة؟ True / False / None (مش مؤكد) — بالسؤال المباشر من Bot API."""
    try:
        my_id = int(str(token).split(":")[0])
    except Exception:
        return None
    data = jk115_botapi("getChatMember", {"chat_id": chat_id, "user_id": my_id})
    if data and data.get("ok"):
        return (data.get("result") or {}).get("status") in ("creator", "administrator")
    return None


def jk115_member_after_peer_error(c, chat_id, uid):
    """بعد PEER_ID_INVALID: نرجّع الذاكرة ونعيد السؤال، وبعدها Bot API. True / False / None."""
    if _t115.time() - _JK115_UNKNOWN.get(chat_id, 0) < JK115_UNKNOWN_TTL:
        return None                                  # لسه مش مؤكد من قريب: مانعطّلش الرسايل بسؤال تاني
    res = _jk115_member_after_peer_error(c, chat_id, uid)
    if res is None:
        if len(_JK115_UNKNOWN) > 2000:
            _JK115_UNKNOWN.clear()
        _JK115_UNKNOWN[chat_id] = _t115.time()
    else:
        _JK115_UNKNOWN.pop(chat_id, None)
    return res


def _jk115_member_after_peer_error(c, chat_id, uid):
    if jk115_heal(c, chat_id):
        try:
            member = c.get_chat_member(chat_id, uid)
            st = getattr(member, "status", None)
            st = str(getattr(st, "name", st) or "").upper()
            if st in JK115_MEMBER_ST:
                jk115_remember(chat_id)
                return True
            if st == "RESTRICTED":
                return bool(getattr(member, "is_member", True))
            return False
        except Exception as e:
            text = f"{type(e).__name__} {e}"
            if "USER_NOT_PARTICIPANT" in text or "UserNotParticipant" in text:
                return False
    return jk115_botapi_member(chat_id, uid)


def _jk115_boot():
    for _ in range(900):
        _t115.sleep(1)
        if getattr(app, "is_connected", False):
            break
    else:
        return
    try:
        count = jk115_restore()
        if count:
            print(f"jk115: restored {count} saved channel peers", flush=True)
    except Exception as e:
        print(f"jk115 boot: {type(e).__name__}", flush=True)


if not any(t.name == "jk115-peers" for t in _th115.enumerate()):
    _th115.Thread(target=_jk115_boot, daemon=True, name="jk115-peers").start()
