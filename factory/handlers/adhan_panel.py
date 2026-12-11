# -*- coding: utf-8 -*-
"""قسم الاذان في لوحة المصنع (لمبرمج السورس): ملصق لكل صلاة + صوت الاذان.

- الملصق بيتبعت قبل رسالة «حان الان موعد اذان ...» وقت كل صلاة بتوقيت القاهرة.
- الملفات بتتحفظ جوه data/factory_assets/adhan والمسار النسبي بيتخزن في اعدادات المصنع،
  والبوتات بتقراه من قاعدة المصنع وقت الاذان: يعني التغيير بيشتغل فورا من غير ريستارت.
- الزر بيتضاف للوحة المبرمج من هنا (من غير تعديل app.py المحمي): الملف ده لازم يتستورد قبل باقي الاقسام.
"""
import asyncio
import os
import uuid

from .. import app as _appmod
from .. import config, db
from ..app import route, state_handler, set_state, clear_state, cancel_kb, is_programmer, kb, BACK

SEC_ADHAN = "قسم الاذان"
MAX_STICKER_BYTES = 5 * 1024 * 1024
MAX_AUDIO_BYTES = 20 * 1024 * 1024

PRAYERS = (("fajr", "الفجر"), ("dhuhr", "الظهر"), ("asr", "العصر"), ("maghrib", "المغرب"), ("isha", "العشاء"))
STICKER_BTN = {f"ملصق اذان {ar}": key for key, ar in PRAYERS}
AR = dict(PRAYERS)
AUDIO_KEYS = {"adhan": ("adhan_audio_path", "صوت الاذان (كل الصلوات)"),
              "fajr": ("adhan_audio_fajr_path", "صوت اذان الفجر")}


def _install_button():
    """بيضيف زر القسم للوحة المبرمج. بيتعمل مرة واحدة."""
    orig = _appmod.admin_panel
    if getattr(orig, "_adhan_patched", False):
        return

    def admin_panel(programmer=False, lang="ar"):
        markup = orig(programmer=programmer, lang=lang)
        if programmer:
            try:
                rows = markup.keyboard
                rows.insert(max(len(rows) - 1, 0), [SEC_ADHAN])
            except Exception:
                pass
        return markup

    admin_panel._adhan_patched = True
    _appmod.admin_panel = admin_panel


_install_button()


def adhan_panel():
    return kb([
        ["ملصق اذان الفجر", "ملصق اذان الظهر"],
        ["ملصق اذان العصر", "ملصق اذان المغرب"],
        ["ملصق اذان العشاء"],
        ["وضع صوت الاذان", "وضع صوت اذان الفجر"],
        ["مسح صوت الاذان", "مسح كل ملصقات الاذان"],
        ["عرض اعدادات الاذان", "مواقيت الاذان اليوم"],
        [BACK],
    ])


def _allowed(m):
    return bool(m.from_user and is_programmer(m.from_user.id))


def _base_dir():
    path = os.path.realpath(os.path.join(config.FACTORY_ASSETS_DIR, "adhan"))
    os.makedirs(path, exist_ok=True)
    return path


def _abs(rel):
    """المسار المخزن (نسبي لـ factory_assets) -> مسار كامل، أو None لو برا الفولدر."""
    if not rel:
        return None
    base = os.path.realpath(config.FACTORY_ASSETS_DIR)
    path = rel if os.path.isabs(rel) else os.path.join(base, rel)
    path = os.path.realpath(path)
    try:
        if os.path.commonpath((base, path)) != base:
            return None
    except ValueError:
        return None
    return path


def _rel(path):
    return os.path.relpath(os.path.realpath(path), os.path.realpath(config.FACTORY_ASSETS_DIR))


def _drop_file(rel):
    path = _abs(rel)
    if path and os.path.isfile(path):
        try:
            os.remove(path)
        except OSError:
            pass


def _set_file(setting, new_rel):
    """يحفظ مسار جديد ويمسح الملف القديم."""
    old = db.get(setting, "")
    db.put(setting, new_rel)
    if old and old != new_rel:
        _drop_file(old)


def _clear_file(setting):
    old = db.get(setting, "")
    db.put(setting, "")
    if old:
        _drop_file(old)
    return bool(old)


def _has(setting):
    path = _abs(db.get(setting, ""))
    return bool(path and os.path.isfile(path))


async def _download(c, m, name, ext, limit):
    path = os.path.join(_base_dir(), f"{name}_{uuid.uuid4().hex[:10]}{ext}")
    try:
        got = c.download_media(m, file_name=path)
        if asyncio.iscoroutine(got):
            got = await got
        if not got or not os.path.isfile(got):
            return None, "تعذر تنزيل الملف من تيليجرام."
        if os.path.getsize(got) > limit:
            os.remove(got)
            return None, f"حجم الملف أكبر من {limit // (1024 * 1024)} ميجابايت."
        return got, None
    except Exception as e:
        try:
            if os.path.exists(path):
                os.remove(path)
        except OSError:
            pass
        return None, f"تعذر حفظ الملف: {type(e).__name__}"


# ---------------------------------------------------------------- القسم
@route(SEC_ADHAN, admin=True)
async def open_adhan(c, m):
    if not _allowed(m):
        return
    await m.reply("- قسم الاذان 🕌\n"
                  "- حط ملصق لكل صلاة (بيتبعت قبل رسالة «حان الان موعد اذان ...» بتوقيت القاهرة).\n"
                  "- تقدر كمان تحط صوت الاذان اللي هيتشغل في الكول، ولو مفيش بيتحمل اذان الحرم المكي تلقائي.\n"
                  "- اي تغيير بيشتغل فورا من غير ريستارت للبوتات.",
                  reply_markup=adhan_panel())


for _label, _key in STICKER_BTN.items():
    def _make(label, key):
        @route(label, admin=True)
        async def ask_sticker(c, m):
            if not _allowed(m):
                return
            set_state(m.from_user.id, "adhan_sticker", key=key)
            current = "✅ فيه ملصق محفوظ حاليا" if _has(f"adhan_sticker_{key}") else "❌ مفيش ملصق محفوظ"
            await m.reply(f"- ابعت الملصق اللي هيظهر وقت اذان {AR[key]} ( {current} ).\n"
                          "- اكتب ( مسح ) لو عايز تشيل الملصق الحالي، او ( الغاء ) للرجوع.",
                          reply_markup=cancel_kb())
        return ask_sticker
    _make(_label, _key)


@state_handler("adhan_sticker")
async def save_sticker(c, m, data):
    if not _allowed(m):
        clear_state(m.from_user.id)
        return
    key = data["key"]
    setting = f"adhan_sticker_{key}"
    if (m.text or "").strip() in ("مسح", "حذف"):
        had = _clear_file(setting)
        clear_state(m.from_user.id)
        return await m.reply(f"تم مسح ملصق اذان {AR[key]}." if had else f"مفيش ملصق لاذان {AR[key]} اصلا.",
                             reply_markup=adhan_panel())
    sticker = getattr(m, "sticker", None)
    if not sticker:
        return await m.reply("- ابعت ملصق ( Sticker ) مش صورة. او اكتب ( مسح ) / ( الغاء ).")
    ext = ".webm" if getattr(sticker, "is_video", False) else ".tgs" if getattr(sticker, "is_animated", False) else ".webp"
    path, error = await _download(c, m, f"sticker_{key}", ext, MAX_STICKER_BYTES)
    if error:
        return await m.reply(error)
    _set_file(setting, _rel(path))
    clear_state(m.from_user.id)
    await m.reply(f"✅ اتحفظ ملصق اذان {AR[key]}.\n"
                  f"هيتبعت وقت الاذان وبعده رسالة: حان الان موعد اذان {AR[key]} بتوقيت القاهرة ♥🌿",
                  reply_markup=adhan_panel())


# ---------------------------------------------------------------- الصوت
@route("وضع صوت الاذان", admin=True)
async def ask_audio(c, m):
    await _ask_audio(m, "adhan")


@route("وضع صوت اذان الفجر", admin=True)
async def ask_audio_fajr(c, m):
    await _ask_audio(m, "fajr")


async def _ask_audio(m, kind):
    if not _allowed(m):
        return
    setting, label = AUDIO_KEYS[kind]
    set_state(m.from_user.id, "adhan_audio", kind=kind)
    state = "✅ فيه صوت محفوظ حاليا" if _has(setting) else "❌ مفيش صوت محفوظ (بيتحمل تلقائي)"
    extra = "\n- اذان الفجر ليه صوت لوحده (فيه «الصلاة خير من النوم»)، ولو مش محدد بيستخدم صوت الاذان العادي." if kind == "fajr" else ""
    await m.reply(f"- ابعت ملف صوتي (mp3 / ogg / m4a) لـ {label} ( {state} ).{extra}\n"
                  "- اكتب ( الغاء ) للرجوع.", reply_markup=cancel_kb())


@state_handler("adhan_audio")
async def save_audio(c, m, data):
    if not _allowed(m):
        clear_state(m.from_user.id)
        return
    kind = data["kind"]
    setting, label = AUDIO_KEYS[kind]
    media = getattr(m, "audio", None) or getattr(m, "voice", None)
    ext = ".mp3"
    if getattr(m, "voice", None) and media is m.voice:
        ext = ".ogg"
    if not media:
        doc = getattr(m, "document", None)
        if doc and str(getattr(doc, "mime_type", "") or "").startswith("audio/"):
            media = doc
    if not media:
        return await m.reply("- ابعت ملف صوتي (Audio) او رسالة صوتية. او اكتب ( الغاء ).")
    name = str(getattr(media, "file_name", "") or "")
    guessed = os.path.splitext(name)[1].lower()
    if guessed in (".mp3", ".ogg", ".m4a", ".wav", ".opus", ".aac", ".flac"):
        ext = guessed
    path, error = await _download(c, m, f"audio_{kind}", ext, MAX_AUDIO_BYTES)
    if error:
        return await m.reply(error)
    _set_file(setting, _rel(path))
    clear_state(m.from_user.id)
    await m.reply(f"✅ اتحفظ {label}. هيتشغل في الكول بالحساب المساعد وقت الاذان.", reply_markup=adhan_panel())


@route("مسح صوت الاذان", admin=True)
async def clear_audio(c, m):
    if not _allowed(m):
        return
    a = _clear_file("adhan_audio_path")
    b = _clear_file("adhan_audio_fajr_path")
    await m.reply("تم مسح صوت الاذان. هيرجع يتحمل اذان الحرم المكي تلقائي." if (a or b) else "مفيش صوت محفوظ اصلا.",
                  reply_markup=adhan_panel())


@route("مسح كل ملصقات الاذان", admin=True)
async def clear_stickers(c, m):
    if not _allowed(m):
        return
    n = sum(1 for key, _ in PRAYERS if _clear_file(f"adhan_sticker_{key}"))
    await m.reply(f"تم مسح {n} ملصق." if n else "مفيش ملصقات محفوظة اصلا.", reply_markup=adhan_panel())


# ---------------------------------------------------------------- عرض
def _times_text():
    try:
        from bot import adhan_times
        return adhan_times.table_text()
    except Exception as e:
        return f"تعذر حساب المواقيت: {type(e).__name__}"


@route("مواقيت الاذان اليوم", admin=True)
async def show_times(c, m):
    if not _allowed(m):
        return
    text = await asyncio.to_thread(_times_text)
    await m.reply(text, reply_markup=adhan_panel())


@route("عرض اعدادات الاذان", admin=True)
async def show_settings(c, m):
    if not _allowed(m):
        return
    lines = ["🕌 اعدادات الاذان", "", "الملصقات:"]
    for key, ar in PRAYERS:
        lines.append(f"• {ar}: {'✅ محدد' if _has(f'adhan_sticker_{key}') else '❌ غير محدد'}")
    lines += ["", "الصوت:",
              f"• صوت الاذان: {'✅ مخصص' if _has('adhan_audio_path') else 'تلقائي ( اذان الحرم المكي من يوتيوب )'}",
              f"• صوت اذان الفجر: {'✅ مخصص' if _has('adhan_audio_fajr_path') else 'نفس صوت الاذان'}",
              "", "في الجروبات: تفعيل الاذان / تعطيل الاذان / تفعيل الاذان في الكول / تجربة الاذان"]
    await m.reply("\n".join(lines), reply_markup=adhan_panel())
    for key, ar in PRAYERS:       # معاينة الملصقات المحفوظة
        path = _abs(db.get(f"adhan_sticker_{key}", ""))
        if path and os.path.isfile(path):
            try:
                await c.send_sticker(m.chat.id, path)
            except Exception:
                pass
