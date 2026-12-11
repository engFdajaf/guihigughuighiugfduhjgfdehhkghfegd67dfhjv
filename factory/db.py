# -*- coding: utf-8 -*-
"""قاعدة بيانات المصنع (SQLite) — مستخدمين، بوتات، اشتراكات، أكواد، طلبات دفع، إعدادات"""
import sqlite3, threading, time, json, secrets, os
from . import config
from .plans import DEFAULT_PLANS

_lock = threading.RLock()
_conn = sqlite3.connect(config.DB_PATH, check_same_thread=False)
_conn.row_factory = sqlite3.Row
_conn_path = os.path.abspath(config.DB_PATH)
# سرعة: WAL + synchronous=NORMAL بيخلوا كل commit أسرع بكتير (من غير fsync كامل)
for _pragma in ("PRAGMA journal_mode=WAL", "PRAGMA synchronous=NORMAL", "PRAGMA temp_store=MEMORY",
                "PRAGMA cache_size=-16000", "PRAGMA busy_timeout=5000"):
    try:
        _conn.execute(_pragma)
    except sqlite3.Error:
        pass
_SEEN_USERS = {}   # id -> (name, username): مفيش كتابة في القاعدة لو مفيش تغيير

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT, username TEXT, banned INTEGER DEFAULT 0, joined REAL);
CREATE TABLE IF NOT EXISTS bots(
  bot_id INTEGER PRIMARY KEY, owner_id INTEGER, token TEXT, username TEXT, name TEXT,
  status TEXT DEFAULT 'active', groups_override TEXT, created REAL, note TEXT,
  banned INTEGER DEFAULT 0, force_paid INTEGER DEFAULT 0, protected INTEGER DEFAULT 0,
  assist_session TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS subs(user_id INTEGER PRIMARY KEY, plan TEXT, expires_at REAL, started REAL);
CREATE TABLE IF NOT EXISTS plans(id TEXT PRIMARY KEY, name TEXT, price REAL, days INTEGER, max_bots INTEGER, groups TEXT, active INTEGER DEFAULT 1, sort INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS codes(code TEXT PRIMARY KEY, plan TEXT, days INTEGER, used_by INTEGER, used_at REAL, created REAL);
CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY, v TEXT);
CREATE TABLE IF NOT EXISTS admins(user_id INTEGER PRIMARY KEY, added REAL);
"""

# أعمدة اتضافت بعد النسخة الاولى من الجدول — بنحاول نضيفها، لو موجودة بنتجاهل الخطأ
MIGRATIONS = [
    "ALTER TABLE bots ADD COLUMN banned INTEGER DEFAULT 0",
    "ALTER TABLE bots ADD COLUMN force_paid INTEGER DEFAULT 0",
    "ALTER TABLE bots ADD COLUMN protected INTEGER DEFAULT 0",
    "ALTER TABLE bots ADD COLUMN assist_session TEXT DEFAULT ''",
]


def q(sql, args=()):
    with _lock:
        return [dict(r) for r in _conn.execute(sql, args).fetchall()]


def one(sql, args=()):
    rows = q(sql, args)
    return rows[0] if rows else None


def x(sql, args=()):
    with _lock:
        cur = _conn.execute(sql, args)
        _conn.commit()
        _cache_clear()
        return cur.lastrowid


# ---- كاش قراءة قصير: الاعدادات/الحظر/المطورين/الباقات بتتسأل مع كل رسالة، فمنقراها من الذاكرة.
# اي كتابة في المصنع بتمسح الكاش كله فورا (فمفيش بيانات قديمة)، والـ TTL القصير بيغطي الكتابة من عمليات تانية.
_CACHE_TTL = 2.0
_CACHE = {}
_MISS = object()


def _cache_clear():
    _CACHE.clear()


def _cached(key, loader):
    now = time.monotonic()
    hit = _CACHE.get(key)
    if hit is not None and hit[0] > now:
        return hit[1]
    value = loader()
    if len(_CACHE) > 5000:
        _CACHE.clear()
    _CACHE[key] = (now + _CACHE_TTL, value)
    return value


def init():
    global _conn, _conn_path
    with _lock:
        # Some deployments switch the data directory before startup (and the
        # factory test runner does the same).  Do not keep writing to the old
        # SQLite connection after config.DB_PATH changes.
        wanted_path = os.path.abspath(config.DB_PATH)
        if wanted_path != _conn_path:
            try:
                _conn.close()
            except Exception:
                pass
            _conn = sqlite3.connect(wanted_path, check_same_thread=False)
            _conn.row_factory = sqlite3.Row
            _conn_path = wanted_path
            for _pragma in ("PRAGMA journal_mode=WAL", "PRAGMA synchronous=NORMAL",
                            "PRAGMA temp_store=MEMORY", "PRAGMA cache_size=-16000",
                            "PRAGMA busy_timeout=5000"):
                try:
                    _conn.execute(_pragma)
                except sqlite3.Error:
                    pass
        _conn.executescript(SCHEMA)
        _conn.commit()
        for m in MIGRATIONS:
            try:
                _conn.execute(m)
                _conn.commit()
            except sqlite3.OperationalError:
                pass  # العمود موجود بالفعل
    try:
        os.chmod(config.DB_PATH, 0o600)
    except OSError:
        pass
    # لو قاعدة بيانات قديمة فيها باقات زيادة (اساسية/احترافية/VIP) بنشيلها ونسيب مجاني/مدفوع بس
    known = {pid for pid, *_ in DEFAULT_PLANS}
    for i, (pid, name, price, days, mb, groups) in enumerate(DEFAULT_PLANS):
        if plan(pid):
            x("UPDATE plans SET groups=? WHERE id=?", (json.dumps(groups), pid))
            continue  # متعملهاش overwrite لسعر/مدة عدّلها الادمن
        x("INSERT INTO plans(id,name,price,days,max_bots,groups,active,sort) VALUES(?,?,?,?,?,?,1,?)",
          (pid, name, price, days, mb, json.dumps(groups), i))
    for r in q("SELECT id FROM plans"):
        if r["id"] not in known:
            x("UPDATE plans SET active=0 WHERE id=?", (r["id"],))
    if get("mode") is None:
        put("mode", config.DEFAULT_MODE)
    # ترحيل لمرة واحدة: القواعد القديمة كانت متخزنة "paid" فكان الصانع بيرفض أي مستخدم.
    # بعد كده الادمن يقدر يغير الوضع من لوحة المصنع عادي.
    if get("mode_migrated_v2") != "1":
        put("mode", config.DEFAULT_MODE)
        put("maker_enabled", "1")
        put("mode_migrated_v2", "1")
    # ترحيل لمرة واحدة: «تفعيل/تعطيل الاشتراك» اتشالوا وبقى «تفعيل/تعطيل الصانع» هو المفتاح الوحيد،
    # فالمصنع بيفضل على الوضع المجاني (تعطيل الصانع بيمنع التصنيع من غير ما يوقف بوتات شغالة).
    if get("mode_unified_v3") != "1":
        put("mode", "free")
        put("mode_unified_v3", "1")
    # قاعدة فاضية (فولدر data اتمسح/اتبدل) + نسخة سحابية = استرجاع السجل قبل ما البوتات تتشغل
    try:
        from . import mirror
        mirror.restore_if_fresh()
    except Exception as exc:
        print(f"mirror restore: {type(exc).__name__}: {exc}", flush=True)
    try:
        from . import assets_sync
        assets_sync.restore()
    except Exception as exc:
        print(f"assets restore: {type(exc).__name__}: {exc}", flush=True)
    _repair_legacy_channel_settings()


def _channel_key(value):
    """Normalize public Telegram channel values for legacy-setting checks."""
    text = str(value or "").strip().rstrip("/")
    for prefix in ("https://t.me/", "http://t.me/", "t.me/"):
        if text.lower().startswith(prefix):
            text = text[len(prefix):]
            break
    return text.lstrip("@").split("?", 1)[0].lower()


def _repair_legacy_channel_settings():
    """Move the retired VIP_C20 source/subscription channel to the current source channel (T4_4C).

    Factory data restored from the cloud mirror (or an older install) may still hold the
    old channel in source_channel_url and force_sub_channel, which every newly started child
    bot would inherit.  Only the known legacy value is migrated; an intentionally configured
    custom channel is kept.
    """
    legacy = {"vip_c20"}
    current = "https://t.me/T4_4C"
    changed = False
    source = str(get("source_channel_url", "") or "").strip()
    if _channel_key(source) in legacy:
        put("source_channel_url", current)
        changed = True
    forced = str(get("force_sub_channel", "") or "").strip()
    if _channel_key(forced) in legacy:
        put("force_sub_channel", current)
        changed = True
    if changed:
        print(f"factory channel migration: replaced legacy VIP_C20 with {current}", flush=True)


def get(k, default=None):
    v = _cached(("get", k), lambda: (lambda r: r["v"] if r else _MISS)(one("SELECT v FROM settings WHERE k=?", (k,))))
    return default if v is _MISS else v


def put(k, v):
    x("INSERT INTO settings(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (k, str(v)))


# ---------------- users
def touch_user(u):
    if is_banned(u.id):
        return                       # المحظور: مفيش تسجيل لاسمه/يوزره
    name, username = u.first_name or "", u.username or ""
    if _SEEN_USERS.get(u.id) == (name, username):
        return
    if len(_SEEN_USERS) > 50000:
        _SEEN_USERS.clear()
    _SEEN_USERS[u.id] = (name, username)
    x("""INSERT INTO users(id,name,username,joined) VALUES(?,?,?,?)
        ON CONFLICT(id) DO UPDATE SET name=excluded.name, username=excluded.username
        WHERE users.name IS NOT excluded.name OR users.username IS NOT excluded.username""",
      (u.id, name, username, time.time()))


def is_banned(uid):
    return _cached(("banned", uid), lambda: (lambda r: bool(r and r["banned"]))(one("SELECT banned FROM users WHERE id=?", (uid,))))


# ---------------- plans / subs
def plan(pid):
    r = _cached(("plan", pid), lambda: one("SELECT * FROM plans WHERE id=?", (pid,)))
    return dict(r) if r else None


def plans(active_only=True):
    return q("SELECT * FROM plans" + (" WHERE active=1" if active_only else "") + " ORDER BY sort")


def mode():
    return get("mode", "paid")


def _sub_row(uid):
    r = _cached(("sub", uid), lambda: one("SELECT * FROM subs WHERE user_id=?", (uid,)))
    return dict(r) if r else None


def active_sub(uid):
    s = _sub_row(uid)
    if s and s["expires_at"] and s["expires_at"] > time.time():
        return s
    return None


def effective_plan(uid):
    """الباقة الفعلية للمستخدم دلوقتي: اشتراك فعال، أو المجانية لو المصنع مجاني، أو None"""
    s = active_sub(uid)
    if s:
        p = plan(s["plan"])
        if p:
            return p
    # كان عنده اشتراك مدفوع وخلص: بوته يتوقف لحد التجديد (حتى لو المصنع مجاني)
    old = _sub_row(uid)
    if old and old["expires_at"]:
        return None
    if mode() == "free":
        return plan("free")
    return None


def grant(uid, plan_id, days):
    p = plan(plan_id)
    now = time.time()
    s = one("SELECT * FROM subs WHERE user_id=?", (uid,))
    base = now
    if s and s["plan"] == plan_id and s["expires_at"] and s["expires_at"] > now:
        base = s["expires_at"]           # تجديد لنفس الباقة = تمديد
    exp = base + days * 86400
    x("INSERT INTO subs(user_id,plan,expires_at,started) VALUES(?,?,?,?) ON CONFLICT(user_id) DO UPDATE SET plan=excluded.plan, expires_at=excluded.expires_at",
      (uid, plan_id, exp, now))
    return exp


def revoke(uid):
    x("DELETE FROM subs WHERE user_id=?", (uid,))


# ---------------- bots
def user_bots(uid):
    return q("SELECT * FROM bots WHERE owner_id=? AND status NOT IN ('deleted','invalid') ORDER BY created", (uid,))


def bot(bot_id):
    return one("SELECT * FROM bots WHERE bot_id=?", (bot_id,))


def find_bot(ident):
    """يلاقي بوت بالتوكن او بالمعرف (يوزرنيم، بـ @ او من غيرها)"""
    ident = str(ident).strip()
    if ":" in ident and "@" not in ident:
        return one("SELECT * FROM bots WHERE token=? AND status!='deleted'", (ident,))
    return one("SELECT * FROM bots WHERE username=? COLLATE NOCASE AND status!='deleted'", (ident.lstrip("@"),))


def new_code():
    return "JF-" + secrets.token_hex(2).upper() + "-" + secrets.token_hex(2).upper() + "-" + secrets.token_hex(2).upper()


# ---------------- مطورين المصنع (أدمنز يتعينوا من المبرمج، بيشوفوا لوحة المصنع)
def add_dev(uid):
    x("INSERT OR IGNORE INTO admins(user_id,added) VALUES(?,?)", (uid, time.time()))


def remove_dev(uid):
    x("DELETE FROM admins WHERE user_id=?", (uid,))


def devs():
    return list(_cached(("devs",), lambda: tuple(r["user_id"] for r in q("SELECT user_id FROM admins ORDER BY added"))))


def admin_ids():
    return set(devs()) | {config.PROGRAMMER_ID}
