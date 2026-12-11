# -*- coding: utf-8 -*-
"""Run one isolated child bot: python run_bot.py <instance-directory>"""
import glob
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

HEAL_ENV = "JK_SESSION_HEALED"
# Telegram refused the saved login of this bot (token regenerated, session terminated, copied session file...).
# A fresh login with the bot token fixes all of these, so the stale session file is simply thrown away.
SESSION_ERRORS = {"SessionRevoked", "SessionExpired", "AuthKeyUnregistered", "AuthKeyInvalid", "AuthKeyDuplicated"}
SESSION_MARKS = ("SESSION_REVOKED", "SESSION_EXPIRED", "AUTH_KEY_UNREGISTERED", "AUTH_KEY_INVALID", "AUTH_KEY_DUPLICATED")


def is_session_error(exc):
    """True if exc, or anything it was raised from/while handling, is a stale-session error."""
    seen = 0
    while exc is not None and seen < 10:
        if type(exc).__name__ in SESSION_ERRORS or any(mark in str(exc) for mark in SESSION_MARKS):
            return True
        exc = exc.__cause__ or exc.__context__
        seen += 1
    return False


def purge_sessions(bot_id, instance_dir):
    """Delete this bot's saved Telegram session files; returns how many files were removed."""
    removed = 0
    for folder in {ROOT, instance_dir, os.getcwd()}:
        for path in glob.glob(os.path.join(glob.escape(folder), f"{bot_id}r3d.session*")):
            try:
                os.remove(path)
                removed += 1
            except OSError:
                pass
    return removed


FLOOD_ENV = "JK_FLOOD_RETRIES"


def flood_wait_seconds(exc):
    """Seconds Telegram asked us to wait (FloodWait), or 0 if exc is not a flood wait."""
    seen = 0
    while exc is not None and seen < 10:
        if type(exc).__name__ in ("FloodWait", "SlowmodeWait"):
            try:
                return int(getattr(exc, "value", 0) or 0)
            except (TypeError, ValueError):
                return 0
        exc = exc.__cause__ or exc.__context__
        seen += 1
    return 0


def _bot_id(config_path):
    try:
        with open(config_path, encoding="utf-8") as f:
            cfg = json.load(f)
        return str(cfg.get("bot_id") or str(cfg.get("token", "")).split(":")[0])
    except Exception:
        return ""


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python run_bot.py <instance-directory>")
    instance_dir = os.path.abspath(sys.argv[1])
    config_path = os.path.join(instance_dir, "instance.json")
    if not os.path.isfile(config_path):
        raise SystemExit("instance.json is missing")
    from bot.loader import run
    try:
        run(config_path)
    except Exception as exc:
        bot_id = _bot_id(config_path)
        if bot_id and os.environ.get(HEAL_ENV) != "1" and is_session_error(exc):
            removed = purge_sessions(bot_id, instance_dir)
            print(f"الجلسة المحفوظة اتلغت من تيليجرام ({type(exc).__name__}) - مسحت {removed} ملف جلسة "
                  "وبعيد تسجيل الدخول بالتوكن من جديد.", flush=True)
            os.environ[HEAL_ENV] = "1"      # one retry only: a revoked *token* must not loop forever
            os.execv(sys.executable, [sys.executable, os.path.abspath(__file__), instance_dir])
        wait = flood_wait_seconds(exc)
        tries = int(os.environ.get(FLOOD_ENV) or 0)
        if 0 < wait <= 900 and tries < 3:
            print(f"تيليجرام طلب انتظار {wait} ثانية (FloodWait) - هستنى وأعيد المحاولة تلقائي.", flush=True)
            time.sleep(wait + 1)
            os.environ[FLOOD_ENV] = str(tries + 1)
            os.execv(sys.executable, [sys.executable, os.path.abspath(__file__), instance_dir])
        raise


if __name__ == "__main__":
    main()
