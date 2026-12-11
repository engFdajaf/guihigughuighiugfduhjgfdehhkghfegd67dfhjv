# -*- coding: utf-8 -*-
"""اكتشاف القنوات والمجموعات اللي البوت منضم فيها اصلا (بوت جديد او اتنصب في المصنع).

تليجرام ما بيدّيش البوت اي طريقة يسأل بيها «انا في انهي محادثات؟»، فالبوت الجديد كان بيعرف بس اللي حصل فيها نشاط بعد تشغيله
(فبيظهر جروب واحد وقناة واحدة). الحل: مصادر مرشّحة بنتحقق منها بتليجرام نفسه (getChat + getChatMember بتوكن البوت):

  1) كل المحادثات المعروفة لكل بوتات المصنع (قوائم المجموعات/القنوات + كل جروب ليه اعدادات محفوظة) = بنجرب البوت الجديد
     عليها. بيتضاف بس اللي تليجرام يأكد ان البوت فعلا عضو/مشرف فيه (البوت مابيشوفش بيانات البوتات التانية، بس ايديهات
     المحادثات كمرشّحين وبنتحقق منها).
  2) محادثات الحساب المساعد (لو مربوط): كل جروب/قناة هو فيها بتتجرب برضو.

القواعد: القناة بتتسجل بس لو البوت مشرف فيها (زي ما كان)، «مش موجود/خرج/اتطرد» بيتذكر 24 ساعة عشان ما نعيدش الفحص
على نفس المحادثة كل مرة، وخطأ الاتصال مابيتسجلش ابدا. الفحص بيتم على دفعات (JK58_PER_RUN) عشان ما نضغطش على تليجرام،
والباقي بيكمل لوحده كل دقيقة ونص، وبعدها فحص دوري كل ساعة. «فحص المحادثات» بيستخدم نفس النظام.
"""
import threading as _jk58_th
import time as _jk58_tm

JK58_NOPE_KEY = "jk58:nope"
JK58_NOPE_TTL = 24 * 3600
JK58_PER_RUN = 1200
JK58_SQL_SET_PATTERNS = ("bot:%:enablelist:%", "bot:%:jk_channels:%", "bot:%:chlist:%",
                         "enablelist:%", "jk_channels:%", "chlist:%")
JK58_STATE = {"pending": set(), "backlog": 0, "found": 0, "last": 0}


def jk58_factory_pool():
    """كل ايديات المحادثات (سالبة) المعروفة لاي بوت في المصنع."""
    ids = set()

    def add(v):
        try:
            cid = int(v)
        except Exception:
            return
        if cid < 0:
            ids.add(cid)

    try:
        where = " OR ".join(["key LIKE %s"] * len(JK58_SQL_SET_PATTERNS))
        rows = _raw_redis._execute(f"SELECT DISTINCT member FROM redis_sets WHERE {where}",
                                   JK58_SQL_SET_PATTERNS, fetch="all") or []
        for (member,) in rows:
            add(member)
    except Exception as e:
        print(f"jk58 pool sets: {type(e).__name__}: {e}", flush=True)
    try:                  # اي جروب/قناة ليها اعدادات محفوظة عند اي بوت (اقفال، رتب، ترحيب ...)
        rows = _raw_redis._execute(
            "SELECT DISTINCT (regexp_match(key, '^bot:[0-9]+:(-100[0-9]{5,}|-[0-9]{6,}):'))[1] "
            "FROM redis_kv WHERE key ~ '^bot:[0-9]+:-[0-9]'", (), fetch="all") or []
        for (cid,) in rows:
            add(cid)
    except Exception as e:
        print(f"jk58 pool keys: {type(e).__name__}: {e}", flush=True)
    return ids


def jk58_assistant_pool():
    """جروبات وقنوات الحساب المساعد (لو شغال)."""
    cli = None
    try:
        cli = JK_ASSIST.get("cli")
    except Exception:
        return set()
    if not cli:
        return set()

    async def collect():
        out = set()
        async for d in cli.get_dialogs():
            chat = getattr(d, "chat", None)
            if chat is not None and int(chat.id) < 0:
                out.add(int(chat.id))
        return out
    try:
        return jk_run(collect(), timeout=240)
    except Exception as e:
        print(f"jk58 assistant dialogs: {type(e).__name__}: {e}", flush=True)
        return set()


def jk58_nope():
    try:
        raw = r.hgetall(JK58_NOPE_KEY) or {}
    except Exception:
        return {}
    out = {}
    for k, v in raw.items():
        try:
            out[int(k.decode() if isinstance(k, bytes) else k)] = float(v.decode() if isinstance(v, bytes) else v)
        except Exception:
            continue
    return out


def jk58_discover(known):
    """{chat_id: 'discovered'} مرشّحين جداد (مش في السجل ومش «مش موجود» من اقل من 24 ساعة)، بحد اقصى JK58_PER_RUN."""
    now = _jk58_tm.time()
    nope = jk58_nope()
    pool = set(jk58_factory_pool()) | set(jk58_assistant_pool())
    fresh = sorted(c for c in pool if c not in known and now - nope.get(c, 0) > JK58_NOPE_TTL)
    JK58_STATE["backlog"] = max(0, len(fresh) - JK58_PER_RUN)
    batch = fresh[:JK58_PER_RUN]
    JK58_STATE["pending"] = set(batch)
    return {c: "discovered" for c in batch}


_jk58_orig_candidates = jk33_candidates
_jk58_orig_check = jk33_check


def jk33_candidates():
    found = _jk58_orig_candidates()
    try:
        for cid, src in jk58_discover(set(found)).items():
            found.setdefault(cid, src)
    except Exception as e:
        print(f"jk58 discover: {type(e).__name__}: {e}", flush=True)
    return found


def jk33_check(cid):
    state, kind = _jk58_orig_check(cid)
    if cid in JK58_STATE["pending"]:
        try:
            if state == "admin" or (state == "member" and kind == "group"):
                r.hdel(JK58_NOPE_KEY, str(cid))
                JK58_STATE["found"] += 1
            elif state == "gone" or (state == "member" and kind == "channel"):
                r.hset(JK58_NOPE_KEY, str(cid), str(int(_jk58_tm.time())))     # مش عضو (او قناة مش مشرف فيها): بلاش نعيد قبل 24 ساعة
        except Exception:
            pass
    return state, kind


def jk58_loop():
    for _ in range(24):
        try:
            app.get_me()
            break
        except Exception:
            _jk58_tm.sleep(5)
    else:
        return
    _jk58_tm.sleep(25)                    # 33_chat_registry بتعمل اول فحص بعد 20 ثانية (وبيشمل الاكتشاف)
    last_full = _jk58_tm.time()
    while True:
        try:
            if JK58_STATE["backlog"] > 0 or _jk58_tm.time() - last_full >= 3600:
                jk33_sync()
                last_full = _jk58_tm.time()
                JK58_STATE["last"] = int(last_full)
                print(f"chat discovery: found {JK58_STATE['found']} so far, backlog {JK58_STATE['backlog']}", flush=True)
        except Exception as e:
            print(f"jk58 loop: {type(e).__name__}: {e}", flush=True)
        _jk58_tm.sleep(90)


_jk58_th.Thread(target=jk58_loop, daemon=True, name="jk58-discovery").start()
