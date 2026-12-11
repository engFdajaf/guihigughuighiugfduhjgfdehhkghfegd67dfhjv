# -*- coding: utf-8 -*-
"""Fixed source identity and hash checks for factory-protected files."""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROGRAMMER_ID = 8545203357
SOURCE_DEV_NAME = "ᒍ O K ᗴ ᖇ"
SOURCE_DEV_URL = "https://t.me/V_SA0"
SOURCE_CHANNEL_URL = "https://t.me/T4_4C"
SOURCE_GROUP_URL = "https://t.me/csszr"
SOURCE_CAPTION = "✪ THE BEST SOURCE ON TELEGRAM"
LOCKED_FILES = (
    "bot/rights_guard.py",
    "bot/hooks.py",
    "bot/loader.py",
    "bot/parts/06_fun.py",
    "bot/parts/07_games.py",
    "bot/parts/00_core.py",
    "bot/parts/11_ranks_welcome.py",
    "bot/parts/12_source_identity.py",
    "bot/parts/13_assistant_player.py",
    "bot/parts/18_moderator_addons.py",
    "bot/parts/21_source_programmer.py",
    "bot/parts/22_factory_panel.py",
    "factory/config.py",
    "factory/app.py",
    "factory/runner.py",
    "factory/handlers/source_assets.py",
    "factory/handlers/source_info.py",
    "run_factory.py",
)
LOCK_PATH = os.path.join(ROOT, "bot", "rights.lock")


def _hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def seal():
    """Regenerate the local integrity manifest after a source-programmer edit."""
    try:
        hashes = {name: _hash(os.path.join(ROOT, name)) for name in LOCKED_FILES}
        with open(LOCK_PATH, "w", encoding="utf-8") as f:
            json.dump({"algorithm": "sha256", "files": hashes}, f, indent=2)
            f.write("\n")
        return True
    except OSError as e:
        print(f"rights seal failed: {e}", file=sys.stderr)
        return False


def verify(fatal=True):
    try:
        with open(LOCK_PATH, encoding="utf-8") as f:
            lock = json.load(f)
        expected = lock.get("files", {})
        if lock.get("algorithm") != "sha256" or set(expected) != set(LOCKED_FILES):
            raise ValueError("rights manifest does not match the protected file list")
        valid = all(_hash(os.path.join(ROOT, name)) == expected.get(name) for name in LOCKED_FILES)
    except (OSError, ValueError, json.JSONDecodeError) as e:
        valid = False
        reason = str(e)
    else:
        reason = "one or more protected source files changed"
    if not valid and fatal:
        raise SystemExit(f"حقوق السورس غير سليمة: {reason}")
    return valid
