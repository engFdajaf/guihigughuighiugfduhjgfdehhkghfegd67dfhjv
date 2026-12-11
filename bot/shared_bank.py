# -*- coding: utf-8 -*-
"""Shared bank wallet/account storage for factory bot instances.

The factory runs each child bot in a separate process. This module therefore
uses the shared factory SQLite database directly rather than process-local KV
caches, so reads and writes are visible immediately across all bot instances.
"""
import fnmatch
import os
import re
import sqlite3
import time

_LEGACY_KV_RE = re.compile(
    r"^bot:(\d+):(\d+):(Floos|Zrf|bankName|bankID|bankType|bankCard|getAccBank)$"
)
_LEGACY_SET_RE = re.compile(r"^bot:(\d+):BankList$")
# لايكات الايدي (زر ♥ تحت كارت الايدي): العداد + سجل مين صوّت، مشتركين بين كل بوتات المصنع
_LIKE_COUNT_RE = re.compile(r"^jk_idlike:(\d+)$")
_LIKE_VOTE_RE = re.compile(r"^jk_idlike_v:(\d+):(\d+)$")
_LEGACY_LIKE_COUNT_RE = re.compile(r"^bot:(\d+):jk_idlike:(\d+)$")
_LEGACY_LIKE_VOTE_RE = re.compile(r"^bot:(\d+):jk_idlike_v:(\d+):(\d+)$")
_USER_BANK_FIELDS = {"Floos", "Zrf", "bankName", "bankID", "bankType", "bankCard"}


class _ClosingConnection:
    """sqlite3's context manager commits but does not close; close each short-lived handle."""
    def __init__(self, con):
        self._con = con

    def __getattr__(self, name):
        return getattr(self._con, name)

    def __enter__(self):
        return self._con

    def __exit__(self, exc_type, exc, tb):
        try:
            if exc_type:
                self._con.rollback()
            else:
                self._con.commit()
        finally:
            self._con.close()


class SharedBankStore:
    def __init__(self, path, redis_client=None, log=print):
        self.path = os.path.abspath(path)
        self.redis_client = redis_client
        self.log = log
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with self._connect() as con:
            try:
                con.execute("PRAGMA journal_mode=WAL")
            except sqlite3.DatabaseError:
                pass
            con.executescript("""
                CREATE TABLE IF NOT EXISTS jk_shared_bank_kv (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    expires_at REAL
                );
                CREATE TABLE IF NOT EXISTS jk_shared_bank_sets (
                    key TEXT NOT NULL,
                    member TEXT NOT NULL,
                    PRIMARY KEY (key, member)
                );
                CREATE TABLE IF NOT EXISTS jk_shared_bank_meta (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
            """)

    def _connect(self):
        con = sqlite3.connect(self.path, timeout=30, isolation_level=None)
        con.execute("PRAGMA busy_timeout=30000")
        return _ClosingConnection(con)

    @staticmethod
    def canonical(key):
        """Return the globally shared logical bank key, or None if unrelated."""
        key = str(key)
        if key == "BankList":
            return "BankList"
        m = re.fullmatch(r"(\d+):(Floos|Zrf|bankName|bankID|bankType|bankCard|getAccBank)", key)
        if m:
            return key
        if _LIKE_COUNT_RE.fullmatch(key) or _LIKE_VOTE_RE.fullmatch(key):
            return key
        return None

    def migrate_likes_once(self):
        """Merge each bot's old private ID-like counters (and voter records) into the shared store once."""
        with self._connect() as con:
            if con.execute("SELECT 1 FROM jk_shared_bank_meta WHERE key='legacy_likes_v1'").fetchone():
                return
        backend = getattr(self.redis_client, "_backend", None)
        counts, votes = {}, set()
        if backend is not None:
            try:
                with backend._lock:
                    for key, (value, expires_at) in list(backend._kv_cache.items()):
                        self._collect_legacy_like(str(key), value, expires_at, counts, votes)
            except Exception:
                pass
            # PostgreSQL too: the in-process cache can lag behind sibling bots.
            try:
                rows = backend._execute(
                    "SELECT key, value, expires_at FROM redis_kv "
                    "WHERE key LIKE 'bot:%:jk_idlike:%' OR key LIKE 'bot:%:jk_idlike_v:%'",
                    fetch="all",
                ) or []
                for key, value, expires_at in rows:
                    self._collect_legacy_like(str(key), value, expires_at, counts, votes, per_bot=True)
            except Exception as exc:
                self.log(f"shared likes legacy scan: {type(exc).__name__}: {exc}")
                if not counts and not votes:
                    return      # source DB unavailable: retry on the next bot start instead of freezing at zero
        total = {}
        for (bot_id, target), n in counts.items():
            total[target] = total.get(target, 0) + n
        con = self._connect()
        try:
            con.execute("BEGIN IMMEDIATE")
            if con.execute("SELECT 1 FROM jk_shared_bank_meta WHERE key='legacy_likes_v1'").fetchone():
                con.rollback()
                return
            for target, n in total.items():
                con.execute("INSERT OR IGNORE INTO jk_shared_bank_kv(key,value) VALUES(?,?)",
                            (f"jk_idlike:{target}", str(n)))
            for target, voter in votes:
                con.execute("INSERT OR IGNORE INTO jk_shared_bank_kv(key,value) VALUES(?,?)",
                            (f"jk_idlike_v:{target}:{voter}", "1"))
            con.execute("INSERT INTO jk_shared_bank_meta(key,value) VALUES('legacy_likes_v1',?)", (str(time.time()),))
            con.commit()
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    @staticmethod
    def _collect_legacy_like(key, value, expires_at, counts, votes, per_bot=False):
        if expires_at is not None and float(expires_at) <= time.time():
            return
        m = _LEGACY_LIKE_COUNT_RE.fullmatch(key)
        if m:
            try:
                n = int(value)
            except (TypeError, ValueError):
                return
            # same (bot, target) can show up in both the cache and PostgreSQL: keep one value, not the sum
            counts[(m.group(1), m.group(2))] = max(n, counts.get((m.group(1), m.group(2)), 0))
            return
        m = _LEGACY_LIKE_VOTE_RE.fullmatch(key)
        if m:
            votes.add((m.group(2), m.group(3)))

    def migrate_legacy_once(self):
        """Merge old per-bot balances and account metadata once, before new writes."""
        with self._connect() as con:
            if con.execute("SELECT 1 FROM jk_shared_bank_meta WHERE key='legacy_v1'").fetchone():
                return
        kv, sets = {}, set()
        backend = getattr(self.redis_client, "_backend", None)
        if backend is not None:
            try:
                with backend._lock:
                    for key, (value, expires_at) in backend._kv_cache.items():
                        m = _LEGACY_KV_RE.fullmatch(str(key))
                        if m and (expires_at is None or expires_at > time.time()):
                            kv[str(key)] = (str(value), expires_at)
                    for key, members in backend._sets_cache.items():
                        if _LEGACY_SET_RE.fullmatch(str(key)):
                            for member in members:
                                sets.add((str(key), str(member)))
            except Exception:
                pass
            # Query PostgreSQL too: the in-process cache can lag behind sibling bots.
            try:
                rows = backend._execute(
                    "SELECT key, value, expires_at FROM redis_kv "
                    "WHERE key LIKE 'bot:%:Floos' OR key LIKE 'bot:%:Zrf' "
                    "OR key LIKE 'bot:%:bankName' OR key LIKE 'bot:%:bankID' "
                    "OR key LIKE 'bot:%:bankType' OR key LIKE 'bot:%:bankCard' "
                    "OR key LIKE 'bot:%:getAccBank'",
                    fetch="all",
                ) or []
                for key, value, expires_at in rows:
                    m = _LEGACY_KV_RE.fullmatch(str(key))
                    if m and (expires_at is None or float(expires_at) > time.time()):
                        kv[str(key)] = (str(value), expires_at)
                rows = backend._execute(
                    "SELECT key, member FROM redis_sets WHERE key LIKE 'bot:%:BankList'",
                    fetch="all",
                ) or []
                for key, member in rows:
                    if _LEGACY_SET_RE.fullmatch(str(key)):
                        sets.add((str(key), str(member)))
            except Exception as exc:
                self.log(f"shared bank legacy scan: {type(exc).__name__}: {exc}")

        # لا تسجّل الترحيل كمكتمل إذا كانت قاعدة المصدر غير متاحة؛ أعد المحاولة
        # عند بدء نسخة بوت أخرى بدل تثبيت رصيد فارغ فوق البيانات القديمة.
        if not kv and not sets:
            backend = getattr(self.redis_client, "_backend", None)
            if backend is None or not callable(getattr(backend, "_execute", None)):
                return
            try:
                backend._execute("SELECT 1", fetch="one")
            except Exception:
                return

        # Sum isolated historic wallets to preserve funds accumulated in each bot.
        balances, zrf = {}, {}
        chosen = {}
        account_members = set()
        for key, (value, _expires) in sorted(kv.items()):
            m = _LEGACY_KV_RE.fullmatch(key)
            if not m:
                continue
            bot_id, owner_id, field = m.groups()
            if field == "Floos":
                try:
                    balances[owner_id] = balances.get(owner_id, 0) + int(value)
                except (TypeError, ValueError):
                    continue
            elif field == "Zrf":
                try:
                    zrf[owner_id] = zrf.get(owner_id, 0) + int(value)
                except (TypeError, ValueError):
                    continue
            elif field in _USER_BANK_FIELDS:
                chosen.setdefault(f"{owner_id}:{field}", value)
            elif field == "getAccBank":
                chosen.setdefault(f"{owner_id}:getAccBank", value)
        for _key, member in sets:
            account_members.add(member)

        con = self._connect()
        try:
            con.execute("BEGIN IMMEDIATE")
            if con.execute("SELECT 1 FROM jk_shared_bank_meta WHERE key='legacy_v1'").fetchone():
                con.rollback()
                return
            now = time.time()
            for uid, amount in balances.items():
                con.execute("INSERT OR IGNORE INTO jk_shared_bank_kv(key,value) VALUES(?,?)",
                            (f"{uid}:Floos", str(amount)))
            for uid, amount in zrf.items():
                con.execute("INSERT OR IGNORE INTO jk_shared_bank_kv(key,value) VALUES(?,?)",
                            (f"{uid}:Zrf", str(amount)))
            for key, value in chosen.items():
                con.execute("INSERT OR IGNORE INTO jk_shared_bank_kv(key,value) VALUES(?,?)", (key, value))
            for member in account_members:
                con.execute("INSERT OR IGNORE INTO jk_shared_bank_sets(key,member) VALUES('BankList',?)", (member,))
            con.execute("INSERT INTO jk_shared_bank_meta(key,value) VALUES('legacy_v1',?)", (str(now),))
            con.commit()
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    def _read(self, key):
        now = time.time()
        with self._connect() as con:
            row = con.execute("SELECT value,expires_at FROM jk_shared_bank_kv WHERE key=?", (key,)).fetchone()
            if not row:
                return None
            value, expires_at = row
            if expires_at is not None and expires_at <= now:
                con.execute("DELETE FROM jk_shared_bank_kv WHERE key=?", (key,))
                return None
            return value

    def get(self, key):
        return self._read(key)

    def set(self, key, value, *args, **kwargs):
        ex = kwargs.get("ex")
        px = kwargs.get("px")
        nx = kwargs.get("nx", False)
        xx = kwargs.get("xx", False)
        if args:
            if len(args) >= 1 and ex is None:
                ex = args[0]
        expires_at = time.time() + float(ex) if ex is not None else (
            time.time() + float(px) / 1000 if px is not None else None
        )
        con = self._connect()
        try:
            con.execute("BEGIN IMMEDIATE")
            exists = con.execute(
                "SELECT 1 FROM jk_shared_bank_kv WHERE key=? AND (expires_at IS NULL OR expires_at>?)",
                (key, time.time()),
            ).fetchone() is not None
            if (nx and exists) or (xx and not exists):
                con.rollback()
                return False
            con.execute(
                "INSERT INTO jk_shared_bank_kv(key,value,expires_at) VALUES(?,?,?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value,expires_at=excluded.expires_at",
                (key, str(value), expires_at),
            )
            con.commit()
            return True
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    def delete(self, *keys):
        con = self._connect()
        try:
            con.execute("BEGIN IMMEDIATE")
            count = 0
            for key in keys:
                cur = con.execute("DELETE FROM jk_shared_bank_kv WHERE key=?", (key,))
                count += cur.rowcount
                cur = con.execute("DELETE FROM jk_shared_bank_sets WHERE key=?", (key,))
                count += cur.rowcount
            con.commit()
            return count
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    def exists(self, *keys):
        now = time.time()
        with self._connect() as con:
            return sum(bool(con.execute(
                "SELECT 1 FROM jk_shared_bank_kv WHERE key=? AND (expires_at IS NULL OR expires_at>?) "
                "UNION ALL SELECT 1 FROM jk_shared_bank_sets WHERE key=? LIMIT 1",
                (key, now, key),
            ).fetchone()) for key in keys)

    def incr(self, key, amount=1):
        con = self._connect()
        try:
            con.execute("BEGIN IMMEDIATE")
            row = con.execute("SELECT value FROM jk_shared_bank_kv WHERE key=? AND (expires_at IS NULL OR expires_at>?)",
                              (key, time.time())).fetchone()
            value = int(row[0]) if row and str(row[0]).lstrip("-").isdigit() else 0
            value += int(amount)
            con.execute("INSERT INTO jk_shared_bank_kv(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value,expires_at=NULL",
                        (key, str(value)))
            con.commit()
            return value
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    def ttl(self, key):
        with self._connect() as con:
            row = con.execute("SELECT expires_at FROM jk_shared_bank_kv WHERE key=?", (key,)).fetchone()
        if not row:
            return -2
        if row[0] is None:
            return -1
        return max(-2, int(row[0] - time.time()))

    def expire(self, key, seconds):
        with self._connect() as con:
            cur = con.execute("UPDATE jk_shared_bank_kv SET expires_at=? WHERE key=?",
                              (time.time() + int(seconds), key))
            return bool(cur.rowcount)

    def keys(self, pattern="*"):
        now = time.time()
        with self._connect() as con:
            rows = con.execute("SELECT key FROM jk_shared_bank_kv WHERE expires_at IS NULL OR expires_at>?", (now,)).fetchall()
            rows += con.execute("SELECT DISTINCT key FROM jk_shared_bank_sets").fetchall()
        return [key for (key,) in rows if fnmatch.fnmatch(key, str(pattern))]

    def smembers(self, key):
        with self._connect() as con:
            return {row[0] for row in con.execute("SELECT member FROM jk_shared_bank_sets WHERE key=?", (key,))}

    def sadd(self, key, *values):
        with self._connect() as con:
            before = con.total_changes
            con.executemany("INSERT OR IGNORE INTO jk_shared_bank_sets(key,member) VALUES(?,?)",
                            [(key, str(value)) for value in values])
            return con.total_changes - before

    def srem(self, key, *values):
        with self._connect() as con:
            count = 0
            for value in values:
                cur = con.execute("DELETE FROM jk_shared_bank_sets WHERE key=? AND member=?", (key, str(value)))
                count += cur.rowcount
            return count

    def sismember(self, key, value):
        with self._connect() as con:
            return bool(con.execute("SELECT 1 FROM jk_shared_bank_sets WHERE key=? AND member=?",
                                    (key, str(value))).fetchone())


def install_shared_bank(redis_client, database_path, log=print):
    """Patch only account/wallet keys; unrelated bot state stays bot-scoped."""
    store = SharedBankStore(database_path, redis_client=redis_client, log=log)
    store.migrate_legacy_once()
    store.migrate_likes_once()
    methods = ("get", "set", "delete", "exists", "incr", "ttl", "expire",
               "keys", "smembers", "sadd", "srem", "sismember")
    original = {name: getattr(redis_client, name) for name in methods}

    def canonical(key):
        return store.canonical(key)

    def get(key):
        norm = canonical(key)
        return store.get(norm) if norm is not None else original["get"](key)

    def set(key, value, *args, **kwargs):
        norm = canonical(key)
        return store.set(norm, value, *args, **kwargs) if norm is not None else original["set"](key, value, *args, **kwargs)

    def delete(*keys):
        shared, other = [], []
        for key in keys:
            norm = canonical(key)
            (shared if norm is not None else other).append(norm if norm is not None else key)
        count = store.delete(*shared) if shared else 0
        if other:
            count += original["delete"](*other)
        return count

    def exists(*keys):
        shared, other = [], []
        for key in keys:
            norm = canonical(key)
            (shared if norm is not None else other).append(norm if norm is not None else key)
        count = store.exists(*shared) if shared else 0
        if other:
            count += original["exists"](*other)
        return count

    def incr(key, amount=1):
        norm = canonical(key)
        return store.incr(norm, amount) if norm is not None else original["incr"](key, amount)

    def ttl(key):
        norm = canonical(key)
        return store.ttl(norm) if norm is not None else original["ttl"](key)

    def expire(key, seconds):
        norm = canonical(key)
        return store.expire(norm, seconds) if norm is not None else original["expire"](key, seconds)

    def keys(pattern="*"):
        # Return this bot's legacy keys plus globally shared wallet keys matching the pattern.
        other = original["keys"](pattern)
        shared = store.keys(pattern)
        return list(dict.fromkeys(list(other) + shared))

    def smembers(key):
        norm = canonical(key)
        return store.smembers(norm) if norm is not None else original["smembers"](key)

    def sadd(key, *values):
        norm = canonical(key)
        return store.sadd(norm, *values) if norm is not None else original["sadd"](key, *values)

    def srem(key, *values):
        norm = canonical(key)
        return store.srem(norm, *values) if norm is not None else original["srem"](key, *values)

    def sismember(key, value):
        norm = canonical(key)
        return store.sismember(norm, value) if norm is not None else original["sismember"](key, value)

    wrappers = {"get": get, "set": set, "delete": delete, "exists": exists,
                "incr": incr, "ttl": ttl, "expire": expire, "keys": keys,
                "smembers": smembers, "sadd": sadd, "srem": srem, "sismember": sismember}
    for name, wrapper in wrappers.items():
        setattr(redis_client, name, wrapper)
    return store
