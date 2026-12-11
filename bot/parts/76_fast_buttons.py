# -*- coding: utf-8 -*-
"""سرعة /start وزر السورس / مبرمج السورس.

السبب: فيديو السورس ملف محلي، وكل ضغطة بتعمل رفع كامل للفيديو لتيليجرام، وبعدها طلب تاني لتلوين الازرار.
نفس الشي لصورة /start لو كانت ملف محلي. هنا بنرفع مرة واحدة بس ونحفظ file_id (في الذاكرة وفي القاعدة عشان يفضل بعد
الريستارت)، وبعدها كل ضغطة = طلب واحد بالـfile_id والازرار الملونة جاهزة فيه.
  * لو الملف اتغير (مسار/وقت تعديل/حجم) الكاش بيتجدد لوحده. لو الارسال بالـfile_id فشل بنرجع للطريقة القديمة.
  * ملفات 07 و12 مختومة فمش بنعدّل فيهم: بنعيد تعريف send_source_menu و jk_send_start هنا (hooks بتقرأ من نفس الـnamespace).
  * /start: تجهيز الصورة والنص والازرار بيشتغل بالتوازي مع ارسال رسالة «صلي علي النبي» والترتيب زي ما هو.
"""
import json as _p76_json
import os as _p76_os
import threading as _p76_th

JK76_FID = {}                     # (kind, sig) -> (method, file_id)
JK76_LOCK = _p76_th.Lock()


def _p76_sig(path):
    try:
        st = _p76_os.stat(path)
        return f"{path}|{int(st.st_mtime)}|{st.st_size}"
    except OSError:
        return None


def _p76_get(kind, sig):
    if not sig:
        return None
    with JK76_LOCK:
        hit = JK76_FID.get((kind, sig))
    if hit:
        return hit
    try:
        raw = r.get(f"{hmshelp}:jk76fid:{kind}")
        if isinstance(raw, bytes):
            raw = raw.decode()
        if raw:
            d = _p76_json.loads(raw)
            if d.get("sig") == sig and d.get("fid"):
                hit = (d.get("method") or "", d["fid"])
                with JK76_LOCK:
                    JK76_FID[(kind, sig)] = hit
                return hit
    except Exception:
        pass
    return None


def _p76_put(kind, sig, method, fid):
    if not (sig and fid):
        return
    with JK76_LOCK:
        JK76_FID[(kind, sig)] = (method, fid)
    try:
        r.set(f"{hmshelp}:jk76fid:{kind}", _p76_json.dumps({"sig": sig, "method": method, "fid": fid}))
    except Exception as e:
        print(f"jk76 save: {type(e).__name__}: {e}", flush=True)


def _p76_drop(kind, sig):
    with JK76_LOCK:
        JK76_FID.pop((kind, sig), None)
    try:
        r.delete(f"{hmshelp}:jk76fid:{kind}")
    except Exception:
        pass


# ------------------------------------------------------------------ زر السورس / مبرمج السورس
_p76_prev_source_menu = send_source_menu


def _p76_source_rows():
    add_url = (f'https://t.me/{botUsername}?startgroup=Commands&admin=ban_users+restrict_members+delete_messages+add_admins+'
               f'change_info+invite_users+pin_messages+manage_call+manage_chat+manage_video_chats+promote_members')
    top = [("𓏺 𝗚𝗥𝗢𝗨𝗣 .", "url", SOURCE_GROUP_URL)] if SOURCE_GROUP_URL else []
    if SOURCE_CHANNEL_URL:
        top.append(("𓏺 𝗖𝗛𝗔𝗡𝗡𝗘𝗟 .", "url", SOURCE_CHANNEL_URL))
    return ([top] if top else []) + [[(SOURCE_DEV_NAME, "url", SOURCE_DEV_URL, "primary")],
                                      [("❤️ اضف البوت الي مجموعتك", "url", add_url)]]


def _p76_media_target():
    """(sig, method, file_id) جاهز للارسال السريع، او (sig, None, None) لو لازم رفع اول مرة، او None لو مفيش فيديو."""
    media = jk_live_source_video()
    if not media:
        return None
    if media.startswith("animation:"):
        return ("tg:" + media, "sendAnimation", media[10:])
    if media.startswith("video:"):
        return ("tg:" + media, "sendVideo", media[6:])
    if not _p76_os.path.isfile(media):
        return None
    sig = _p76_sig(media)
    hit = _p76_get("src", sig)
    if hit and hit[0]:
        return (sig, hit[0], hit[1])
    return (sig, None, None)


def _p76_fast_source(c, m, tgt):
    sig, method, fid = tgt
    key = "animation" if method == "sendAnimation" else "video"
    payload = {"chat_id": m.chat.id, key: fid, "caption": SOURCE_CAPTION,
               "reply_markup": _p76_json.dumps(jk_kb(_p76_source_rows())),
               "reply_parameters": _p76_json.dumps({"message_id": m.id, "allow_sending_without_reply": True})}
    res = jk_api(method, payload)
    if res.get("ok"):
        return res["result"]
    print(f"jk76 fast source failed: {str(res.get('description'))[:150]}", flush=True)
    if not sig.startswith("tg:"):
        _p76_drop("src", sig)
    return None


def send_source_menu(c, m):
    tgt = None
    try:
        tgt = _p76_media_target()
        if tgt and tgt[1]:
            sent = _p76_fast_source(c, m, tgt)
            if sent is not None:
                return sent
    except Exception as e:
        print(f"jk76 source: {type(e).__name__}: {e}", flush=True)
    msg = _p76_prev_source_menu(c, m)           # اول مرة (او لو السريع فشل): الطريقة القديمة ونحفظ file_id
    try:
        if tgt and not tgt[1] and msg is not None and not str(tgt[0]).startswith("tg:"):
            if getattr(msg, "animation", None):
                _p76_put("src", tgt[0], "sendAnimation", msg.animation.file_id)
            elif getattr(msg, "video", None):
                _p76_put("src", tgt[0], "sendVideo", msg.video.file_id)
    except Exception as e:
        print(f"jk76 learn source: {type(e).__name__}: {e}", flush=True)
    return msg


# ------------------------------------------------------------------ /start في الخاص
def jk_send_start(c, m):
    uid = m.from_user.id
    box = {}

    def _prep():
        try:
            box["photo"] = jk_bot_photo(c)
            box["cap"] = jk_start_caption(uid)
            box["rows"] = jk_start_rows(uid)
        except Exception as e:
            box["err"] = e

    th = _p76_th.Thread(target=_prep, daemon=True)
    th.start()
    try:
        jk_send_ent_kb(m.chat.id, "صلي علي النبي وتبسم ✨♥", m.id)
    except Exception as e:
        print(f"jk_send_start(1): {e}")
    th.join(timeout=20)
    photo = box.get("photo")
    cap = box.get("cap") or jk_start_caption(uid)
    rows = box.get("rows") or jk_start_rows(uid)
    sig = None
    if isinstance(photo, str) and _p76_os.path.isfile(photo):
        sig = _p76_sig(photo)
        hit = _p76_get("start", sig)
        if hit:
            res = jk_send(uid, cap, rows=rows, style="primary", photo=hit[1])
            if res:
                return res
            _p76_drop("start", sig)
    res = jk_send(uid, cap, rows=rows, style="primary", photo=photo)
    try:
        if sig and isinstance(res, dict) and res.get("photo"):
            _p76_put("start", sig, "sendPhoto", res["photo"][-1]["file_id"])
    except Exception as e:
        print(f"jk76 learn start: {type(e).__name__}: {e}", flush=True)
    return res
