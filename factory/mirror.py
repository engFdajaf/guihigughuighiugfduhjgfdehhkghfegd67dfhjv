# -*- coding: utf-8 -*-
"""نسخة سحابية تلقائية من سجل المصنع (مستخدمين، بوتات، اشتراكات، اعدادات، ادمنز) في Postgres.

كمان بيحفظ نسخة من «البنك المشترك + لايكات الايدي» (جداول jk_shared_bank_* اللي في نفس ملف SQLite): كانت بتتمسح مع data/
وبترجع من الصفر. دلوقتي بتتحفظ في Postgres (name='bank' + نسخة 'bank_prev' عمرها ساعة على الاقل) وبترجع قبل ما البوتات تشتغل.

المشكلة: سجل المصنع في ملف SQLite داخل فولدر data/. لو الفولدر اتمسح أو اتبدل مع تحديث الملفات،
المصنع بيبدأ فاضي (احصائيات صفر، ومفيش بوتات يشغّلها).
الحل: كل دقيقتين لو فيه تغيير بنحفظ نسخة في Postgres، ولو المصنع اشتغل وقاعدته فاضية بنسترجع النسخة
قبل ما البوتات تتشغّل. الاسترجاع بيحصل بس لو القاعدة المحلية فاضية تماما، وعمره ما بيكتب فوق بيانات موجودة.
"""
import atexit
import base64
import gzip
import hashlib
import json
import threading
import time

from . import db, pgconn

_REAL_PG_CONNECT = pgconn.connect


def _cloud_enabled():
    """لا تحاول SQLite المحلية الاتصال بـ PostgreSQL، مع السماح بالحقن في الاختبارات."""
    return not (str(db.config.DATABASE_URL).startswith("sqlite://") and pgconn.connect is _REAL_PG_CONNECT)

TABLES = ("users", "bots", "subs", "plans", "codes", "settings", "admins")
# اعدادات بتشاور على ملفات محلية (الملفات نفسها مش في النسخة) فمنسترجعهاش
SKIP_SETTINGS = set()
# اعدادات مسارات ملفات: بتتخزن نسبية لفولدر data (@DATA/...) وملفاتها بترجع من assets_sync، فبتشتغل حتى لو السيرفر اتبدل
PATH_SETTINGS = {"factory_avatar_paths", "factory_photo_path", "source_video_path"}
SAVE_EVERY = 3          # كل 3 ثواني بنشوف لو فيه تغيير (الفحص رخيص، والحفظ في Postgres بيحصل بس لو فيه تغيير فعلا)
_last_hash = None
_lock = threading.Lock()
LAST_RESTORE = None          # (users, bots, subs) بعد آخر استرجاع ناجح


def _ensure(cur):
    cur.execute("CREATE TABLE IF NOT EXISTS jk_factory_mirror("
                "name TEXT PRIMARY KEY, payload TEXT NOT NULL, updated BIGINT NOT NULL)")


def _count(name):
    return db.one(f"SELECT COUNT(*) n FROM {name}")["n"]


def local_is_empty():
    return all(_count(t) == 0 for t in ("users", "bots", "subs", "admins"))


def _rel_path(v):
    import os
    base = os.path.realpath(config_data_dir())
    p = str(v or "")
    try:
        rp = os.path.realpath(p)
    except Exception:
        return p
    if p and (rp == base or rp.startswith(base + os.sep)):
        return "@DATA/" + os.path.relpath(rp, base).replace(os.sep, "/")
    return p


def _abs_path(v):
    import os
    p = str(v or "")
    if p.startswith("@DATA/"):
        return os.path.join(config_data_dir(), *p[len("@DATA/"):].split("/"))
    return p


def config_data_dir():
    from . import config
    return config.DATA_DIR


def _map_setting(key, value, fn):
    if key not in PATH_SETTINGS or value in (None, ""):
        return value
    if key == "factory_avatar_paths":
        try:
            lst = json.loads(value)
            if isinstance(lst, list):
                return json.dumps([fn(x) for x in lst], ensure_ascii=False)
        except Exception:
            return value
        return value
    return fn(value)


def _clean_rows(table, cols, rows):
    """بوتات محذوفة = مش بتتحفظ؛ بوت/مستخدم محظور = ايدي + علامة الحظر بس (من غير توكن/اسم/جلسة)."""
    idx = {c: i for i, c in enumerate(cols)}
    out = []
    for row in rows:
        row = list(row)
        if table == "bots" and "status" in idx:
            if row[idx["status"]] == "deleted":
                continue
            if row[idx["status"]] == "banned" or ("banned" in idx and row[idx["banned"]] == 1):
                for c in ("token", "name", "note", "assist_session"):
                    if c in idx:
                        row[idx[c]] = ""
        elif table == "users" and "banned" in idx and row[idx["banned"]] == 1:
            for c in ("name", "username"):
                if c in idx:
                    row[idx[c]] = ""
        out.append(row)
    return out


def _map_rows(table, cols, rows, fn):
    if table != "settings" or "k" not in cols:
        return rows
    ki, vi = cols.index("k"), cols.index("v")
    out = []
    for row in rows:
        row = list(row)
        row[vi] = _map_setting(row[ki], row[vi], fn)
        out.append(row)
    return out


def _dump():
    """Reads through a private SQLite connection (WAL = readers don't block the writer) so a big dump never
    holds the factory's shared DB lock, which the bot's event loop also needs on every message."""
    import sqlite3
    data = {}
    conn = sqlite3.connect(config_db_path(), timeout=10)
    try:
        for t in TABLES:
            cur = conn.execute(f"SELECT * FROM {t}")
            cols = [d[0] for d in cur.description]
            rows = [list(r) for r in cur.fetchall()]
            if rows:
                rows = _map_rows(t, cols, _clean_rows(t, cols, rows), _rel_path)
            data[t] = {"cols": cols if rows else [], "rows": rows}
    finally:
        conn.close()
    return data


def config_db_path():
    return db._conn_path


def _pack(data):
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return base64.b64encode(gzip.compress(raw, 6)).decode("ascii")


def _unpack(payload):
    return json.loads(gzip.decompress(base64.b64decode(payload)).decode("utf-8"))


def save(force=False):
    """يحفظ نسخة لو فيه تغيير. بيرجع True لو اتكتبت نسخة جديدة."""
    global _last_hash
    if not _cloud_enabled():
        return False
    with _lock:
        data = _dump()
        payload = _pack(data)
        digest = hashlib.sha256(payload.encode("ascii")).hexdigest()
        if not force and digest == _last_hash:
            return False
        empty = local_is_empty()
        conn = pgconn.connect()
        try:
            with conn.cursor() as cur:
                _ensure(cur)
                if empty:
                    # قاعدة محلية فاضية: منكتبش فوق نسخة فيها بيانات
                    cur.execute("SELECT 1 FROM jk_factory_mirror WHERE name='main'")
                    if cur.fetchone():
                        conn.rollback()
                        return False
                # مفيش نسخة 'prev' بعد كده: كانت بتحتفظ ببوتات اتحذفت/اتحظرت. وبنمسح اللي كان موجود.
                cur.execute("DELETE FROM jk_factory_mirror WHERE name='prev'")
                cur.execute("INSERT INTO jk_factory_mirror(name,payload,updated) VALUES('main',%s,%s) "
                            "ON CONFLICT(name) DO UPDATE SET payload=EXCLUDED.payload, updated=EXCLUDED.updated",
                            (payload, int(time.time())))
            conn.commit()
        finally:
            conn.close()
        _last_hash = digest
        return True


def _apply(data):
    """يرجّع الصفوف في SQLite (INSERT OR REPLACE على الاعمدة الموجودة فعلا)."""
    for t in TABLES:
        part = data.get(t) or {}
        cols = part.get("cols") or []
        if not cols:
            continue
        have = {r["name"] for r in db.q(f"PRAGMA table_info({t})")}
        use = [c for c in cols if c in have]
        if not use:
            continue
        idx = [cols.index(c) for c in use]
        sql = f"INSERT OR REPLACE INTO {t}({','.join(use)}) VALUES({','.join('?' * len(use))})"
        for row in _map_rows(t, cols, _clean_rows(t, cols, part.get("rows") or []), _abs_path):
            if t == "settings" and row[cols.index("k")] in SKIP_SETTINGS:
                continue
            db.x(sql, tuple(row[i] for i in idx))


BANK_MIN_GAP = 10          # اقل فاصل بين حفظتين للبنك (ثواني)
BANK_GUARD_RATIO = 0.5     # لو النسخة الجديدة اصغر من نص القديمة (ومش صغيرة اصلا) = شكل مسح/تلف، منكتبش فوق السحابية
BANK_PREV_EVERY = 3600
_BANK_SCHEMA = (
    "CREATE TABLE IF NOT EXISTS jk_shared_bank_kv (key TEXT PRIMARY KEY, value TEXT NOT NULL, expires_at REAL)",
    "CREATE TABLE IF NOT EXISTS jk_shared_bank_sets (key TEXT NOT NULL, member TEXT NOT NULL, PRIMARY KEY (key, member))",
    "CREATE TABLE IF NOT EXISTS jk_shared_bank_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)",
)
_bank_hash = None
_bank_last = 0.0
_bank_lock = threading.Lock()


def _bank_connect():
    import sqlite3
    con = sqlite3.connect(config_db_path(), timeout=30)
    con.execute("PRAGMA busy_timeout=30000")
    return con


def _bank_dump():
    con = _bank_connect()
    try:
        now = time.time()
        have = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        data = {"kv": [], "sets": [], "meta": []}
        if "jk_shared_bank_kv" in have:
            data["kv"] = [list(r) for r in con.execute(
                "SELECT key,value,expires_at FROM jk_shared_bank_kv WHERE expires_at IS NULL OR expires_at>?", (now,))]
        if "jk_shared_bank_sets" in have:
            data["sets"] = [list(r) for r in con.execute("SELECT key,member FROM jk_shared_bank_sets")]
        if "jk_shared_bank_meta" in have:
            data["meta"] = [list(r) for r in con.execute("SELECT key,value FROM jk_shared_bank_meta")]
        return data
    finally:
        con.close()


def _bank_n(data):
    return len(data.get("kv") or []) + len(data.get("sets") or [])


def _bank_merge(data):
    """INSERT OR IGNORE: اللي موجود محليا بيفضل زي ما هو، والناقص بس بيتضاف."""
    con = _bank_connect()
    try:
        for stmt in _BANK_SCHEMA:
            con.execute(stmt)
        con.execute("BEGIN IMMEDIATE")
        con.executemany("INSERT OR IGNORE INTO jk_shared_bank_kv(key,value,expires_at) VALUES(?,?,?)", data.get("kv") or [])
        con.executemany("INSERT OR IGNORE INTO jk_shared_bank_sets(key,member) VALUES(?,?)", data.get("sets") or [])
        con.executemany("INSERT OR IGNORE INTO jk_shared_bank_meta(key,value) VALUES(?,?)", data.get("meta") or [])
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


def save_bank(force=False):
    """يحفظ نسخة البنك/اللايكات في Postgres لو اتغيرت. True لو اتكتبت نسخة جديدة."""
    global _bank_hash, _bank_last
    with _bank_lock:
        data = _bank_dump()
        n = _bank_n(data)
        payload = _pack(data)
        digest = hashlib.sha256(payload.encode("ascii")).hexdigest()
        _bank_last = time.time()
        if not force and digest == _bank_hash:
            return False
        conn = pgconn.connect()
        heal = None
        try:
            with conn.cursor() as cur:
                _ensure(cur)
                cur.execute("SELECT payload FROM jk_factory_mirror WHERE name='bank'")
                old = cur.fetchone()
                if old:
                    old_data = _unpack(old[0])
                    old_n = _bank_n(old_data)
                    if (n == 0 and old_n > 0) or (old_n >= 20 and n < old_n * BANK_GUARD_RATIO):
                        heal = old_data
                    else:
                        cur.execute("SELECT updated FROM jk_factory_mirror WHERE name='bank_prev'")
                        prev = cur.fetchone()
                        if not prev or time.time() - prev[0] > BANK_PREV_EVERY:
                            cur.execute("INSERT INTO jk_factory_mirror(name,payload,updated) VALUES('bank_prev',%s,%s) "
                                        "ON CONFLICT(name) DO UPDATE SET payload=EXCLUDED.payload, updated=EXCLUDED.updated",
                                        (old[0], int(time.time())))
                if heal is None:
                    cur.execute("INSERT INTO jk_factory_mirror(name,payload,updated) VALUES('bank',%s,%s) "
                                "ON CONFLICT(name) DO UPDATE SET payload=EXCLUDED.payload, updated=EXCLUDED.updated",
                                (payload, int(time.time())))
            conn.commit()
        finally:
            conn.close()
        if heal is not None:
            print(f"mirror bank: النسخة المحلية ({n}) اصغر بكتير من السحابية ({_bank_n(heal)}) — "
                  f"مش هكتب فوقها، بكمّل الناقص محليا", flush=True)
            _bank_merge(heal)
            _bank_hash = None
            return False
        _bank_hash = digest
        return True


def restore_bank():
    """لو جداول البنك المحلية فاضية او ناقصة بالنسبة للنسخة السحابية، يكمّلها قبل ما البوتات تشتغل. بيرجع عدد الصفوف الناقصة او None."""
    if not _cloud_enabled():
        return None
    try:
        conn = pgconn.connect()
        try:
            with conn.cursor() as cur:
                _ensure(cur)
                cur.execute("SELECT payload FROM jk_factory_mirror WHERE name='bank'")
                row = cur.fetchone()
            conn.commit()
        finally:
            conn.close()
        if not row:
            return None
        data = _unpack(row[0])
        remote_n = _bank_n(data)
        local_n = _bank_n(_bank_dump())
        if remote_n == 0 or local_n >= remote_n * 0.9:
            return None
        _bank_merge(data)
        print(f"استرجعت البنك واللايكات من النسخة السحابية: كان محلي {local_n} وبقى {_bank_n(_bank_dump())} (السحابية {remote_n})", flush=True)
        return remote_n - local_n
    except Exception as exc:
        print(f"mirror bank restore: {type(exc).__name__}: {exc}", flush=True)
        return None


def restore_if_fresh():
    """لو سجل المصنع المحلي فاضي والنسخة السحابية موجودة، يسترجعها. بيرجع (users, bots, subs) أو None."""
    global LAST_RESTORE, _last_hash
    if not _cloud_enabled():
        return None
    restore_bank()
    try:
        if not local_is_empty():
            return None
        conn = pgconn.connect()
        try:
            with conn.cursor() as cur:
                _ensure(cur)
                cur.execute("SELECT payload FROM jk_factory_mirror WHERE name='main'")
                row = cur.fetchone()
            conn.commit()
        finally:
            conn.close()
        if not row:
            return None
        data = _unpack(row[0])
        _apply(data)
        LAST_RESTORE = (_count("users"), _count("bots"), _count("subs"))
        _last_hash = None
        print(f"استرجعت سجل المصنع من النسخة السحابية: {LAST_RESTORE[0]} مستخدم، "
              f"{LAST_RESTORE[1]} بوت، {LAST_RESTORE[2]} اشتراك", flush=True)
        threading.Thread(target=_announce, args=(LAST_RESTORE,), daemon=True).start()
        return LAST_RESTORE
    except Exception as exc:
        print(f"mirror restore: {type(exc).__name__}: {exc}", flush=True)
        return None


def _announce(counts):
    """يبلّغ مبرمج السورس بالاسترجاع أول ما المصنع يتصل (runner.notify بيتضبط بعد تشغيل بوت المصنع)."""
    try:
        from . import config, runner
        default = runner.notify
        for _ in range(120):
            time.sleep(5)
            if runner.notify is not default:
                runner.notify(config.PROGRAMMER_ID,
                              f"تم استرجاع سجل المصنع تلقائيا من النسخة السحابية: {counts[0]} مستخدم، "
                              f"{counts[1]} بوت، {counts[2]} اشتراك. البوتات هتشتغل تلقائي.")
                return
    except Exception as exc:
        print(f"mirror announce: {type(exc).__name__}: {exc}", flush=True)


def _loop():
    """كل SAVE_EVERY ثانية: PRAGMA data_version (رخيص جدا) بيقول هل قاعدة المصنع اتغيرت، ولو اتغيرت بس بنعمل dump وحفظ."""
    import sqlite3
    time.sleep(30)
    watch = None
    seen = None
    first = True
    bank_dirty = True
    while True:
        try:
            if watch is None:
                watch = sqlite3.connect(config_db_path(), timeout=10)
                seen = None
            ver = watch.execute("PRAGMA data_version").fetchone()[0]
            if first or ver != seen:
                seen = ver
                first = False
                save()
                bank_dirty = True
            if bank_dirty and time.time() - _bank_last >= BANK_MIN_GAP:
                bank_dirty = False
                save_bank()
        except Exception as exc:
            print(f"mirror save: {type(exc).__name__}: {exc}", flush=True)
            try:
                if watch is not None:
                    watch.close()
            except Exception:
                pass
            watch = None
        time.sleep(SAVE_EVERY)


def start_background():
    if not _cloud_enabled():
        return
    threading.Thread(target=_loop, daemon=True).start()

    def _final():
        try:
            save()
        except Exception:
            pass
        try:
            save_bank()
        except Exception:
            pass
    atexit.register(_final)
