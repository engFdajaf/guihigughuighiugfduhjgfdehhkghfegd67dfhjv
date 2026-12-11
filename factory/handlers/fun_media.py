# -*- coding: utf-8 -*-
"""Programmer-only factory controls for sticker/video attachments in fun games."""
import asyncio
import json
import os
import re
import uuid
from datetime import datetime, timezone

from pyrogram import filters
from pyrogram.types import ReplyKeyboardRemove

from .. import config, db
from ..app import app, route, kb, BACK, is_programmer, SEC_FUN_MEDIA

CONTROL_GROUP_KEY = "fun_media_control_group_id"
CONTROL_TITLE_KEY = "fun_media_control_group_title"
PENDING_PREFIX = "fun_media_pending_add:"
MAX_MEDIA_BYTES = 20 * 1024 * 1024
MAX_ITEMS_PER_GAME = 40
# مفتاح الوسائط -> اسم القسم. نفس المفاتيح في bot/parts/06_fun.py (JK_FUN_MEDIA_CATEGORY).
CATEGORIES = {
    "cake": "رفع كيك", "honey": "رفع عسل", "nasab": "رفع نصاب", "donkey": "رفع حمار",
    "cow": "رفع بقرة", "dog": "رفع كلب", "monkey": "رفع قرد", "goat": "رفع تيس",
    "bull": "رفع ثور", "hacker": "رفع هكر", "chicken": "رفع دجاجة", "queen": "رفع ملكة",
    "hunter": "رفع صياد", "sheep": "رفع خروف", "spit": "تف",
}
# الاسم اللي بيتكتب في الأزرار (بدون كلمة «رفع»)
_SHORT = {"cake": "كيك", "honey": "عسل", "nasab": "نصاب", "donkey": "حمار", "cow": "بقرة",
          "dog": "كلب", "monkey": "قرد", "goat": "تيس", "bull": "ثور", "hacker": "هكر",
          "chicken": "دجاجة", "queen": "ملكة", "hunter": "صياد", "sheep": "خروف"}
# أسماء بديلة لأمر «اضفه في رفع ...»
_ALIASES = {
    "cake": ("كيك", "كيكه", "كيكة"), "honey": ("عسل",), "nasab": ("نصاب", "زق"),
    "donkey": ("حمار",), "cow": ("بقره", "بقرة"), "dog": ("كلب",), "monkey": ("قرد",),
    "goat": ("تيس",), "bull": ("ثور",), "hacker": ("هكر",), "chicken": ("دجاجه", "دجاجة"),
    "queen": ("ملكه", "ملكة"), "hunter": ("صياد",), "sheep": ("خروف", "خاروف"),
}


def _add_button(cat):
    return "إضافة لتف" if cat == "spit" else f"إضافة لرفع {_SHORT[cat]}"


def _view_button(cat):
    return "عرض وسائط تف" if cat == "spit" else f"عرض وسائط رفع {_SHORT[cat]}"


def _norm_text(text):
    text = " ".join((text or "").strip().split()).lower()
    return text.translate(str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ة": "ه", "ى": "ي"}))


ADD_BUTTONS = {_norm_text(_add_button(cat)): cat for cat in CATEGORIES}
VIEW_BUTTONS = {_norm_text(_view_button(cat)): cat for cat in CATEGORIES}
ADD_ALIASES = {_norm_text(name): cat for cat, names in _ALIASES.items() for name in names}
ADD_ALIASES[_norm_text("تف")] = "spit"
_INDEX_LOCK = asyncio.Lock()


def _base_dir():
    path = os.path.realpath(os.path.join(config.FACTORY_ASSETS_DIR, "fun_media"))
    os.makedirs(path, exist_ok=True)
    return path


def _index_path():
    return os.path.join(_base_dir(), "index.json")


def _read_index():
    try:
        with open(_index_path(), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError, TypeError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    result = {category: [] for category in CATEGORIES}
    for category in result:
        entries = data.get(category, [])
        if not isinstance(entries, list):
            continue
        for item in entries:
            if not isinstance(item, dict):
                continue
            rel = item.get("path")
            kind = item.get("type")
            if isinstance(rel, str) and kind in ("sticker", "video", "animation"):
                result[category].append({
                    "path": rel,
                    "type": kind,
                    "added_at": str(item.get("added_at") or ""),
                })
    return result


def _write_index(data):
    path = _index_path()
    temp = path + ".tmp"
    with open(temp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp, path)


def _safe_file(rel):
    base = _base_dir()
    path = os.path.realpath(os.path.join(base, rel))
    if os.path.commonpath((base, path)) != base or not os.path.isfile(path):
        return None
    return path


def _get_media(message):
    sticker = getattr(message, "sticker", None)
    if sticker:
        ext = ".webm" if getattr(sticker, "is_video", False) else ".tgs" if getattr(sticker, "is_animated", False) else ".webp"
        return sticker, "sticker", ext
    video = getattr(message, "video", None)
    if video:
        return video, "video", ".mp4"
    animation = getattr(message, "animation", None)
    if animation:
        return animation, "animation", ".mp4"
    document = getattr(message, "document", None)
    if document and str(getattr(document, "mime_type", "") or "").lower().startswith("video/"):
        name = str(getattr(document, "file_name", "") or "")
        ext = os.path.splitext(name)[1].lower()
        if ext not in (".mp4", ".m4v", ".mov", ".webm"):
            ext = ".mp4"
        return document, "video", ext
    return None, None, None


def _media_kind_label(kind):
    return {"sticker": "ملصق", "video": "فيديو", "animation": "صورة متحركة"}.get(kind, "وسيط")


def _bot_stats():
    try:
        from .. import runner
        bots = db.q("SELECT bot_id, status FROM bots WHERE status!='deleted'")
        running = sum(1 for row in bots if runner.is_running(row["bot_id"]))
        active = sum(1 for row in bots if row.get("status") == "active")
        return (
            f"إحصائيات التطبيق: {len(bots)} بوت مسجل، {active} بحالة نشطة، "
            f"و{running} يعمل الآن.\nالوسائط مشتركة؛ لا يلزم إعادة تشغيل البوتات الشغالة."
        )
    except Exception as e:
        print(f"fun-media bot stats: {type(e).__name__}: {e}")
        return "تم الحفظ؛ والوسيط متاح لجميع البوتات من التخزين المشترك."


def _media_rows():
    return [[_add_button(cat), _view_button(cat)] for cat in CATEGORIES]


def _group_keyboard():
    return kb(_media_rows() + [
        ["تعليمات وسائط التسالي", "إلغاء رفع الوسيط"],
        ["فصل جروب التسالي"], [BACK],
    ])


async def _reply_and_stop(m, text, **kwargs):
    result = await m.reply(text, **kwargs)
    try:
        m.stop_propagation()
    except Exception:
        pass
    return result


def _normalize(text):
    return _norm_text(text)


def _category_for_add(text):
    normalized = _normalize(text)
    match = re.fullmatch(r"(?:اضفه|اضيفه|ضيفه|اضف) في (?:رفع )?(\S+)", normalized)
    if not match:
        return None
    name = match.group(1)
    if name == "تف":
        return "spit"
    return ADD_ALIASES.get(name)


async def _save_replied_media(c, reply, category):
    media, kind, ext = _get_media(reply)
    if not media:
        return None, "الرسالة اللي رديت عليها لازم تكون ملصق أو فيديو أو صورة متحركة."
    size = int(getattr(media, "file_size", 0) or 0)
    if size > MAX_MEDIA_BYTES:
        return None, "حجم الملف أكبر من 20 ميجابايت؛ ابعت نسخة أصغر."

    async with _INDEX_LOCK:
        current = _read_index()
        if len(current[category]) >= MAX_ITEMS_PER_GAME:
            return None, f"وصل قسم {CATEGORIES[category]} للحد الأقصى ({MAX_ITEMS_PER_GAME} مرفقًا)."

    base = _base_dir()
    subdir = os.path.join(base, category)
    os.makedirs(subdir, exist_ok=True)
    name = uuid.uuid4().hex + ext
    target = os.path.join(subdir, name)
    try:
        downloaded = await c.download_media(reply, file_name=target)
        if not downloaded or not os.path.isfile(downloaded):
            return None, "تعذر تنزيل الملف من تيليجرام."
        downloaded = os.path.realpath(downloaded)
        if os.path.commonpath((base, downloaded)) != base:
            try:
                os.remove(downloaded)
            except OSError:
                pass
            return None, "مسار الملف غير آمن؛ لم يتم حفظه."
        actual_size = os.path.getsize(downloaded)
        if actual_size > MAX_MEDIA_BYTES:
            os.remove(downloaded)
            return None, "حجم الملف أكبر من 20 ميجابايت؛ ابعت نسخة أصغر."
        rel = os.path.relpath(downloaded, base)
        async with _INDEX_LOCK:
            current = _read_index()
            if len(current[category]) >= MAX_ITEMS_PER_GAME:
                os.remove(downloaded)
                return None, f"وصل قسم {CATEGORIES[category]} للحد الأقصى ({MAX_ITEMS_PER_GAME} مرفقًا)."
            current[category].append({
                "path": rel,
                "type": kind,
                "added_at": datetime.now(timezone.utc).isoformat(),
            })
            _write_index(current)
        return {"type": kind, "path": rel, "count": len(current[category])}, None
    except Exception as e:
        try:
            if os.path.exists(target):
                os.remove(target)
        except OSError:
            pass
        return None, f"تعذر حفظ المرفق: {type(e).__name__}."


async def _show_media(c, chat_id, category):
    async with _INDEX_LOCK:
        entries = list(_read_index()[category])
    label = CATEGORIES[category]
    if not entries:
        await c.send_message(chat_id, f"مفيش وسائط مضافة في {label} لحد دلوقتي.", reply_markup=_group_keyboard())
        return
    await c.send_message(chat_id, f"وسائط {label}: {len(entries)} مرفقًا.", reply_markup=_group_keyboard())
    for number, item in enumerate(entries, 1):
        path = _safe_file(item["path"])
        if not path:
            await c.send_message(chat_id, f"المرفق رقم {number} غير موجود على التخزين.")
            continue
        caption = f"{label} — المرفق {number} ({_media_kind_label(item['type'])})"
        try:
            if item["type"] == "sticker":
                await c.send_sticker(chat_id, path)
                await c.send_message(chat_id, caption)
            elif item["type"] == "animation":
                await c.send_animation(chat_id, path, caption=caption)
            else:
                await c.send_video(chat_id, path, caption=caption)
        except Exception as e:
            await c.send_message(chat_id, f"تعذر عرض المرفق {number}: {type(e).__name__}.")


@route(SEC_FUN_MEDIA, admin=True)
async def open_fun_media_section(c, m):
    if not m.from_user or not is_programmer(m.from_user.id):
        return
    group_id = db.get(CONTROL_GROUP_KEY, "")
    group_title = db.get(CONTROL_TITLE_KEY, "")
    async with _INDEX_LOCK:
        counts = _read_index()
    status = "غير مربوط (اختياري؛ تقدر تدير الوسائط من الخاص مباشرة)"
    if group_id:
        status = f"مربوط: {group_title or 'جروب التحكم'} (ID: {group_id})"
    await m.reply(
        "قسم وسائط التسالي\n"
        f"حالة جروب التحكم الاختياري: {status}\n"
        "عدد الوسائط في كل أمر:\n"
        + "\n".join(f"• {label}: {len(counts[cat])}" for cat, label in CATEGORIES.items())
        + "\n\nمش محتاج تنشئ أو تضيف جروب للمصنع: اختَر زر «إضافة لـ...» الخاص بالأمر اللي عايزه (رفع كيك، رفع كلب، تف ... إلخ)، وبعدها ابعت الملصق الثابت أو المتحرك أو الفيديو.\n"
        "وتقدر كمان ترد على الوسيط وتكتب مثلًا «اضفه في رفع كيك» أو «اضفه في تف». زر «عرض وسائط ...» بيعرض اللي اتضاف. "
        "وعند عدم وجود وسيط لأمر معين يفضل رد البوت النصي كما هو.",
        reply_markup=kb(_media_rows() + [["تعليمات وسائط التسالي", "إلغاء رفع الوسيط"], [BACK]]),
    )


@app.on_message((filters.private | filters.group) & filters.text, group=-2000)
async def fun_media_group_router(c, m):
    if not m.from_user or not is_programmer(m.from_user.id):
        return
    text = (m.text or "").strip()
    normalized = _normalize(text)
    chat_type = getattr(m.chat, "type", "")
    is_private = str(getattr(chat_type, "value", chat_type)).lower() == "private"
    if normalized.split("@", 1)[0] in ("/link_fun_media", "ربط جروب التسالي"):
        if is_private:
            return await _reply_and_stop(m, "مش لازم تربط جروب؛ تقدر تستخدم أزرار قسم وسائط التسالي هنا في الخاص.", reply_markup=_group_keyboard())
        db.put(CONTROL_GROUP_KEY, m.chat.id)
        db.put(CONTROL_TITLE_KEY, m.chat.title or "")
        await _reply_and_stop(
            m,
            "تم ربط هذا الجروب كجروب إدارة وسائط التسالي.\n"
            "اختر زر إضافة لرفع كيك أو إضافة لرفع كلب، وبعدها ابعت الملصق أو الفيديو. ويمكنك أيضًا الرد على الوسيط وكتابة أمر الإضافة.",
            reply_markup=_group_keyboard(),
        )
        return

    if not is_private:
        linked_group = db.get(CONTROL_GROUP_KEY, "")
        try:
            linked_group = int(linked_group) if linked_group else None
        except (TypeError, ValueError):
            linked_group = None
        if m.chat.id != linked_group:
            return

    if normalized in ("تعليمات وسائط التسالي", "مساعدة وسائط التسالي"):
        return await _reply_and_stop(
            m,
            "اختَر زر «إضافة لـ...» الخاص بالأمر (رفع كيك، رفع كلب، رفع حمار ... أو تف) ثم أرسل ملصقًا ثابتًا أو متحركًا أو فيديو.\n"
            "أو رد على الوسيط واكتب «اضفه في رفع كيك» أو «اضفه في تف» (ونفس الشيء لباقي الأوامر).\n"
            "استخدم زري العرض لمشاهدة كل ما أُضيف. الحد الأقصى 40 مرفقًا لكل قسم، وحجم الملف 20 ميجابايت.",
            reply_markup=_group_keyboard(),
        )
    if normalized == "فصل جروب التسالي":
        db.put(CONTROL_GROUP_KEY, "")
        db.put(CONTROL_TITLE_KEY, "")
        return await _reply_and_stop(m, "تم فصل جروب التحكم. الوسائط المحفوظة لم تُحذف.", reply_markup=ReplyKeyboardRemove())

    pending_key = f"{PENDING_PREFIX}{m.from_user.id}"
    if normalized == "الغاء رفع الوسيط":
        db.put(pending_key, "")
        return await _reply_and_stop(m, "تم إلغاء انتظار الوسيط.", reply_markup=_group_keyboard())

    view_category = VIEW_BUTTONS.get(normalized)
    if view_category:
        await _show_media(c, m.chat.id, view_category)
        m.stop_propagation()
        return

    add_category = ADD_BUTTONS.get(normalized)
    if add_category:
        db.put(pending_key, add_category)
        return await _reply_and_stop(
            m,
            f"تمام، اخترت {CATEGORIES[add_category]}. ابعت دلوقتي ملصق ثابت أو متحرك أو فيديو عشان يتحفظ ويتاح لكل بوتات المصنع.",
            reply_markup=_group_keyboard(),
        )

    category = _category_for_add(text)
    if not category:
        return
    if not m.reply_to_message:
        return await _reply_and_stop(m, "لازم ترد على رسالة الملصق أو الفيديو، وبعدها اكتب أمر الإضافة.", reply_markup=_group_keyboard())
    saved, error = await _save_replied_media(c, m.reply_to_message, category)
    if error:
        return await _reply_and_stop(m, error, reply_markup=_group_keyboard())
    await _reply_and_stop(
        m,
        f"اتضاف {_media_kind_label(saved['type'])} في {CATEGORIES[category]} بنجاح. إجمالي المرفقات: {saved['count']}.\n{_bot_stats()}",
        reply_markup=_group_keyboard(),
    )


@app.on_message(filters.media & (filters.private | filters.group), group=-1999)
async def fun_media_pending_upload(c, m):
    if not m.from_user or not is_programmer(m.from_user.id):
        return
    chat_type = getattr(m.chat, "type", "")
    is_private = str(getattr(chat_type, "value", chat_type)).lower() == "private"
    if not is_private:
        linked_group = db.get(CONTROL_GROUP_KEY, "")
        try:
            linked_group = int(linked_group) if linked_group else None
        except (TypeError, ValueError):
            linked_group = None
        if m.chat.id != linked_group:
            return
    pending_key = f"{PENDING_PREFIX}{m.from_user.id}"
    category = db.get(pending_key, "")
    if category not in CATEGORIES:
        return
    saved, error = await _save_replied_media(c, m, category)
    if error:
        return await _reply_and_stop(m, error, reply_markup=_group_keyboard())
    db.put(pending_key, "")
    await _reply_and_stop(
        m,
        f"تم حفظ {_media_kind_label(saved['type'])} في {CATEGORIES[category]} وتفعيله لكل بوتات المصنع.\n"
        f"إجمالي وسائط القسم: {saved['count']}.\n{_bot_stats()}",
        reply_markup=_group_keyboard(),
    )
