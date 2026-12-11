# -*- coding: utf-8 -*-
"""Factory-wide broadcast through each active child bot to its own users and groups."""
import asyncio
import os
import re
import tempfile
import time

import requests

from .. import config, db, formatcopy


def _connect():
    """اتصال قاعدة تخزين البوتات: SQLite المحلي (الافتراضي) او PostgreSQL، من نفس مكان اتصال المصنع."""
    from .. import pgconn
    return pgconn.connect(timeout=6)


NO_TARGETS_MSG = "لم أجد مستخدمين أو مجموعات مسجلين في البوتات النشطة."


def _targets_by_bot(kinds=("users", "groups")):
    """Read each bot's own namespaced user/group lists; also recognize old unique list keys.
    kinds: اي انواع الاهداف نجيبها (users / groups) — الافتراضي الاتنين زي الاول."""
    bots = db.q("SELECT bot_id, token FROM bots WHERE status='active' AND banned=0")
    by_bot = {int(row["bot_id"]): {"token": row["token"], "targets": set()} for row in bots}
    keys = {}
    for bot_id, item in by_bot.items():
        token_id = str(item["token"]).split(":", 1)[0]
        prefix = f"bot:{bot_id}:"
        if "users" in kinds:
            keys[prefix + f"{token_id}:UsersList"] = (bot_id, "users")
            # Legacy token-specific keys are safe to associate with exactly one bot.
            keys[f"{token_id}:UsersList"] = (bot_id, "users")
        if "groups" in kinds:
            keys[prefix + f"enablelist:{token_id}"] = (bot_id, "groups")
            keys[f"enablelist:{token_id}"] = (bot_id, "groups")
    if not keys:
        return by_bot

    conn = _connect()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT key, member FROM redis_sets WHERE key = ANY(%s)", (list(keys),))
            for key, member in cur.fetchall():
                route = keys.get(key)
                if not route:
                    continue
                bot_id, _kind = route
                try:
                    by_bot[bot_id]["targets"].add(int(member))
                except (TypeError, ValueError):
                    continue
    finally:
        conn.close()
    return by_bot


def _media_spec(message):
    for attr, method, field, takes_caption, default_name in (
        ("photo", "sendPhoto", "photo", True, "broadcast.jpg"),
        ("video", "sendVideo", "video", True, "broadcast.mp4"),
        ("document", "sendDocument", "document", True, "broadcast.bin"),
        ("animation", "sendAnimation", "animation", True, "broadcast.mp4"),
        ("audio", "sendAudio", "audio", True, "broadcast.mp3"),
        ("voice", "sendVoice", "voice", True, "broadcast.ogg"),
        ("video_note", "sendVideoNote", "video_note", False, "broadcast.mp4"),
        ("sticker", "sendSticker", "sticker", False, "broadcast.webp"),
    ):
        media_obj = getattr(message, attr, None)
        if media_obj:
            filename = os.path.basename(getattr(media_obj, "file_name", None) or default_name)
            return method, field, takes_caption, filename
    return None


def _ok(response):
    try:
        return bool(response.json().get("ok")), str(response.json().get("description") or "")
    except Exception:
        return False, ""


_FAIL_LOGGED = [0]


def _log_fail(chat_id, desc, ents):
    if _FAIL_LOGGED[0] < 8:                       # اول 8 رفضات بس، عشان السجل ما يتملاش
        _FAIL_LOGGED[0] += 1
        print(f"[broadcast] telegram refused {chat_id}: {desc!r} (entities: {[d['type'] for d in ents]})", flush=True)


def _post_once(token, chat_id, text, media_path, media, ents):
    """طلب ارسال واحد لتيليجرام بالتنسيقات المعطاة."""
    if media:
        method, field, takes_caption, _filename = media
        data = {"chat_id": chat_id}
        if takes_caption and text:
            cap, cap_ents = formatcopy.clip(text, ents, 1024)
            data["caption"] = cap
            if cap_ents:
                data["caption_entities"] = formatcopy.encode(cap_ents)
        with open(media_path, "rb") as f:
            return requests.post(
                f"https://api.telegram.org/bot{token}/{method}",
                data=data, files={field: f}, timeout=25,
            )
    body, body_ents = formatcopy.clip(text, ents, 4096)
    data = {"chat_id": chat_id, "text": body, "disable_web_page_preview": "true"}
    if body_ents:
        data["entities"] = formatcopy.encode(body_ents)
    return requests.post(f"https://api.telegram.org/bot{token}/sendMessage", data=data, timeout=25)


def _retry_after(response):
    """لو تيليجرام رد 429 بيرجّع المدة (ثواني) اللي لازم نستناها، غير كده 0."""
    try:
        js = response.json()
        if js.get("ok"):
            return 0
        wait = (js.get("parameters") or {}).get("retry_after")
        if wait is None and int(js.get("error_code") or 0) == 429:
            wait = 3
        return int(wait or 0)
    except Exception:
        return 0


def _send_one(token, chat_id, text, media_path=None, media=None, entities=None):
    """يبعت بكل التنسيقات. لو تيليجرام رفض الـ entities (زي ايموجي مميز البوت مايقدرش يبعته) بيعيد من غيرها بالتدريج.
    لو رد 429 (ضغط) بيستنى المدة المطلوبة ويعيد بدل ما الرسالة تتحسب فاشلة."""
    try:
        for ents in formatcopy.attempts(entities):
            response = _post_once(token, chat_id, text, media_path, media, ents)
            ok, desc = _ok(response)
            if ok:
                return True
            for _ in range(3):
                wait = _retry_after(response)
                if not wait:
                    break
                time.sleep(min(wait, 30) + 0.5)
                response = _post_once(token, chat_id, text, media_path, media, ents)
                ok, desc = _ok(response)
                if ok:
                    return True
            _log_fail(chat_id, desc, ents)
            if "entit" not in desc.lower() and "parse" not in desc.lower() and "emoji" not in desc.lower():
                return False                          # حظر/مش موجود/...: اعادة المحاولة مش هتفرق
        return False
    except Exception:
        return False


async def broadcast_from_factory(client, message, kinds=("users", "groups")):
    """Copy a factory message's plain text/caption or media to every child-bot target."""
    text = str(message.text or message.caption or "")   # str عادي: Str بتاع Pyrogram بيقطّع بـ UTF-16
    media = _media_spec(message)
    # كل التنسيقات: entities الخام من تيليجرام (اقتباس/سبويلر/...)، واحتياطي entities بتاعة Pyrogram
    got = await formatcopy.raw_entities(client, message)
    entities = formatcopy.raw_to_botapi(got[0]) if got else []
    source = "raw"
    if not entities:                              # الخام فاضي: نجرب entities بتاعة Pyrogram
        entities = formatcopy.pyrogram_to_botapi(message.entities or message.caption_entities)
        source = "pyrogram"
    print(f"[broadcast] formatting from {source}: {[d['type'] for d in entities]}", flush=True)
    if not text and not media:
        return 0, 0, 0, "الرسالة دي نوعها غير مدعوم للإذاعة؛ ابعت نص أو صورة أو ملف أو صوت/فيديو."

    by_bot = await asyncio.to_thread(_targets_by_bot, kinds)
    total_targets = sum(len(item["targets"]) for item in by_bot.values())
    active_with_targets = sum(bool(item["targets"]) for item in by_bot.values())
    if total_targets == 0:
        return 0, 0, 0, NO_TARGETS_MSG

    media_path = None
    if media:
        try:
            filename = f"factory_broadcast_{message.id}_{media[3]}"
            media_path = await message.download(file_name=os.path.join(tempfile.gettempdir(), filename))
        except Exception as exc:
            return 0, 0, total_targets, f"تعذر تنزيل الوسائط من رسالة المصنع: {type(exc).__name__}"
        if not media_path:
            return 0, 0, total_targets, "تعذر تجهيز ملف الوسائط للإذاعة."

    sent = failed = 0

    async def run_bot(item):
        ok_n = bad_n = 0
        for target in item["targets"]:
            ok = await asyncio.to_thread(_send_one, item["token"], target, text, media_path, media, entities)
            if ok:
                ok_n += 1
            else:
                bad_n += 1
            await asyncio.sleep(0.04)                 # كل بوت له حد ارسال لوحده، فبنشغلهم مع بعض
        return ok_n, bad_n

    try:
        results = await asyncio.gather(*(run_bot(i) for i in by_bot.values() if i["targets"]))
        sent = sum(r[0] for r in results)
        failed = sum(r[1] for r in results)
    finally:
        if media_path:
            try:
                os.remove(media_path)
            except OSError:
                pass
    return sent, failed, active_with_targets, ""
