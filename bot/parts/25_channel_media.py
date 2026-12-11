# -*- coding: utf-8 -*-
"""Child bots consume the factory's shared media catalog; only the factory bot reads channels."""
import os as _jkcm_os
import sqlite3 as _jkcm_sqlite
import threading as _jkcm_threading
import time as _jkcm_time

JKCM_DB_PATH = str(RUNTIME_CONFIG.get("factory_db_path") or os.path.join(ROOT, "data", "factory.db"))
JKCM_MEDIA_DIR = str(RUNTIME_CONFIG.get("factory_media_dir") or os.path.join(ROOT, "data", "factory_assets", "source_media"))
JKCM_KINDS = {"avatars": "الرمزيات", "images": "الصور"}
JKCM_LOCKS = {kind: _jkcm_threading.RLock() for kind in JKCM_KINDS}
JKCM_SETTINGS_CACHE = {}
JKCM_SETTINGS_LOCK = _jkcm_threading.Lock()


def _jkcm_cfg_key(kind):
    return f"factorymedia:{kind}:channel"


def _jkcm_db_get(key, default=""):
    now = _jkcm_time.time()
    with JKCM_SETTINGS_LOCK:
        cached = JKCM_SETTINGS_CACHE.get(key)
        if cached and now - cached[0] < 3:
            return cached[1]
    value = default
    try:
        with _jkcm_sqlite.connect(JKCM_DB_PATH, timeout=15) as con:
            row = con.execute("SELECT v FROM settings WHERE k=?", (key,)).fetchone()
        if row:
            value = row[0]
    except Exception:
        pass
    with JKCM_SETTINGS_LOCK:
        JKCM_SETTINGS_CACHE[key] = (now, value)
    return value


def _jkcm_raw_channel(kind):
    return str(_jkcm_db_get(_jkcm_cfg_key(kind), "") or "").strip()


def _jkcm_value(key, default=None):
    value = r.get(key)
    if isinstance(value, bytes):
        return value.decode("utf-8", "ignore")
    return value if value is not None else default


def _jkcm_file_id_key(kind, unique_id):
    return f"jk_media:{kind}:fileid:{unique_id}"


def _jkcm_items(kind):
    try:
        with _jkcm_sqlite.connect(JKCM_DB_PATH, timeout=15) as con:
            con.row_factory = _jkcm_sqlite.Row
            rows = con.execute(
                "SELECT unique_id,file_path,media_type,source_message_id,created_at "
                "FROM factory_media_files WHERE kind=? ORDER BY source_message_id ASC,created_at ASC",
                (kind,)).fetchall()
        root = _jkcm_os.path.realpath(JKCM_MEDIA_DIR)
        items = []
        for row in rows:
            path = _jkcm_os.path.realpath(str(row["file_path"] or ""))
            try:
                if _jkcm_os.path.commonpath((root, path)) != root:
                    continue
            except ValueError:
                continue
            items.append({"unique_id": str(row["unique_id"]), "file_path": path,
                          "type": str(row["media_type"]),
                          "message_id": int(row["source_message_id"] or 0),
                          "created_at": float(row["created_at"] or 0)})
        return items
    except Exception as exc:
        print(f"jk factory media catalog: {type(exc).__name__}: {exc}", flush=True)
        return []


def _jkcm_count(kind):
    return len(_jkcm_items(kind))


def _jkcm_sent_file_id(sent, media_type):
    if media_type == "document":
        media = getattr(sent, "document", None)
        return getattr(media, "file_id", None) if media else None
    sizes = getattr(sent, "photo", None)
    if not sizes:
        return None
    try:
        media = sizes[-1]
    except Exception:
        media = sizes
    return getattr(media, "file_id", None)


def _jkcm_send(c, message, kind):
    with JKCM_LOCKS[kind]:
        items = _jkcm_items(kind)
        if not items:
            channel = _jkcm_raw_channel(kind)
            if not channel:
                message.reply(f"لم يعيّن المصنع الأم قناة {JKCM_KINDS[kind]} بعد.", quote=True)
            else:
                message.reply(f"مخزن {JKCM_KINDS[kind]} المركزي فارغ أو ما زال يستورد الصور. تحقق من أن بوت المصنع الأم مسؤول في القناة.", quote=True)
            return False
        try:
            cursor = int(_jkcm_value(f"jk_media:{kind}:cursor", 0) or 0)
        except (TypeError, ValueError):
            cursor = 0
        if cursor < 0 or cursor >= len(items):
            cursor = 0
        item = items[cursor]
        cache_key = _jkcm_file_id_key(kind, item["unique_id"])
        cached_id = _jkcm_value(cache_key)
        try:
            if item["type"] == "document":
                sender = message.reply_document
            else:
                sender = message.reply_photo
            send_options = {"quote": True}
            try:
                caption = jk_photo_caption()
                if caption:
                    send_options["caption"] = caption
            except Exception:
                pass
            if cached_id:
                try:
                    sent = sender(cached_id, **send_options)
                except Exception:
                    r.delete(cache_key)
                    cached_id = None
            if not cached_id:
                if not _jkcm_os.path.isfile(item["file_path"]):
                    raise FileNotFoundError("central media file is missing")
                sent = sender(item["file_path"], **send_options)
            new_file_id = _jkcm_sent_file_id(sent, item["type"])
            if new_file_id:
                r.set(cache_key, new_file_id)
            r.set(f"jk_media:{kind}:cursor", 0 if cursor + 1 >= len(items) else cursor + 1)
            return sent
        except Exception as exc:
            print(f"jk central media send ({kind}): {type(exc).__name__}: {exc}", flush=True)
            message.reply("تعذر إرسال الصورة من المخزن المركزي؛ لم يتغير الترتيب، حاول لاحقًا.", quote=True)
            return False


def jk_ent_avatar(c, m, kinds=None):
    return _jkcm_send(c, m, "avatars")


def jk_ent_photo(c, m):
    return _jkcm_send(c, m, "images")


# Replace the legacy upload-backed commands with the central factory catalog.
try:
    for _key in ("رمزيه", "رمزية", "رمزيه شباب", "رمزيه بنات", "رمزية شباب", "رمزية بنات"):
        JK_ENT[_key] = lambda c, m, _fn=jk_ent_avatar: _fn(c, m)
    for _key in ("صور", "صوره", "صورة"):
        JK_ENT[_key] = jk_ent_photo
except Exception as _exc:
    print(f"jk central media command map: {_exc}", flush=True)


def _jkcm_state_key(uid):
    return f"{uid}:jk_media_setup:{hmshelp}"


def _jkcm_count_text(kind):
    configured = _jkcm_raw_channel(kind) or "غير معيّنة"
    return f"عدد {JKCM_KINDS[kind]} في مخزن المصنع المركزي: {_jkcm_count(kind)}\nالقناة: {configured}"


def _jkcm_admin_input(c, m):
    if not m.from_user or not jk_is_dev(m.from_user.id):
        return False
    text = (m.text or "").strip()
    state_key = _jkcm_state_key(int(m.from_user.id))
    state = _jkcm_value(state_key)
    counts = {"عدد الرمزيات": "avatars", "عدد الصور": "images"}
    central_controls = {"تعيين قناة الرمزيات", "تعيين قناة الصور", "مسح قناة الرمزيات", "مسح قناة الصور",
                        "وضع فيديو السورس", "مسح فيديو السورس"}
    if text in ("اضافة صور", "مسح صور"):
        r.delete(state_key)
        m.reply("إدارة الصور والرمزيات وفيديو السورس متاحة من المصنع الأم فقط.", quote=True)
        return True
    if text in counts:
        m.reply(_jkcm_count_text(counts[text]), quote=True)
        return True
    if text in central_controls or state:
        r.delete(state_key)
        m.reply("تحكم القنوات والوسائط مركزي من المصنع الأم؛ البوت التابع يرسل من المكتبة المشتركة فقط.", quote=True)
        return True
    return False


@app.on_message(filters.private & filters.text, group=-1000000000000000000)
def jk_channel_media_admin(c, m):
    try:
        if _jkcm_admin_input(c, m):
            m.stop_propagation()
    except Exception as exc:
        print(f"jk channel media admin: {type(exc).__name__}: {exc}", flush=True)


# Remove media controls from child-bot developer panels; the factory is the sole control plane.
try:
    _jkcm_managed_labels = {"اضافة صور", "مسح صور", "عدد الرمزيات", "عدد الصور",
                            "تعيين قناة الرمزيات", "تعيين قناة الصور", "مسح قناة الرمزيات", "مسح قناة الصور",
                            "وضع فيديو السورس", "مسح فيديو السورس"}
    def _jkcm_row_is_managed(row):
        values = row if isinstance(row, (list, tuple)) else [row]
        for item in values:
            label = item[0] if isinstance(item, (list, tuple)) and item else item
            if str(label).strip() in _jkcm_managed_labels:
                return True
        return False
    FP_FACTORY_ROWS[:] = [row for row in FP_FACTORY_ROWS if not _jkcm_row_is_managed(row)]
    FP_LABELS.difference_update(_jkcm_managed_labels)
    for _label in _jkcm_managed_labels:
        FP_LOCKED.discard(_dv_norm(_label))
except Exception as _exc:
    print(f"jk central media child panel: {_exc}", flush=True)


try:
    def jk_dev_base_markup():
        return ReplyKeyboardMarkup([
            [("نسخة الجروبات"), ("نسخة المستخدمين")],
            [("قسم الاحصائيات")],
            [("معلومات السيرفر"), ("الملفات")],
            [("تفعيل البوت الخدمي"), ("تعطيل البوت الخدمي")],
            [("قائمة التسلية")],
            [("تفعيل البوت بصورة"), ("تعطيل البوت بصورة")],
            [("الردود العامه"), ("الاوامر العامه")],
            [("تغيير المطور الاساسي")],
            [("اذاعة بالخاص"), ("اذاعة بالجروبات")],
            [("المحظورين عام"), ("المجموعات المحظورة")],
            [("المكتومين عام"), ("المحظورين من الالعاب")],
            [("وضع قناة السورس"), ("مسح قناة السورس")],
            [("قناة السورس")],
            [("تعيين اسم البوت"), ("مسح اسم البوت")],
            [("اسم البوت")],
            [("المكالمات النشطه"), ("تشغيل مخصص")],
            [("تعيين قناة البوت"), ("تعيين مجموعة البوت")],
            [("قسم الاذاعه"), ("قسم التحكم المساعد")],
            [("تفعيل سجل التشغيل"), ("تعطيل سجل التشغيل")],
            [("تفعيل التواصل"), ("تعطيل التواصل")],
            [("ربط الحساب المساعد"), ("فصل الحساب المساعد")],
            [("حالة الحساب المساعد")],
            [("وضع مجموعة المطور"), ("مسح مجموعة المطور")],
            [("مجموعة المطور")],
            [(JK_PROMO_BTN_MAIN)],
            [("الغاء")],
        ], resize_keyboard=True)
except Exception as _exc:
    print(f"jk central media child keyboard: {_exc}", flush=True)


try:
    if isinstance(JK_PAGE_E, str):
        import re as _jkcm_re
        JK_PAGE_E = _jkcm_re.sub(
            r"(?m)^⌯ اضافة صور[^\n]*\n⌯ عدد الرمزيات[^\n]*$",
            "⌯ الصور والرمزيات وفيديو السورس تُدار من المصنع الأم وتُوزع تلقائيًا على البوتات",
            JK_PAGE_E, count=1)
        JK_PAGES["E"] = JK_PAGE_E
except Exception:
    pass
