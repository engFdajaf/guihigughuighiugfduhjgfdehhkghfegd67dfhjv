# -*- coding: utf-8 -*-
"""نقل الرسالة بكل تنسيقاتها (اقتباس، اقتباس قابل للطي، سبويلر/تشويش، عريض، مائل، تحته خط، مشطوب، كود، pre، روابط، ايموجي مميز).

ليه raw؟ مكتبة Pyrogram بتحوّل التنسيقات لكائناتها وبتتجاهل اللي مش تعرفه (زي الاقتباس القابل للطي في بعض النسخ)،
فبنجيب الرسالة الاصلية من تيليجرام (messages.GetMessages) ونستخدم entities الخام زي ما هي. لو الجلب فشل بنرجع
للطريقة العادية (m.copy / entities بتاعة Pyrogram) من غير ما الاذاعة تقف.
"""
import collections
import json
import threading
import types as _types

try:
    from pyrogram import errors, raw
except Exception:                                   # للاختبار من غير pyrogram
    errors = raw = None

_BOTAPI_BY_RAW = {
    "MessageEntityBold": "bold", "MessageEntityItalic": "italic", "MessageEntityUnderline": "underline",
    "MessageEntityStrike": "strikethrough", "MessageEntitySpoiler": "spoiler", "MessageEntityCode": "code",
    "MessageEntityPre": "pre", "MessageEntityTextUrl": "text_link", "MessageEntityMentionName": "text_mention",
    "MessageEntityCustomEmoji": "custom_emoji", "MessageEntityBlockquote": "blockquote",
}
_FORMAT_TYPES = set(_BOTAPI_BY_RAW.values()) | {"expandable_blockquote"}


def raw_to_botapi(entities):
    """entities الخام (من messages.GetMessages) -> قايمة dict بصيغة Bot API."""
    out = []
    for e in entities or []:
        t = _BOTAPI_BY_RAW.get(type(e).__name__)
        if not t:
            continue                                  # mention/hashtag/url/... بيتعرفوا لوحدهم عند العرض
        d = {"type": t, "offset": int(e.offset), "length": int(e.length)}
        if t == "blockquote" and getattr(e, "collapsed", False):
            d["type"] = "expandable_blockquote"
        elif t == "pre" and getattr(e, "language", ""):
            d["language"] = e.language
        elif t == "text_link":
            if not getattr(e, "url", None):
                continue
            d["url"] = e.url
        elif t == "text_mention":
            uid = getattr(e, "user_id", None)
            uid = getattr(uid, "user_id", uid)
            if not uid:
                continue
            d["user"] = {"id": int(uid)}
        elif t == "custom_emoji":
            cid = getattr(e, "document_id", None)
            if not cid:
                continue
            d["custom_emoji_id"] = str(cid)
        out.append(d)
    return out


def pyrogram_to_botapi(entities):
    """احتياطي: entities بتاعة Pyrogram (بعد parsing) -> Bot API."""
    out = []
    for e in entities or []:
        t = getattr(getattr(e, "type", None), "name", str(getattr(e, "type", ""))).lower()
        if t not in _FORMAT_TYPES:
            continue
        d = {"type": t, "offset": int(e.offset), "length": int(e.length)}
        if t == "pre" and getattr(e, "language", None):
            d["language"] = e.language
        elif t == "text_link":
            if not getattr(e, "url", None):
                continue
            d["url"] = e.url
        elif t == "text_mention":
            u = getattr(e, "user", None)
            if not u:
                continue
            d["user"] = {"id": int(u.id)}
        elif t == "custom_emoji":
            cid = getattr(e, "custom_emoji_id", None)
            if not cid:
                continue
            d["custom_emoji_id"] = str(cid)
        out.append(d)
    return out


def clip(text, entities, limit):
    """يقص النص عند limit وحدة UTF-16 (حد تيليجرام) ويقص/يشيل الـ entities اللي بعده."""
    # str() مهم: message.text في Pyrogram نوعه Str وتقطيعه [:n] بيتحسب بوحدات UTF-16،
    # فأي ايموجي (زي 🌿) كان بيخلي آخر حرف في الاذاعة يضيع. بنحوله لنص عادي قبل القص.
    text = str(text or "")
    units = 0
    cut = len(text)
    for i, ch in enumerate(text):
        w = 2 if ord(ch) > 0xFFFF else 1
        if units + w > limit:
            cut = i
            break
        units += w
    out = []
    for d in entities or []:
        if d["offset"] >= units:
            continue
        d = dict(d)
        d["length"] = min(d["length"], units - d["offset"])
        if d["length"] > 0:
            out.append(d)
    return text[:cut], out


def encode(entities):
    return json.dumps(entities, ensure_ascii=False) if entities else None


def attempts(entities):
    """ترتيب المحاولات: كامل -> من غير ايموجي مميز (البوت ممكن مايقدرش يبعته) -> نص عادي."""
    seq = []
    if entities:
        seq.append(entities)
        no_emoji = [d for d in entities if d["type"] != "custom_emoji"]
        if len(no_emoji) != len(entities):
            seq.append(no_emoji)
    seq.append([])
    return seq


# ---- التقاط الـ entities الخام من التحديث نفسه (قبل ما Pyrogram يحوّلها ويتجاهل اللي مش بيعرفه).
# مستقل عن messages.GetMessages: لو تيليجرام منع الجلب او رجّع رسالة فاضية، التنسيق لسه موجود هنا.
_SEEN = collections.OrderedDict()                  # (user_id, msg_id) -> (text, [raw entities])
_SEEN_MAX = 300
_seen_lock = threading.Lock()


def remember(key, text, entities):
    with _seen_lock:
        _SEEN[key] = (text, list(entities))
        _SEEN.move_to_end(key)
        while len(_SEEN) > _SEEN_MAX:
            _SEEN.popitem(last=False)


def recall(key):
    with _seen_lock:
        return _SEEN.get(key)


def install_capture(app):
    """بيسجّل handler خام في اول مجموعة: اي رسالة خاص فيها تنسيق بنحفظ entities بتاعتها (آخر 300 رسالة بس)."""
    from pyrogram.handlers import RawUpdateHandler

    async def on_raw(client, update, users, chats):
        try:
            msg = getattr(update, "message", None)
            ents = getattr(msg, "entities", None)
            if not ents:
                return
            uid = getattr(getattr(msg, "peer_id", None), "user_id", None)
            if uid is None:                          # خاص بس: الاذاعة بتتبعت للبوت في الخاص
                return
            remember((int(uid), int(msg.id)), getattr(msg, "message", "") or "", ents)
        except Exception:
            pass

    app.add_handler(RawUpdateHandler(on_raw), group=-2147483000)


async def raw_entities(c, m):
    """(entities الخام, رسالة فيها .message) او None لو مفيش طريقة نجيبها بيها."""
    key = (int(m.chat.id), int(m.id))
    hit = recall(key)
    if hit and hit[1]:
        return list(hit[1]), _types.SimpleNamespace(message=hit[0])
    if raw is None:
        return None
    try:
        peer = await c.resolve_peer(m.chat.id)
        ids = [raw.types.InputMessageID(id=m.id)]
        if isinstance(peer, raw.types.InputPeerChannel):
            res = await c.invoke(raw.functions.channels.GetMessages(
                channel=raw.types.InputChannel(channel_id=peer.channel_id, access_hash=peer.access_hash), id=ids))
        else:
            res = await c.invoke(raw.functions.messages.GetMessages(id=ids))
        msg = res.messages[0]
        if not hasattr(msg, "message"):              # MessageEmpty: مفيش حاجة نعتمد عليها
            return None
        return list(getattr(msg, "entities", None) or []), msg
    except Exception:
        return None


async def copy(c, m, chat_id):
    """بديل m.copy بيحافظ على كل تنسيقات النص. الميديا والتوجيه زي ما هم (m.copy)."""
    if raw is None or not m.text or m.media:
        return await m.copy(chat_id)
    got = await raw_entities(c, m)
    if not got or not got[0]:
        return await m.copy(chat_id)                  # مفيش تنسيق او الجلب فشل
    ents, msg = got
    try:
        peer = await c.resolve_peer(chat_id)
        return await c.invoke(raw.functions.messages.SendMessage(
            peer=peer, message=msg.message, random_id=c.rnd_id(), entities=ents, no_webpage=True))
    except errors.FloodWait:
        raise
    except Exception:
        return await m.copy(chat_id)


try:                                                 # التسجيل مرة واحدة وقت التحميل
    from .app import app as _app
    install_capture(_app)
except Exception as _exc:                            # pragma: no cover
    print(f"formatcopy capture: {type(_exc).__name__}: {_exc}", flush=True)
