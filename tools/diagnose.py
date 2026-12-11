# -*- coding: utf-8 -*-
"""أداة تشخيص البوتات الفرعية — شغّلها على السيرفر نفسه:

    python tools/diagnose.py              # فحص عام + حالة كل البوتات + آخر أخطاء السجل
    python tools/diagnose.py --run 12345  # تشغيل بوت واحد (بالايدي) قدامك لمدة 60 ثانية وطباعة الخطأ

مش بتطبع التوكنات ولا الباسورد (بتتخفى).
"""
import os, sys, re, json, time, sqlite3, subprocess, importlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

OK, BAD, WARN = "[OK] ", "[خطأ] ", "[تنبيه] "


def mask(s):
    s = str(s)
    s = re.sub(r"(\d{6,12}):[A-Za-z0-9_-]{20,}", r"\1:***", s)
    s = re.sub(r"(postgresql://[^:]+:)[^@]+@", r"\1***@", s)
    return s


def head(t):
    print("\n==== " + t + " ====")


def check_python():
    head("بايثون والمكتبات")
    print("python", sys.version.split()[0])
    # (اسم الموديول، مطلوب لتشغيل البوت؟)
    mods = [("pyrogram", 1), ("tgcrypto", 0), ("kvsqlite", 1), ("httpx", 1), ("aiohttp", 1),
            ("aiofiles", 1), ("pytz", 1), ("psycopg2", 1), ("requests", 1), ("redis", 0),
            ("pytgcalls", 0), ("yt_dlp", 0), ("pydub", 0), ("PIL", 0), ("arabic_reshaper", 0),
            ("bidi", 0), ("psutil", 0), ("meval", 0), ("pytio", 0), ("Python_ARQ", 0)]
    missing_required = []
    for name, required in mods:
        try:
            m = importlib.import_module(name)
            ver = getattr(m, "__version__", "")
            print(OK + name + (" " + str(ver) if ver else ""))
        except Exception as e:
            tag = BAD if required else WARN
            print(f"{tag}{name}: {type(e).__name__}: {e}" + ("  <-- مطلوبة، البوت مش هيشتغل من غيرها" if required else "  (اختيارية)"))
            if required:
                missing_required.append(name)
    try:
        import pyrogram
        if getattr(pyrogram, "__version__", "") != "2.0.106":
            print(WARN + f"نسخة pyrogram {pyrogram.__version__} والمطلوب 2.0.106 (pip install -r requirements.txt)")
    except Exception:
        pass
    return missing_required


def check_rights():
    head("ختم حقوق السورس")
    try:
        from bot import rights_guard
        if rights_guard.verify(fatal=False):
            print(OK + "الختم سليم")
            return True
        print(BAD + "الختم مكسور — المصنع والبوتات هيرفضوا يشتغلوا (python tools/seal_rights.py بعد أي تعديل شرعي)")
    except Exception as e:
        print(BAD + f"{type(e).__name__}: {e}")
    return False


def check_db(dsn):
    head("قاعدة البيانات (Postgres) — البوت الفرعي بيقع لو مفتحتش")
    try:
        import psycopg2
    except Exception:
        print(BAD + "psycopg2 مش متنصبة")
        return False
    print("DSN:", mask(dsn))
    try:
        c = psycopg2.connect(dsn, connect_timeout=8)
        cur = c.cursor()
        cur.execute("SELECT 1")
        print(OK + "الاتصال المباشر شغال")
        c.close()
        return True
    except Exception as e:
        print(BAD + "الاتصال المباشر فشل: " + mask(str(e).strip().splitlines()[0] if str(e).strip() else repr(e)))
    m = re.match(r"^postgresql://([^:]+):([^@]+)@db\.([a-zA-Z0-9_-]+)\.supabase\.co:?\d*/(.*)$", dsn)
    if not m:
        print("   (مش رابط Supabase مباشر، مفيش بديل يتجرب)")
        return False
    print("   الرابط ده Supabase مباشر (غالبا IPv6 بس) — بجرب الـ pooler زي ما البوت بيعمل:")
    user, pwd, ref, dbname = m.groups()
    puser = f"{user}.{ref}" if "." not in user else user
    for reg in ["eu-central-1", "eu-west-1", "eu-west-2", "us-east-1", "us-west-1", "ap-southeast-1", "sa-east-1"]:
        try:
            c = psycopg2.connect(f"postgresql://{puser}:{pwd}@aws-0-{reg}.pooler.supabase.com:6543/{dbname}", connect_timeout=6)
            c.close()
            print(OK + f"الـ pooler شغال على منطقة {reg} — حط الرابط ده في DATABASE_URL عشان البوتات تبدأ أسرع")
            return True
        except Exception as e:
            msg = str(e).strip().splitlines()[0] if str(e).strip() else repr(e)
            print(f"   {reg}: {mask(msg)[:110]}")
    print(BAD + "كل المحاولات فشلت: الباسورد غلط أو مشروع Supabase موقوف (Paused) أو السيرفر معندوش وصول للشبكة.")
    return False


def getme(token):
    import requests
    try:
        j = requests.get(f"https://api.telegram.org/bot{token}/getMe", timeout=10).json()
        return j.get("ok"), (j.get("result") or {}).get("username") or j.get("description")
    except Exception as e:
        return None, mask(f"{type(e).__name__}: {e}")[:160]


def tail(path, n=12):
    try:
        with open(path, "rb") as f:
            data = f.read()[-5000:].decode("utf-8", "ignore")
        return "\n".join(data.splitlines()[-n:])
    except OSError:
        return ""


def check_bots():
    head("البوتات المصنوعة")
    db_path = os.path.join(ROOT, "data", "factory.db")
    if not os.path.isfile(db_path):
        print(WARN + "data/factory.db مش موجود (المصنع لسه ما اشتغلش على السيرفر ده)")
        return
    con = sqlite3.connect("file:" + db_path + "?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    bots = [dict(r) for r in con.execute("SELECT * FROM bots WHERE status!='deleted'")]
    mode = (con.execute("SELECT v FROM settings WHERE k='mode'").fetchone() or ["?"])[0]
    print(f"وضع المصنع: {mode} | عدد البوتات: {len(bots)}")
    for b in bots:
        bid = b["bot_id"]
        d = os.path.join(ROOT, "data", "instances", str(bid))
        print(f"\n-- @{b.get('username')} ({bid}) الحالة: {b['status']}" + (" [محظور]" if b.get("banned") else ""))
        ok, info = getme(b["token"])
        if ok is True:
            print("   " + OK + "التوكن سليم عند تليجرام")
        elif ok is False:
            print("   " + BAD + f"التوكن مرفوض من تليجرام ({info}) — اتلغى او اتغير من BotFather، البوت مستحيل يشتغل بيه")
        else:
            print("   " + WARN + f"مقدرتش اوصل لتليجرام: {info}")
        if not os.path.isfile(os.path.join(d, "instance.json")):
            print("   " + WARN + "مفيش instance.json (البوت عمره ما اتشغل من المصنع)")
        t = tail(os.path.join(d, "bot.log"))
        if t:
            print("   آخر السجل:")
            for line in mask(t).splitlines():
                print("     | " + line)
        else:
            print("   " + WARN + "السجل فاضي/مش موجود")


def run_one(bot_id, seconds=60):
    head(f"تشغيل البوت {bot_id} قدامك ({seconds} ثانية)")
    d = os.path.join(ROOT, "data", "instances", str(bot_id))
    if not os.path.isfile(os.path.join(d, "instance.json")):
        print(BAD + "مفيش instance.json للبوت ده — شغّل المصنع الاول او اعمل ريستارت للبوت من المصنع (بيكتبه).")
        return
    p = subprocess.Popen([sys.executable, os.path.join(ROOT, "run_bot.py"), d], cwd=d,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         env={**os.environ, "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8", "FACTORY_TOKEN": ""})
    start = time.time()
    ready = False
    try:
        import selectors
        sel = selectors.DefaultSelector()
        sel.register(p.stdout, selectors.EVENT_READ)
        while time.time() - start < seconds and p.poll() is None:
            for key, _ in sel.select(timeout=1):
                line = key.fileobj.readline().decode("utf-8", "ignore").rstrip()
                if line:
                    print("  | " + mask(line))
                    if "بوت المصنع شغال" in line:
                        ready = True
            if ready:
                break
    finally:
        code = p.poll()
        if code is None:
            p.terminate()
    if ready:
        print(OK + "البوت اشتغل وبدأ يستقبل. المشكلة مش في تحميل البوت نفسه (راجع قاعدة البيانات/التوكن فوق).")
    elif code is not None:
        print(BAD + f"العملية وقفت بكود {code} — الخطأ فوق هو السبب.")
        rest = p.stdout.read().decode("utf-8", "ignore") if p.stdout else ""
        for line in mask(rest).splitlines()[-25:]:
            print("  | " + line)
    else:
        print(WARN + f"البوت لسه ما بدأش بعد {seconds} ثانية — غالبا بيحاول يتصل بقاعدة البيانات ومش قادر.")


def main():
    args = sys.argv[1:]
    missing = check_python()
    check_rights()
    try:
        from factory import config
        dsn = config.DATABASE_URL
        if not dsn:
            print(BAD + "DATABASE_URL فاضي")
        else:
            check_db(dsn)
        if not config.FACTORY_TOKEN or ":" not in config.FACTORY_TOKEN:
            print(BAD + "FACTORY_TOKEN فاضي")
        else:
            ok, info = getme(config.FACTORY_TOKEN)
            head("بوت المصنع نفسه")
            print((OK + "@" + str(info)) if ok else (BAD + str(info)))
    except SystemExit as e:
        print(BAD + str(e))
    except Exception as e:
        print(BAD + f"{type(e).__name__}: {e}")
    check_bots()
    if "--run" in args:
        i = args.index("--run")
        if i + 1 < len(args):
            run_one(args[i + 1])
    if missing:
        print("\nالمكتبات الناقصة المطلوبة:", ", ".join(missing), "→ pip install -r requirements.txt")


if __name__ == "__main__":
    main()
