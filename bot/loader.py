# -*- coding: utf-8 -*-
"""Load the modular bot in order while preserving its legacy shared globals."""
import json
import os
import threading
import time

from . import rights_guard

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOT_DIR = os.path.dirname(os.path.abspath(__file__))


def check_all():
    """Compile every module without importing credentials or starting Telegram clients."""
    import py_compile

    manifest_path = os.path.join(BOT_DIR, "manifest.json")
    with open(manifest_path, encoding="utf-8") as f:
        manifest = json.load(f)
    count = 0
    for item in manifest:
        path = os.path.join(BOT_DIR, item["file"])
        if not os.path.isfile(path):
            raise FileNotFoundError(path)
        py_compile.compile(path, doraise=True)
        count += 1
    return count


def _read_config(config_path):
    with open(config_path, encoding="utf-8") as f:
        cfg = json.load(f)
    required = ("token", "owner_id", "api_id", "api_hash", "dsn")
    missing = [key for key in required if not cfg.get(key)]
    if missing:
        raise ValueError("instance.json is missing required settings: " + ", ".join(missing))
    return cfg


def _compiled(path):
    """code object للجزء: متخزن في bot/.codecache بمفتاح sha1 للمصدر + نسخة بايثون، فالتشغيل ما يعيدش كومبايل ~3MB كل مرة."""
    import hashlib
    import marshal
    import sys as _sys
    with open(path, "rb") as f:
        raw = f.read()
    tag = hashlib.sha1(raw + repr(_sys.version_info[:3]).encode() + os.path.abspath(path).encode()).hexdigest()
    cache_dir = os.path.join(BOT_DIR, ".codecache")
    cache_file = os.path.join(cache_dir, os.path.basename(path) + "." + tag[:16] + ".bin")
    try:
        with open(cache_file, "rb") as f:
            return marshal.loads(f.read())
    except Exception:
        pass
    code = compile(raw.decode("utf-8"), path, "exec")
    try:
        os.makedirs(cache_dir, exist_ok=True)
        tmp = f"{cache_file}.{os.getpid()}.tmp"
        with open(tmp, "wb") as f:
            f.write(marshal.dumps(code))
        os.replace(tmp, cache_file)
        for old in os.listdir(cache_dir):          # نسخ قديمة لنفس الملف
            if old.startswith(os.path.basename(path) + ".") and old.endswith(".bin") and old != os.path.basename(cache_file):
                try:
                    os.remove(os.path.join(cache_dir, old))
                except OSError:
                    pass
    except Exception:
        pass
    return code


def load(config_path):
    if not rights_guard.verify(fatal=False):
        raise RuntimeError("ختم حقوق السورس غير سليم — تم إيقاف البوت.")
    cfg = _read_config(config_path)
    with open(os.path.join(BOT_DIR, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    namespace = {
        "__builtins__": __builtins__,
        "__name__": "joker_bot_runtime",
        "__file__": os.path.abspath(config_path),
        "RUNTIME_CONFIG": cfg,
        "SOURCE_RIGHTS": rights_guard,
        "PROGRAMMER_ID": rights_guard.PROGRAMMER_ID,
    }
    for item in manifest:
        path = os.path.join(BOT_DIR, item["file"])
        exec(_compiled(path), namespace, namespace)

    from . import hooks

    hooks.install(namespace)
    return namespace


def run(config_path):
    from pyrogram import idle

    namespace = load(config_path)
    client = namespace["app"]
    try:
        client.start()
        assist_session = namespace.get("RUNTIME_CONFIG", {}).get("assist_session")
        if assist_session:
            try:
                key = f"{namespace['hmshelp']}:AssistSession"
                if not namespace["r"].get(key):
                    namespace["r"].set(key, assist_session)
            except Exception as e:
                print(f"assistant session config: {type(e).__name__}: {e}", flush=True)
        try:
            namespace["botUsername"] = client.get_me().username or namespace.get("botUsername", "")
        except Exception:
            pass

        def boot_assistant():
            time.sleep(8)
            try:
                namespace["jk_assist_boot"]()
            except Exception as e:
                print(f"assistant boot: {e}", flush=True)

        threading.Thread(target=boot_assistant, daemon=True).start()
        print(f"بوت المصنع شغال: @{namespace.get('botUsername', '')}", flush=True)
        idle()
    finally:
        try:
            client.stop()
        except Exception:
            pass
