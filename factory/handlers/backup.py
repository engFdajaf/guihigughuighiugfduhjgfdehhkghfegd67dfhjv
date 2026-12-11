# -*- coding: utf-8 -*-
"""Full factory data backup/restore. Restricted to the source programmer."""
import asyncio
import gzip
import hashlib
import json
import os
import re
import shutil
import sqlite3
import stat
import tempfile
import time
import zipfile
from datetime import datetime, timezone

from pyrogram import filters
from ..app import app, route, state_handler, set_state, clear_state, cancel_kb, ikb, is_programmer
from .. import config, db, runner

BACKUP_FORMAT = "joker_factory_full_backup"
BACKUP_VERSION = 1
PG_TABLES = {
    "redis_kv": ["key", "value", "expires_at"],
    "redis_sets": ["key", "member"],
    "redis_hashes": ["key", "field", "value"],
    "redis_zsets": ["key", "member", "score"],
}
PART_SIZE = 15 * 1024 * 1024
MAX_ARCHIVE_SIZE = 4 * 1024 * 1024 * 1024
MAX_UNPACKED_SIZE = 8 * 1024 * 1024 * 1024
UPLOADS = {}
RESTORES = {}


def _sha256_stream(stream):
    h = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        h.update(block)
    return h.hexdigest()


def _pg_connect():
    from .broadcast import _connect
    return _connect()


def _pg_dump_into_zip(workdir):
    """Export the four Redis-compatible child-bot tables as compressed JSONL."""
    conn = _pg_connect()
    exported = []
    try:
        try:
            conn.set_session(isolation_level="REPEATABLE READ", readonly=True, autocommit=False)
        except Exception:
            pass
        for table, columns in PG_TABLES.items():
            path = os.path.join(workdir, f"{table}.jsonl.gz")
            cur = conn.cursor(name=f"backup_{table}_{int(time.time())}")
            cur.itersize = 5000
            cur.execute(f"SELECT {', '.join(columns)} FROM {table}")
            with gzip.open(path, "wt", encoding="utf-8", newline="\n") as out:
                while True:
                    rows = cur.fetchmany(5000)
                    if not rows:
                        break
                    for row in rows:
                        out.write(json.dumps(list(row), ensure_ascii=False, separators=(",", ":"), default=str) + "\n")
            cur.close()
            exported.append((table, path))
    finally:
        try:
            conn.rollback()
        except Exception:
            pass
        conn.close()
    return exported


def _create_backup_archive():
    workdir = tempfile.mkdtemp(prefix="joker_factory_backup_")
    archive_path = os.path.join(workdir, "joker_factory_backup.zip")
    snapshot_db = os.path.join(workdir, "factory.db")
    dest = sqlite3.connect(snapshot_db)
    try:
        with db._lock:
            db._conn.backup(dest)
    finally:
        dest.close()

    # The factory database and local data are copied while the live SQLite DB remains usable.
    pg_files = _pg_dump_into_zip(workdir)
    data_root = os.path.realpath(config.DATA_DIR)
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED,
                         compresslevel=6, allowZip64=True) as zf:
        for root, dirs, files in os.walk(data_root):
            dirs[:] = [d for d in dirs if d != "backups"]
            for filename in files:
                full = os.path.join(root, filename)
                if os.path.islink(full):
                    continue
                rel = os.path.relpath(full, data_root)
                if rel in {"factory.db", "factory.db-wal", "factory.db-shm"} or rel.startswith("backups" + os.sep):
                    continue
                zf.write(full, os.path.join("data", rel))
        zf.write(snapshot_db, "data/factory.db")
        for table, path in pg_files:
            zf.write(path, f"postgres/{table}.jsonl.gz")
        info_db = sqlite3.connect(f"file:{snapshot_db}?mode=ro", uri=True)
        try:
            bot_count = info_db.execute("SELECT COUNT(*) FROM bots WHERE status!='deleted'").fetchone()[0]
            user_count = info_db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        finally:
            info_db.close()
        file_hashes = {}
        for name in zf.namelist():
            if name.endswith("/"):
                continue
            with zf.open(name) as f:
                file_hashes[name] = _sha256_stream(f)
        manifest = {
            "format": BACKUP_FORMAT,
            "version": BACKUP_VERSION,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "source_data_dir": data_root,
            "bots": bot_count,
            "users": user_count,
            "postgres_tables": list(PG_TABLES),
            "environment_variables_required": ["FACTORY_TOKEN", "API_ID", "API_HASH", "DATABASE_URL"],
            "files": file_hashes,
        }
        zf.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
    return workdir, archive_path


def _safe_extract_and_validate(archive_path, root):
    if os.path.getsize(archive_path) > MAX_ARCHIVE_SIZE:
        raise ValueError("حجم الأرشيف أكبر من الحد الآمن للاستعادة.")
    os.makedirs(root, exist_ok=True)
    with zipfile.ZipFile(archive_path, "r") as zf:
        bad = zf.testzip()
        if bad:
            raise ValueError("الأرشيف تالف: " + bad[:100])
        infos = zf.infolist()
        if len(infos) > 100000:
            raise ValueError("الأرشيف يحتوي عددًا غير طبيعي من الملفات.")
        total = sum(i.file_size for i in infos)
        if total > MAX_UNPACKED_SIZE:
            raise ValueError("الحجم بعد فك الضغط أكبر من الحد الآمن.")
        names = set()
        for info in infos:
            name = info.filename
            if name in names:
                raise ValueError("الأرشيف يحتوي أسماء ملفات مكررة.")
            names.add(name)
            if "\\" in name or name.startswith("/") or ".." in name.split("/"):
                raise ValueError("الأرشيف يحتوي مسارًا غير آمن.")
            mode = (info.external_attr >> 16) & 0xFFFF
            if stat.S_ISLNK(mode):
                raise ValueError("الأرشيف يحتوي روابط ملفات غير مسموحة.")
        if "manifest.json" not in names:
            raise ValueError("ملف النسخة لا يحتوي manifest صالحًا.")
        manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
        if manifest.get("format") != BACKUP_FORMAT or manifest.get("version") != BACKUP_VERSION:
            raise ValueError("صيغة النسخة غير مدعومة.")
        expected = manifest.get("files")
        if not isinstance(expected, dict) or set(expected) != (names - {"manifest.json"}):
            raise ValueError("قائمة ملفات النسخة لا تطابق محتواها.")
        for name, digest in expected.items():
            with zf.open(name) as f:
                if _sha256_stream(f) != digest:
                    raise ValueError("فشل التحقق من سلامة الملف: " + name[:100])
            if not name.startswith(("data/", "postgres/")):
                raise ValueError("الأرشيف يحتوي ملفًا خارج نطاق النسخة.")
            dest = os.path.realpath(os.path.join(root, *name.split("/")))
            if os.path.commonpath((os.path.realpath(root), dest)) != os.path.realpath(root):
                raise ValueError("مسار استخراج غير آمن.")
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with zf.open(name) as src, open(dest, "wb") as out:
                shutil.copyfileobj(src, out, 1024 * 1024)
    required = {"data/factory.db"} | {f"postgres/{t}.jsonl.gz" for t in PG_TABLES}
    if not required.issubset(names):
        raise ValueError("النسخة ناقصة: قاعدة المصنع أو بيانات البوتات غير موجودة.")
    db_path = os.path.join(root, "data", "factory.db")
    check = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        integrity = check.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            raise ValueError("قاعدة المصنع داخل النسخة تالفة.")
        tables = {r[0] for r in check.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not {"bots", "users", "subs", "settings", "admins"}.issubset(tables):
            raise ValueError("قاعدة المصنع داخل النسخة ليست كاملة.")
        manifest["bots"] = check.execute("SELECT COUNT(*) FROM bots WHERE status!='deleted'").fetchone()[0]
        manifest["users"] = check.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        manifest["assets"] = sum(1 for _, _, fs in os.walk(os.path.join(root, "data", "factory_assets")) for _ in fs)
    finally:
        check.close()
    return manifest


def _restore_sqlite(extracted_root):
    """نفس الاسترجاع لكن على ملف SQLite المحلي (التخزين الافتراضي) بدل PostgreSQL."""
    conn = _pg_connect()
    try:
        with conn:
            with conn.cursor() as cur:
                for table in PG_TABLES:
                    cur.execute(f"DELETE FROM {table}")
                for table, columns in PG_TABLES.items():
                    path = os.path.join(extracted_root, "postgres", f"{table}.jsonl.gz")
                    insert = (f"INSERT OR REPLACE INTO {table} ({', '.join(columns)}) "
                              f"VALUES ({', '.join('?' * len(columns))})")
                    batch = []
                    with gzip.open(path, "rt", encoding="utf-8") as f:
                        for line in f:
                            row = json.loads(line)
                            if not isinstance(row, list) or len(row) != len(columns):
                                raise ValueError(f"صف غير صالح في بيانات {table}.")
                            batch.append(tuple(row))
                            if len(batch) >= 1000:
                                cur.executemany(insert, batch)
                                batch.clear()
                    if batch:
                        cur.executemany(insert, batch)
    finally:
        conn.close()


def _restore_postgres(extracted_root):
    from .. import pgconn
    if pgconn.is_sqlite_url():
        return _restore_sqlite(extracted_root)
    import psycopg2.extras
    conn = _pg_connect()
    try:
        with conn:
            with conn.cursor() as cur:
                for table in PG_TABLES:
                    cur.execute(f"DELETE FROM {table}")
                for table, columns in PG_TABLES.items():
                    path = os.path.join(extracted_root, "postgres", f"{table}.jsonl.gz")
                    insert = f"INSERT INTO {table} ({', '.join(columns)}) VALUES %s"
                    batch = []
                    with gzip.open(path, "rt", encoding="utf-8") as f:
                        for line in f:
                            row = json.loads(line)
                            if not isinstance(row, list) or len(row) != len(columns):
                                raise ValueError(f"صف غير صالح في بيانات {table}.")
                            batch.append(tuple(row))
                            if len(batch) >= 1000:
                                psycopg2.extras.execute_values(cur, insert, batch, page_size=1000)
                                batch.clear()
                    if batch:
                        psycopg2.extras.execute_values(cur, insert, batch, page_size=1000)
    finally:
        conn.close()


def _remap_asset_paths(db_path, manifest):
    old_root = manifest.get("source_data_dir")
    if not old_root:
        return
    new_root = os.path.realpath(config.DATA_DIR)
    con = sqlite3.connect(db_path)
    try:
        for key in ("factory_photo_path", "source_video_path"):
            row = con.execute("SELECT v FROM settings WHERE k=?", (key,)).fetchone()
            if not row or not row[0]:
                continue
            value = row[0]
            if os.path.isabs(value):
                try:
                    rel = os.path.relpath(os.path.realpath(value), os.path.realpath(old_root))
                    if rel != os.pardir and not rel.startswith(os.pardir + os.sep):
                        con.execute("UPDATE settings SET v=? WHERE k=?", (os.path.join(new_root, rel), key))
                except Exception:
                    pass
        row = con.execute("SELECT v FROM settings WHERE k='factory_avatar_paths'").fetchone()
        if row and row[0]:
            try:
                values = json.loads(row[0])
                remapped = []
                for value in values:
                    try:
                        rel = os.path.relpath(os.path.realpath(value), os.path.realpath(old_root))
                        if os.path.isabs(value) and rel != os.pardir and not rel.startswith(os.pardir + os.sep):
                            value = os.path.join(new_root, rel)
                    except Exception:
                        pass
                    remapped.append(value)
                con.execute("UPDATE settings SET v=? WHERE k='factory_avatar_paths'",
                            (json.dumps(remapped, ensure_ascii=False),))
            except Exception:
                pass
        con.commit()
    finally:
        con.close()


def _apply_extracted(extracted_root, manifest):
    """Apply already validated data; preserve the currently open factory bot session and safety backups."""
    _restore_postgres(extracted_root)
    restored_db = os.path.join(extracted_root, "data", "factory.db")
    _remap_asset_paths(restored_db, manifest)
    src = sqlite3.connect(f"file:{restored_db}?mode=ro", uri=True)
    try:
        with db._lock:
            src.backup(db._conn)
            db._conn.commit()
    finally:
        src.close()

    data_root = os.path.realpath(config.DATA_DIR)
    os.makedirs(data_root, exist_ok=True)
    for name in os.listdir(data_root):
        if name == "backups" or name.startswith("factory_session.session") or name in {"factory.db-wal", "factory.db-shm"}:
            continue
        path = os.path.join(data_root, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            try:
                os.remove(path)
            except FileNotFoundError:
                pass
    source_data = os.path.join(extracted_root, "data")
    for root, dirs, files in os.walk(source_data):
        rel_dir = os.path.relpath(root, source_data)
        dirs[:] = [d for d in dirs if d != "backups"]
        for filename in files:
            rel = filename if rel_dir == "." else os.path.join(rel_dir, filename)
            if (rel in {"factory.db", "factory.db-wal", "factory.db-shm"}
                    or rel.startswith("backups" + os.sep) or rel.startswith("factory_session.session")):
                continue
            source = os.path.join(root, filename)
            target = os.path.join(data_root, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(source, target)
    os.makedirs(config.INSTANCES_DIR, exist_ok=True)
    os.makedirs(config.FACTORY_ASSETS_DIR, exist_ok=True)
    db.init()


def _active_bot_ids():
    return [int(b["bot_id"]) for b in db.q("SELECT bot_id FROM bots WHERE status='active'")]


def _restore_transaction(extracted_root, manifest):
    """Stop child bots, save a rollback archive, restore, and relaunch archived active bots."""
    all_bots = db.q("SELECT bot_id FROM bots WHERE status!='deleted'")
    for row in all_bots:
        runner.stop(int(row["bot_id"]))
    safety_path = None
    safety_dir = None
    try:
        safety_dir, safety_tmp = _create_backup_archive()
        backup_dir = os.path.join(config.DATA_DIR, "backups")
        os.makedirs(backup_dir, exist_ok=True)
        safety_path = os.path.join(backup_dir, "before_restore_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".zip")
        shutil.move(safety_tmp, safety_path)
        shutil.rmtree(safety_dir, ignore_errors=True)
        _apply_extracted(extracted_root, manifest)
    except Exception:
        # If applying fails, restore the pre-restore snapshot while child bots remain stopped.
        if safety_path and os.path.isfile(safety_path):
            rollback_dir = tempfile.mkdtemp(prefix="joker_factory_rollback_")
            try:
                rollback_manifest = _safe_extract_and_validate(safety_path, os.path.join(rollback_dir, "payload"))
                _apply_extracted(os.path.join(rollback_dir, "payload"), rollback_manifest)
            except Exception as rollback_exc:
                print(f"backup rollback failed: {type(rollback_exc).__name__}: {rollback_exc}", flush=True)
            finally:
                shutil.rmtree(rollback_dir, ignore_errors=True)
        for bid in _active_bot_ids():
            try:
                runner.start(bid)
            except Exception:
                pass
        raise
    started = 0
    for bid in _active_bot_ids():
        try:
            ok, _ = runner.start(bid)
            started += 1 if ok else 0
        except Exception as exc:
            print(f"restored bot start failed {bid}: {exc}", flush=True)
    return started, safety_path


def _split_archive(path, base):
    size = os.path.getsize(path)
    if size <= PART_SIZE:
        target = base + ".zip"
        if os.path.realpath(path) == os.path.realpath(target):
            return [path]
        shutil.copy2(path, target)
        return [target]
    total = (size + PART_SIZE - 1) // PART_SIZE
    result = []
    with open(path, "rb") as source:
        for index in range(1, total + 1):
            target = f"{base}.zip.part{index:03d}of{total:03d}"
            with open(target, "wb") as out:
                remaining = PART_SIZE
                while remaining:
                    block = source.read(min(1024 * 1024, remaining))
                    if not block:
                        break
                    out.write(block)
                    remaining -= len(block)
            result.append(target)
    return result


def _count_db(path):
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        return {
            "bots": con.execute("SELECT COUNT(*) FROM bots WHERE status!='deleted'").fetchone()[0],
            "users": con.execute("SELECT COUNT(*) FROM users").fetchone()[0],
            "subs": con.execute("SELECT COUNT(*) FROM subs WHERE expires_at > ?", (time.time(),)).fetchone()[0],
        }
    finally:
        con.close()


def _cleanup_upload(uid):
    old = UPLOADS.pop(uid, None)
    if old:
        shutil.rmtree(old.get("dir", ""), ignore_errors=True)


@route("نسخة احتياطية", admin=True)
async def make_backup(c, m):
    if not (m.from_user and is_programmer(m.from_user.id)):
        return await m.reply("النسخ الاحتياطي الكامل لمبرمج السورس فقط لأنه يحتوي بيانات دخول البوتات.")
    wait = await m.reply("جاري تجهيز نسخة كاملة (قاعدة المصنع، ملفات البوتات، الصور والفيديو والإحصائيات)...")
    workdir = None
    try:
        workdir, archive_path = await asyncio.to_thread(_create_backup_archive)
        if os.path.getsize(archive_path) > MAX_ARCHIVE_SIZE:
            raise ValueError("حجم النسخة تجاوز 4 جيجابايت؛ لم يتم إرسالها.")
        parts = _split_archive(archive_path, os.path.join(workdir, "joker_factory_backup"))
        await wait.edit_text(f"اكتملت النسخة. سيتم إرسال {len(parts)} ملف/أجزاء. احتفظ بها كلها؛ تحتوي توكنات البوتات وبياناتها.")
        for i, path in enumerate(parts):
            await m.reply_document(path, caption=("نسخة مصنع كاملة — احتفظ بهذا الملف" if len(parts) == 1 else f"جزء {i+1}/{len(parts)} — احتفظ بكل الأجزاء"))
    except Exception as exc:
        print(f"backup create/send failed: {type(exc).__name__}: {exc}", flush=True)
        await wait.edit_text(f"تعذر إنشاء/إرسال النسخة: {type(exc).__name__}. لم يتم تغيير البيانات.")
    finally:
        if workdir:
            await asyncio.to_thread(shutil.rmtree, workdir, ignore_errors=True)


@route("استعادة نسخة احتياطية", admin=True)
async def ask_restore(c, m):
    if not (m.from_user and is_programmer(m.from_user.id)):
        return await m.reply("استعادة النسخة الكاملة لمبرمج السورس فقط.")
    uid = m.from_user.id
    _cleanup_upload(uid)
    upload_dir = tempfile.mkdtemp(prefix=f"joker_restore_upload_{uid}_")
    UPLOADS[uid] = {"dir": upload_dir, "parts": {}, "base": None, "total": None,
                    "expires": time.time() + 1800}
    set_state(uid, "backup_upload")
    await m.reply("ارفع ملف النسخة ZIP هنا. لو النسخة وصلتك كأجزاء، ارفع كل الأجزاء بالترتيب أو بأي ترتيب؛ هبدأ الفحص بعد اكتمالها.\n\nالاستعادة لن تبدأ إلا بعد فحص النسخة وضغط تأكيد. اكتب (الغاء) للإلغاء.", reply_markup=cancel_kb())


@state_handler("backup_upload")
async def receive_backup(c, m, data):
    uid = m.from_user.id if m.from_user else None
    if not uid or not is_programmer(uid):
        if uid:
            clear_state(uid)
            _cleanup_upload(uid)
        return
    upload = UPLOADS.get(uid)
    if not upload or upload["expires"] < time.time():
        clear_state(uid)
        _cleanup_upload(uid)
        return await m.reply("انتهت مهلة رفع النسخة. ابدأ من زر (استعادة نسخة احتياطية) من جديد.")
    if not m.document:
        return await m.reply("ارفع ملف ZIP أو أجزاء النسخة فقط. اكتب (الغاء) للإلغاء.")
    doc = m.document
    if doc.file_size and doc.file_size > PART_SIZE + 1024 * 1024:
        return await m.reply("الجزء أكبر من الحد المسموح. استخدم ملفات الأجزاء التي أرسلها المصنع.")
    name = os.path.basename(doc.file_name or "").strip()
    part_match = re.fullmatch(r"(.+\.zip)\.part(\d{3})of(\d{3})", name, re.IGNORECASE)
    if part_match:
        base, index, total = part_match.group(1), int(part_match.group(2)), int(part_match.group(3))
        if total < 2 or total > 280 or index < 1 or index > total:
            return await m.reply("اسم الجزء غير صالح.")
        if upload["base"] not in (None, base) or upload["total"] not in (None, total):
            return await m.reply("الأجزاء المرفوعة ليست من نفس النسخة. اكتب (الغاء) وابدأ من جديد.")
        upload["base"], upload["total"] = base, total
        target = os.path.join(upload["dir"], f"part{index:03d}")
    elif name.lower().endswith(".zip"):
        if upload["parts"]:
            return await m.reply("بدأت برفع أجزاء؛ لا تخلط بينها وبين ملف ZIP منفرد. ابدأ جلسة استعادة جديدة.")
        target = os.path.join(upload["dir"], "backup.zip")
    else:
        return await m.reply("اسم الملف غير معروف. المطلوب ملف .zip أو جزء بالصيغة .zip.part001of003")
    try:
        downloaded = await c.download_media(m, file_name=target)
        if not downloaded or not os.path.isfile(downloaded):
            raise ValueError("تعذر تنزيل الملف")
        upload["parts"][index if part_match else 1] = downloaded
    except Exception as exc:
        return await m.reply(f"تعذر استقبال الملف: {type(exc).__name__}.")
    if part_match and len(upload["parts"]) < upload["total"]:
        return await m.reply(f"تم استلام الجزء {index}/{total}. ارفع باقي الأجزاء ({len(upload['parts'])}/{total}).")
    archive_path = os.path.join(upload["dir"], "assembled.zip")
    try:
        if part_match:
            size = sum(os.path.getsize(p) for p in upload["parts"].values())
            if size > MAX_ARCHIVE_SIZE:
                raise ValueError("حجم النسخة أكبر من الحد الآمن")
            with open(archive_path, "wb") as out:
                for i in range(1, upload["total"] + 1):
                    with open(upload["parts"][i], "rb") as part:
                        shutil.copyfileobj(part, out)
        else:
            shutil.copy2(downloaded, archive_path)
        extract_dir = os.path.join(upload["dir"], "payload")
        manifest = await asyncio.to_thread(_safe_extract_and_validate, archive_path, extract_dir)
        counts = _count_db(os.path.join(extract_dir, "data", "factory.db"))
    except Exception as exc:
        print(f"backup validation failed: {type(exc).__name__}: {exc}", flush=True)
        _cleanup_upload(uid)
        clear_state(uid)
        return await m.reply(f"رفضت النسخة ولم أغيّر البيانات: {str(exc)[:220]}")

    clear_state(uid)
    key = os.urandom(5).hex()
    RESTORES[key] = {"uid": uid, "dir": upload["dir"], "extract": extract_dir,
                     "manifest": manifest, "expires": time.time() + 900}
    UPLOADS.pop(uid, None)
    text = (f"فحص النسخة نجح — لم يتم تطبيقها بعد.\n"
            f"- تاريخ النسخة: {manifest.get('created_at', 'غير معروف')}\n"
            f"- البوتات: {counts['bots']}\n- مستخدمو المصنع: {counts['users']}\n"
            f"- اشتراكات فعالة: {counts['subs']}\n- ملفات الوسائط: {manifest.get('assets', 0)}\n\n"
            "الاستعادة ستستبدل قاعدة المصنع وبيانات البوتات الحالية. ستتوقف البوتات مؤقتًا، وتُحفظ نسخة أمان تلقائية للحالة الحالية. هل تؤكد؟")
    await m.reply(text, reply_markup=ikb([[("تأكيد الاستعادة", f"factorybackup:restore:{key}")],
                                          [("إلغاء", f"factorybackup:cancel:{key}")]]))


@app.on_callback_query(filters.regex(r"^factorybackup:(restore|cancel):([a-f0-9]+)$"))
async def confirm_restore(c, q):
    if not (q.from_user and is_programmer(q.from_user.id)):
        return await q.answer("لمبرمج السورس فقط", show_alert=True)
    action, key = q.matches[0].group(1), q.matches[0].group(2)
    session = RESTORES.get(key)
    if not session or session["uid"] != q.from_user.id or session["expires"] < time.time():
        RESTORES.pop(key, None)
        return await q.answer("انتهت صلاحية المعاينة؛ ارفع النسخة من جديد", show_alert=True)
    if action == "cancel":
        RESTORES.pop(key, None)
        await asyncio.to_thread(shutil.rmtree, session["dir"], ignore_errors=True)
        await q.answer("تم الإلغاء، لم تتغير البيانات")
        return await q.message.edit_reply_markup(None)
    await q.answer("جاري حفظ نسخة الأمان وتطبيق الاستعادة...")
    try:
        started, safety_path = await asyncio.to_thread(_restore_transaction, session["extract"], session["manifest"])
        message = (f"تم استرجاع النسخة بنجاح. أعيد تشغيل {started} بوت من الحالة المحفوظة.\n"
                   "احتُفظ بنسخة أمان تلقائية قبل الاستعادة داخل مجلد backups.")
        await q.message.edit_reply_markup(None)
        await q.message.reply_text(message)
    except Exception as exc:
        print(f"restore failed: {type(exc).__name__}: {exc}", flush=True)
        await q.message.reply_text("فشلت الاستعادة. حاول النظام الرجوع لنسخة الأمان؛ راجع سجل المصنع للتأكد من حالة البوتات.")
    finally:
        RESTORES.pop(key, None)
        await asyncio.to_thread(shutil.rmtree, session["dir"], ignore_errors=True)
