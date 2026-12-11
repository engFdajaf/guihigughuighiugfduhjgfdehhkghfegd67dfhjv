# -*- coding: utf-8 -*-
"""«تم تشغيل بوتك بنجاح» card, posted to the bot's owner in the factory every time ANY bot starts running.

    - تم تشغيل بوتك بنجاح .

    User name : @bot
    DeV : @owner
    Storage group : https://t.me/+...

It hooks runner.start, which every start path goes through (new bot, token refresh, update/restart button, admin restart,
subscription restart, backup restore, factory boot, watchdog). Several starts of one bot within DEDUP_SECONDS give one card.
runner.py itself is untouched (it is a sealed file).
"""
import json
import os
import threading
import time

from . import botapi, config, db, runner, startcheck

CARD_FILE = "storage_card.json"
DEDUP_SECONDS = 300
READY_TIMEOUT = 90
STORAGE_WAIT = 330           # the assistant account builds the storage group a little after boot
_last = {}
_busy = set()
_quiet = set()               # bots whose creation flow posts its own single final message
_lock = threading.Lock()


def quiet_on(bot_id):
    with _lock:
        _quiet.add(bot_id)


def quiet_off(bot_id):
    with _lock:
        _quiet.discard(bot_id)


def wait_link(bot_id, since, timeout=STORAGE_WAIT):
    """Storage-group invite link published by the bot after `since` ('' if none shows up in time)."""
    end = time.time() + timeout
    while time.time() < end and runner.is_running(bot_id):
        card = _read_card(bot_id, since)
        if card:
            return card.get("link") or ""
        time.sleep(0.5)
    return ""


def _card_path(bot_id):
    return os.path.join(runner.inst_dir(bot_id), CARD_FILE)


def _read_card(bot_id, since):
    try:
        with open(_card_path(bot_id), encoding="utf-8") as f:
            data = json.load(f)
        if float(data.get("time") or 0) >= since:
            return data
    except Exception:
        pass
    return None


def _owner_label(uid):
    chat, _ = botapi.call("getChat", {"chat_id": int(uid)})
    username = (chat or {}).get("username")
    return f"@{username}" if username else f"ID: {int(uid)}"


def build_text(bot, storage_link):
    lines = ["- تم تشغيل بوتك بنجاح .", "",
             f"User name : @{bot.get('username') or ''}",
             f"DeV : {_owner_label(bot['owner_id'])}"]
    if storage_link:
        lines.append(f"Storage group : {storage_link}")
    return "\n".join(lines)


def _announce(bot_id, offset, started_at):
    try:
        ok, _ = startcheck.wait_ready(bot_id, offset, READY_TIMEOUT)
        if not ok:
            return                                   # the failure is reported by the existing flows / watchdog
        bot = db.bot(bot_id)
        if not bot or bot.get("banned"):
            return
        link = ""
        if (bot.get("assist_session") or "").strip():
            end = time.time() + STORAGE_WAIT
            while time.time() < end and runner.is_running(bot_id):
                card = _read_card(bot_id, started_at)
                if card:
                    link = card.get("link") or ""
                    break
                time.sleep(0.5)
        with _lock:
            if time.time() - _last.get(bot_id, 0) < DEDUP_SECONDS:
                return
            _last[bot_id] = time.time()
        botapi.call("sendMessage", {"chat_id": int(bot["owner_id"]), "text": build_text(bot, link)})
    except Exception as exc:
        print(f"started_card {bot_id}: {type(exc).__name__}: {exc}", flush=True)
    finally:
        with _lock:
            _busy.discard(bot_id)


_orig_start = runner.start


def start(bot_id):
    was_running = runner.is_running(bot_id)
    offset = startcheck.log_offset(bot_id)
    started_at = time.time()
    ok, why = _orig_start(bot_id)
    if ok and not was_running:
        with _lock:
            fresh = bot_id not in _busy and bot_id not in _quiet
            if fresh:
                _busy.add(bot_id)
        if fresh:
            threading.Thread(target=_announce, args=(bot_id, offset, started_at), daemon=True).start()
    return ok, why


runner.start = start
