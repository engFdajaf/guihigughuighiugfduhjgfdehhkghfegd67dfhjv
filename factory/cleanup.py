# -*- coding: utf-8 -*-
"""مسح كل بيانات بوت اتحذف من المصنع، عشان لو اتنصّب تاني بنفس التوكن يبدأ من الصفر.

بيمسح:
  - كل مفاتيح البوت في Postgres (redis_kv / redis_sets / redis_hashes / redis_zsets):
    المفاتيح المعزولة bot:<id>:* + اي مفتاح قديم فيه ايدي البوت (نفس شرط الترحيل في BotScopedRedisClient
    عشان البوت ما يسحبش بيانات قديمة تاني).
  - ملفات الجلسة {id}r3d.session* في مجلد المشروع ومجلد النسخة.
  - جلسة الحساب المساعد المخزنة في سجل المصنع.
البنك المشترك (فلوس المستخدمين) مش بيتمسح لانه مشترك بين كل البوتات ومربوط بالمستخدم مش بالبوت.
"""
import glob
import os

from . import config

TABLES = ("redis_kv", "redis_sets", "redis_hashes", "redis_zsets")


def key_regex(bot_id):
    """ايدي البوت كرقم كامل (مش جزء من رقم اطول)"""
    return r"(^|[^0-9])" + str(int(bot_id)) + r"([^0-9]|$)"


def wipe_postgres(bot_id):
    """بيرجّع عدد الصفوف المحذوفة. بيرمي خطأ لو القاعدة مش متاحة."""
    from . import pgconn
    pattern = key_regex(bot_id)
    total = 0
    conn = pgconn.connect()
    try:
        with conn.cursor() as cur:
            for table in TABLES:
                cur.execute(f"DELETE FROM {table} WHERE key ~ %s", (pattern,))
                total += max(cur.rowcount or 0, 0)
        conn.commit()
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    finally:
        try:
            conn.close()
        except Exception:
            pass
    return total


def wipe_sessions(bot_id, instance_dir=None):
    removed = 0
    for folder in {config.ROOT, instance_dir or ""}:
        if not folder:
            continue
        for path in glob.glob(os.path.join(glob.escape(folder), f"{int(bot_id)}r3d.session*")):
            try:
                os.remove(path)
                removed += 1
            except OSError:
                pass
    return removed


def wipe_bot(bot_id, instance_dir=None):
    """مسح شامل؛ فشل Postgres ما بيوقفش الحذف لكنه بيتسجل في اللوج."""
    out = {"sessions": wipe_sessions(bot_id, instance_dir), "rows": 0, "error": ""}
    try:
        out["rows"] = wipe_postgres(bot_id)
    except Exception as exc:
        out["error"] = f"{type(exc).__name__}: {exc}"
        print(f"[delete] تعذر مسح بيانات البوت {bot_id} من القاعدة: {out['error']}", flush=True)
    return out
