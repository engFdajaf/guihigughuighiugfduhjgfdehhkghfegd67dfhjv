# -*- coding: utf-8 -*-
"""فحص إن البوت الفرعي اشتغل فعلا (مش بس إن العملية اتفتحت).

runner.start بيرجّع True أول ما العملية تتفتح، حتى لو البوت وقع بعدها بثواني
(قاعدة بيانات مش متاحة، توكن ملغي، مكتبة ناقصة...). الدالة هنا بتستنى لحد ما
البوت يطبع سطر "بوت المصنع شغال" في السجل، أو لحد ما العملية تموت وتطلّع سبب الوقوع.
"""
import os, re, time
from . import runner

READY_MARK = "بوت المصنع شغال"


def log_path(bot_id):
    return os.path.join(runner.inst_dir(bot_id), "bot.log")


def log_offset(bot_id):
    try:
        return os.path.getsize(log_path(bot_id))
    except OSError:
        return 0


def _new_log(bot_id, offset):
    try:
        with open(log_path(bot_id), "rb") as f:
            f.seek(offset)
            return f.read().decode("utf-8", "ignore")
    except OSError:
        return ""


def last_error(bot_id, offset=0, lines=12):
    """آخر أسطر من السجل (من بعد offset) - فيها الـ Traceback لو البوت وقع"""
    txt = _new_log(bot_id, offset).strip()
    if not txt:
        return ""
    return "\n".join(txt.splitlines()[-lines:])[-1500:]


def explain(err):
    """Arabic hint for the common Telegram login failures, appended under the raw log lines."""
    low = (err or "").upper()
    if "ACCESS_TOKEN_INVALID" in low or "ACCESS_TOKEN_EXPIRED" in low or "TOKEN_INVALID" in low:
        return "\n\nالسبب: التوكن مش صالح او اتلغى من BotFather. ابعت التوكن الجديد هنا في المصنع في اي وقت وهحدّثه وأشغّل البوت."
    if any(m in low for m in ("SESSION_REVOKED", "AUTH_KEY_UNREGISTERED", "AUTH_KEY_INVALID", "AUTH_KEY_DUPLICATED")):
        return ("\n\nالسبب: جلسة البوت المحفوظة اتلغت. البوت بيمسحها ويسجل دخول من جديد تلقائي؛ "
                "لو الخطأ اتكرر يبقى التوكن نفسه اتجدد من BotFather: ابعته هنا في المصنع في اي وقت وهحدّثه.")
    return ""


_TOKEN_FIX = "ابعت التوكن الجديد من @BotFather للمصنع في اي وقت (في الخاص) وهيتحدّث ويشتغل تلقائي."

# (علامات في السجل, السبب, الحل) بالترتيب: اول واحدة تنطبق هي اللي بتظهر
_REASONS = (
    (("ACCESS_TOKEN_EXPIRED", "ACCESSTOKENEXPIRED"),
     "التوكن انتهى (اتجدد او اتلغى من BotFather).", _TOKEN_FIX),
    (("ACCESS_TOKEN_INVALID", "ACCESSTOKENINVALID", "TOKEN_INVALID", "401: UNAUTHORIZED"),
     "التوكن غير صحيح او اتلغى.", _TOKEN_FIX),
    (("USER_DEACTIVATED", "BOT_DEACTIVATED"),
     "حساب البوت اتقفل او اتحذف من تيليجرام.", "لازم يتعمل بوت جديد من @BotFather."),
    (("SESSION_REVOKED", "SESSION_EXPIRED", "AUTH_KEY_UNREGISTERED", "AUTH_KEY_INVALID", "AUTH_KEY_DUPLICATED"),
     "جلسة البوت المحفوظة اتلغت.", "المصنع بيمسحها ويسجل دخول من جديد تلقائي؛ لو اتكرر ابعت التوكن الجديد."),
    (("FLOODWAIT", "FLOOD_WAIT"),
     "تيليجرام طلب انتظار مؤقت (كتر طلبات).", "هيتعاد تشغيله تلقائي بعد المهلة، مفيش حاجة مطلوبة."),
    (("API_ID_INVALID", "API_ID_PUBLISHED_FLOOD"),
     "API_ID / API_HASH غير صالحين.", "راجع API_ID و API_HASH في اعدادات المصنع."),
    (("PSYCOPG2.OPERATIONALERROR", "SERVER CLOSED THE CONNECTION", "COULD NOT CONNECT TO SERVER"),
     "مشكلة اتصال بقاعدة البيانات (Postgres).", "راجع DATABASE_URL وان القاعدة شغالة."),
    (("MODULENOTFOUNDERROR", "IMPORTERROR", "NO MODULE NAMED"),
     "مكتبة ناقصة على السيرفر.", "ثبّت المكتبات: pip install -r requirements.txt"),
    (("ختم حقوق السورس",),
     "ختم حقوق السورس مكسور.", "اعمل ختم جديد بـ tools/seal_rights.py."),
)

_EXC_LINE = re.compile(r"^(?:[\w.]+\.)?([A-Z]\w*(?:Error|Exception|Expired|Invalid|Wait)\w*)\s*:\s*(.+)$")


def friendly_error(text):
    """(سبب, حل) بالعربي من سجل البوت بدل ما نبعت الـ Traceback الخام. الحل ممكن يكون ''."""
    raw = text or ""
    up = raw.upper()
    for marks, reason, fix in _REASONS:
        if any(mk.upper() in up for mk in marks):
            return reason, fix
    # مفيش سبب معروف: نعرض سطر الخطأ الاخير بس (مش الـ Traceback كله)
    for line in reversed([ln.strip() for ln in raw.splitlines() if ln.strip()]):
        m = _EXC_LINE.match(line)
        if m:
            return f"خطأ غير معروف: {m.group(1)} - {m.group(2)[:160]}", "لو اتكرر كلم مطور السورس."
    return "البوت وقف من غير سبب واضح في السجل.", "لو اتكرر كلم مطور السورس."


def friendly_text(text):
    reason, fix = friendly_error(text)
    return "السبب: " + reason + (("\nالحل: " + fix) if fix else "")


def wait_ready(bot_id, offset, timeout=60):
    """(True, '') لو البوت اشتغل | (False, سبب) لو وقع أو ما ردش في المهلة"""
    end = time.time() + timeout
    while time.time() < end:
        out = _new_log(bot_id, offset)
        if READY_MARK in out:
            return True, ""
        if not runner.is_running(bot_id):
            time.sleep(0.5)
            err = last_error(bot_id, offset)
            if not err:
                return False, "البوت وقف بعد التشغيل من غير ما يكتب سبب في السجل."
            return False, "البوت وقف بعد التشغيل.\n" + friendly_text(_new_log(bot_id, offset) or err)
        time.sleep(0.1)
    err = _new_log(bot_id, offset)
    return False, "البوت لسه ما بدأش بعد %d ثانية (غالبا مشكلة اتصال بقاعدة البيانات)." % timeout + (("\n" + friendly_text(err)) if err.strip() else "")


SOFT_SECONDS = 3
HARD_SECONDS = 60
LATE_MSG = "البوت بيشتغل دلوقتي (عدّت {n} ثواني)، هيوصلك تنبيه بالنتيجة أول ما يخلص."


def wait_ready_soft(bot_id, offset, soft=SOFT_SECONDS, hard=HARD_SECONDS):
    """بيستنى {soft} ثواني بالكتير (بيرجع اسرع لو البوت جهز قبلها):
       (True, '')   البوت شغال
       (False, سبب) العملية وقعت
       (None, رسالة) لسه بيبدأ: بنكمل مراقبته في الخلفية لحد {hard} ثانية ونبلّغ صاحبه والادارة بالنتيجة.
    """
    end = time.time() + soft
    while time.time() < end:
        if READY_MARK in _new_log(bot_id, offset):
            return True, ""
        if not runner.is_running(bot_id):
            return wait_ready(bot_id, offset, 2)       # وقع: بيطلّع السبب من السجل
        time.sleep(0.2)
    if READY_MARK in _new_log(bot_id, offset):
        return True, ""
    import threading
    from . import db

    def _follow():
        try:
            ok, why = wait_ready(bot_id, offset, hard)
            b = db.bot(bot_id)
            fn = getattr(runner, "notify", None)
            if not b or not callable(fn):
                return
            name = "@" + (b.get("username") or str(bot_id))
            text = f"بوتك {name} اشتغل ✅" if ok else f"بوتك {name} ما اشتغلش:\n{why}"[:3900]
            fn(b["owner_id"], text)
            if not ok:
                for a in db.admin_ids():
                    if a != b["owner_id"]:
                        fn(a, f"بوت {name} ({bot_id}) ما اشتغلش:\n{why}"[:3900])
        except Exception as exc:
            print(f"wait_ready_soft follow: {type(exc).__name__}: {exc}", flush=True)

    threading.Thread(target=_follow, daemon=True, name=f"startfollow-{bot_id}").start()
    return None, LATE_MSG.format(n=soft)
