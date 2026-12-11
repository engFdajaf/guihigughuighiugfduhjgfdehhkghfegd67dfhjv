# -*- coding: utf-8 -*-
"""Local factory-owned Telegram membership verifier for child bots.

The factory token never leaves this process. Child bots call a loopback-only,
per-process authenticated endpoint; only a boolean membership result is returned.
"""
import hmac
import json
import os
import re
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, unquote
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from . import config, db


class _QuietServer(ThreadingHTTPServer):
    """A child bot that already gave up (timeout) closes the socket before we answer: that is not an error."""

    def handle_error(self, request, client_address):
        import sys
        if isinstance(sys.exc_info()[1], (BrokenPipeError, ConnectionResetError, ConnectionAbortedError)):
            return
        super().handle_error(request, client_address)


_LOG_LOCK = threading.Lock()
_LOG_SEEN = {}                   # reason -> [last printed monotonic time, suppressed count]
_LOG_EVERY = 60.0
_TOKEN_RE = re.compile(r"\d{6,}:[A-Za-z0-9_-]{20,}")


def _log_failure(exc):
    """One readable line per distinct failure reason (at most once a minute), never with a token."""
    import time
    reason = f"{type(exc).__name__}: {_TOKEN_RE.sub('<token>', str(exc))[:120]}".rstrip(": ")
    now = time.monotonic()
    with _LOG_LOCK:
        entry = _LOG_SEEN.get(reason)
        if entry and now - entry[0] < _LOG_EVERY:
            entry[1] += 1
            return
        extra = entry[1] if entry else 0
        _LOG_SEEN[reason] = [now, 0]
        if len(_LOG_SEEN) > 200:
            _LOG_SEEN.clear()
    more = f" (+{extra} مرة مكررة)" if extra else ""
    print(f"factory fsub verifier: {reason}{more}", flush=True)

_lock = threading.Lock()
_server = None
_thread = None
_secret = None
_endpoint = None
_membership_cache = {}
_membership_cache_lock = threading.Lock()
_MEMBERSHIP_CACHE_TTL = 3        # non-member: re-check fast right after they join
_MEMBERSHIP_OK_TTL = 30          # member: no need to ask Telegram on every message (plain chat messages)
_FRESH_REUSE = 1.5               # a command re-asks Telegram, except for a user checked in the last 1.5s
_telegram_slots = threading.BoundedSemaphore(32)
_last_member_ok = {}             # (channel, user) -> monotonic time Telegram last CONFIRMED membership
_STALE_GRACE = 3600              # if Telegram is briefly unreachable, a user confirmed < 1h ago keeps access
_TOTAL_BUDGET = 6.5                # seconds for all tries together (< the child bot's 8s timeout)
_ATTEMPT_TIMEOUT = 2.5            # seconds per try, so all tries fit inside _TOTAL_BUDGET
_TELEGRAM_TRIES = 3              # transient failures (429 / 5xx / timeout) are retried before giving up


def normalize_channel(value):
    """Normalize public Telegram usernames and numeric channel IDs."""
    raw = str(value or "").strip()
    if not raw:
        return ""
    if raw.startswith("https://") or raw.startswith("http://"):
        parsed = urlparse(raw)
        host = (parsed.hostname or "").lower()
        if host not in {"t.me", "www.t.me", "telegram.me", "www.telegram.me"}:
            return ""
        path = unquote(parsed.path).strip("/")
        if not path or path.startswith("+") or path.startswith("joinchat/"):
            return ""
        raw = path.split("/", 1)[0]
    if raw.startswith("@"): 
        raw = raw[1:]
    if re.fullmatch(r"-100\d{5,}", raw):
        return raw
    if re.fullmatch(r"[A-Za-z0-9_]{5,32}", raw):
        return "@" + raw.lower()
    return ""


def _active_request(channel, plan):
    if db.get("force_sub_enabled") != "1":
        return False
    scope = str(db.get("force_sub_scope", "free") or "free").strip().lower()
    if plan not in {"free", "paid"} or plan != scope:
        return False
    configured = normalize_channel(db.get("force_sub_channel", ""))
    requested = normalize_channel(channel)
    if not configured or not requested:
        # Active but unresolvable settings must fail closed, not disable the gate.
        raise ValueError("factory subscription channel is not a public username or numeric ID")
    if configured != requested:
        raise ValueError("request channel does not match the active factory channel")
    return True


_NOT_MEMBER_HINTS = ("user not found", "member not found", "participant_id_invalid", "user_not_participant",
                     "wrong user_id", "user_id_invalid", "invalid user_id")
_SETUP_HINTS = ("chat not found", "member list is inaccessible", "chat_admin_required",
                "not enough rights", "bot is not a member", "forbidden", "channel_private")
_last_alert = 0.0


class SetupError(RuntimeError):
    """The factory bot cannot see the channel (usually: it is not an admin there)."""


def last_error():
    """Last verifier problem as (unix_time, text) or None - shown by the admin check command."""
    try:
        raw = db.get("fsub_last_error", "") or ""
        data = json.loads(raw) if raw else None
        return (float(data["t"]), str(data["msg"])) if data else None
    except Exception:
        return None


def _record_error(msg):
    """Remember the problem and tell the source programmer at most once every 30 minutes."""
    global _last_alert
    import time
    try:
        db.put("fsub_last_error", json.dumps({"t": time.time(), "msg": msg}, ensure_ascii=False))
    except Exception:
        pass
    now = time.time()
    # The throttle is stored in the database: a server restart must not repeat the same warning.
    # The same problem is reported at most every 6 hours, a different problem every 30 minutes.
    sig = re.sub(r"\d+", "#", str(msg or ""))[:120]
    try:
        saved = json.loads(db.get("fsub_last_alert", "") or "{}")
        saved_t = float(saved.get("t") or 0)
        saved_sig = str(saved.get("sig") or "")
    except Exception:
        saved_t, saved_sig = 0.0, ""
    last = max(_last_alert, saved_t)
    if now - last < (6 * 3600 if sig == saved_sig else 1800):
        return
    _last_alert = now
    try:
        db.put("fsub_last_alert", json.dumps({"t": now, "sig": sig}, ensure_ascii=False))
    except Exception:
        pass
    try:
        from . import runner
        runner.notify(config.PROGRAMMER_ID,
                      "⚠️ الاشتراك الاجباري: المصنع مش قادر يتحقق من اشتراك المستخدمين.\n"
                      f"السبب: {msg}\n"
                      "الحل: ضيف بوت المصنع نفسه مشرف في قناة الاشتراك (مرة واحدة)، "
                      "وبعدها اكتب: فحص الاشتراك الاجباري")
    except Exception:
        pass


def _telegram_error_text(exc):
    """Telegram's `description` field from a 4xx reply, lower-cased; never contains the token."""
    try:
        if isinstance(exc, HTTPError):
            return str(json.loads(exc.read(4096).decode("utf-8")).get("description") or "").lower()
    except Exception:
        pass
    return ""


def _retry_after(exc):
    """Seconds Telegram asks us to wait on a 429 (capped), else 0."""
    try:
        data = json.loads(exc.read(4096).decode("utf-8"))
        return min(float((data.get("parameters") or {}).get("retry_after") or 1), 2.0)
    except Exception:
        return 1.0


def _ask_telegram(req):
    """POST getChatMember with retries for transient problems; returns the decoded reply.

    "user not in channel" answers are turned into a normal {"status": "left"} result. Setup problems (bot is
    not an admin of the channel) raise SetupError at once. 429 / 5xx / timeouts are retried a few times."""
    import time
    last = None
    started = time.monotonic()
    for attempt in range(_TELEGRAM_TRIES):
        # The child bot waits 8s for our answer; stay inside that, otherwise it has hung up (Broken pipe).
        remaining = _TOTAL_BUDGET - (time.monotonic() - started)
        if remaining <= 0.5:
            break
        wait = 0.3 * (attempt + 1)
        if not _telegram_slots.acquire(timeout=min(2.0, remaining)):
            last = RuntimeError("factory membership verifier is busy")
            continue
        try:
            with urlopen(req, timeout=min(_ATTEMPT_TIMEOUT, max(1.0, remaining - 0.3))) as response:
                result = json.loads(response.read(65536).decode("utf-8"))
            if result.get("ok"):
                return result
            last = RuntimeError("Telegram membership lookup failed")
        except HTTPError as exc:
            text = _telegram_error_text(exc) if exc.code != 429 else ""
            if any(hint in text for hint in _NOT_MEMBER_HINTS):
                return {"ok": True, "result": {"status": "left"}}
            if exc.code == 429:
                last = RuntimeError("Telegram HTTP 429")
                wait = _retry_after(exc)
            elif exc.code >= 500:
                last = RuntimeError(f"Telegram HTTP {exc.code}")
                wait = 0.3 * (attempt + 1)
            else:
                if any(hint in text for hint in _SETUP_HINTS) or exc.code == 403:
                    _record_error(text or f"HTTP {exc.code}")
                    raise SetupError(text or f"HTTP {exc.code}") from None
                raise RuntimeError(f"Telegram HTTP {exc.code}: {text[:80]}".rstrip(": ")) from None
        except Exception as exc:               # timeout, connection reset, DNS ...
            last = RuntimeError(type(exc).__name__)
        finally:
            try:
                _telegram_slots.release()
            except ValueError:
                pass
        if attempt < _TELEGRAM_TRIES - 1:
            time.sleep(max(0.0, min(wait, _TOTAL_BUDGET - (time.monotonic() - started) - 0.5)))
    raise last or RuntimeError("Telegram membership lookup failed")


def _telegram_member(channel, user_id, fresh=False):
    """Membership of user_id in channel. fresh=True (a command / private message) skips the cached answer so
    a user who just left - or just joined - is recognised immediately, like the classic bots do."""
    import time
    cache_key = (str(channel), int(user_id))
    now = time.monotonic()
    with _membership_cache_lock:
        cached = _membership_cache.get(cache_key)
        if cached:
            if fresh:
                if len(cached) > 2 and now - cached[2] < _FRESH_REUSE:
                    return cached[1]
            elif cached[0] > now:
                return cached[1]
    token = str(config.FACTORY_TOKEN or "")
    if not token:
        raise RuntimeError("factory verifier is not configured")
    body = f"chat_id={channel}&user_id={int(user_id)}".encode("utf-8")
    req = Request(
        f"https://api.telegram.org/bot{token}/getChatMember",
        data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        result = _ask_telegram(req)
    except SetupError:
        raise
    except Exception:
        # Telegram could not be reached / rate-limited even after retries. This is NOT proof that the user
        # left, so a user we confirmed as a member within the last hour keeps access. A user never confirmed
        # (or confirmed longer ago) still fails closed. A confirmed "left" never reaches this branch.
        with _membership_cache_lock:
            seen = _last_member_ok.get(cache_key)
        if seen is not None and now - seen < _STALE_GRACE:
            print("factory fsub verifier: Telegram unreachable, kept confirmed member", flush=True)
            return True
        raise
    member = result.get("result") or {}
    status = member.get("status")
    if status in {"creator", "administrator", "member"}:
        is_member = True
    elif status == "restricted":
        is_member = bool(member.get("is_member"))
    else:
        is_member = False
    with _membership_cache_lock:
        if len(_membership_cache) > 10000:
            _membership_cache.clear()
        _membership_cache[cache_key] = (now + (_MEMBERSHIP_OK_TTL if is_member else _MEMBERSHIP_CACHE_TTL), is_member, now)
        if is_member:
            if len(_last_member_ok) > 20000:
                _last_member_ok.clear()
            _last_member_ok[cache_key] = now
        else:
            _last_member_ok.pop(cache_key, None)      # confirmed left -> no grace
    return is_member


def verify_payload(payload):
    """Return active/member, keeping API and credentials inside the factory."""
    channel = str(payload.get("channel") or "")
    user_id = int(payload.get("user_id") or 0)
    plan = str(payload.get("plan") or "")
    bot_id = str(payload.get("bot_id") or "")
    if user_id <= 0 or len(channel) > 256 or not bot_id.isdigit():
        raise ValueError("invalid verification request")
    if not _active_request(channel, plan):
        return {"ok": True, "active": False, "member": True}
    bot = db.one("SELECT status, banned FROM bots WHERE bot_id=?", (int(bot_id),))
    if not bot or bot.get("status") != "active" or bot.get("banned"):
        return {"ok": True, "active": False, "member": True}
    fresh = payload.get("fresh") is True
    member = _telegram_member(channel, user_id, fresh=True) if fresh else _telegram_member(channel, user_id)
    return {"ok": True, "active": True, "member": member}


def endpoint():
    """Start the localhost-only verifier once and return its URL and shared key."""
    global _server, _thread, _secret, _endpoint
    with _lock:
        if _server is not None:
            return {"url": _endpoint, "key": _secret}
        state_path = os.path.join(config.DATA_DIR, "factory_fsub_proxy.json")
        saved_port = 0
        try:
            with open(state_path, encoding="utf-8") as f:
                saved = json.load(f)
            saved_port = int(saved.get("port") or 0)
            _secret = str(saved.get("key") or "")
        except (OSError, ValueError, json.JSONDecodeError):
            _secret = ""
        if not _secret:
            _secret = secrets.token_urlsafe(32)

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, _format, *_args):
                return

            def _send(self, status, body):
                raw = json.dumps(body, separators=(",", ":")).encode("utf-8")
                try:
                    self.send_response(status)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.send_header("Content-Length", str(len(raw)))
                    self.send_header("Cache-Control", "no-store")
                    self.end_headers()
                    self.wfile.write(raw)
                except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                    pass            # the child bot already closed the connection

            def do_POST(self):
                if self.path != "/check":
                    return self._send(404, {"ok": False})
                supplied = self.headers.get("X-Factory-FSub-Key", "")
                if not hmac.compare_digest(supplied, _secret or ""):
                    return self._send(403, {"ok": False})
                try:
                    length = int(self.headers.get("Content-Length", "0"))
                    if length <= 0 or length > 8192:
                        raise ValueError("invalid request length")
                    payload = json.loads(self.rfile.read(length).decode("utf-8"))
                    result = verify_payload(payload)
                    return self._send(200, result)
                except Exception as exc:
                    # Do not expose Telegram error details or token-bearing request URLs.
                    _log_failure(exc)
                    return self._send(503, {"ok": False})

        try:
            _server = _QuietServer(("127.0.0.1", saved_port), Handler)
        except OSError:
            if not saved_port:
                raise
            # Keep the factory available if a stale port is occupied; new child configs
            # use this replacement endpoint, while old ones fail closed until restarted.
            _server = _QuietServer(("127.0.0.1", 0), Handler)
        _server.daemon_threads = True
        _endpoint = f"http://127.0.0.1:{_server.server_port}/check"
        try:
            os.makedirs(os.path.dirname(state_path), exist_ok=True)
            temp_path = state_path + ".tmp"
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump({"port": _server.server_port, "key": _secret}, f)
            os.chmod(temp_path, 0o600)
            os.replace(temp_path, state_path)
        except OSError as exc:
            _server.server_close()
            _server = None
            raise RuntimeError("could not persist factory verifier state") from exc
        _thread = threading.Thread(target=_server.serve_forever, name="factory-fsub-verifier", daemon=True)
        _thread.start()
        return {"url": _endpoint, "key": _secret}
