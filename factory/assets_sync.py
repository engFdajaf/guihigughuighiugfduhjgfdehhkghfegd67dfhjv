# -*- coding: utf-8 -*-
"""نسخة سحابية لملفات المصنع (ملصقات التسالي، ملفات الاذان، فيديو السورس، الصور...) في Postgres.

المشكلة: الملفات في data/factory_assets على قرص السيرفر. لو الفولدر اتمسح أو اتبدل مع ايقاف/تشغيل أو تحديث
الملفات، كل اللي ضفته (ملصقات / فيديو السورس / ملفات الاذان) بيروح وتضطر تضيفه من الاول.

الحل:
  * restore(): مع كل تشغيل، أي ملف موجود في السحابة ومش موجود محليا بيترجع مكانه (قبل ما البوتات تشتغل).
  * sync(): كل دقيقتين بيرفع الملفات الجديدة/اللي اتغيرت، وأي ملف انت مسحته من لوحة المصنع بيتمسح من السحابة
    كمان (فمش بيرجع تاني). المسح من السحابة مابيحصلش ابدا قبل ما الاسترجاع ينجح، ولا لو الفولدر المحلي فاضي.
  * حدود: 60MB للملف الواحد، 400MB للكل (الزيادة بتتخطى ويتسجل ده في اللوج).
"""
import os
import threading
import time

from . import config, pgconn

_REAL_PG_CONNECT = pgconn.connect


def _cloud_enabled():
    return not (str(config.DATABASE_URL).startswith("sqlite://") and pgconn.connect is _REAL_PG_CONNECT)

MAX_FILE = 60 * 1024 * 1024
MAX_TOTAL = 400 * 1024 * 1024
SYNC_EVERY = 120
SETTLE_SECONDS = 3            # ملف لسه بيتكتب (اتعدل من اقل من 3 ثواني) بنسيبه للدورة الجاية
_lock = threading.Lock()
_state = {}                   # rel path -> (size, mtime_ns) آخر نسخة اتحفظت
_restored = False
_warned = set()


def _base():
    return os.path.realpath(config.FACTORY_ASSETS_DIR)


def _ensure(cur):
    cur.execute("CREATE TABLE IF NOT EXISTS jk_factory_assets("
                "path TEXT PRIMARY KEY, data BYTEA NOT NULL, size BIGINT NOT NULL, updated BIGINT NOT NULL)")


def _safe_target(rel):
    base = _base()
    target = os.path.realpath(os.path.join(base, rel))
    if target != base and not target.startswith(base + os.sep):
        return None
    return target


def _local_files():
    base = _base()
    out = {}
    for root, _dirs, files in os.walk(base):
        for name in files:
            if name.endswith((".tmp", ".part")):
                continue
            full = os.path.join(root, name)
            try:
                st = os.stat(full)
            except OSError:
                continue
            out[os.path.relpath(full, base).replace(os.sep, "/")] = (full, st.st_size, st.st_mtime_ns, st.st_mtime)
    return out


def restore():
    """بيرجع عدد الملفات اللي اترجعت. فشل الاتصال مش بيوقف المصنع."""
    global _restored
    if not _cloud_enabled():
        _restored = True
        return 0
    restored = 0
    try:
        conn = pgconn.connect()
    except Exception as exc:
        print(f"assets restore: {type(exc).__name__}: {exc}", flush=True)
        return 0
    try:
        with conn.cursor() as cur:
            _ensure(cur)
            conn.commit()
            cur.execute("SELECT path, size FROM jk_factory_assets")
            rows = cur.fetchall()
            local = _local_files()
            for rel, size in rows:
                if rel in local:
                    continue
                target = _safe_target(rel)
                if not target:
                    continue
                cur.execute("SELECT data FROM jk_factory_assets WHERE path=%s", (rel,))
                got = cur.fetchone()
                if not got:
                    continue
                os.makedirs(os.path.dirname(target), exist_ok=True)
                tmp = target + ".part"
                with open(tmp, "wb") as f:
                    f.write(bytes(got[0]))
                os.replace(tmp, target)
                restored += 1
        conn.commit()
        with _lock:
            for rel, (_full, size, mtime_ns, _mt) in _local_files().items():
                _state[rel] = (size, mtime_ns)
            _restored = True
        if restored:
            print(f"استرجعت {restored} ملف من النسخة السحابية (ملصقات/فيديو/اذان...)", flush=True)
    except Exception as exc:
        print(f"assets restore: {type(exc).__name__}: {exc}", flush=True)
    finally:
        try:
            conn.close()
        except Exception:
            pass
    return restored


def sync():
    """يرفع الجديد/المتغير ويمسح من السحابة اللي اتمسح محليا. بيرجع (uploaded, removed)."""
    if not _cloud_enabled():
        return 0, 0
    if not _restored:
        restore()
        if not _restored:
            return 0, 0
    local = _local_files()
    uploaded = removed = 0
    now = time.time()
    conn = pgconn.connect()
    try:
        with conn.cursor() as cur:
            _ensure(cur)
            cur.execute("SELECT path, size FROM jk_factory_assets")
            cloud = {p: s for p, s in cur.fetchall()}
            total = sum(v[1] for v in local.values())
            if total > MAX_TOTAL and "total" not in _warned:
                _warned.add("total")
                print(f"assets sync: حجم الملفات {total // 1048576}MB اكبر من حد النسخة السحابية {MAX_TOTAL // 1048576}MB", flush=True)
            for rel, (full, size, mtime_ns, mtime) in local.items():
                if size > MAX_FILE:
                    if rel not in _warned:
                        _warned.add(rel)
                        print(f"assets sync: تخطيت {rel} ({size // 1048576}MB اكبر من {MAX_FILE // 1048576}MB)", flush=True)
                    continue
                if now - mtime < SETTLE_SECONDS:
                    continue
                if _state.get(rel) == (size, mtime_ns) and rel in cloud:
                    continue
                try:
                    with open(full, "rb") as f:
                        data = f.read()
                except OSError:
                    continue
                import psycopg2
                cur.execute("INSERT INTO jk_factory_assets(path,data,size,updated) VALUES(%s,%s,%s,%s) "
                            "ON CONFLICT(path) DO UPDATE SET data=EXCLUDED.data,size=EXCLUDED.size,updated=EXCLUDED.updated",
                            (rel, psycopg2.Binary(data), len(data), int(now)))
                _state[rel] = (size, mtime_ns)
                uploaded += 1
            if local:                                   # فولدر فاضي = اكيد اتمسح كله، مش قرار مسح من المطور
                for rel in cloud:
                    if rel not in local:
                        cur.execute("DELETE FROM jk_factory_assets WHERE path=%s", (rel,))
                        _state.pop(rel, None)
                        removed += 1
        conn.commit()
    finally:
        conn.close()
    return uploaded, removed


def _loop():
    time.sleep(45)
    while True:
        try:
            with _lock_run:
                sync()
        except Exception as exc:
            print(f"assets sync: {type(exc).__name__}: {exc}", flush=True)
        time.sleep(SYNC_EVERY)


_lock_run = threading.Lock()


def start_background():
    if not _cloud_enabled():
        return
    threading.Thread(target=_loop, daemon=True, name="assets-sync").start()
