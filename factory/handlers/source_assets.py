# -*- coding: utf-8 -*-
"""Programmer-only controls for source links, shared bot images, and source video."""
import asyncio
import json
import os
import re
import uuid
from urllib.parse import urlparse

from pyrogram import filters
from ..app import (app, route, state_handler, set_state, clear_state, cancel_kb, admin_panel, ikb, is_programmer,
                   images_panel, links_panel, SEC_IMAGES, SEC_LINKS)
from .. import config, db, runner

MAX_ASSET_BYTES = 20 * 1024 * 1024


def _allowed(m):
    return bool(m.from_user and is_programmer(m.from_user.id))


def _avatar_paths():
    try:
        value = json.loads(db.get("factory_avatar_paths", "[]") or "[]")
        return [p for p in value if isinstance(p, str)]
    except Exception:
        return []


_REFRESH = {"task": None, "sleeping": False}
REFRESH_DELAY = 45  # ثواني: كل التعديلات المتتالية بتتجمع في ريستارت واحد للبوتات


async def _refresh_job():
    _REFRESH["sleeping"] = True
    try:
        await asyncio.sleep(REFRESH_DELAY)
    except asyncio.CancelledError:
        return
    _REFRESH["sleeping"] = False
    try:
        await asyncio.to_thread(runner.refresh_active)
    except Exception as e:
        print(f"refresh_active: {type(e).__name__}: {e}", flush=True)


def _refresh_later():
    t = _REFRESH["task"]
    if t and not t.done() and _REFRESH["sleeping"]:
        t.cancel()
    _REFRESH["task"] = asyncio.create_task(_refresh_job())


def _normalise_link(text):
    value = (text or "").strip()
    if not value:
        return None
    if value.startswith("@"):
        value = "https://t.me/" + value[1:]
    elif not value.startswith(("https://", "http://")):
        if re.fullmatch(r"[A-Za-z0-9_]{4,64}", value):
            value = "https://t.me/" + value
        else:
            return None
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or parsed.netloc.lower() not in ("t.me", "telegram.me", "www.t.me"):
        return None
    return value


def _factory_asset_path(name):
    base = os.path.realpath(config.FACTORY_ASSETS_DIR)
    path = os.path.realpath(os.path.join(base, name))
    if os.path.commonpath((base, path)) != base:
        raise ValueError("مسار الملف غير صالح")
    os.makedirs(base, exist_ok=True)
    return path


def _is_factory_asset(path):
    try:
        base = os.path.realpath(config.FACTORY_ASSETS_DIR)
        target = os.path.realpath(path)
        return os.path.commonpath((base, target)) == base
    except (OSError, ValueError, TypeError):
        return False


async def _download_asset(c, m, kind):
    if kind in ("avatar", "factory_photo"):
        media = getattr(m, "photo", None)
        ext = ".jpg"
        if not media:
            doc = getattr(m, "document", None)
            mime = str(getattr(doc, "mime_type", "") or "")
            if doc and mime.startswith("image/"):
                media = doc
                ext = {"image/png": ".png", "image/webp": ".webp"}.get(mime, ".jpg")
        size = getattr(media, "file_size", 0) if media else 0
    else:
        media = getattr(m, "video", None) or getattr(m, "animation", None)
        if not media:
            doc = getattr(m, "document", None)
            if doc and str(getattr(doc, "mime_type", "") or "").startswith(("video/", "image/gif")):
                media = doc
        mime = getattr(media, "mime_type", "") if media else ""
        ext = ".gif" if "gif" in mime else ".mp4"
        size = getattr(media, "file_size", 0) if media else 0
    if not media:
        expected = "صورة" if kind in ("avatar", "factory_photo") else "فيديو أو صورة متحركة"
        return None, f"ابعت {expected} في الرسالة نفسها."
    if size and size > MAX_ASSET_BYTES:
        return None, "حجم الملف أكبر من 20 ميجابايت؛ ابعت نسخة أصغر."
    path = _factory_asset_path(f"{kind}_{uuid.uuid4().hex}{ext}")
    try:
        downloaded = c.download_media(m, file_name=path)
        if asyncio.iscoroutine(downloaded):
            downloaded = await downloaded
        if not downloaded or not os.path.isfile(downloaded):
            return None, "تعذر تنزيل الملف من تيليجرام."
        if os.path.getsize(downloaded) > MAX_ASSET_BYTES:
            os.remove(downloaded)
            return None, "حجم الملف أكبر من 20 ميجابايت؛ ابعت نسخة أصغر."
        return downloaded, None
    except Exception as e:
        try:
            if os.path.exists(path):
                os.remove(path)
        except Exception:
            pass
        return None, f"تعذر حفظ الملف: {type(e).__name__}"


@route("تعيين قناة السورس", admin=True)
async def ask_source_channel(c, m):
    if not _allowed(m):
        return
    set_state(m.from_user.id, "source_url", kind="source_channel_url")
    await m.reply("- ابعت يوزر أو رابط قناة السورس. اكتب (الغاء) للرجوع.", reply_markup=cancel_kb())


@route("تعيين جروب السورس", admin=True)
async def ask_source_group(c, m):
    if not _allowed(m):
        return
    set_state(m.from_user.id, "source_url", kind="source_group_url")
    await m.reply("- ابعت يوزر أو رابط جروب السورس. اكتب (الغاء) للرجوع.", reply_markup=cancel_kb())


@route("مسح قناة السورس", admin=True)
async def clear_source_channel(c, m):
    await _ask_clear_link(c, m, "channel")


@route("مسح جروب السورس", admin=True)
async def clear_source_group(c, m):
    await _ask_clear_link(c, m, "group")


@state_handler("source_url")
async def save_source_url(c, m, data):
    if not _allowed(m):
        clear_state(m.from_user.id)
        return
    url = _normalise_link(m.text or "")
    if not url:
        return await m.reply("- الرابط أو اليوزر مش واضح. ابعته كرابط تيليجرام أو يوزر، أو اكتب (الغاء).")
    db.put(data["kind"], url)
    clear_state(m.from_user.id)
    _refresh_later()
    label = "القناة" if data["kind"] == "source_channel_url" else "الجروب"
    await m.reply(f"تم تعيين {label} السورس وتحديث إعدادات البوتات الفرعية.\n{url}",
                  reply_markup=links_panel(), disable_web_page_preview=True)


@route("اضافة صور", admin=True)
async def ask_avatar(c, m):
    if not _allowed(m):
        return
    set_state(m.from_user.id, "source_asset", kind="avatar")
    await m.reply("- ابعت الصور كلها مع بعض (البوم) او اكتر من البوم، وهرد برسالة واحدة بالاجمالي.\n"
                  "- هتظهر في كروت وصور البوتات الفرعية كلها.\n- اكتب ( تم ) لما تخلص.",
                  reply_markup=cancel_kb())


@route("اضافة صورة للمصنع", admin=True)
async def ask_factory_photo(c, m):
    if not _allowed(m):
        return
    set_state(m.from_user.id, "source_asset", kind="factory_photo")
    await m.reply("- ابعت صورة المصنع (صورة واحدة)، هتظهر مع رسالة /start في المصنع.\n- اكتب (الغاء) للرجوع.",
                  reply_markup=cancel_kb())


@route("مسح صورة المصنع", admin=True)
async def ask_delete_factory_photo(c, m):
    await _ask_delete(c, m, "fphoto")


@route(SEC_IMAGES, admin=True)
async def open_images_section(c, m):
    if not _allowed(m):
        return
    await m.reply("- قسم الصور والرمزيات والصورة الخاصة بالمصنع .\n- اختر من الازرار .", reply_markup=images_panel())


@route(SEC_LINKS, admin=True)
async def open_links_section(c, m):
    if not _allowed(m):
        return
    await m.reply("- قسم قناة وجروب السورس .\n- اختر من الازرار .", reply_markup=links_panel())


@route("وضع فيديو السورس", admin=True)
async def ask_source_video(c, m):
    if not _allowed(m):
        return
    set_state(m.from_user.id, "source_asset", kind="video")
    await m.reply("- ابعت فيديو أو صورة متحركة لفيديو السورس. اكتب (الغاء) للرجوع.",
                  reply_markup=cancel_kb())


# ---- الصور: كل صور الالبوم بتتحفظ مع بعض، ورسالة واحدة بالاجمالي بعد ما الارسال يهدى
_BATCH = {}          # user_id -> {"added", "failed", "busy", "task"}
BATCH_QUIET = 2.0    # ثواني بدون صور جديدة = خلص الدفعة


async def _flush_avatars(c, uid, chat_id, delay):
    try:
        if delay:
            await asyncio.sleep(delay)
    except asyncio.CancelledError:
        return
    b = _BATCH.pop(uid, None)
    if not b:
        return
    total = len([p for p in _avatar_paths() if os.path.isfile(p)])
    text = f"اتضافت {b['added']} صورة. إجمالي الصور: {total}."
    if b["failed"]:
        text += f"\nتعذر حفظ {b['failed']} صورة."
    return text      # الصور مابقتش بتتحمل على البوتات الفرعية، فمفيش ريستارت


async def _save_avatar(c, m):
    uid = m.from_user.id
    txt = (m.text or "").strip()
    if txt in ("تم", "انهاء", "خلاص"):
        b = _BATCH.get(uid)
        if b and b.get("task"):
            b["task"].cancel()
        text = await _flush_avatars(c, uid, m.chat.id, 0)
        clear_state(uid)
        total = len([p for p in _avatar_paths() if os.path.isfile(p)])
        return await m.reply((text + "\n" if text else "") + f"تم الانتهاء ✅ إجمالي الصور: {total}.",
                             reply_markup=images_panel())
    b = _BATCH.setdefault(uid, {"added": 0, "failed": 0, "busy": 0, "task": None})
    if not (getattr(m, "photo", None) or getattr(m, "document", None)):
        return await m.reply("- ابعت صور (او اكتب تم لما تخلص).")
    if b["task"]:
        b["task"].cancel()
        b["task"] = None
    b["busy"] += 1
    try:
        path, error = await _download_asset(c, m, "avatar")
    finally:
        b["busy"] -= 1
    if error:
        b["failed"] += 1
    else:
        paths = _avatar_paths()
        paths.append(path)
        db.put("factory_avatar_paths", json.dumps(paths, ensure_ascii=False))
        b["added"] += 1
    if b["busy"] <= 0:
        async def finish():
            text = await _flush_avatars(c, uid, m.chat.id, BATCH_QUIET)
            if text:
                await c.send_message(m.chat.id, text + "\nتقدر تبعت صور تانية، او اكتب ( تم ) للانهاء.",
                                     reply_markup=images_panel())
        if b["task"]:
            b["task"].cancel()
        b["task"] = asyncio.create_task(finish())


@state_handler("source_asset")
async def save_source_asset(c, m, data):
    if not _allowed(m):
        clear_state(m.from_user.id)
        return
    kind = data.get("kind")
    if kind == "avatar":
        return await _save_avatar(c, m)
    path, error = await _download_asset(c, m, kind)
    if error:
        return await m.reply(error)
    if kind == "factory_photo":
        old = db.get("factory_photo_path", "")
        db.put("factory_photo_path", path)
        if old and _is_factory_asset(old) and os.path.isfile(old):
            try:
                os.remove(old)
            except OSError:
                pass
        clear_state(m.from_user.id)
        return await m.reply("اتحفظت صورة المصنع وهتظهر مع رسالة /start ✅\n- البوتات شغالة زي ما هي من غير ريستارت.", reply_markup=images_panel())
    if kind == "avatar":
        paths = _avatar_paths()
        paths.append(path)
        db.put("factory_avatar_paths", json.dumps(paths, ensure_ascii=False))
        message = f"اتضافت الصورة. إجمالي الصور: {len(paths)}."
    else:
        old = db.get("source_video_path", "")
        db.put("source_video_path", path)
        if old and _is_factory_asset(old) and os.path.isfile(old):
            try:
                os.remove(old)
            except OSError:
                pass
        message = "اتحفظ فيديو السورس وطُبق فورًا على كل البوتات الفرعية من غير ريستارت ✅"
    clear_state(m.from_user.id)
    await m.reply(message, reply_markup=images_panel() if kind == "avatar" else admin_panel(programmer=True))


@route("عدد الرمزيات", admin=True)
async def avatar_count(c, m):
    if not _allowed(m):
        return
    paths = [p for p in _avatar_paths() if os.path.isfile(p)]
    await m.reply(f"عدد الصور/الرمزيات المتاحة لكل البوتات الفرعية: {len(paths)}.",
                  reply_markup=images_panel())


async def _ask_delete(c, m, target):
    if not _allowed(m):
        return
    label = {"avatars": "كل الصور/الرمزيات", "fphoto": "صورة المصنع"}.get(target, "فيديو السورس")
    await m.reply(
        f"تأكيد مسح {label} من المصنع؟ التغيير هيتطبق على البوتات الفرعية بعد تحديثها.",
        reply_markup=ikb([[("تأكيد المسح", f"sourceasset:delete:{target}"),
                           ("إلغاء", f"sourceasset:cancel:{target}")]]))


async def _ask_clear_link(c, m, target):
    if not _allowed(m):
        return
    label = "قناة" if target == "channel" else "جروب"
    await m.reply(
        f"تأكيد مسح رابط {label} السورس؟ هيتشال من معلومات وأزرار كل البوتات الفرعية.",
        reply_markup=ikb([[("تأكيد المسح", f"sourceasset:linkclear:{target}"),
                           ("إلغاء", f"sourceasset:linkcancel:{target}")]]))


@route("مسح صور", admin=True)
async def ask_delete_avatars(c, m):
    await _ask_delete(c, m, "avatars")


@route("مسح فيديو السورس", admin=True)
async def ask_delete_video(c, m):
    await _ask_delete(c, m, "video")


@app.on_callback_query(filters.regex(r"^sourceasset:(delete|cancel):(avatars|video|fphoto)$"))
async def confirm_delete_asset(c, q):
    if not is_programmer(q.from_user.id):
        return await q.answer("لمبرمج السورس فقط.", show_alert=True)
    action, target = q.matches[0].group(1), q.matches[0].group(2)
    await q.answer()
    if action == "cancel":
        return await q.message.edit_text("تم الإلغاء. الملفات لم تتغير.")
    if target == "avatars":
        paths = _avatar_paths()
        db.put("factory_avatar_paths", "[]")
    elif target == "fphoto":
        old = db.get("factory_photo_path", "")
        paths = [old] if old else []
        db.put("factory_photo_path", "")
    else:
        old = db.get("source_video_path", "")
        paths = [old] if old else []
        db.put("source_video_path", "")
    for path in paths:
        try:
            real = os.path.realpath(path)
            base = os.path.realpath(config.FACTORY_ASSETS_DIR)
            if os.path.commonpath((base, real)) == base and os.path.isfile(real):
                os.remove(real)
        except (OSError, ValueError):
            pass
    if target == "fphoto":
        return await q.message.edit_text("تم مسح صورة المصنع. البوتات شغالة زي ما هي ✅")
    label = "الصور/الرمزيات" if target == "avatars" else "فيديو السورس"
    await q.message.edit_text(f"تم مسح {label} من إعدادات المصنع."
                              + (" واتطبق على كل البوتات فورًا ✅" if target == "video" else " البوتات شغالة زي ما هي ✅"))


@app.on_callback_query(filters.regex(r"^sourceasset:(linkclear|linkcancel):(channel|group)$"))
async def confirm_clear_source_link(c, q):
    if not is_programmer(q.from_user.id):
        return await q.answer("لمبرمج السورس فقط.", show_alert=True)
    action, target = q.matches[0].group(1), q.matches[0].group(2)
    await q.answer()
    if action == "linkcancel":
        return await q.message.edit_text("تم الإلغاء. رابط السورس لم يتغير.")
    key = "source_channel_url" if target == "channel" else "source_group_url"
    db.put(key, "")
    _refresh_later()
    label = "قناة" if target == "channel" else "جروب"
    await q.message.edit_text(f"تم مسح رابط {label} السورس. البوتات الفرعية هتتحدث.")

