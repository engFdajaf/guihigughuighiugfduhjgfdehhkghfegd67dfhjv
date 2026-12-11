# -*- coding: utf-8 -*-
"""معلومات السورس: زر ( معلومات السورس ) بيفتح قايمة فيها ( المطور ) و ( قناه السورس ) و ( رجوع ).
كل زر بيبعت صورة الحساب/القناة الحقيقية (بتتجاب مباشرة من تيليجرام، مفيش صورة عشوائية) + كابشن + زر رابط
(المطور ازرق). فيديو السورس بيتطبق على البوتات الفرعية بس، مش على كروت المصنع.
الحقوق ثابتة من bot/rights_guard.py المختوم، والرابط من لوحة المبرمج."""
import asyncio, json, os, re
import requests
from ..app import route, ikb, kb, user_panel, EN_TO_AR
from .. import botlink, db, config


_PHOTO_IDS = {}   # اسم الملف المحفوظ -> file_unique_id لآخر صورة نزلناها (عشان ما نحملش كل مرة)


def _username(url):
    """يوزر تيليجرام من رابط عادي (t.me/xxx). روابط الدعوة الخاصة مالهاش يوزر."""
    m = re.match(r"^https?://(?:www\.)?(?:t|telegram)\.me/([A-Za-z][A-Za-z0-9_]{3,})/?(?:\?.*)?$", (url or "").strip())
    return m.group(1) if m else None


def _cache_dir():
    base = getattr(config, "FACTORY_ASSETS_DIR", None) or os.path.join(os.getcwd(), "data", "factory_assets")
    path = os.path.join(base, "source_cards")
    os.makedirs(path, exist_ok=True)
    return path


async def _profile_photo(c, key, url, fallback_id=None):
    """صورة الحساب/القناة الحقيقية من تيليجرام مباشرة (مش من الرمزيات ومش عشوائية).
    لو تيليجرام ما ردش بس عندنا نسخة محفوظة من نفس الحساب/القناة بنستخدمها، غير كده بيرجع None (نص بس)."""
    if c is None:
        return None
    targets = [t for t in (_username(url), fallback_id) if t]
    for target in targets:
        path = os.path.join(_cache_dir(), re.sub(r"[^A-Za-z0-9_]", "_", f"{key}_{target}") + ".jpg")
        try:
            chat = await c.get_chat(target)
            photo = getattr(chat, "photo", None)
            if not photo:
                continue
            uid = getattr(photo, "big_photo_unique_id", None) or getattr(photo, "big_file_unique_id", None)
            if os.path.isfile(path) and uid and _PHOTO_IDS.get(path) == uid:
                return path
            tmp = path + ".tmp"
            got = await c.download_media(photo.big_file_id, file_name=tmp)
            if got and os.path.isfile(got):
                os.replace(got, path)
                _PHOTO_IDS[path] = uid
                return path
        except Exception as e:
            print(f"source info profile photo ({key}): {type(e).__name__}: {e}", flush=True)
        if os.path.isfile(path):
            return path
    return None


def _style_dev_button(chat_id, message_id, rows):
    """نفس بوتات السورس: زر المطور ازرق (style=primary) عن طريق Bot API"""
    kb = []
    for row in rows:
        line = []
        for text, url, *rest in row:
            d = {"text": text, "url": url}
            if rest and rest[0]:
                d["style"] = rest[0]
            line.append(d)
        kb.append(line)
    try:
        requests.post(f"https://api.telegram.org/bot{config.FACTORY_TOKEN}/editMessageReplyMarkup",
                      data={"chat_id": chat_id, "message_id": message_id,
                            "reply_markup": json.dumps({"inline_keyboard": kb}, ensure_ascii=False)}, timeout=15)
    except Exception as e:
        print("source info style:", e, flush=True)


BTN_DEV, BTN_CHAN, BTN_BACK = "المطور", "قناه السورس", "رجوع"


def _menu(uid):
    rows = [[BTN_DEV], [BTN_CHAN], [BTN_BACK]]
    if db.get(f"lang:{uid}", "ar") == "en":
        rows = [[next((en for en, ar in EN_TO_AR.items() if ar == label), label) for label in row] for row in rows]
    return kb(rows)


async def _send_card(c, m, caption, label, url, key, primary=False, fallback_id=None):
    """صورة الحساب/القناة الحقيقية (لو اتجابت) او نص، + زر رابط واحد (ازرق للمطور)"""
    markup = ikb([[(label, url)]])
    msg = None
    photo = await _profile_photo(c, key, url, fallback_id)
    if photo:
        try:
            msg = await m.reply_photo(photo, caption=caption, reply_markup=markup, quote=True)
        except Exception as e:
            print("source info photo:", e, flush=True)
    if msg is None:
        msg = await m.reply(caption, reply_markup=markup, quote=True)
    if primary and msg is not None:
        await asyncio.to_thread(_style_dev_button, msg.chat.id, msg.id, [[(label, url, "primary")]])


@route("معلومات السورس")
async def source_info(c, m):
    if not botlink.HAS_RIGHTS:
        return await m.reply("- معلومات السورس غير متاحة حاليا (ملفات البوت غير موجودة على السيرفر) .")
    await m.reply("- معلومات السورس، اختار من الازرار بالاسفل 👇 .", reply_markup=_menu(m.from_user.id), quote=True)


@route(BTN_CHAN, "قناة السورس")
async def source_channel(c, m):
    if not botlink.HAS_RIGHTS:
        return await m.reply("- معلومات السورس غير متاحة حاليا .")
    channel = db.get("source_channel_url", botlink.rights_guard.SOURCE_CHANNEL_URL)
    if not channel:
        return await m.reply("- قناة السورس غير محددة حاليا .", quote=True)
    await _send_card(c, m, "هذه هي قناه السورس .", "قناة السورس", channel, "channel")


@route(BTN_DEV)
async def source_developer(c, m):
    if not botlink.HAS_RIGHTS:
        return await m.reply("- معلومات السورس غير متاحة حاليا .")
    RG = botlink.rights_guard
    await _send_card(c, m, "هذا هو المبرمج ياعزيزي .", "مطور السورس", RG.SOURCE_DEV_URL, "developer",
                     primary=True, fallback_id=getattr(config, "PROGRAMMER_ID", None))


@route(BTN_BACK)
async def source_back(c, m):
    await m.reply("- القائمة الرئيسية .", reply_markup=user_panel(m.from_user.id, as_user=True), quote=True)
