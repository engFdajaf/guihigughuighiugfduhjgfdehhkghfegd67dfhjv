# -*- coding: utf-8 -*-
"""اتصال Postgres للمصنع (نفس منطق اتصال البوتات الفرعية، مع بديل Supabase pooler)."""
import re

from . import config

_REGIONS = ("eu-central-1", "eu-west-1", "eu-west-2", "us-east-1",
            "us-west-1", "ap-southeast-1", "sa-east-1")


# ---------------------------------------------------------------- SQLite (التخزين المحلي الافتراضي)
# التخزين الافتراضي بقى ملف SQLite محلي (sqlite://...)، لكن فحص المحادثات والاذاعة والنسخ الاحتياطي ومسح بيانات
# البوت كانت بتتصل بـ psycopg2 على طول، فكانت بتفشل بـ «تعذر قراءة بيانات محادثات البوت من قاعدة البيانات».
# الغلاف ده بيخلي نفس الاستعلامات (placeholders %s و = ANY(%s) و ~ regex) تشتغل على نفس ملف SQLite بتاع البوتات.
_ANY_OR_PARAM = re.compile(r"(\w+)\s*=\s*ANY\(\s*%s\s*\)|(\w+)\s*~\s*%s|%s")


def is_sqlite_url(url=None):
    return str(config.DATABASE_URL if url is None else url).startswith("sqlite://")


def sqlite_path(url=None):
    """نفس طريقة PostgresRedisClient في البوت عشان نفتح نفس الملف بالظبط."""
    import os
    path = str(config.DATABASE_URL if url is None else url)[len("sqlite://"):]
    return path if path.startswith("/") else os.path.abspath(path)


def translate_sql(sql, params=()):
    """psycopg2-style SQL → SQLite: %s→?، col = ANY(%s)→IN (...)، col ~ %s→jk_regexp(col, ?)."""
    params = list(params or ())
    out_params, pos = [], [0]

    def sub(m):
        value = params[pos[0]] if pos[0] < len(params) else None
        pos[0] += 1
        if m.group(1):
            items = list(value or ())
            out_params.extend(items)
            return f"{m.group(1)} IN ({','.join('?' * len(items))})" if items else "1=0"
        out_params.append(value)
        if m.group(2):
            return f"jk_regexp({m.group(2)}, ?)"
        return "?"

    return _ANY_OR_PARAM.sub(sub, sql), tuple(out_params)


class _SqliteCursor:
    def __init__(self, raw):
        self._cur = raw.cursor()
        self.itersize = 0

    def execute(self, sql, params=()):
        sql, params = translate_sql(sql, params)
        self._cur.execute(sql, params)
        return self

    def executemany(self, sql, seq):
        sql, _ = translate_sql(sql, ())
        self._cur.executemany(sql, seq)
        return self

    def fetchone(self):
        return self._cur.fetchone()

    def fetchall(self):
        return self._cur.fetchall()

    def fetchmany(self, size=None):
        return self._cur.fetchmany(size or 100)

    def __iter__(self):
        return iter(self._cur)

    @property
    def rowcount(self):
        return self._cur.rowcount

    def close(self):
        try:
            self._cur.close()
        except Exception:
            pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False


class SqliteConn:
    """واجهة شبيهة بـ psycopg2.connection فوق sqlite3 (للقراءة/الكتابة البسيطة اللي المصنع محتاجها)."""
    closed = 0

    def __init__(self, path, timeout=30):
        import sqlite3

        def _regexp(value, pattern):
            try:
                return 1 if re.search(pattern, str(value)) else 0
            except Exception:
                return 0

        self._raw = sqlite3.connect(path, timeout=timeout, check_same_thread=False)
        self._raw.execute("PRAGMA busy_timeout=30000")
        self._raw.create_function("jk_regexp", 2, _regexp)

    def cursor(self, name=None, **_kw):
        return _SqliteCursor(self._raw)

    def set_session(self, *a, **kw):
        return None

    def commit(self):
        self._raw.commit()

    def rollback(self):
        self._raw.rollback()

    def close(self):
        self.closed = 1
        try:
            self._raw.close()
        except Exception:
            pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, *_):
        if exc_type is None:
            self.commit()
        else:
            self.rollback()
        return False


def connect(timeout=8):
    if is_sqlite_url():
        return SqliteConn(sqlite_path(), timeout=max(timeout, 10))
    import psycopg2
    try:
        return psycopg2.connect(config.DATABASE_URL, connect_timeout=timeout)
    except psycopg2.OperationalError:
        match = re.match(r"^postgresql://([^:]+):([^@]+)@db\.([a-zA-Z0-9_-]+)\.supabase\.co:?\d*/(.*)$",
                         config.DATABASE_URL)
        if not match:
            raise
        user, password, ref, dbname = match.groups()
        pool_user = f"{user}.{ref}" if "." not in user else user
        last = None
        for region in _REGIONS:
            try:
                return psycopg2.connect(
                    f"postgresql://{pool_user}:{password}@aws-0-{region}.pooler.supabase.com:6543/{dbname}",
                    connect_timeout=timeout)
            except Exception as exc:
                last = exc
        raise last
