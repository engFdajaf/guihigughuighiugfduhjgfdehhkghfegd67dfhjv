# -*- coding: utf-8 -*-
"""اذاعة البوت (بالخاص / بالجروبات) بكل التنسيقات: اقتباس (حتى القابل للطي)، سبويلر/تشويش، عريض، مائل، تحته خط، مشطوب،
كود، pre، روابط، ايموجي مميز.

Pyrogram بيتجاهل التنسيقات اللي مش بيعرفها لما بيحوّل الرسالة، فبنجيب الرسالة الاصلية من تيليجرام (messages.GetMessages)
وبنبعت نفس الـ entities الخام. لو الجلب او الارسال فشل بنرجع لـ m.copy العادي. الميديا والتوجيه زي ما هم.
"""
import collections as _jk72_col
from pyrogram import errors as _jk72_errors, raw as _jk72_raw
from pyrogram.handlers import RawUpdateHandler as _jk72_RUH

_JK72_SEEN = _jk72_col.OrderedDict()     # (user_id, msg_id) -> (text, [raw entities]) آخر 300 رسالة خاص فيها تنسيق


def _jk72_peer_chat_id(peer):
    """معرّف المحادثة بصيغة Pyrogram (خاص: id المستخدم، جروب عادي: -id، سوبر جروب/قناة: -100id)."""
    v = getattr(peer, "user_id", None)
    if v:
        return int(v)
    v = getattr(peer, "chat_id", None)
    if v:
        return -int(v)
    v = getattr(peer, "channel_id", None)
    if v:
        return int("-100" + str(int(v)))
    return None


async def _jk72_capture(client, update, users, chats):
    try:
        msg = getattr(update, "message", None)
        ents = getattr(msg, "entities", None)
        cid = _jk72_peer_chat_id(getattr(msg, "peer_id", None))
        if not ents or cid is None:
            return
        _JK72_SEEN[(int(cid), int(msg.id))] = (getattr(msg, "message", "") or "", list(ents))
        while len(_JK72_SEEN) > 300:
            _JK72_SEEN.popitem(last=False)
    except Exception:
        pass


app.add_handler(_jk72_RUH(_jk72_capture), group=-2147483000)


async def _jk72_entities(c, m):
    hit = _JK72_SEEN.get((int(m.chat.id), int(m.id)))
    if hit and hit[1]:
        return hit[1], type("_M", (), {"message": hit[0]})()
    try:
        peer = await c.resolve_peer(m.chat.id)
        ids = [_jk72_raw.types.InputMessageID(id=m.id)]
        if isinstance(peer, _jk72_raw.types.InputPeerChannel):
            res = await c.invoke(_jk72_raw.functions.channels.GetMessages(
                channel=_jk72_raw.types.InputChannel(channel_id=peer.channel_id, access_hash=peer.access_hash), id=ids))
        else:
            res = await c.invoke(_jk72_raw.functions.messages.GetMessages(id=ids))
        msg = res.messages[0]
        if not hasattr(msg, "message"):
            return None
        return list(getattr(msg, "entities", None) or []), msg
    except Exception:
        return None


def _jk72_botapi_copy(chat_id, from_chat_id, message_id):
    """copyMessage بتاع Bot API: بينسخ الرسالة زي ما اتكتبت بالظبط (اقتباس/قابل للطي/سبويلر/عريض/روابط/ايموجي مميز/ميديا...).
    بيرجع (تم, retry_after, نهائي): نهائي=True معناها الفشل مش هيتصلح بطريقة تانية (حظر/جروب مش موجود)."""
    import requests as _rq
    try:
        resp = _rq.post(f"https://api.telegram.org/bot{token}/copyMessage",
                        data={"chat_id": chat_id, "from_chat_id": from_chat_id, "message_id": message_id}, timeout=25)
        data = resp.json()
    except Exception:
        return False, 0, False
    if data.get("ok"):
        return True, 0, False
    desc = str(data.get("description") or "").lower()
    retry = int((data.get("parameters") or {}).get("retry_after") or 0)
    final = any(w in desc for w in ("blocked", "deactivated", "kicked", "chat not found", "forbidden",
                                    "not enough rights", "have no rights", "user not found"))
    return False, retry, final


async def jk72_copy(c, m, chat_id):
    # 1) الاساسي: copyMessage بتاع Bot API (اي نسخة Pyrogram، وبيحافظ على كل التنسيق زي ما كتبته)
    import asyncio as _aio
    for _ in range(3):
        ok, retry, final = await _aio.to_thread(_jk72_botapi_copy, chat_id, m.chat.id, m.id)
        if ok:
            return True
        if retry:
            await _aio.sleep(min(retry, 30) + 1)
            continue
        if final:
            raise RuntimeError("telegram refused broadcast target")
        break
    # 2) احتياطي: entities الخام عن طريق MTProto، 3) وآخر حل m.copy العادي
    if not m.text or m.media:
        return await m.copy(chat_id)
    got = await _jk72_entities(c, m)
    if not got or not got[0]:
        return await m.copy(chat_id)
    ents, msg = got
    try:
        peer = await c.resolve_peer(chat_id)
        return await c.invoke(_jk72_raw.functions.messages.SendMessage(
            peer=peer, message=msg.message, random_id=c.rnd_id(), entities=ents, no_webpage=True))
    except _jk72_errors.FloodWait:
        raise
    except Exception:
        return await m.copy(chat_id)


# ---------------------------------------------------------------- الترحيب بكل التنسيقات (اقتباس/قابل للطي/سبويلر/عريض/ايموجي مميز)
_JK72_BOTAPI_TYPES = {
    "MessageEntityBold": "bold", "MessageEntityItalic": "italic", "MessageEntityUnderline": "underline",
    "MessageEntityStrike": "strikethrough", "MessageEntitySpoiler": "spoiler", "MessageEntityCode": "code",
    "MessageEntityPre": "pre", "MessageEntityTextUrl": "text_link", "MessageEntityMentionName": "text_mention",
    "MessageEntityCustomEmoji": "custom_emoji", "MessageEntityBlockquote": "blockquote",
}


def _jk72_raw_to_botapi(entities):
    out = []
    for e in entities or []:
        t = _JK72_BOTAPI_TYPES.get(type(e).__name__)
        if not t:
            continue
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


def _jk72_u16(s):
    return len(s.encode("utf-16-le")) // 2


def _jk72_subst(text, ents, repl, mention_keys=(), mention_uid=None):
    """يستبدل المتغيرات {الاسم}... في النص ويظبط offsets التنسيقات (UTF-16) بعد الاستبدال.
    مفاتيح mention_keys بتتحول لـ text_mention على المستخدم. بيرجع (النص الجديد, entities)."""
    import re as _re
    text = text or ""
    ents = [dict(d) for d in (ents or [])]
    spans, parts, last = [], [], 0
    if repl:
        pat = _re.compile("|".join(_re.escape(k) for k in sorted(repl, key=len, reverse=True)))
        for mt in pat.finditer(text):
            val = str(repl[mt.group(0)])
            parts.append(text[last:mt.start()])
            parts.append(val)
            spans.append((mt.start(), mt.end(), val, mt.group(0)))
            last = mt.end()
    parts.append(text[last:])
    new = "".join(parts)

    def new_idx(i, is_end):
        d = 0
        for s_, e_, v_, _k in spans:
            if e_ <= i:
                d += len(v_) - (e_ - s_)
            elif s_ < i < e_:
                return s_ + d + (len(v_) if is_end else 0)
        return i + d

    pos, acc = [], 0
    for ch in text:
        pos.append(acc)
        acc += 2 if ord(ch) > 0xFFFF else 1
    pos.append(acc)
    inv = {p: i for i, p in enumerate(pos)}
    out = []
    for d in ents:
        si, ei = inv.get(d["offset"]), inv.get(d["offset"] + d["length"])
        if si is None or ei is None:
            continue
        ns, ne = new_idx(si, False), new_idx(ei, True)
        length = _jk72_u16(new[ns:ne])
        if length <= 0:
            continue
        d["offset"], d["length"] = _jk72_u16(new[:ns]), length
        out.append(d)
    if mention_uid:
        shift = 0
        for s_, e_, v_, k_ in spans:
            if k_ in mention_keys and v_:
                ns = s_ + shift
                out.append({"type": "text_mention", "offset": _jk72_u16(new[:ns]), "length": _jk72_u16(v_),
                            "user": {"id": int(mention_uid)}})
            shift += len(v_) - (e_ - s_)
    out.sort(key=lambda d: (d["offset"], -d["length"]))
    return new, out


def jk72_welcome_store(cid, m):
    """بعد ما الادمن يضبط الترحيب: نحفظ النص + التنسيقات الخام (من الـ capture) عشان تتبعت زي ما اتكتبت. مفيش تنسيق = نمسح القديم."""
    import json as _json
    key = f"{cid}:CustomWelcomeRaw:{hmshelp}"
    try:
        hit = _JK72_SEEN.get((int(m.chat.id), int(m.id)))
        ents = _jk72_raw_to_botapi(hit[1]) if hit else []
        if hit and ents:
            r.set(key, _json.dumps({"text": hit[0], "ents": ents}, ensure_ascii=False))
            return True
    except Exception as e:
        print(f"jk72_welcome_store: {type(e).__name__}: {e}")
    r.delete(key)
    return False


def jk72_welcome_send(c, chat, me, reply_to=None):
    """يبعت الترحيب المخزن بتنسيقاته الخام عن طريق Bot API. True لو اتبعت، False = كمّل بالطريقة العادية (HTML)."""
    import json as _json
    import html as _h
    import re as _re
    import requests as _rq
    cid = chat.id
    raw = r.get(f"{cid}:CustomWelcomeRaw:{hmshelp}")
    if not raw:
        return False
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8", "ignore")
    data = _json.loads(raw)
    text, ents = data.get("text") or "", data.get("ents") or []

    def plain(x):
        if isinstance(x, bytes):
            x = x.decode("utf-8", "ignore")
        return _h.unescape(_re.sub(r"<[^>]+>", "", str(x or "")))

    from datetime import datetime as _dtm
    now = _dtm.now()
    name = me.first_name or ""
    uname = f"@{me.username}" if getattr(me, "username", None) else "لا يوجد يوزر"
    title = chat.title or ""
    clock = now.strftime("%I:%M %p")
    mention_keys = ("{منشن}", "{المنشن}", "{الاسم}")      # الاسم كمان بيفتح ملف العضو
    repl = {"{الايدي}": str(me.id), "{الاسم}": name or str(me.id), "{منشن}": name or str(me.id), "{المنشن}": name or str(me.id),
            "{يوزر}": uname, "{اليوزر}": uname, "{المجموعه}": title, "{المجموعة}": title,
            "{التاريخ}": now.strftime("%d/%m/%Y"), "{الوقت}": clock, "{الساعه}": clock, "{الساعة}": clock,
            "{المالك}": plain(jk_chat_owner(cid)), "{القوانين}": plain(r.get(f"{cid}:CustomRules:{hmshelp}") or "")}
    text, ents = _jk72_subst(text, ents, repl, mention_keys, me.id)
    media = r.get(f"{cid}:CustomWelcomeMedia:{hmshelp}")
    if isinstance(media, bytes):
        media = media.decode("utf-8", "ignore")
    kind = fid = None
    if media and ":" in media:
        kind, fid = media.split(":", 1)
        if kind not in ("photo", "video", "animation"):
            kind = "photo"
    if _jk72_u16(text) > (1024 if kind else 4096):
        return False
    if not kind and not text:
        return False

    variants = [ents]
    no_emoji = [d for d in ents if d["type"] != "custom_emoji"]
    if len(no_emoji) != len(ents):
        variants.append(no_emoji)
    safe = [d for d in no_emoji if d["type"] != "text_mention"]
    if len(safe) != len(no_emoji):
        variants.append(safe)
    for ev in variants:
        payload = {"chat_id": cid}
        if reply_to is not None:
            payload["reply_to_message_id"] = reply_to.id
            payload["allow_sending_without_reply"] = "true"
        if kind:
            method = {"photo": "sendPhoto", "video": "sendVideo", "animation": "sendAnimation"}[kind]
            payload[kind] = fid
            if text:
                payload["caption"] = text
                if ev:
                    payload["caption_entities"] = _json.dumps(ev, ensure_ascii=False)
        else:
            method = "sendMessage"
            payload["text"] = text
            payload["disable_web_page_preview"] = "true"
            if ev:
                payload["entities"] = _json.dumps(ev, ensure_ascii=False)
        try:
            res = _rq.post(f"https://api.telegram.org/bot{token}/{method}", data=payload, timeout=25).json()
        except Exception:
            return False
        if res.get("ok"):
            return True
        desc = str(res.get("description") or "").lower()
        if not any(w in desc for w in ("entit", "emoji", "mention", "parse", "user")):
            return False
    return False
