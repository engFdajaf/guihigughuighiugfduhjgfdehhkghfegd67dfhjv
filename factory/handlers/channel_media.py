# -*- coding: utf-8 -*-
"""Factory-owned media catalog; child bots read shared files and never join source channels."""
import asyncio
import hashlib
import mimetypes
import os
import re
import time
from urllib.parse import urlparse

from .. import app as app_module, config, db
from ..app import (app, filters, route, state_handler, set_state, clear_state,
                   cancel_kb, is_programmer, kb)
from . import source_assets

CHANNEL_KINDS = {"avatars": "الرمزيات", "images": "الصور"}
MAX_MEDIA_ITEMS = 20000
MEDIA_DIR = os.path.join(config.FACTORY_ASSETS_DIR, "source_media")
os.makedirs(MEDIA_DIR, exist_ok=True)
_KIND_LOCKS = {kind: asyncio.Lock() for kind in CHANNEL_KINDS}
_BACKFILL_TASKS = {}
_BACKFILL_CHANNELS = {}
_CATALOG_COUNTS = {}


def _channel_key(kind):
    return f"factorymedia:{kind}:channel"


def _backfill_key(kind):
    return f"factorymedia:{kind}:backfilled_channel"


def _ensure_catalog():
    db.x("""CREATE TABLE IF NOT EXISTS factory_media_files(
        kind TEXT NOT NULL,
        unique_id TEXT NOT NULL,
        file_path TEXT NOT NULL,
        media_type TEXT NOT NULL,
        source_chat_id INTEGER NOT NULL,
        source_message_id INTEGER NOT NULL,
        created_at REAL NOT NULL,
        PRIMARY KEY(kind, unique_id)
    )""")
    db.x("CREATE INDEX IF NOT EXISTS idx_factory_media_order ON factory_media_files(kind, source_message_id, created_at)")


_ensure_catalog()


def _panel():
    return kb([
        ["عدد الرمزيات", "عدد الصور"],
        ["تعيين قناة الرمزيات", "تعيين قناة الصور"],
        ["مسح قناة الرمزيات", "مسح قناة الصور"],
        ["وضع فيديو السورس", "مسح فيديو السورس"],
        ["اضافة صورة للمصنع", "مسح صورة المصنع"],
        ["• رجوع •"],
    ])


# The main-factory images panel is the single control surface for media.
app_module.images_panel = _panel
source_assets.images_panel = _panel


def _allowed(message):
    return bool(message.from_user and is_programmer(message.from_user.id))


def _channel_from_input(text):
    value = (text or "").strip()
    if re.fullmatch(r"-100\d{5,20}", value):
        return value
    if value.startswith(("https://", "http://")):
        parsed = urlparse(value)
        if parsed.netloc.lower() not in ("t.me", "telegram.me", "www.t.me"):
            return None
        parts = parsed.path.strip("/").split("/")
        if not parts or parts[0].startswith(("+", "joinchat")):
            return None
        if parts[0] == "c" and len(parts) > 1 and re.fullmatch(r"\d{5,20}", parts[1]):
            return "-100" + parts[1]
        if parts[0] == "s" and len(parts) > 1:
            parts = parts[1:]
        value = parts[0]
    value = value.lstrip("@")
    return "@" + value if re.fullmatch(r"[A-Za-z0-9_]{4,64}", value) else None


def _catalog_count(kind):
    if kind in _CATALOG_COUNTS:
        return _CATALOG_COUNTS[kind]
    try:
        row = db.one("SELECT COUNT(*) AS n FROM factory_media_files WHERE kind=?", (kind,))
        count = max(0, int((row or {}).get("n", 0)))
    except Exception:
        count = 0
    _CATALOG_COUNTS[kind] = count
    return count


def _count_text(kind):
    channel = (db.get(_channel_key(kind), "") or "").strip()
    return (f"عدد {CHANNEL_KINDS[kind]} المخزنة مركزيًا: {_catalog_count(kind)}\n"
            f"القناة: {channel or 'غير معيّنة'}")


def _media_info(message):
    media = getattr(message, "photo", None)
    media_type = "photo"
    mime = "image/jpeg"
    if not media:
        document = getattr(message, "document", None)
        mime = str(getattr(document, "mime_type", "") or "").lower()
        if document and mime.startswith("image/"):
            media, media_type = document, "document"
    if not media:
        return None
    unique_id = getattr(media, "file_unique_id", None)
    file_id = getattr(media, "file_id", None)
    if not unique_id or not file_id:
        return None
    return {"unique_id": str(unique_id), "file_id": str(file_id),
            "media_type": media_type, "mime": mime}


def _catalog_item_exists(kind, unique_id):
    return db.one("SELECT file_path FROM factory_media_files WHERE kind=? AND unique_id=?",
                  (kind, unique_id))


async def _ingest_message(message, kind, channel_id):
    info = _media_info(message)
    if not info:
        return False
    async with _KIND_LOCKS[kind]:
        if str(db.get(_channel_key(kind), "")) != str(channel_id):
            return False
        if _catalog_count(kind) >= MAX_MEDIA_ITEMS and not _catalog_item_exists(kind, info["unique_id"]):
            return False
        existing = _catalog_item_exists(kind, info["unique_id"])
        if existing and os.path.isfile(existing.get("file_path", "")):
            return False
        if existing:
            db.x("DELETE FROM factory_media_files WHERE kind=? AND unique_id=?",
                 (kind, info["unique_id"]))
            _CATALOG_COUNTS.pop(kind, None)

        folder = os.path.join(MEDIA_DIR, kind)
        os.makedirs(folder, exist_ok=True)
        digest = hashlib.sha256(info["unique_id"].encode("utf-8")).hexdigest()
        ext = ".jpg" if info["media_type"] == "photo" else (mimetypes.guess_extension(info["mime"]) or ".img")
        target = os.path.join(folder, digest + ext)
        temporary = target + f".{os.getpid()}.part"
        try:
            downloaded = await message.download(file_name=temporary)
            source_path = os.path.abspath(str(downloaded or temporary))
            if not os.path.isfile(source_path) or os.path.getsize(source_path) <= 0:
                raise OSError("download produced no media file")
            if str(db.get(_channel_key(kind), "")) != str(channel_id):
                try:
                    if os.path.isfile(source_path):
                        os.remove(source_path)
                except OSError:
                    pass
                return False
            if source_path != os.path.abspath(target):
                os.replace(source_path, target)
            try:
                os.chmod(target, 0o600)
            except OSError:
                pass
            msg_id = int(getattr(message, "id", 0) or 0)
            date = getattr(message, "date", None)
            try:
                created_at = float(date.timestamp()) if date else time.time()
            except Exception:
                created_at = time.time()
            count_before = _catalog_count(kind)
            inserted = db.x("""INSERT OR IGNORE INTO factory_media_files
                   (kind,unique_id,file_path,media_type,source_chat_id,source_message_id,created_at)
                   VALUES(?,?,?,?,?,?,?)""",
                 (kind, info["unique_id"], target, info["media_type"], int(channel_id), msg_id, created_at))
            _CATALOG_COUNTS[kind] = min(MAX_MEDIA_ITEMS, count_before + (1 if inserted else 0))
            return bool(inserted)
        except asyncio.CancelledError:
            for path in (temporary, target):
                try:
                    if os.path.isfile(path) and not _catalog_item_exists(kind, info["unique_id"]):
                        os.remove(path)
                except OSError:
                    pass
            raise
        except Exception as exc:
            for path in (temporary, target):
                try:
                    if os.path.isfile(path) and not _catalog_item_exists(kind, info["unique_id"]):
                        os.remove(path)
                except OSError:
                    pass
            print(f"factory media download ({kind}): {type(exc).__name__}: {exc}", flush=True)
            return False


def _clear_catalog_locked(kind):
    rows = db.q("SELECT file_path FROM factory_media_files WHERE kind=?", (kind,))
    db.x("DELETE FROM factory_media_files WHERE kind=?", (kind,))
    _CATALOG_COUNTS[kind] = 0
    for row in rows:
        path = row.get("file_path", "")
        try:
            if path and os.path.isfile(path) and os.path.commonpath((os.path.realpath(MEDIA_DIR), os.path.realpath(path))) == os.path.realpath(MEDIA_DIR):
                os.remove(path)
        except (OSError, ValueError):
            pass


async def _clear_catalog(kind):
    async with _KIND_LOCKS[kind]:
        _clear_catalog_locked(kind)


async def _backfill_channel(kind, channel_id):
    """Factory bot imports old channel images once; all child bots consume this disk catalog.

    Bot accounts are NOT allowed to call messages.GetHistory (get_chat_history raises
    BOT_METHOD_INVALID), so old posts are read by message id in batches instead, which is
    allowed for a bot that is an administrator of the channel.
    """
    from pyrogram.errors import FloodWait
    batch_size, max_empty_batches, max_id = 200, 10, 300000
    try:
        start, empty_batches, imported = 1, 0, 0
        while start <= max_id and empty_batches < max_empty_batches:
            if str(db.get(_channel_key(kind), "")) != str(channel_id):
                return
            ids = list(range(start, start + batch_size))
            try:
                messages = await app.get_messages(int(channel_id), ids)
            except FloodWait as exc:
                await asyncio.sleep(int(getattr(exc, "value", 5) or 5) + 1)
                continue
            if not isinstance(messages, list):
                messages = [messages]
            real = [m for m in messages if m and not getattr(m, "empty", False)]
            empty_batches = 0 if real else empty_batches + 1
            for message in real:
                if str(db.get(_channel_key(kind), "")) != str(channel_id):
                    return
                if _media_info(message):
                    if await _ingest_message(message, kind, int(channel_id)):
                        imported += 1
            start += batch_size
        if str(db.get(_channel_key(kind), "")) == str(channel_id):
            db.put(_backfill_key(kind), str(channel_id))
        print(f"factory media backfill ({kind}): done, imported {imported}", flush=True)
    except asyncio.CancelledError:
        raise
    except Exception as exc:
        print(f"factory media backfill ({kind}): {type(exc).__name__}: {exc}", flush=True)


def _schedule_backfill(kind, channel_id):
    channel_key = str(channel_id)
    if str(db.get(_backfill_key(kind), "")) == channel_key:
        return None
    previous = _BACKFILL_TASKS.get(kind)
    if previous and not previous.done():
        if _BACKFILL_CHANNELS.get(kind) == channel_key:
            return previous
        previous.cancel()
    _BACKFILL_TASKS[kind] = asyncio.create_task(_backfill_channel(kind, int(channel_id)))
    _BACKFILL_CHANNELS[kind] = channel_key
    return _BACKFILL_TASKS[kind]


async def _ensure_backfill(kind):
    raw = str(db.get(_channel_key(kind), "") or "").strip()
    if not raw:
        return
    if _catalog_count(kind) == 0:
        db.put(_backfill_key(kind), "")   # مخزن فاضي: أعد المحاولة بدل اعتبار الاستيراد مكتمل
    try:
        channel_id = int(raw) if re.fullmatch(r"-100\d{5,20}", raw) else await _resolve_factory_channel(raw)
        if raw != str(channel_id):
            db.put(_channel_key(kind), str(channel_id))
        _schedule_backfill(kind, channel_id)
    except Exception as exc:
        print(f"factory media backfill request ({kind}): {type(exc).__name__}: {exc}", flush=True)


@route("عدد الرمزيات", admin=True)
async def avatar_count(c, m):
    if _allowed(m):
        await _ensure_backfill("avatars")
        return await m.reply(_count_text("avatars"), reply_markup=_panel())


@route("عدد الصور", admin=True)
async def photo_count(c, m):
    if _allowed(m):
        await _ensure_backfill("images")
        return await m.reply(_count_text("images"), reply_markup=_panel())


async def _ask_channel(message, kind):
    if not _allowed(message):
        return
    set_state(message.from_user.id, "factory_media_channel", kind=kind)
    return await message.reply(
        f"ابعت يوزر قناة {CHANNEL_KINDS[kind]} أو رابطها العام أو معرفها بصيغة -100…\n"
        "المصنع الأم وحده سيقرأ القناة ويخزن الصور، ثم تتوزع تلقائيًا على كل البوتات المجانية والمدفوعة.\n"
        "أضف بوت المصنع الأم فقط كمسؤول في القناة؛ لا يلزم إضافة البوتات التابعة.",
        reply_markup=cancel_kb())


@route("تعيين قناة الرمزيات", admin=True)
async def set_avatar_channel(c, m):
    return await _ask_channel(m, "avatars")


@route("تعيين قناة الصور", admin=True)
async def set_photo_channel(c, m):
    return await _ask_channel(m, "images")


async def _resolve_factory_channel(raw):
    chat = await app.get_chat(raw)
    me = await app.get_me()
    member = await app.get_chat_member(int(chat.id), int(me.id))
    status = str(getattr(member, "status", "")).lower()
    if "administrator" not in status and "creator" not in status and "owner" not in status:
        raise PermissionError("factory bot is not an administrator in the channel")
    return int(chat.id)


@state_handler("factory_media_channel")
async def save_media_channel(c, m, data):
    if not _allowed(m):
        clear_state(m.from_user.id)
        return
    text = (m.text or "").strip()
    if text.lower() in ("الغاء", "إلغاء", "/cancel"):
        clear_state(m.from_user.id)
        return await m.reply("تم الإلغاء.", reply_markup=_panel())
    channel = _channel_from_input(text)
    if not channel:
        return await m.reply("القناة غير واضحة. أرسل @يوزر القناة أو رابطًا عامًا أو معرف -100 للقناة.")
    kind = data.get("kind")
    if kind not in CHANNEL_KINDS:
        clear_state(m.from_user.id)
        return await m.reply("تعذر تحديد نوع القناة. افتح قسم الصور من المصنع وحاول مرة أخرى.", reply_markup=_panel())
    try:
        channel_id = await _resolve_factory_channel(channel)
    except Exception as exc:
        print(f"factory media channel access: {type(exc).__name__}: {exc}", flush=True)
        return await m.reply("بوت المصنع الأم لا يستطيع قراءة القناة بعد. أضفه كمسؤول فيها، ثم أعد إرسال يوزر القناة أو معرفها.\n(لو هو مسؤول فعلا: انشر منشور واحد في القناة وأعد المحاولة.)")

    key = _channel_key(kind)
    previous = str(db.get(key, "") or "").strip()
    if previous != str(channel_id):
        task = _BACKFILL_TASKS.get(kind)
        if task and not task.done():
            task.cancel()
        async with _KIND_LOCKS[kind]:
            db.put(key, str(channel_id))
            db.put(_backfill_key(kind), "")
            _clear_catalog_locked(kind)
    else:
        db.put(key, str(channel_id))
    clear_state(m.from_user.id)
    _schedule_backfill(kind, channel_id)
    import_status = ("مكتبة القناة مستوردة بالفعل، وستضاف المنشورات الجديدة تلقائيًا."
                     if str(db.get(_backfill_key(kind), "")) == str(channel_id)
                     else "بدأ استيراد الصور القديمة في الخلفية؛ والمنشورات الجديدة تُضاف تلقائيًا.")
    return await m.reply(
        f"تم تعيين قناة {CHANNEL_KINDS[kind]} المركزية: {channel_id}\n"
        "بوت المصنع الأم وحده سيسحب الصور ويخزنها، ثم ستستخدمها كل البوتات المجانية والمدفوعة دون دخول القناة. "
        + import_status,
        reply_markup=_panel())


@route("مسح قناة الرمزيات", admin=True)
async def clear_avatar_channel(c, m):
    return await _clear_channel(m, "avatars")


@route("مسح قناة الصور", admin=True)
async def clear_photo_channel(c, m):
    return await _clear_channel(m, "images")


async def _clear_channel(message, kind):
    if not _allowed(message):
        return
    task = _BACKFILL_TASKS.get(kind)
    if task and not task.done():
        task.cancel()
    async with _KIND_LOCKS[kind]:
        db.put(_channel_key(kind), "")
        db.put(_backfill_key(kind), "")
        _clear_catalog_locked(kind)
    return await message.reply(f"تم مسح قناة {CHANNEL_KINDS[kind]} ومحتواها من المخزن المركزي.", reply_markup=_panel())


@route("اضافة صور", admin=True)
async def retired_add_images(c, m):
    if _allowed(m):
        return await m.reply("تم إيقاف الرفع اليدوي. استخدم زر تعيين قناة الصور أو الرمزيات في المصنع الأم.",
                              reply_markup=_panel())


@route("مسح صور", admin=True)
async def retired_delete_images(c, m):
    if _allowed(m):
        return await m.reply("تم إيقاف المسح اليدوي؛ يمكنك مسح قناة الوسائط من أزرار المصنع الأم.",
                              reply_markup=_panel())


@app.on_message(filters.channel, group=-1000000000000000000)
async def factory_channel_media_ingest(c, message):
    try:
        channel_id = int(message.chat.id)
        for kind in CHANNEL_KINDS:
            raw = str(db.get(_channel_key(kind), "") or "").strip()
            username = str(getattr(message.chat, "username", "") or "").strip().lower()
            if raw == str(channel_id) or (username and raw.lstrip("@").lower() == username):
                if raw != str(channel_id):
                    db.put(_channel_key(kind), str(channel_id))
                _schedule_backfill(kind, channel_id)
                await _ingest_message(message, kind, channel_id)
    except Exception as exc:
        print(f"factory media channel update: {type(exc).__name__}: {exc}", flush=True)


_STARTUP_DONE = []


@app.on_message(filters.private, group=-999999999999999999)
async def factory_media_startup_backfill(c, message):
    """First update after boot: resume/retry the central import for both channels."""
    if _STARTUP_DONE:
        return
    _STARTUP_DONE.append(True)
    for kind in CHANNEL_KINDS:
        try:
            await _ensure_backfill(kind)
        except Exception as exc:
            print(f"factory media startup ({kind}): {type(exc).__name__}: {exc}", flush=True)
