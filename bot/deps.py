# -*- coding: utf-8 -*-
"""تثبيت تلقائي لمكتبات تشغيل الصوت (ntgcalls / py-tgcalls) لو ناقصة على السيرفر.

الحساب المساعد كان بيتربط وبعدين يفشل بـ «No module named 'ntgcalls'» لأن المكتبة ما اتثبتتش مع requirements.
المحاولات (بالترتيب لحد ما تنجح): pip عادي ← --break-system-packages ← --user ← --target جوه فولدر المشروع (.pylibs)
(الاخير بيشتغل حتى لو صلاحيات الكتابة على بايثون ممنوعة، وبيتضاف لمسار بايثون تلقائي عند كل تشغيل).
لو pip نفسه مش موجود بنجرب ensurepip. كل التشخيص بيتكتب في data/auto_install.log وبيظهر في رسالة الخطأ.
بيعيد المحاولة بعد 10 دقايق لو فشل. للايقاف: JK_AUTO_PIP=0
"""
import importlib
import importlib.util
import os
import platform
import subprocess
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIBS = os.path.join(ROOT, ".pylibs")
LOG = os.path.join(ROOT, "data", "auto_install.log")
 # py-tgcalls 2.0.6 يطلب صراحة ntgcalls >=1.2.0,<1.3.0.
 # ترك ntgcalls بدون قيد يجعل pip يثبت إصدارًا أحدث غير متوافق.
REQS = (("ntgcalls", "ntgcalls>=1.2.0,<1.3.0"), ("pytgcalls", "py-tgcalls==2.0.6"))
RETRY_AFTER = 600
_LOCK = threading.Lock()
_STATE = {"tried": 0.0, "ok": None, "err": ""}


def use_local_libs():
    """يضيف .pylibs لمسار بايثون (لو موجود) عشان اللي اتثبت هناك يتلقط."""
    if os.path.isdir(LIBS) and LIBS not in sys.path:
        sys.path.insert(0, LIBS)
        try:
            importlib.invalidate_caches()
        except Exception:
            pass


use_local_libs()


def missing():
    out = []
    for module, pip_name in REQS:
        try:
            # find_spec وحده لا يكفي: قد تكون الحزمة موجودة لكن الـ native
            # extension لا يمكن تحميله، وهي نفس حالة الخطأ التي نريد إصلاحها.
            importlib.import_module(module)
            found = True
        except Exception:
            found = False
        if not found:
            out.append(pip_name)
    return out


def last_error():
    return _STATE["err"]


def _log(text):
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + text + "\n")
    except Exception:
        pass


def _short(text, n=220):
    return " ".join(str(text or "").split())[-n:]


def _run(cmd, timeout):
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return proc.returncode, _short((proc.stderr or "") + " " + (proc.stdout or ""))


def ensure(timeout=150):
    """يرجّع True لو المكتبات موجودة (او اتثبتت دلوقتي)."""
    with _LOCK:
        use_local_libs()
        need = missing()
        if not need:
            _STATE.update(ok=True, err="")
            return True
        if os.environ.get("JK_AUTO_PIP", "1") == "0":
            return False
        if _STATE["tried"] and time.time() - _STATE["tried"] < RETRY_AFTER:
            return False
        _STATE["tried"] = time.time()
        info = f"python {platform.python_version()} {platform.machine()} {platform.system()} exe={sys.executable}"
        notes = []
        py = [sys.executable, "-m", "pip"]
        base = py + ["install", "--no-input", "--disable-pip-version-check"]
        attempts = [
            ("pip", base + ["--upgrade"] + need),
            ("break-system", base + ["--break-system-packages", "--upgrade"] + need),
            ("user", base + ["--user", "--upgrade"] + need),
            ("target", base + ["--target", LIBS, "--upgrade"] + need),
        ]
        try:
            rc, out = _run(py + ["--version"], 30)
            if rc != 0:
                notes.append("pip-missing:" + out[:80])
                rc2, out2 = _run([sys.executable, "-m", "ensurepip", "--upgrade"], 120)
                notes.append(f"ensurepip rc={rc2} {out2[:80]}")
        except Exception as exc:
            notes.append(f"pip-check {type(exc).__name__}: {exc}"[:100])
        for name, cmd in attempts:
            try:
                print(f"auto-install[{name}]:", " ".join(need), flush=True)
                rc, out = _run(cmd, timeout)
            except Exception as exc:
                rc, out = -1, f"{type(exc).__name__}: {exc}"[:200]
            if name == "target":
                use_local_libs()
            try:
                importlib.invalidate_caches()
            except Exception:
                pass
            left = missing()
            notes.append(f"{name} rc={rc} left={left} {out[-120:]}")
            if not left:
                break
        ok = not missing()
        detail = info + " | " + " | ".join(notes)
        _log(("OK " if ok else "FAILED ") + detail)
        _STATE.update(ok=ok, err="" if ok else _short(detail, 400))
        print("auto-install:", "ok" if ok else f"failed ({_STATE['err']})", flush=True)
        return ok


def ensure_in_background():
    """للتشغيل وقت بدء المصنع: ما بيوقفش الاقلاع."""
    use_local_libs()
    if not missing():
        return None
    thread = threading.Thread(target=ensure, name="jk-deps", daemon=True)
    thread.start()
    return thread
