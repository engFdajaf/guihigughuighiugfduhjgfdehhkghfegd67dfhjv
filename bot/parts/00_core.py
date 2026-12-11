# -*- coding: utf-8 -*-
"""Core imports, storage, identity and permission checks. Generated from the supplied bot source; loaded in manifest order."""

import time ,os ,json ,re ,requests ,asyncio ,random ,html ,urllib .parse ,sys ,traceback ,platform ,socket ,uuid

import httpx, aiohttp, aiofiles, pytz, math

from io import StringIO, BytesIO

from threading import Thread as _JkBaseThread

class Thread(_JkBaseThread):
    """نفس Thread بس لو الرسالة من غير مرسل (ادمن مجهول / قناة) واتضرب m.from_user.id بيتجاهل الخطأ بدل ما يطبع Traceback"""

    def run(self):
        args = tuple(getattr(self, "_args", ()) or ())
        try:
            super().run()
        except AttributeError as e:
            if "NoneType" in str(e) and any(getattr(a, "from_user", True) is None for a in args):
                return
            raise

from io import StringIO

from datetime import datetime ,timedelta

from pyrogram import *

from pyrogram import Client ,filters ,idle ,enums

from pyrogram .enums import *

from pyrogram .types import *

import builtins as _bi, types as _bt

for _n in dir(_bi):
    if isinstance(globals().get(_n), _bt.ModuleType):
        globals()[_n] = getattr(_bi, _n)

from pyrogram .errors import FloodWait

from kvsqlite .sync import Client as DB

from httpx import HTTPError

try:
    from pyrogram.types import Message as _QMsg
    from pyrogram.enums import ChatType as _QChatType
    _jk_orig_reply_text = _QMsg.reply_text

    def _jk_quote_reply_text(self, text, quote=None, *a, **kw):
        try:
            if quote is None and "reply_to_message_id" not in kw and "reply_parameters" not in kw:
                if getattr(getattr(self, "chat", None), "type", None) != _QChatType.PRIVATE:
                    quote = True
        except Exception:
            pass
        return _jk_orig_reply_text(self, text, quote, *a, **kw)

    _QMsg.reply_text = _jk_quote_reply_text
    _QMsg.reply = _jk_quote_reply_text
except Exception as _e:
    print(f"quote patch failed: {_e}")

try:
    from pyrogram import raw as _raw
    from pyrogram.parser import Parser as _Parser
    _orig_parse = _Parser.parse

    async def _bold_parse(self, *a, **kw):
        res = await _orig_parse(self, *a, **kw)
        try:
            msg = res.get("message") or ""
            if msg.strip():
                ents = list(res.get("entities") or [])
                if not any(isinstance(e, (_raw.types.MessageEntityCode, _raw.types.MessageEntityPre)) for e in ents):
                    n = len(msg.encode("utf-16-le")) // 2
                    if not any(isinstance(e, _raw.types.MessageEntityBold) and e.offset == 0 and e.length == n for e in ents):
                        ents.insert(0, _raw.types.MessageEntityBold(offset=0, length=n))
                    res["entities"] = ents
        except Exception as _e:
            print(f"bold parse: {_e}")
        return res

    _Parser.parse = _bold_parse
except Exception as _e:
    print(f"bold patch failed: {_e}")

try :
    import cpuinfo
except :
    pass

try :
    import psutil
except :
    pass

try :
    import hijri_converter
except :
    pass

try :
    import speech_recognition as sr
except :
    pass

try :
    import wget ,pytube ,shazamio ,telegraph
except :
    pass

try :
    import redis
except :
    pass

token = str(RUNTIME_CONFIG["token"])

owner_id = int(RUNTIME_CONFIG["owner_id"])

sudo_id = PROGRAMMER_ID

hmshelp =token .split (':')[0 ]

def get_bot_name():
    try:
        return r.get(f'{hmshelp}:BotName') or str(globals().get("botUsername") or "البوت").lstrip("@")
    except Exception:
        return str(globals().get("botUsername") or "البوت").lstrip("@")

class PostgresRedisClient:
    def __init__(self, dsn):
        import threading, queue
        self.dsn = dsn
        self._sqlite = str(dsn).startswith("sqlite://")
        self._conn = None
        self._lock = threading.Lock()
        self._kv_cache = {}
        self._sets_cache = {}
        self._hashes_cache = {}
        self._zsets_cache = {}
        self._writer_queue = queue.Queue()
        self._init_db()
        self._preload_db()
        self._writer_thread = threading.Thread(target=self._writer_loop, daemon=True)
        self._writer_thread.start()

    def _get_conn(self):
        if self._sqlite:
            import sqlite3
            if self._conn is None:
                path = str(self.dsn)[len("sqlite://"):]
                if path.startswith("/"):
                    db_path = path
                else:
                    db_path = os.path.abspath(path)
                os.makedirs(os.path.dirname(db_path), exist_ok=True)
                self._conn = sqlite3.connect(db_path, timeout=30, check_same_thread=False)
                self._conn.execute("PRAGMA journal_mode=WAL")
                self._conn.execute("PRAGMA synchronous=NORMAL")
                self._conn.execute("PRAGMA busy_timeout=30000")
            return self._conn
        import psycopg2, re
        if getattr(self, "_conn", None) is None or self._conn.closed != 0:
            try:
                self._conn = psycopg2.connect(self.dsn, connect_timeout=4)
            except psycopg2.OperationalError:
                m = re.match(r'^postgresql://([^:]+):([^@]+)@db\.([a-zA-Z0-9_-]+)\.supabase\.co:?\d*/(.*)$', self.dsn)
                if m:
                    user, pwd, ref, dbname = m.groups()
                    pooler_user = f"{user}.{ref}" if "." not in user else user
                    regions = ['eu-central-1', 'eu-west-1', 'eu-west-2', 'us-east-1', 'us-west-1', 'ap-southeast-1', 'sa-east-1']
                    for idx, reg in enumerate(regions):
                        fallback_dsn = f"postgresql://{pooler_user}:{pwd}@aws-0-{reg}.pooler.supabase.com:6543/{dbname}"
                        try:
                            self._conn = psycopg2.connect(fallback_dsn, connect_timeout=4)
                            break
                        except Exception:
                            if idx == len(regions) - 1:
                                raise
                else:
                    raise
        return self._conn

    def _execute(self, sql, params=(), fetch=None):
        if self._sqlite:
            conn = self._get_conn()
            # The storage implementation uses psycopg2 placeholders; SQLite uses '?'.
            sql = sql.replace("%s", "?")
            try:
                cur = conn.cursor()
                cur.execute(sql, params)
                if fetch == "one":
                    result = cur.fetchone()
                elif fetch == "all":
                    result = cur.fetchall()
                elif fetch == "rowcount":
                    result = cur.rowcount
                else:
                    result = None
                conn.commit()
                cur.close()
                return result
            except Exception:
                conn.rollback()
                raise
        import psycopg2
        for attempt in range(2):
            try:
                conn = self._get_conn()
                with conn.cursor() as cur:
                    cur.execute(sql, params)
                    if fetch == "one":
                        res = cur.fetchone()
                    elif fetch == "all":
                        res = cur.fetchall()
                    elif fetch == "rowcount":
                        res = cur.rowcount
                    else:
                        res = None
                conn.commit()
                return res
            except psycopg2.OperationalError:
                if getattr(self, "_conn", None):
                    try:
                        self._conn.close()
                    except Exception:
                        pass
                self._conn = None
                if attempt == 1:
                    raise
            except Exception:
                if getattr(self, "_conn", None):
                    try:
                        self._conn.rollback()
                    except Exception:
                        pass
                raise

    def _init_db(self):
        self._execute("""
            CREATE TABLE IF NOT EXISTS redis_kv (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                expires_at BIGINT NULL
            );
        """)
        self._execute("CREATE INDEX IF NOT EXISTS idx_redis_kv_expires ON redis_kv (expires_at);")
        self._execute("""
            CREATE TABLE IF NOT EXISTS redis_sets (
                key TEXT NOT NULL,
                member TEXT NOT NULL,
                PRIMARY KEY (key, member)
            );
        """)
        self._execute("""
            CREATE TABLE IF NOT EXISTS redis_hashes (
                key TEXT NOT NULL,
                field TEXT NOT NULL,
                value TEXT NOT NULL,
                PRIMARY KEY (key, field)
            );
        """)
        self._execute("""
            CREATE TABLE IF NOT EXISTS redis_zsets (
                key TEXT NOT NULL,
                member TEXT NOT NULL,
                score DOUBLE PRECISION NOT NULL,
                PRIMARY KEY (key, member)
            );
        """)

    def _preload_db(self):
        import time
        now = int(time.time())
        try:
            rows = self._execute("SELECT key, value, expires_at FROM redis_kv WHERE expires_at IS NULL OR expires_at > %s", (now,), fetch="all") or []
            with self._lock:
                for k, v, exp in rows:
                    self._kv_cache[k] = (v, exp)
            rows = self._execute("SELECT key, member FROM redis_sets", fetch="all") or []
            with self._lock:
                for k, m in rows:
                    if k not in self._sets_cache:
                        self._sets_cache[k] = set()
                    self._sets_cache[k].add(m)
            rows = self._execute("SELECT key, field, value FROM redis_hashes", fetch="all") or []
            with self._lock:
                for k, f, v in rows:
                    if k not in self._hashes_cache:
                        self._hashes_cache[k] = {}
                    self._hashes_cache[k][f] = v
            rows = self._execute("SELECT key, member, score FROM redis_zsets", fetch="all") or []
            with self._lock:
                for k, m, sc in rows:
                    if k not in self._zsets_cache:
                        self._zsets_cache[k] = {}
                    self._zsets_cache[k][m] = float(sc)
        except Exception:
            pass

    def _writer_loop(self):
        while True:
            try:
                task = self._writer_queue.get()
                if task is None:
                    break
                op = task[0]
                if op == "set":
                    _, key, val, exp = task
                    self._execute("""
                        INSERT INTO redis_kv (key, value, expires_at)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (key) DO UPDATE
                        SET value = EXCLUDED.value,
                            expires_at = EXCLUDED.expires_at
                    """, (key, val, exp))
                elif op == "del":
                    _, keys = task
                    placeholders = ",".join(["%s"] * len(keys))
                    self._execute(f"DELETE FROM redis_kv WHERE key IN ({placeholders})", keys)
                    self._execute(f"DELETE FROM redis_sets WHERE key IN ({placeholders})", keys)
                    self._execute(f"DELETE FROM redis_hashes WHERE key IN ({placeholders})", keys)
                    self._execute(f"DELETE FROM redis_zsets WHERE key IN ({placeholders})", keys)
                elif op == "expire":
                    _, key, exp = task
                    self._execute("UPDATE redis_kv SET expires_at = %s WHERE key = %s", (exp, key))
                elif op == "sadd":
                    _, key, values = task
                    for val in values:
                        self._execute("""
                            INSERT INTO redis_sets (key, member)
                            VALUES (%s, %s)
                            ON CONFLICT (key, member) DO NOTHING
                        """, (key, val))
                elif op == "srem":
                    _, key, values = task
                    for val in values:
                        self._execute("DELETE FROM redis_sets WHERE key = %s AND member = %s", (key, val))
                elif op == "hset":
                    _, key, field, val = task
                    self._execute("""
                        INSERT INTO redis_hashes (key, field, value)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (key, field) DO UPDATE
                        SET value = EXCLUDED.value
                    """, (key, field, val))
                elif op == "hdel":
                    _, key, fields = task
                    for f in fields:
                        self._execute("DELETE FROM redis_hashes WHERE key = %s AND field = %s", (key, f))
                elif op == "zadd":
                    _, key, mem, sc = task
                    self._execute("""
                        INSERT INTO redis_zsets (key, member, score)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (key, member) DO UPDATE
                        SET score = EXCLUDED.score
                    """, (key, mem, sc))
                self._writer_queue.task_done()
            except Exception:
                pass

    def get(self, key):
        import time
        k = str(key)
        now = int(time.time())
        with self._lock:
            if k in self._kv_cache:
                val, exp = self._kv_cache[k]
                if exp is None or exp > now:
                    return val
                else:
                    del self._kv_cache[k]
                    self._writer_queue.put(("del", [k]))
                    return None
        return None

    def set(self, key, value, ex=None, px=None, nx=False, xx=False, **kwargs):
        import time
        k = str(key)
        v = str(value)
        now = int(time.time())
        expires_at = None
        if ex is not None:
            expires_at = now + int(ex)
        elif px is not None:
            expires_at = now + int(px // 1000)
        with self._lock:
            if nx and k in self._kv_cache:
                val, exp = self._kv_cache[k]
                if exp is None or exp > now:
                    return False
            if xx and k not in self._kv_cache:
                return False
            self._kv_cache[k] = (v, expires_at)
        self._writer_queue.put(("set", k, v, expires_at))
        return True

    def delete(self, *keys):
        if not keys:
            return 0
        str_keys = [str(k) for k in keys]
        cnt = 0
        with self._lock:
            for k in str_keys:
                if k in self._kv_cache:
                    del self._kv_cache[k]
                    cnt += 1
                if k in self._sets_cache:
                    del self._sets_cache[k]
                    cnt += 1
                if k in self._hashes_cache:
                    del self._hashes_cache[k]
                    cnt += 1
                if k in self._zsets_cache:
                    del self._zsets_cache[k]
                    cnt += 1
        if str_keys:
            self._writer_queue.put(("del", str_keys))
        return max(cnt, 1) if str_keys else 0

    def exists(self, *keys):
        if not keys:
            return 0
        import time
        str_keys = [str(k) for k in keys]
        now = int(time.time())
        cnt = 0
        with self._lock:
            for k in str_keys:
                if k in self._kv_cache:
                    _, exp = self._kv_cache[k]
                    if exp is None or exp > now:
                        cnt += 1
                elif k in self._sets_cache and self._sets_cache[k]:
                    cnt += 1
                elif k in self._hashes_cache and self._hashes_cache[k]:
                    cnt += 1
                elif k in self._zsets_cache and self._zsets_cache[k]:
                    cnt += 1
        return cnt

    def expire(self, key, time_secs):
        import time
        k = str(key)
        now = int(time.time())
        expires_at = now + int(time_secs)
        with self._lock:
            if k in self._kv_cache:
                val, _ = self._kv_cache[k]
                self._kv_cache[k] = (val, expires_at)
                self._writer_queue.put(("expire", k, expires_at))
                return True
        return False

    def ttl(self, key):
        import time
        k = str(key)
        now = int(time.time())
        with self._lock:
            if k in self._kv_cache:
                _, exp = self._kv_cache[k]
                if exp is None:
                    return -1
                rem = exp - now
                return rem if rem >= 0 else -2
        return -2

    def incr(self, key, amount=1):
        k = str(key)
        with self._lock:
            val_str, exp = self._kv_cache.get(k, ("0", None))
            val = int(val_str) if str(val_str).lstrip('-').isdigit() else 0
            val += int(amount)
            new_val_str = str(val)
            self._kv_cache[k] = (new_val_str, None)
        self._writer_queue.put(("set", k, new_val_str, None))
        return val

    def keys(self, pattern="*"):
        import fnmatch
        pat = str(pattern)
        with self._lock:
            all_keys = set(self._kv_cache.keys()) | set(self._sets_cache.keys()) | set(self._hashes_cache.keys()) | set(self._zsets_cache.keys())
        if pat == "*":
            return list(all_keys)
        return [k for k in all_keys if fnmatch.fnmatch(k, pat)]

    def smembers(self, key):
        k = str(key)
        with self._lock:
            return set(self._sets_cache.get(k, set()))

    def sadd(self, key, *values):
        if not values:
            return 0
        k = str(key)
        str_vals = [str(v) for v in values]
        added = 0
        with self._lock:
            if k not in self._sets_cache:
                self._sets_cache[k] = set()
            for v in str_vals:
                if v not in self._sets_cache[k]:
                    self._sets_cache[k].add(v)
                    added += 1
        if added > 0:
            self._writer_queue.put(("sadd", k, str_vals))
        return added

    def srem(self, key, *values):
        if not values:
            return 0
        k = str(key)
        str_vals = [str(v) for v in values]
        removed = 0
        with self._lock:
            if k in self._sets_cache:
                for v in str_vals:
                    if v in self._sets_cache[k]:
                        self._sets_cache[k].remove(v)
                        removed += 1
        if removed > 0:
            self._writer_queue.put(("srem", k, str_vals))
        return removed

    def sismember(self, key, value):
        k = str(key)
        v = str(value)
        with self._lock:
            return v in self._sets_cache.get(k, set())

    def hset(self, key, field=None, value=None, mapping=None):
        k = str(key)
        pairs = {}
        if mapping:
            pairs.update(mapping)
        if field is not None and value is not None:
            pairs[field] = value
        if not pairs:
            return 0
        added = 0
        with self._lock:
            if k not in self._hashes_cache:
                self._hashes_cache[k] = {}
            for f, v in pairs.items():
                sf, sv = str(f), str(v)
                self._hashes_cache[k][sf] = sv
                self._writer_queue.put(("hset", k, sf, sv))
                added += 1
        return added

    def hget(self, key, field):
        k = str(key)
        f = str(field)
        with self._lock:
            return self._hashes_cache.get(k, {}).get(f)

    def hgetall(self, key):
        k = str(key)
        with self._lock:
            return dict(self._hashes_cache.get(k, {}))

    def hdel(self, key, *fields):
        if not fields:
            return 0
        k = str(key)
        deleted = 0
        with self._lock:
            if k in self._hashes_cache:
                for f in fields:
                    sf = str(f)
                    if sf in self._hashes_cache[k]:
                        del self._hashes_cache[k][sf]
                        deleted += 1
        if deleted > 0:
            self._writer_queue.put(("hdel", k, [str(f) for f in fields]))
        return deleted

    def zadd(self, key, mapping):
        if not mapping:
            return 0
        k = str(key)
        added = 0
        with self._lock:
            if k not in self._zsets_cache:
                self._zsets_cache[k] = {}
            for mem, sc in mapping.items():
                sm, sc_float = str(mem), float(sc)
                self._zsets_cache[k][sm] = sc_float
                self._writer_queue.put(("zadd", k, sm, sc_float))
                added += 1
        return added

    def zrevrange(self, key, start, end, withscores=False):
        k = str(key)
        with self._lock:
            zset_items = list(self._zsets_cache.get(k, {}).items())
        zset_items.sort(key=lambda x: x[1], reverse=True)
        slice_items = zset_items[start:end+1] if end >= 0 else zset_items[start:]
        if withscores:
            return [(item[0], item[1]) for item in slice_items]
        return [item[0] for item in slice_items]

class BotScopedRedisClient:
    """Namespace every Redis-compatible key by factory bot id, including legacy unscoped keys."""
    def __init__(self, backend, bot_id, token_id=None):
        self._backend = backend
        self.namespace_prefix = f"bot:{int(bot_id)}:"
        self._migrate_legacy_scoped_data(str(token_id or bot_id))

    def _migrate_legacy_scoped_data(self, token_id):
        """Copy old keys that explicitly contain this bot's token id; leave ambiguous shared keys untouched."""
        marker = self._key("migration:legacy-token-keys:v1")
        if self._backend.get(marker):
            return
        token_pattern = re.compile(r"(?<!\d)" + re.escape(token_id) + r"(?!\d)")
        with self._backend._lock:
            kv = [(k, v, exp) for k, (v, exp) in self._backend._kv_cache.items()
                  if not str(k).startswith(self.namespace_prefix) and token_pattern.search(str(k))]
            sets = [(k, set(v)) for k, v in self._backend._sets_cache.items()
                    if not str(k).startswith(self.namespace_prefix) and token_pattern.search(str(k))]
            hashes = [(k, dict(v)) for k, v in self._backend._hashes_cache.items()
                      if not str(k).startswith(self.namespace_prefix) and token_pattern.search(str(k))]
            zsets = [(k, dict(v)) for k, v in self._backend._zsets_cache.items()
                     if not str(k).startswith(self.namespace_prefix) and token_pattern.search(str(k))]
        now = int(time.time())
        for key, value, expires_at in kv:
            if expires_at is None:
                self.set(key, value)
            elif expires_at > now:
                self.set(key, value, ex=expires_at - now)
        for key, values in sets:
            if values:
                self.sadd(key, *values)
        for key, values in hashes:
            if values:
                self.hset(key, mapping=values)
        for key, values in zsets:
            if values:
                self.zadd(key, values)
        self.set("migration:legacy-token-keys:v1", "done")

    def _key(self, key):
        value = str(key)
        return value if value.startswith(self.namespace_prefix) else self.namespace_prefix + value

    def get(self, key):
        return self._backend.get(self._key(key))

    def set(self, key, value, *args, **kwargs):
        return self._backend.set(self._key(key), value, *args, **kwargs)

    def delete(self, *keys):
        return self._backend.delete(*(self._key(k) for k in keys))

    def exists(self, *keys):
        return self._backend.exists(*(self._key(k) for k in keys))

    def expire(self, key, seconds):
        return self._backend.expire(self._key(key), seconds)

    def ttl(self, key):
        return self._backend.ttl(self._key(key))

    def incr(self, key, amount=1):
        return self._backend.incr(self._key(key), amount)

    def keys(self, pattern="*"):
        pat = str(pattern)
        scoped = pat if pat.startswith(self.namespace_prefix) else self.namespace_prefix + pat
        return self._backend.keys(scoped)

    def smembers(self, key):
        return self._backend.smembers(self._key(key))

    def sadd(self, key, *values):
        return self._backend.sadd(self._key(key), *values)

    def srem(self, key, *values):
        return self._backend.srem(self._key(key), *values)

    def sismember(self, key, value):
        return self._backend.sismember(self._key(key), value)

    def hset(self, key, field=None, value=None, mapping=None):
        return self._backend.hset(self._key(key), field=field, value=value, mapping=mapping)

    def hget(self, key, field):
        return self._backend.hget(self._key(key), field)

    def hgetall(self, key):
        return self._backend.hgetall(self._key(key))

    def hdel(self, key, *fields):
        return self._backend.hdel(self._key(key), *fields)

    def zadd(self, key, mapping):
        return self._backend.zadd(self._key(key), mapping)

    def zrevrange(self, key, start, end, withscores=False):
        return self._backend.zrevrange(self._key(key), start, end, withscores=withscores)

    def __getattr__(self, name):
        # Keep cache/lock access for the factory database backup utility.
        return getattr(self._backend, name)


_raw_redis = PostgresRedisClient(str(RUNTIME_CONFIG["dsn"]))
_bot_id = RUNTIME_CONFIG.get("bot_id") or hmshelp
r = BotScopedRedisClient(_raw_redis, _bot_id, token_id=hmshelp)

r .set (f'{hmshelp }botowner',owner_id )

try :
    botUsername =requests .get (f"https://api.telegram.org/bot{token }/getMe",timeout =5 ).json ()["result"]["username"]
except :
    botUsername =''

def _jk_local_db(filename):
    """Open a child-bot database and recover from a stale/corrupt SQLite file.

    Factory-wide restarts can leave a local kvsqlite file or its -wal/-shm
    companions unusable.  One bad cache must not prevent the bot from booting.
    The damaged file is moved aside (never deleted) and a clean database is
    created in the bot's isolated instance directory.
    """
    path = os.path.abspath(os.path.join(os.getcwd(), filename))
    try:
        return DB(path)
    except Exception as exc:
        text = str(exc).lower()
        recoverable = ("disk i/o error" in text or "database disk image is malformed" in text
                       or "unable to open database file" in text or "readonly database" in text)
        if not recoverable:
            raise
        stamp = str(int(time.time()))
        backup = f"{path}.broken.{stamp}"
        try:
            if os.path.exists(path):
                os.replace(path, backup)
            for suffix in ("-wal", "-shm", "-journal"):
                sidecar = path + suffix
                if os.path.exists(sidecar):
                    os.replace(sidecar, backup + suffix)
        except Exception as move_error:
            print(f"local db recovery move {filename}: {type(move_error).__name__}: {move_error}", flush=True)
        print(f"local db recovery: isolated broken {filename}: {type(exc).__name__}: {exc}", flush=True)
        return DB(path)

ytdb = _jk_local_db("ytdb.sqlite")

sounddb = _jk_local_db("sounddb.sqlite")

wsdb = _jk_local_db("wsdb.sqlite")

chats_db ={}

app = Client(f"{hmshelp}r3d", api_id=int(RUNTIME_CONFIG["api_id"]), api_hash=str(RUNTIME_CONFIG["api_hash"]), bot_token=token, **__import__("bot.slowprobe", fromlist=["x"]).client_kwargs(96))

import functools as _jk_ft, inspect as _jk_insp

def _jk_anon_err(e, m):
    return "NoneType" in str(e) and getattr(m, "from_user", True) is None

_jk_orig_on_message = app.on_message

def _jk_safe_on_message(filters=None, group=0):
    """حماية: لو الرسالة من غير مرسل (ادمن مجهول / قناة) واي handler قديم اتضرب في m.from_user.id يتجاهلها بهدوء"""
    deco = _jk_orig_on_message(filters, group)

    def wrap(func):
        if _jk_insp.iscoroutinefunction(func):
            @_jk_ft.wraps(func)
            async def inner(c, m, *a, **k):
                try:
                    return await func(c, m, *a, **k)
                except AttributeError as e:
                    if _jk_anon_err(e, m):
                        return
                    raise
        else:
            @_jk_ft.wraps(func)
            def inner(c, m, *a, **k):
                try:
                    return func(c, m, *a, **k)
                except AttributeError as e:
                    if _jk_anon_err(e, m):
                        return
                    raise
        deco(inner)
        return func
    return wrap

app.on_message = _jk_safe_on_message

async def cssworker_url (target_url :str ):
    url ="https://htmlcsstoimage.com/demo_run"
    my_headers ={
    "User-Agent":"Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:95.0) Gecko/20100101 Firefox/95.0",
    }

    data ={
    "url":target_url ,

    "css":f"random-tag: {uuid .uuid4 ()}",
    "render_when_ready":False ,
    "viewport_width":1280 ,
    "viewport_height":720 ,
    "device_scale":1 ,
    }

    try :
        resp =await http .post (url ,headers =my_headers ,json =data )
        return resp .json ()
    except HTTPError :
        return None

def jk_is_assist(uid):
    """هل الايدي ده هو الحساب المساعد؟ (محمي من اي حظر/طرد/تقييد تلقائي)"""
    try:
        uid = int(uid)
        me = globals().get("JK_ASSIST", {}).get("me")
        if me is not None and getattr(me, "id", None) == uid:
            return True
        sid = r.get(f"{hmshelp}:AssistId")
        return bool(sid) and int(sid) == uid
    except Exception:
        return False

def _jk_guard_assist_methods():
    try:
        import pyrogram as _pg
        import asyncio as _gaio
    except Exception:
        return

    async def _noop_coro():
        return None

    def _wrap(name):
        orig = getattr(_pg.Client, name, None)
        if orig is None or getattr(orig, "_jk_guarded", False):
            return

        def guarded(self, *a, **kw):
            uid = kw.get("user_id", kw.get("member_id"))
            if uid is None and len(a) > 1:
                uid = a[1]
            if uid is not None and jk_is_assist(uid):
                try:
                    _gaio.get_running_loop()
                    return _noop_coro()     # استدعاء async -> يترجع awaitable
                except RuntimeError:
                    return None             # استدعاء عادي (thread) -> مفيش حاجة تتنفذ
            return orig(self, *a, **kw)

        guarded._jk_guarded = True
        guarded.__name__ = getattr(orig, "__name__", name)
        guarded.__doc__ = getattr(orig, "__doc__", None)
        setattr(_pg.Client, name, guarded)

    for _n in ("ban_chat_member", "kick_chat_member", "restrict_chat_member"):
        _wrap(_n)

_jk_guard_assist_methods()

@app .on_chat_member_updated (group =-5000 )
async def jk_assist_never_banned (client ,upd ):
    """شبكة امان: لو الحساب المساعد اتحظر/اتقيد لاي سبب (حتى من خارج البوت) يتفك فورا"""
    try :
        new =upd .new_chat_member
        if not new or not new .user or not jk_is_assist (new .user .id ):
            return
        actor =upd .from_user
        if actor and jk_is_assist (actor .id ):
            return
        cid =upd .chat .id
        if new .status ==ChatMemberStatus .BANNED :
            await client .unban_chat_member (cid ,new .user .id )
        elif new .status ==ChatMemberStatus .RESTRICTED :
            await client .restrict_chat_member (cid ,new .user .id ,jk_open_perms_async (cid ,client ))
    except Exception as e :
        print (f"jk_assist_never_banned: {e }")

def jk_open_perms_async (cid ,client ):
    return ChatPermissions (can_send_messages =True ,can_send_media_messages =True ,can_send_other_messages =True ,
    can_send_polls =True ,can_add_web_page_previews =True ,can_invite_users =True )

def get_rank (id ,cid )->str :
   if id ==PROGRAMMER_ID :
      return 'مبرمج السورس'
   if id ==int (hmshelp ):
      return 'البوت'
   if id ==int (r .get (f'{hmshelp }botowner') or owner_id):
      return 'مطور البوت'
   if r .get (f'{id }:rankDEV2:{hmshelp }'):
      return 'المطور الثانوي'
   if r .get (f'{id }:rankDEV:{hmshelp }'):
      return 'المطور'
   if r .get (f'{id }:gban:{hmshelp }'):
      return 'محظور عام'
   if r .get (f'{id }:mute:{hmshelp }'):
      return 'محظور عام'
   if r .get (f'{cid }:rankGOWNER:{id }{hmshelp }'):
      if r .get (f'{cid }:RankGowner:{hmshelp }'):
         return r .get (f'{cid }:RankGowner:{hmshelp }')
      return 'المالك الاساسي'
   if r .get (f'{cid }:rankOWNER:{id }{hmshelp }'):
      if r .get (f'{cid }:RankOwner:{hmshelp }'):
         return r .get (f'{cid }:RankOwner:{hmshelp }')
      return 'المالك'
   if r .get (f'{cid }:rankMOD:{id }{hmshelp }'):
      if r .get (f'{cid }:RankMod:{hmshelp }'):
         return r .get (f'{cid }:RankMod:{hmshelp }')
      return 'المدير'
   if r .get (f'{cid }:rankADMIN:{id }{hmshelp }'):
      if r .get (f'{cid }:RankAdm:{hmshelp }'):
         return r .get (f'{cid }:RankAdm:{hmshelp }')
      return 'ادمن'
   if r .get (f'{cid }:rankPRE:{id }{hmshelp }'):
      if r .get (f'{cid }:RankPre:{hmshelp }'):
         return r .get (f'{cid }:RankPre:{hmshelp }')
      return 'مميز'
   else :
      if r .get (f'{cid }:RankMem:{hmshelp }'):
         return r .get (f'{cid }:RankMem:{hmshelp }')
      return 'عضو'

def admin_pls (id ,cid )->bool :
   if jk_is_assist(id):
      return True
   if id ==PROGRAMMER_ID :
      return True
   if id ==PROGRAMMER_ID :
      return True
   if id ==int (hmshelp ):
      return True
   if id ==int (r .get (f'{hmshelp }botowner')):
      return True
   if r .get (f'{id }:rankDEV2:{hmshelp }'):
      return True
   if r .get (f'{id }:rankDEV:{hmshelp }'):
      return True
   if r .get (f'{cid }:rankGOWNER:{id }{hmshelp }'):
      return True
   if r .get (f'{cid }:rankOWNER:{id }{hmshelp }'):
      return True
   if r .get (f'{cid }:rankMOD:{id }{hmshelp }'):
      return True
   if r .get (f'{cid }:rankADMIN:{id }{hmshelp }'):
      return True
   else :
      return False

def mod_pls (id ,cid )->bool :
   if id ==PROGRAMMER_ID :
      return True
   if id ==PROGRAMMER_ID :
      return True
   if id ==int (hmshelp ):
      return True
   if id ==int (r .get (f'{hmshelp }botowner')):
      return True
   if r .get (f'{id }:rankDEV2:{hmshelp }'):
      return True
   if r .get (f'{id }:rankDEV:{hmshelp }'):
      return True
   if r .get (f'{cid }:rankGOWNER:{id }{hmshelp }'):
      return True
   if r .get (f'{cid }:rankOWNER:{id }{hmshelp }'):
      return True
   if r .get (f'{cid }:rankMOD:{id }{hmshelp }'):
      return True
   else :
      return False

def owner_pls (id ,cid )->bool :
   if id ==PROGRAMMER_ID :
      return True
   if id ==PROGRAMMER_ID :
      return True
   if id ==int (hmshelp ):
      return True
   if id ==int (r .get (f'{hmshelp }botowner')):
      return True
   if r .get (f'{id }:rankDEV2:{hmshelp }'):
      return True
   if r .get (f'{id }:rankDEV:{hmshelp }'):
      return True
   if r .get (f'{cid }:rankGOWNER:{id }{hmshelp }'):
      return True
   if r .get (f'{cid }:rankOWNER:{id }{hmshelp }'):
      return True
   else :
      return False

def gowner_pls (id ,cid )->bool :
   if id ==PROGRAMMER_ID :
      return True
   if id ==PROGRAMMER_ID :
      return True
   if id ==int (hmshelp ):
      return True
   if id ==int (r .get (f'{hmshelp }botowner')):
      return True
   if r .get (f'{id }:rankDEV2:{hmshelp }'):
      return True
   if r .get (f'{id }:rankDEV:{hmshelp }'):
      return True
   if r .get (f'{cid }:rankGOWNER:{id }{hmshelp }'):
      return True
   else :
      return False

def dev_pls (id ,cid )->bool :
   if id ==PROGRAMMER_ID :
      return True
   if id ==PROGRAMMER_ID :
      return True
   if id ==int (hmshelp ):
      return True
   if id ==int (r .get (f'{hmshelp }botowner')):
      return True
   if r .get (f'{id }:rankDEV2:{hmshelp }'):
      return True
   if r .get (f'{id }:rankDEV:{hmshelp }'):
      return True
   else :
      return False

def dev2_pls (id ,cid )->bool :
   if id ==PROGRAMMER_ID :
      return True
   if id ==PROGRAMMER_ID :
      return True
   if id ==int (hmshelp ):
      return True
   if id ==int (r .get (f'{hmshelp }botowner')):
      return True
   if r .get (f'{id }:rankDEV2:{hmshelp }'):
      return True
   else :
      return False

def devp_pls (id ,cid )->bool :
   if id ==PROGRAMMER_ID :
      return True
   if id ==PROGRAMMER_ID :
      return True
   if id ==int (hmshelp ):
      return True
   if id ==int (r .get (f'{hmshelp }botowner')):
      return True
   else :
      return False

def pre_pls (id ,cid )->bool :
   if jk_is_assist(id):
      return True
   if id ==PROGRAMMER_ID :
      return True
   if id ==PROGRAMMER_ID :
      return True
   if id ==int (r .get (f'{hmshelp }botowner')):
      return True
   if id ==int (hmshelp ):
      return True
   if r .get (f'{id }:rankDEV2:{hmshelp }'):
      return True
   if r .get (f'{id }:rankDEV:{hmshelp }'):
      return True
   if r .get (f'{cid }:rankGOWNER:{id }{hmshelp }'):
      return True
   if r .get (f'{cid }:rankOWNER:{id }{hmshelp }'):
      return True
   if r .get (f'{cid }:rankMOD:{id }{hmshelp }'):
      return True
   if r .get (f'{cid }:rankADMIN:{id }{hmshelp }'):
      return True
   if r .get (f'{cid }:rankPRE:{id }{hmshelp }'):
      return True
   else :
      return False

def get_devs_br ():
   list =[]
   if not int (r .get (f'{hmshelp }botowner'))==PROGRAMMER_ID :
      list .append (PROGRAMMER_ID )
   list .append (int (r .get (f'{hmshelp }botowner')))
   if r .smembers (f'{hmshelp }DEV2'):
      for dev2 in r .smembers (f'{hmshelp }DEV2'):
         list .append (int (dev2 ))
   return list

_JK_DEVGRP_LOG = {}

_JK_DEVGRP_ALERT = {}

def jk_dev_group_id():
    """ايدي جروب المطور المحفوظ (او None لو مش معين)"""
    try:
        v = r .get (f'DevGroup:{hmshelp }')
        return int (v ) if v else None
    except Exception :
        return None

def _jk_devgrp_log(why):
    now = time .time ()
    if now - _JK_DEVGRP_LOG .get (why [:60 ],0 )> 600 :
        _JK_DEVGRP_LOG [why [:60 ]]= now
        print (f'[DevGroup] {why }')

def jk_dev_notify(c, text, **kw):
    """يبعت اشعار لجروب المطور فقط. مفيش اي ارسال للخاص. يرجع True لو وصل"""
    gid = jk_dev_group_id ()
    if not gid :
        _jk_devgrp_log ('جروب المطور مش معين، اكتب (وضع مجموعة المطور) جوه الجروب')
        return False
    kw .setdefault ('disable_web_page_preview',True )
    for _try in range (2 ):
        try :
            c .send_message (gid ,text ,**kw )
            return True
        except FloodWait as fw :
            time .sleep (min (int (getattr (fw ,'value',3 ) or 3 ),30 )+1 )
        except Exception as e :
            _jk_devgrp_log (f'فشل الارسال لجروب المطور {gid }: {type (e ).__name__}: {str (e )[:120 ]}')
            return False
    return False

async def jk_dev_notify_async(c, text, **kw):
    gid = jk_dev_group_id ()
    if not gid :
        _jk_devgrp_log ('جروب المطور مش معين، اكتب (وضع مجموعة المطور) جوه الجروب')
        return False
    kw .setdefault ('disable_web_page_preview',True )
    for _try in range (2 ):
        try :
            await c .send_message (gid ,text ,**kw )
            return True
        except FloodWait as fw :
            await asyncio .sleep (min (int (getattr (fw ,'value',3 ) or 3 ),30 )+1 )
        except Exception as e :
            _jk_devgrp_log (f'فشل الارسال لجروب المطور {gid }: {type (e ).__name__}: {str (e )[:120 ]}')
            return False
    return False

def jk_dev_alert(key, title, details, every=900):
    """تنبيه مشاكل (الحساب المساعد وغيره) لجروب المطور، نفس المشكلة مرة كل 15 دقيقة عشان ما يحصلش سبام"""
    try :
        now = time .time ()
        if now - _JK_DEVGRP_ALERT .get (key ,0 )< every :
            return False
        _JK_DEVGRP_ALERT [key ]= now
        return jk_dev_notify (app ,f'{title }\n\n{details }')
    except Exception as e :
        print (f'jk_dev_alert: {e }')
        return False

def isLockCommand (fid :int ,cid :int ,text :str ):
   if not r .hgetall (hmshelp +f"locks-{cid }"):
      return False
   else :
      commands =r .hgetall (hmshelp +f"locks-{cid }")
      if text not in commands :return False
      for command in commands :
         cc =int (commands [command ])
         if command .lower ()in text .lower ():
            print (text )
            print (command )
            if cc ==0 :
               if not gowner_pls (fid ,cid ):
                  return True
               else :
                  return False
            if cc ==1 :
               if not owner_pls (fid ,cid ):
                  return True
               else :
                  return False
            if cc ==2 :
               if not mod_pls (fid ,cid ):
                  return True
               else :
                  return False
            if cc ==3 :
               if not admin_pls (fid ,cid ):
                  return True
               else :
                  return False
            if cc ==4 :
               if not pre_pls (fid ,cid ):
                  return True
               else :
                  return False
