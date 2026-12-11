# -*- coding: utf-8 -*-
"""Legacy in-bot factory panel (restricted by hooks). Generated from the supplied bot source; loaded in manifest order."""

import re as _fp_re

import json as _fp_json

import os as _fp_os

import time as _fp_tm

import io as _fp_io

FP_FACTORY_ID = JK_PROG_ID

FP_FACTORY_LOCK = True

_FP_BUL = "•"

def _fp_b(t):
    return f"{_FP_BUL} {t} {_FP_BUL}"

FP_OWNER_ROWS = [
    ["السورس"],
    ["تعيين اسم البوت", "اضف صورة البوت"],
    ["المكالمات النشطه", "تشغيل مخصص"],
    ["تعيين جروب السورس", "تعيين قناة السورس"],
    ["تغير اسم التشغيل"],
    ["قنوات الاشتراك"],
    ["تفعيل الاشتراك الإجباري", "تعطيل الاشتراك الإجباري"],
    ["اضافة قناة اشتراك", "حذف قناة اشتراك"],
    ["الاحصائيات"],
    ["جلب نسخه البنك", "رفع نسخه البنك"],
    ["المجموعات", "المستخدمين"],
    ["قسم الاذاعه"],
    ["قسم التحكم في المساعد"],
    ["تغير مكان سجل التخزين"],
    ["تفعيل سجل التخزين"],
    ["تعطيل سجل التخزين"],
    ["تعطيل التواصل", "تفعيل التواصل"],
    ["تعطيل التشغيل", "تفعيل التشغيل"],
    ["تعطيل اليوتيوب", "تفعيل اليوتيوب"],
    ["حظر عضو", "الغاء حظر عضو"],
    ["قسم الترويج"],
]

FP_FACTORY_ROWS = [
    ["اضافة صور", "مسح صور"],
    ["عدد الرمزيات"],
    ["وضع فيديو السورس", "مسح فيديو السورس"],
    ["مسح قناة السورس"],
    ["وضع صورة البوت", "مسح صورة البوت"],
]

FP_PROG_ROWS = [
    ["اضافة مطور ثانوي", "حذف مطور ثانوي"],
    ["اضافة مطور", "حذف مطور"],
    ["عرض المطورين"],
]

FP_DEV2_ROWS = [
    ["السورس"],
    ["المكالمات النشطه", "تشغيل مخصص"],
    ["قسم التحكم في المساعد"],
]

FP_LABELS = set()

for _row in FP_OWNER_ROWS + FP_FACTORY_ROWS + FP_PROG_ROWS + FP_DEV2_ROWS:
    FP_LABELS.update(_row)

FP_ALIAS = {_dv_norm(k): v for k, v in {
    "تفعيل الاشتراك الإجباري": "تفعيل الاشتراك",
    "تعطيل الاشتراك الإجباري": "تعطيل الاشتراك",
    "قسم التحكم في المساعد": "قسم التحكم المساعد",
    "تفعيل سجل التخزين": "تفعيل سجل التشغيل",
    "تعطيل سجل التخزين": "تعطيل سجل التشغيل",
}.items()}

FP_IS_PAID = str(RUNTIME_CONFIG.get("plan") or "").lower() == "paid"

# أوامر الاشتراك الإجباري: مدفوع فقط. في البوت المجاني بتظهر الازرار بس الرد برسالة التفعيل.
FP_PAID_ONLY = {_dv_norm(x) for x in [
    "تفعيل الاشتراك", "تعطيل الاشتراك", "تفعيل الاشتراك الإجباري", "تعطيل الاشتراك الإجباري",
    "اضافة قناة اشتراك", "حذف قناة اشتراك", "قنوات الاشتراك",
    "تعيين قناة السورس", "وضع قناة السورس", "تغيير قناة السورس",
    "تعيين جروب السورس", "وضع جروب السورس", "تغيير جروب السورس",
]}

FP_PAID_MSG = "- هذا الامر في وضع المدفوع راسل مطور السورس لتفعيل المدفوع\n- @" + SOURCE_RIGHTS.SOURCE_DEV_URL.rstrip("/").rsplit("/", 1)[-1]

FP_LOCKED = {_dv_norm(x) for x in [
    "مسح قناة السورس", "وضع فيديو السورس", "مسح فيديو السورس",
    "تعيين قناة البوت", "وضع قناة البوت", "تعيين مجموعة البوت", "وضع مجموعة البوت",
    "اضافة صور", "مسح صور",
]}

def fp_is_factory(uid):
    return uid in (FP_FACTORY_ID, JK_PROG_ID)

FP_BTN_STYLE = "primary"

class _FpBlue(ReplyKeyboardMarkup):
    """كيبورد اللوحة: بيتبعت بـ Bot API عشان الازرار تتلون (بايروجرام مايدعمش اللون)"""
    pass

def _fp_markup(rows):
    return _FpBlue([[_fp_b(x) for x in row] for row in rows], resize_keyboard=True)

def jk_dev_base_markup():
    return _fp_markup(FP_OWNER_ROWS)

def fs_panel_markup(uid, base=None):
    if devp_pls(uid, uid):
        rows = [list(x) for x in FP_OWNER_ROWS]
        if fp_is_factory(uid):
            rows += FP_FACTORY_ROWS
            if uid == JK_PROG_ID:
                rows += FP_PROG_ROWS
    else:
        rows = [list(x) for x in FP_DEV2_ROWS]
    return _fp_markup(rows)

try:
    from pyrogram.types import Message as _FpMsg
    _fp_prev_reply = _FpMsg.reply_text

    def _fp_reply_text(self, text, quote=None, *a, **kw):
        mk = kw.get("reply_markup")
        if isinstance(mk, _FpBlue):
            try:
                body = str(text).replace("**", "")
                rows = []
                for row in mk.keyboard:
                    line = []
                    for b in row:
                        d = {"text": b if isinstance(b, str) else b.text}
                        if FP_BTN_STYLE:
                            d["style"] = FP_BTN_STYLE
                        line.append(d)
                    rows.append(line)
                n = len(body.encode("utf-16-le")) // 2
                payload = {
                    "chat_id": self.chat.id,
                    "text": body,
                    "entities": _fp_json.dumps([{"type": "bold", "offset": 0, "length": n}]),
                    "reply_markup": _fp_json.dumps({"keyboard": rows, "resize_keyboard": True}),
                }
                if quote:
                    payload["reply_to_message_id"] = self.id
                res = jk_api("sendMessage", data=payload)
                if res.get("ok"):
                    return None
                print(f"fp blue keyboard: {res.get('description')}")
            except Exception as e:
                print(f"fp blue keyboard: {e}")
            kw["reply_markup"] = ReplyKeyboardMarkup(mk.keyboard, resize_keyboard=True)
        return _fp_prev_reply(self, text, quote, *a, **kw)

    _FpMsg.reply_text = _fp_reply_text
    _FpMsg.reply = _fp_reply_text
except Exception as _e:
    print(f"fp reply patch failed: {_e}")

@app.on_message(filters.private & filters.text, group=-9999999999999)
def fp_unbullet(c, m):
    try:
        t = (m.text or "").strip()
        if t in JK_PROMO_ALL:
            return
        mt = _fp_re.fullmatch(r"[•·●▪]\s*(.+?)\s*[•·●▪]", t)
        if not mt:
            return
        inner = mt.group(1).strip()
        if inner not in FP_LABELS:
            return
        m.text = FP_ALIAS.get(_dv_norm(inner), inner)
    except Exception as e:
        print(f"fp_unbullet: {e}")

@app.on_message(filters.text, group=-9999999999998)
def fp_playword(c, m):
    try:
        w = _dv_val(f"{hmshelp}:PlayWord")
        if not w:
            return
        t = (m.text or "")
        if t.startswith(w + " ") and len(t.strip()) > len(w) + 1:
            m.text = "شغل " + t[len(w) + 1:].strip()
    except Exception as e:
        print(f"fp_playword: {e}")

@app.on_message(filters.text, group=-9999999999000)
def fp_lock_guard(c, m):
    block = False
    try:
        if FP_FACTORY_LOCK and m.from_user and jk_is_dev(m.from_user.id):
            nt = _dv_norm(m.text or "")
            if not FP_IS_PAID and nt in FP_PAID_ONLY:
                block = True
                m.reply(FP_PAID_MSG, quote=True)
            elif not fp_is_factory(m.from_user.id) and nt in FP_LOCKED:
                block = True
                m.reply("- هذا الأمر يتحكم فيه الصانع فقط .", quote=True)
    except Exception as e:
        print(f"fp_lock_guard: {e}")
    if block:
        m.stop_propagation()

def _fp_sender_is_dev(m):
    try:
        return bool(m.from_user) and jk_is_dev(m.from_user.id)
    except Exception:
        return False

def _fp_blocked(m, kind, query=None):
    """kind: play / yt  -> بيرجع True لو الميزة معطلة والمستخدم مش مطور"""
    try:
        if _fp_sender_is_dev(m):
            return False
        if kind == "play" and _dv_val(f"{hmshelp}:PlayOff"):
            m.reply("<b>التشغيل معطل حاليا من قبل المطور ❌</b>", quote=True, parse_mode=_enums.ParseMode.HTML)
            return True
        if _dv_val(f"{hmshelp}:YtOff"):
            if kind == "yt" or (kind == "play" and query):
                m.reply("<b>اليوتيوب معطل حاليا من قبل المطور ❌</b>", quote=True, parse_mode=_enums.ParseMode.HTML)
                return True
    except Exception as e:
        print(f"_fp_blocked: {e}")
    return False

_fp_orig_play = jk_cmd_play

_fp_orig_search = jk_cmd_search

_fp_orig_download = jk_cmd_download

_fp_orig_yt = jk_cmd_yt

def jk_cmd_play(c, m, query, video, tgt=None):
    if _fp_blocked(m, "play", query):
        return
    return _fp_orig_play(c, m, query, video, tgt=tgt)

def jk_cmd_search(m, q):
    if _fp_blocked(m, "yt"):
        return
    return _fp_orig_search(m, q)

def jk_cmd_download(c, m, q, video):
    if _fp_blocked(m, "yt"):
        return
    return _fp_orig_download(c, m, q, video)

def jk_cmd_yt(c, m, q):
    if _fp_blocked(m, "yt"):
        return
    return _fp_orig_yt(c, m, q)

def _dv_log_play(cid, item):
    try:
        try:
            title = app.get_chat(cid).title or str(cid)
        except Exception:
            title = str(cid)
        by = _html.unescape(str(item.get("by", "")))
        text = (f"🎧 سجل التخزين\n\n▸ المجموعة: {title}\n▸ الايدي: {cid}\n"
                f"▸ المقطع: {str(item.get('title', ''))[:100]}\n▸ المدة: {item.get('dur', '')}\n"
                f"▸ بواسطة: {by}\n▸ الوقت: {_dt.now().strftime('%Y-%m-%d %H:%M:%S')}")
        place = _dv_val(f"{hmshelp}:StorageLogChat")
        if place:
            try:
                app.send_message(int(place), text)
                return
            except Exception as e:
                print(f"storage log place: {e}")
        if not jk_dev_notify(app, text):
            to = _dv_val(f"{hmshelp}:PlayLogTo")
            if to:
                app.send_message(int(to), text)
    except Exception as e:
        print(f"_dv_log_play: {e}")

def fp_dump_db():
    out = {"v": 1, "bot": str(hmshelp), "kv": {}, "sets": {}, "hashes": {}, "zsets": {}}
    now = int(_fp_tm.time())
    mine = str(hmshelp)
    prefix = getattr(r, "namespace_prefix", "")
    belongs = lambda key: (bool(prefix) and str(key).startswith(prefix)) or mine in str(key)
    with r._lock:
        for k, (v, exp) in list(r._kv_cache.items()):
            if belongs(k) and exp is None:
                out["kv"][k] = v
        for k, s in list(r._sets_cache.items()):
            if belongs(k) and s:
                out["sets"][k] = sorted(str(x) for x in s)
        for k, h in list(r._hashes_cache.items()):
            if belongs(k) and h:
                out["hashes"][k] = {str(a): str(b) for a, b in h.items()}
        for k, z in list(r._zsets_cache.items()):
            if belongs(k) and z:
                out["zsets"][k] = {str(a): float(b) for a, b in z.items()}
    return out

def fp_restore_db(data):
    n = 0
    mine = str(hmshelp)
    prefix = getattr(r, "namespace_prefix", "")
    belongs = lambda key: (bool(prefix) and str(key).startswith(prefix)) or mine in str(key)
    for k, v in (data.get("kv") or {}).items():
        if belongs(k):
            r.set(k, v)
            n += 1
    for k, vals in (data.get("sets") or {}).items():
        if belongs(k) and vals:
            r.sadd(k, *vals)
            n += 1
    for k, mp in (data.get("hashes") or {}).items():
        if belongs(k) and mp:
            r.hset(k, mapping=mp)
            n += 1
    for k, mp in (data.get("zsets") or {}).items():
        if belongs(k) and mp:
            r.zadd(k, mp)
            n += 1
    return n

def _fp_skey(uid):
    return f"{uid}:fpstate:{hmshelp}"

def fp_load_source():
    global SOURCE_CHANNEL_URL, SOURCE_GROUP_URL
    SOURCE_CHANNEL_URL = str(RUNTIME_CONFIG.get("source_channel_url") or SOURCE_RIGHTS.SOURCE_CHANNEL_URL)
    SOURCE_GROUP_URL = str(RUNTIME_CONFIG.get("source_group_url") or SOURCE_RIGHTS.SOURCE_GROUP_URL)

fp_load_source()

FP_CMDS = {_dv_norm(k): v for k, v in {
    "تعيين قناة السورس": "src_chan", "وضع قناة السورس": "src_chan", "تغيير قناة السورس": "src_chan",
    "تعيين جروب السورس": "src_grp", "وضع جروب السورس": "src_grp", "تغيير جروب السورس": "src_grp",
    "تغير اسم التشغيل": "play_word", "تغيير اسم التشغيل": "play_word",
    "تفعيل التشغيل": "play1", "تعطيل التشغيل": "play0",
    "تفعيل اليوتيوب": "yt1", "تعطيل اليوتيوب": "yt0",
    "حظر عضو": "ban", "الغاء حظر عضو": "unban",
    "جلب نسخه البنك": "bk_get", "رفع نسخه البنك": "bk_put",
    "تغير مكان سجل التخزين": "logplace",
}.items()}

_FP_ASK = {
    "src_chan": "- ارسل يوزر او رابط قناة السورس الجديدة\n- او ارسل (الغاء)",
    "src_grp": "- ارسل يوزر او رابط جروب السورس الجديد\n- او ارسل (الغاء)",
    "play_word": "- ارسل اسم التشغيل الجديد (كلمة واحدة) بدل كلمة ( شغل )\n- مثال: لو ارسلت ( بلاي ) هتشغل بـ: بلاي + اسم الاغنية\n- ارسل ( افتراضي ) للرجوع لكلمة شغل\n- او ارسل (الغاء)",
    "ban": "- ارسل ايدي او يوزر العضو اللي عايز تحظره من البوت\n- او ارسل (الغاء)",
    "unban": "- ارسل ايدي او يوزر العضو اللي عايز تلغي حظره\n- او ارسل (الغاء)",
    "bk_put": "- ارسل ملف نسخة البنك (ملف json اللي جبته من ( جلب نسخه البنك ))\n- هيتم دمج البيانات مع الموجود\n- او ارسل (الغاء)",
    "logplace": "- ارسل يوزر او رابط او ايدي الجروب/القناة اللي عايز سجل التخزين يوصل فيها (البوت لازم يكون فيها)\n- او ارسل ( هنا ) عشان يوصلك في الخاص\n- او ارسل (الغاء)",
}

def _fp_run(c, m, uid, cmd):
    k = jk_k()
    if cmd in _FP_ASK:
        r.set(_fp_skey(uid), cmd, ex=600)
        return m.reply(_FP_ASK[cmd], quote=True)
    if cmd == "play1":
        r.delete(f"{hmshelp}:PlayOff")
        return m.reply("✅ تم تفعيل التشغيل", quote=True)
    if cmd == "play0":
        r.set(f"{hmshelp}:PlayOff", 1)
        return m.reply("✅ تم تعطيل التشغيل للأعضاء (المطورين يقدروا يشغلوا)", quote=True)
    if cmd == "yt1":
        r.delete(f"{hmshelp}:YtOff")
        return m.reply("✅ تم تفعيل اليوتيوب", quote=True)
    if cmd == "yt0":
        r.set(f"{hmshelp}:YtOff", 1)
        return m.reply("✅ تم تعطيل اليوتيوب للأعضاء (البحث والتحميل والتشغيل بالاسم)", quote=True)
    if cmd == "bk_get":
        data = fp_dump_db()
        raw = _fp_json.dumps(data, ensure_ascii=False).encode("utf-8")
        bio = _fp_io.BytesIO(raw)
        bio.name = f"bank_backup_{hmshelp}_{_dt.now().strftime('%Y%m%d_%H%M')}.json"
        total = sum(len(data[x]) for x in ("kv", "sets", "hashes", "zsets"))
        return c.send_document(m.chat.id, bio, caption=f"✅ نسخة البنك\n- عدد العناصر: {total}",
                               reply_to_message_id=m.id)

def _fp_resolve_user(c, txt):
    txt = (txt or "").strip()
    if txt.lstrip("-").isdigit():
        return int(txt)
    return c.get_chat(txt.replace("https://t.me/", "").replace("t.me/", "").lstrip("@")).id

def _fp_state_step(c, m, uid, st):
    global SOURCE_CHANNEL_URL, SOURCE_GROUP_URL
    k = jk_k()
    txt = (m.text or "").strip()
    skey = _fp_skey(uid)
    if txt == "الغاء":
        r.delete(skey)
        return m.reply(f"تم الالغاء ✅", quote=True)
    if st in ("src_chan", "src_grp"):
        if not FP_IS_PAID:
            r.delete(skey)
            return m.reply(FP_PAID_MSG, quote=True)
        try:
            active_owner = int(jk_owner_id())
        except Exception:
            active_owner = int(owner_id)
        if int(uid) != active_owner:
            r.delete(skey)
            return m.reply("إعدادات روابط التشغيل تخص صاحب البوت فقط.", quote=True)
        url = _dv_to_url(txt)
        if not url:
            return m.reply("- الرابط/اليوزر غلط، ارسله تاني او (الغاء)", quote=True)
        r.delete(skey)
        if st == "src_chan":
            r.set(f"{hmshelp}:OperationSourceChannelUrl", url)
            return m.reply(f"{k} تم تعيين قناة بطاقة التشغيل ✅\n{url}\nروابط السورس العامة تظل ثابتة للمصنع.", quote=True, disable_web_page_preview=True)
        r.set(f"{hmshelp}:OperationSourceGroupUrl", url)
        return m.reply(f"{k} تم تعيين جروب بطاقة التشغيل ✅\n{url}\nروابط السورس العامة تظل ثابتة للمصنع.", quote=True, disable_web_page_preview=True)
    if st == "play_word":
        if txt in ("افتراضي", "الافتراضي"):
            r.delete(skey)
            r.delete(f"{hmshelp}:PlayWord")
            return m.reply("✅ رجعت كلمة التشغيل ( شغل )", quote=True)
        if " " in txt or not (1 <= len(txt) <= 20) or txt.startswith("/"):
            return m.reply("- لازم كلمة واحدة (لحد 20 حرف)، ارسلها تاني او (الغاء)", quote=True)
        r.delete(skey)
        r.set(f"{hmshelp}:PlayWord", txt)
        return m.reply(f"✅ تم تغيير اسم التشغيل\n- دلوقتي اكتب: {txt} + اسم الاغنية\n- ( شغل ) لسه شغالة برضه", quote=True)
    if st in ("ban", "unban"):
        try:
            tid = _fp_resolve_user(c, txt)
        except Exception:
            return m.reply("- ما لقيت العضو، ارسل الايدي او اليوزر صح او (الغاء)", quote=True)
        r.delete(skey)
        if st == "ban":
            if dev_pls(tid, tid):
                return m.reply(f"{k} ما اقدر احظر مطور", quote=True)
            if r.get(f"{tid}:gban:{hmshelp}"):
                return m.reply("- العضو محظور من قبل", quote=True)
            r.set(f"{tid}:gban:{hmshelp}", 1)
            r.sadd(f"listGBAN:{hmshelp}", tid)
            return m.reply(f"✅ تم حظر العضو {tid} من البوت", quote=True)
        if not r.get(f"{tid}:gban:{hmshelp}"):
            return m.reply("- العضو مش محظور", quote=True)
        r.delete(f"{tid}:gban:{hmshelp}")
        r.srem(f"listGBAN:{hmshelp}", tid)
        return m.reply(f"✅ تم الغاء حظر العضو {tid}", quote=True)
    if st == "logplace":
        if txt in ("هنا", "الخاص"):
            r.delete(skey)
            r.set(f"{hmshelp}:StorageLogChat", uid)
            return m.reply("✅ سجل التخزين هيوصلك هنا في الخاص", quote=True)
        try:
            ch = _dv_resolve_chat(c, txt)
            c.send_message(ch.id, "✅ تم تعيين هذا المكان لسجل التخزين")
        except Exception as e:
            return m.reply(f"- ما قدرت ابعت للمكان ده (البوت لازم يكون فيه): {str(e)[:100]}\n- جرب تاني او (الغاء)", quote=True)
        r.delete(skey)
        r.set(f"{hmshelp}:StorageLogChat", ch.id)
        return m.reply(f"✅ تم تغيير مكان سجل التخزين لـ {ch.title or ch.id}", quote=True)
    if st == "bk_put":
        doc = m.document
        if not doc:
            return m.reply("- ارسل ملف النسخة نفسه (json) او (الغاء)", quote=True)
        p = None
        try:
            p = c.download_media(m, file_name=_fp_os.path.join(JK_TMP, f"bk_{m.id}.json"))
            with open(p, "r", encoding="utf-8") as f:
                data = _fp_json.load(f)
            if not isinstance(data, dict) or "kv" not in data:
                raise ValueError("ملف غير صالح")
            if str(data.get("bot")) != str(hmshelp):
                m.reply("⚠️ النسخة دي من بوت تاني، هتتطبق بس البيانات الخاصة بالبوت ده", quote=True)
            n = fp_restore_db(data)
            r.delete(skey)
            return m.reply(f"✅ تم رفع نسخة البنك\n- عدد العناصر: {n}", quote=True)
        except Exception as e:
            return m.reply(f"❌ فشل رفع النسخة: {type(e).__name__}: {str(e)[:100]}", quote=True)
        finally:
            try:
                if p:
                    _fp_os.remove(p)
            except Exception:
                pass

@app.on_message(filters.private & ~filters.service, group=-9999999998000)
def fp_private(c, m):
    handled = False
    try:
        if not m.from_user:
            return
        uid = m.from_user.id
        if not devp_pls(uid, uid):
            return
        st = _dv_val(_fp_skey(uid))
        t = (m.text or "").strip()
        n = _dv_norm(t) if t else ""
        is_button = bool(t) and (t in FP_LABELS or n in FP_CMDS or n in FP_ALIAS.values()
                                 or n in _DV_CMDS or t.startswith("/"))
        if st and not is_button:
            _fp_state_step(c, m, uid, st)
            handled = True
        elif t and n in FP_CMDS:
            r.delete(_fp_skey(uid))
            _fp_run(c, m, uid, FP_CMDS[n])
            handled = True
        elif st and is_button:
            r.delete(_fp_skey(uid))
    except Exception as e:
        print(f"fp_private: {type(e).__name__}: {e}")
        traceback.print_exc()
    if handled:
        m.stop_propagation()
