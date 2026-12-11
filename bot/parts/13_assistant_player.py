# -*- coding: utf-8 -*-
"""Assistant account, music and playback. Generated from the supplied bot source; loaded in manifest order."""

def jk_pick_idx(cid, kind, n):
    """يرجع رقم عنصر جديد من 0..n-1 مختلف عن اللي فات (لكل شات وكل نوع لوحده)"""
    if n <= 0:
        return None
    if n == 1:
        return 0
    key = f"{cid}:jknr:{kind}:{hmshelp}"
    with JK_NR_LOCK:
        st = JK_NR_MEM.get(key)
        if st is None:
            try:
                raw = r.get(key)
                if raw:
                    st = _json.loads(raw)
            except Exception:
                st = None
        if not isinstance(st, dict) or st.get("n") != n or int(st.get("pos", 0)) >= n:
            st = {"n": n, "seed": _rnd.randint(1, 10 ** 9), "pos": 0,
                  "prev": st.get("last") if isinstance(st, dict) else None, "last": None}
        order = _jk_nr_order(n, st["seed"], st.get("prev"))
        idx = order[st["pos"]]
        st["pos"] += 1
        st["last"] = idx
        JK_NR_MEM[key] = st
        try:
            r.set(key, _json.dumps(st), ex=60 * 60 * 24 * 60)
        except Exception:
            pass
        return idx

def jk_pick_nr(cid, kind, pool):
    pool = list(pool)
    i = jk_pick_idx(cid, kind, len(pool))
    return pool[i] if i is not None else None

def _jk_uniq(seq):
    out, seen = [], set()
    for x in seq:
        k = x if isinstance(x, str) else repr(x)
        if k not in seen:
            seen.add(k)
            out.append(x)
    return out

try:
    _jk_cut = [x.strip() for x in cut if isinstance(x, str) and x.strip()]     # قايمة "كت تويت" القديمة (1220 سؤال) بتتضاف للتويت
except Exception:
    _jk_cut = []

JK_TWEET_POOL = _jk_uniq(list(JK_TWEET) + [x for x in _jk_cut if "لو خيروك" not in x and "صراحة" not in x and "صراحه" not in x])

JK_SARAHA_POOL = _jk_uniq(list(JK_SARAHA) + [x for x in _jk_cut if "صراحة" in x or "صراحه" in x])

JK_WYR_POOL = _jk_uniq(list(JK_WYR) + [x for x in _jk_cut if "لو خيروك" in x])

JK_RELIGIOUS = _jk_uniq(JK_RELIGIOUS)

JK_QA = _jk_uniq(JK_QA)

JK_PROVERBS = _jk_uniq(JK_PROVERBS)

JK_JOKES = _jk_uniq(JK_JOKES)

JK_RIDDLES = _jk_uniq(JK_RIDDLES)

JK_PUNISH = _jk_uniq(JK_PUNISH)

JK_CHALLENGE = _jk_uniq(JK_CHALLENGE)

JK_WORDS = _jk_uniq(JK_WORDS)

def _jk_qa_unpack(item):
    q, a = item[0], item[1]
    alts = list(item[2]) if len(item) > 2 else []
    return q, a, alts

def jk_send_image(m, url, caption=None):
    try:
        data = requests.get(url, timeout=20).content
        bio = _io.BytesIO(data)
        bio.name = "jk_image.png"
        return m.reply_photo(bio, caption=caption, quote=True)
    except Exception as e:
        print(f"jk_send_image: {e}")
        return m.reply("ما قدرت اجيب الصورة دلوقتي، جرب تاني بعد شوية 🙏", quote=True)

def _ent_tweet(c, m): m.reply("◂ " + jk_pick_nr(m.chat.id, "tweet", JK_TWEET_POOL), quote=True)

def _ent_saraha(c, m): m.reply("◂ " + jk_pick_nr(m.chat.id, "saraha", JK_SARAHA_POOL), quote=True)

def _ent_relig(c, m): m.reply("◂ " + jk_pick_nr(m.chat.id, "relig", JK_RELIGIOUS), quote=True)

def _jk_wr(m):
    """في الجروب: رد على الاجابة الغلط وكشف الاجابة (في الخاص الرد شغال اصلا)"""
    return m.chat.type != _enums.ChatType.PRIVATE

def _ent_qa(c, m):
    q, a, alts = _jk_qa_unpack(jk_pick_nr(m.chat.id, "qa", JK_QA))
    jk_game_set(m.chat.id, [a] + alts, a, wrong_reply=_jk_wr(m))
    m.reply(f"◂ {q}", quote=True)

def _ent_proverb(c, m):
    p, mean = jk_pick_nr(m.chat.id, "proverb", JK_PROVERBS)
    m.reply(f"◂ المثل: {p}\n\n◂ معناه: ||{mean}||", quote=True, parse_mode=_enums.ParseMode.MARKDOWN)

def _ent_joke(c, m): m.reply("◂ " + jk_pick_nr(m.chat.id, "joke", JK_JOKES), quote=True)

def _ent_riddle(c, m):
    q, a, alts = _jk_qa_unpack(jk_pick_nr(m.chat.id, "riddle", JK_RIDDLES))
    jk_game_set(m.chat.id, [a] + alts, a, wrong_reply=_jk_wr(m))
    m.reply(f"◂ فزورة: {q}", quote=True)

JK_ODD_PAIRS = [("↗️", "⬆️"), ("↗️", "↘️"), ("🇵🇸", "🇸🇩"), ("🇪🇬", "🇸🇾"), ("🇸🇦", "🇵🇰"), ("🇲🇦", "🇹🇳"), ("🇮🇶", "🇸🇾"),
                ("🍎", "🍏"), ("🐶", "🐱"), ("🌕", "🌑"), ("😀", "😃"), ("⭐", "🌟"), ("🔴", "🟠"), ("🐵", "🙈"),
                ("😎", "🤓"), ("🍕", "🍔"), ("🚗", "🚕"), ("🌷", "🌹"), ("❤️", "🧡"), ("😊", "🙂"), ("🐔", "🐤"),
                ("⬅️", "↖️"), ("🔼", "⏫"), ("🟦", "🟪"), ("🥶", "😨"), ("🙄", "😒")]

def _ent_odd(c, m):
    a, b = jk_pick_nr(m.chat.id, "odd", JK_ODD_PAIRS)
    if _rnd.random() < 0.5:
        a, b = b, a
    n = 20
    cells = [a] * n
    cells[_rnd.randrange(n)] = b
    jk_game_set(m.chat.id, [b], b, wrong_reply=_jk_wr(m))
    m.reply("".join(cells[:11]) + "\n" + "".join(cells[11:]), quote=True)

def _ent_flag(c, m):
    pool = []
    try:
        pool = [x for x in countries_ if "israel" not in x["flag"].lower()]
    except Exception:
        pool = []
    if pool:
        x = jk_pick_nr(m.chat.id, "flag", pool)
        name = "مالي" if x["flag"].lower().endswith("flag-of-mali.png") else x["name"]
        jk_game_set(m.chat.id, [name], name, wrong_reply=m.chat.type != _enums.ChatType.PRIVATE)
        try:
            m.reply_photo(x["flag"], caption="ما اسم الدولة ؟", quote=True)
            return
        except Exception as e:
            print(f"_ent_flag: {e}")
    f, n = jk_pick_nr(m.chat.id, "flag2", JK_FLAGS)
    jk_game_set(m.chat.id, [n], n)
    m.reply(f"◂ ما اسم الدولة ؟\n\n{f}", quote=True)

def _jk_tafkik_pool():
    pool = list(JK_WORDS) + ["دراجة", "جرادة", "سمك", "نمر", "قمر", "بحر", "نجمة", "طائرة", "كرسي", "شباك", "حصان", "قلعة"]
    try:
        pool += [w for w in trteep if isinstance(w, str)]
    except Exception:
        pass
    out = []
    for w in pool:
        w = w.strip()
        if len(w) >= 3 and " " not in w and w not in out:
            out.append(w)
    return out

def _ent_tafkik(c, m):
    pool = _jk_tafkik_pool()
    w = jk_pick_nr(m.chat.id, "tafkik", pool)
    letters = list(w)
    for _ in range(20):
        _rnd.shuffle(letters)
        if "".join(letters) != w:
            break
    key = sorted(jk_norm(w))
    same = [x for x in pool if sorted(jk_norm(x)) == key]
    jk_game_set(m.chat.id, same, w, wrong_reply=_jk_wr(m))
    m.reply(" ".join(letters), quote=True)

def _ent_punish(c, m): m.reply("◂ العقاب: " + jk_pick_nr(m.chat.id, "punish", JK_PUNISH), quote=True)

def _ent_challenge(c, m): m.reply("◂ التحدي: " + jk_pick_nr(m.chat.id, "challenge", JK_CHALLENGE), quote=True)

def _ent_wyr(c, m): m.reply("◂ " + jk_pick_nr(m.chat.id, "wyr", JK_WYR_POOL), quote=True)

def _ent_source(c, m): send_source_menu(c, m)

def _ent_dev(c, m): jk_dev_card(c, m, owner_id, source_programmer=False)

def _ent_prog(c, m): jk_dev_card(c, m, JK_PROG_ID, source_programmer=True)

JK_ENT = {
    "السورس": _ent_source, "المطور": _ent_dev, "مطور السورس": _ent_prog, "مبرمج السورس": _ent_prog,
    "تويت": _ent_tweet, "صراحه": _ent_saraha,
    "معلومات دينيه": _ent_relig, "اسئله": _ent_qa, "امثله": _ent_proverb, "نكته": _ent_joke, "فزوره": _ent_riddle,
    "المختلف": _ent_odd, "اعلام": _ent_flag, "تفكيك": _ent_tafkik, "رمزيه": lambda c, m: jk_ent_avatar(c, m), "صور": lambda c, m: jk_ent_photo(c, m),
    "عقاب": _ent_punish, "تحدي": _ent_challenge, "لو خيروك": _ent_wyr,
}

def jk_private_show_start(m, uid):
    cap = bool(m.message.photo)
    jk_edit(m.message.chat.id, m.message.id, jk_start_caption(uid), jk_start_rows(uid), "primary", caption=cap)

@app.on_callback_query(filters.regex(r"^jkp:"), group=-49)
def jk_private_cb(c, m):
    uid = m.from_user.id
    act = m.data.split(":", 1)[1]
    t = JK_I18N[jk_lang(uid)]
    cap = bool(m.message.photo)
    chat_id, mid = m.message.chat.id, m.message.id
    back = [[(t["back"], "cb", "jkp:group_cmds")]]
    if act == "cmds":
        jk_edit(chat_id, mid, t["cmds"], back, "primary", caption=cap)
        m.answer()
    elif act == "group_cmds":
        jk_edit_cb(m, jk_main_text(m.from_user), jk_main_markup(uid))
        m.answer()
    elif act == "back":
        jk_private_show_start(m, uid)
        m.answer()
    elif act == "dev":
        m.answer()
        jk_dev_card(c, m.message, owner_id, source_programmer=False)
    elif act == "lang":
        rows = [[("English 🇺🇸", "cb", "jkp:l:en"), ("🇪🇬 عربي", "cb", "jkp:l:ar")], [(JK_DEV_BTN, "url", jk_dev_url(), "primary")]]
        jk_edit(chat_id, mid, t["pick"], rows, "primary", caption=cap)
        m.answer()
    elif act.startswith("l:"):
        lg = act.split(":")[1]
        if lg in JK_I18N:
            r.set(f"{uid}:jklang:{hmshelp}", lg)
            m.answer(JK_I18N[lg]["picked"])
            jk_private_show_start(m, uid)
    m.stop_propagation()

try:
    JK_LOOP = getattr(app, "loop", None) or _aio.get_event_loop()
except Exception:
    JK_LOOP = None

JK_ASSIST = {"cli": None, "calls": None, "me": None}

JK_Q = {}

JK_NOW = {}

JK_LOGIN = {}

JK_ASSIST_GROUP_NOTICE = ""
JK_ASSIST_OWNER_INVITE = {"link": "", "group": 0}

JK_TMP = _os.path.join(_os.getcwd(), "jk_tmp")

def jk_run(coro, timeout=120):
    """تشغيل coroutine على اللوب الرئيسي من اي thread"""
    fut = _aio.run_coroutine_threadsafe(coro, JK_LOOP)
    try:
        return fut.result(timeout)
    except Exception as e:
        if type(e).__name__ == "TimeoutError":
            fut.cancel()
        raise

def jk_err_text(e):
    n = type(e).__name__
    if n == "ImportError" and "pyrogram" in str(e):
        return ("نسخة py-tgcalls المثبتة محتاجة Pyrogram أحدث من اللي في البوت.\n"
                "الحل: pip install py-tgcalls==2.0.6 وبعدها اعادة تشغيل البوت\n"
                f"(التفاصيل: {str(e)[:110]})")
    mp = {
        "PhoneNumberInvalid": "رقم الهاتف غير صحيح، ارسله مع كود الدولة مثل +201234567890",
        "PhoneCodeInvalid": "الكود غير صحيح، حاول تاني",
        "PhoneCodeExpired": "الكود انتهت صلاحيته، ابدأ من جديد بـ ربط الحساب المساعد",
        "PasswordHashInvalid": "كلمة سر التحقق بخطوتين غير صحيحة",
        "PhoneNumberBanned": "الرقم ده محظور من تيليجرام",
        "PhoneNumberFlood": "طلبات كتير على الرقم ده، جرب بعد شوية",
        "SendCodeUnavailable": "تيليجرام مفيش عنده طريقة ارسال تانية دلوقتي، استنى شوية وجرب تاني",
        "FloodWait": "تيليجرام طلب الانتظار شوية، جرب بعد دقائق",
        "SessionPasswordNeeded": "الحساب عليه تحقق بخطوتين",
        "ModuleNotFoundError": "مكتبة ناقصة: " + str(e),
    }
    return mp.get(n, f"{n}: {str(e)[:150]}")

def jk_cookies():
    for p in ("cookies.txt", _os.path.join(_os.getcwd(), "cookies.txt")):
        if _os.path.exists(p):
            return p
    return None

def jk_fmt_dur(sec):
    try:
        sec = int(sec)
        h, rem = divmod(sec, 3600)
        mi, s = divmod(rem, 60)
        return f"{h}:{mi:02d}:{s:02d}" if h else f"{mi}:{s:02d}"
    except Exception:
        return "Live"

import unicodedata

JK_RESEND_WORDS = {"ارسال", "إرسال", "اعادة", "اعادة ارسال", "إعادة إرسال", "اعاده", "اعادة الارسال", "سمس", "sms", "resend", "code"}


def jk_is_resend(text):
    return " ".join((text or "").strip().lower().split()) in JK_RESEND_WORDS


def jk_normalize_phone(text):
    """رقم دولي بصيغة +<كود الدولة><الرقم>. بيقبل ارقام عربية/هندية، مسافات، شرطات، اقواس، 00 بدل +.
    ولو الرقم مصري محلي (01xxxxxxxxx) بيضيف +20 تلقائي. اي دولة تانية لازم تتكتب بكود دولتها."""
    raw = (text or "").strip()
    digits = []
    for ch in raw:
        try:
            digits.append(str(unicodedata.digit(ch)))
        except (TypeError, ValueError):
            pass
    d = "".join(digits)
    if not d:
        return ""
    if raw.lstrip().startswith("+"):
        pass
    elif d.startswith("00"):
        d = d[2:]
    elif d.startswith("01") and len(d) == 11:        # مصري محلي: 01012345678
        d = "20" + d[1:]
    if d.startswith("200") and len(d) >= 13:         # +2001012345678 (صفر زيادة بعد كود مصر)
        d = "20" + d[3:]
    return "+" + d


def jk_describe_sent(sent):
    """(وصف طريقة وصول الكود, هل في طريقة تانية متاحة للاعادة)."""
    def name(v):
        return str(getattr(v, "name", v) or "").upper()
    t, nxt = name(getattr(sent, "type", None)), name(getattr(sent, "next_type", None))
    if "APP" in t:
        how = ("الكود اتبعت جوه تطبيق تيليجرام (رسالة من «Telegram» / 777000) على أي جهاز مسجل دخول بنفس الرقم — مش SMS. "
               "لو الرقم مش مفتوح على جهاز تاني ماهيجيش.")
    elif "FLASH" in t or "MISSED" in t:
        how = "تيليجرام هيرن على الرقم مكالمة والكود هو آخر ارقام الرقم اللي رن."
    elif "CALL" in t:
        how = "تيليجرام هيتصل بيك ويقرا الكود صوت."
    elif "SMS" in t:
        how = "الكود اتبعت برسالة SMS على الرقم."
    elif "EMAIL" in t:
        how = "الكود اتبعت على الايميل المربوط بالحساب."
    else:
        how = "الكود اتبعت."
    return how, bool(nxt and nxt not in ("NONE", ""))


def jk_resend_hint(has_next):
    return "\nلو الكود ما وصلش اكتب: ارسال — وتيليجرام هيبعته بطريقة تانية (SMS أو مكالمة)." if has_next else ""


async def _login_start(uid, phone):
    old = JK_LOGIN.pop(uid, None)
    if old:
        try:
            await old["cli"].disconnect()
        except Exception:
            pass
    cli = Client(f"jk_login_{uid}", api_id=app.api_id, api_hash=app.api_hash, in_memory=True)
    await cli.connect()
    sent = await cli.send_code(phone)
    JK_LOGIN[uid] = {"cli": cli, "phone": phone, "hash": sent.phone_code_hash}
    return jk_describe_sent(sent)

async def _login_resend(uid):
    d = JK_LOGIN.get(uid)
    if not d:
        return None
    sent = await d["cli"].resend_code(d["phone"], d["hash"])
    d["hash"] = sent.phone_code_hash
    return jk_describe_sent(sent)

async def _login_code(uid, code):
    d = JK_LOGIN.get(uid)
    if not d:
        return "expired"
    try:
        await d["cli"].sign_in(d["phone"], d["hash"], code)
    except Exception as e:
        if type(e).__name__ == "SessionPasswordNeeded":
            return "password"
        raise
    return await _login_finish(uid)

async def _login_pass(uid, pwd):
    d = JK_LOGIN.get(uid)
    if not d:
        return "expired"
    await d["cli"].check_password(pwd)
    return await _login_finish(uid)

async def _login_finish(uid):
    d = JK_LOGIN.pop(uid)
    sess = await d["cli"].export_session_string()
    try:
        await d["cli"].disconnect()
    except Exception:
        pass
    if isinstance(sess, bytes):
        sess = sess.decode("utf-8", "strict")
    if not isinstance(sess, str) or not sess.strip():
        raise ValueError("Telegram returned an empty assistant session")
    r.set(f"{hmshelp}:AssistSession", sess.strip())
    return "ok"

def jk_login_start(uid, phone):
    """بيرجع (تم, رسالة): لو تم الرسالة هي وصف طريقة وصول الكود + تلميح اعادة الارسال."""
    try:
        how, has_next = jk_run(_login_start(uid, phone), 60)
        return True, how + jk_resend_hint(has_next)
    except Exception as e:
        return False, jk_err_text(e)

def jk_login_resend(uid):
    try:
        res = jk_run(_login_resend(uid), 60)
        if res is None:
            return False, "انتهت الجلسة، ابدأ من جديد بـ ربط الحساب المساعد"
        how, has_next = res
        return True, "أعدت الإرسال. " + how + jk_resend_hint(has_next)
    except Exception as e:
        return False, jk_err_text(e) + "\nانتظر دقيقتين وجرب تاني، أو افتح تيليجرام على الجهاز المسجل بالرقم وشوف رسالة Telegram."

def jk_login_code(uid, code):
    try:
        return jk_run(_login_code(uid, code), 60), ""
    except Exception as e:
        return "error", jk_err_text(e)

def jk_login_pass(uid, pwd):
    try:
        return jk_run(_login_pass(uid, pwd), 60), ""
    except Exception as e:
        return "error", jk_err_text(e)

def jk_clean_err(e):
    if type(e).__name__ == "TimeoutError" and not str(e):
        return "انتهت مهلة الاتصال بالمكالمة الصوتية، تأكد ان المحادثة الصوتية مفتوحة وجرب تاني"
    t = str(e)
    t = _re.sub(r"[\x00-\x08\x0b-\x1f\x7f]?\[[0-9;]*m", "", t)
    t = _re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", t)
    t = _re.sub(r"\d{1,3}m(?=ERROR|WARNING)", "", t)
    t = t.replace("ERROR:", "").replace("[0m", "").strip()
    low = t.lower()
    if "requested format is not available" in low or "format is not available" in low:
        return "مش لاقي صيغة تشغيل متاحة للفيديو ده، جرب فيديو تاني"
    if "sign in" in low or "confirm you" in low or "bot" in low and "youtube" in low:
        return "يوتيوب حاجب الطلب، حط ملف cookies.txt جديد"
    if "private video" in low or "unavailable" in low:
        return "الفيديو ده غير متاح"
    return t[:160]

def jk_cleanup_item(item):
    p = item.get("tmpfile") if item else None
    if p and _os.path.exists(p):
        try:
            _os.remove(p)
        except Exception:
            pass

def _find_fn(calls, *words):
    """يلاقي اول دالة مناسبة في PyTgCalls (او في الـ binding بتاعها) مهما كان اسمها في الاصدار"""
    holders = [calls, getattr(calls, "_binding", None), getattr(calls, "_app", None)]
    holders = [h for h in holders if h is not None]
    for w in words:
        for h in holders:
            fn = getattr(h, w, None)
            if callable(fn):
                return fn
    for w in words:
        for h in holders:
            for n in dir(h):
                if not n.startswith("_") and w in n.lower() and callable(getattr(h, n, None)):
                    return getattr(h, n)
    raise AttributeError(f"{type(calls).__name__} has no {words[0]}")

def _call_fn(obj, *names):
    return _find_fn(obj, *names)

async def _maybe_await(v):
    if _aio.iscoroutine(v) or isinstance(v, _aio.Future):
        return await v
    return v

async def _ctl(cid, action):
    """ايقاف مؤقت / استكمال بدون ما يعتمد على اسم دالة ثابت"""
    calls = JK_ASSIST["calls"]
    if action == "pause":
        names = ("pause_stream", "pause", "mute_stream", "mute")
    else:
        names = ("resume_stream", "resume", "unmute_stream", "unmute")
    last = None
    for n in names:
        try:
            fn = _find_fn(calls, n)
        except AttributeError as e:
            last = e
            continue
        try:
            await _maybe_await(fn(cid))
            return True
        except TypeError as e:
            last = e
            continue
    raise last or AttributeError("no control method")

# The old list tried six YouTube clients for every format.  A single request
# could therefore repeat the same search/download many times before replying.
# Keep one normal client and two reliable fallbacks; this covers the common
# cases while making private, group and channel downloads much faster.
JK_CLIENTS = [None, ["android"], ["ios"]]

def jk_ydl_base():
    base = {"quiet": True, "no_warnings": True, "noplaylist": True, "ignore_no_formats_error": True,
            "socket_timeout": 12, "retries": 1, "fragment_retries": 1,
            "concurrent_fragment_downloads": 4}
    ck = jk_cookies()
    if ck:
        base["cookiefile"] = ck
    return base

def jk_with_client(opts, client):
    o = dict(opts)
    if client:
        o["extractor_args"] = {"youtube": {"player_client": client}}
    return o

def jk_ydl_download(q, fmts, extra=None):
    """تحميل بملف: يجرب كل الصيغ وكل عملاء يوتيوب لحد ما واحد ينجح (يتفادى Requested format is not available)"""
    import yt_dlp
    _os.makedirs(JK_TMP, exist_ok=True)
    target = q if q.startswith("http") else f"ytsearch1:{q}"
    last = None
    # Do not retry duplicate/low-value selectors indefinitely.  The first
    # selector normally succeeds; the remaining two are format fallbacks.
    selectors = list(dict.fromkeys(list(fmts) + ["best", "worst"]))[:5]
    for client in JK_CLIENTS:
        for f in selectors:
            opts = jk_with_client({**jk_ydl_base(), "outtmpl": _os.path.join(JK_TMP, "%(id)s.%(ext)s"),
                                   "format": f, "ignore_no_formats_error": False, **(extra or {})}, client)
            try:
                with yt_dlp.YoutubeDL(opts) as ydl:
                    info = ydl.extract_info(target, download=True)
                    if info.get("entries"):
                        info = info["entries"][0]
                    path = ydl.prepare_filename(info)
                base = _os.path.splitext(path)[0]
                for cand in (path, base + ".mp4", base + ".mp3", base + ".mkv", base + ".webm", base + ".m4a"):
                    if _os.path.exists(cand):
                        return info, cand
                last = RuntimeError("الملف كبير او ما اتحملش")
            except Exception as e:
                last = e
    raise last or RuntimeError("download failed")

def jk_download_local(q):
    """تحميل الفيديو كملف mp4 على السيرفر (احتياطي لو البث المباشر فشل)"""
    fmts = ["bv*[height<=480]+ba/b[height<=480]", "b[height<=720]", "bv*+ba/b", "best", "worst"]
    _, path = jk_ydl_download(q, fmts, {"merge_output_format": "mp4", "max_filesize": 2 * 1024 ** 3})
    return path

JK_NSFW_AR = ("سكس", "سيكس", "نيك", "ناك", "منيوك", "شرموط", "عاهر", "قحب", "كس", "كسم", "طيز", "زب", "زبر",
              "اباح", "بورن", "جنس", "متناك", "عريان", "عاري", "فاضح", "مص", "نياكه")

JK_NSFW_AR_RE = _re.compile(r"(?<![؀-ۿ])(?:ال|و|ب|ل|ف)?(?:" + "|".join(JK_NSFW_AR) +
                            r")(?:ه|ها|ك|ني|ي|ين|ات|ون|ا|يه|يات)?(?![؀-ۿ])")

JK_NSFW_EN = r"\b(sex|sexy|porn|porno|xxx|nsfw|nude|naked|hentai|fuck|fucking|blowjob|milf|onlyfans|erotic|boobs|pussy|dick)\b"

JK_NSFW_MSG = "لا يسمح بتشغيل هذه النوعيه من الوسائط 🚦"

def jk_is_nsfw(text):
    t = (text or "").lower()
    t = _re.sub(r"[ً-ٟـ]", "", t)
    t = t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه")
    return bool(JK_NSFW_AR_RE.search(t) or _re.search(JK_NSFW_EN, t))

def _mk_stream(item):
    from pytgcalls.types import MediaStream, AudioQuality, VideoQuality
    src, video = item["stream"], item["video"]

    def flag(name):
        v = getattr(MediaStream, name, None)
        if v is None:
            v = getattr(getattr(MediaStream, "Flags", None), name, None)
        return v

    kw = {"audio_parameters": AudioQuality.HIGH}
    if video:
        try:
            kw["video_parameters"] = VideoQuality.SD_480p
        except Exception:
            pass
        f = flag("REQUIRED")
        if f is not None:
            kw["video_flags"] = f
    else:
        f = flag("IGNORE")
        if f is not None:
            kw["video_flags"] = f
    if item.get("audio"):
        kw["audio_path"] = item["audio"]
    if item.get("headers"):
        kw["headers"] = item["headers"]
    for drop in ([], ["headers"], ["headers", "audio_path"], ["headers", "audio_path", "video_flags"]):
        if "audio_path" in drop and item.get("audio"):
            raise RuntimeError("no-audio-path")
        try:
            return MediaStream(src, **{k: v for k, v in kw.items() if k not in drop})
        except TypeError:
            continue
    return MediaStream(src)

async def _play_item(cid, item):
    calls = JK_ASSIST["calls"]
    await _call_fn(calls, "play")(cid, _mk_stream(item))
    JK_NOW[cid] = item

async def _stop_chat(cid):
    calls = JK_ASSIST["calls"]
    try:
        await _call_fn(calls, "leave_call", "leave_group_call")(cid)
    except Exception as e:
        JK_LAST_ERR["call"] = f"leave: {e}"
    jk_cleanup_item(JK_NOW.pop(cid, None))
    for it in (JK_Q.pop(cid, None) or []):
        jk_cleanup_item(it)

async def _next(cid):
    q = JK_Q.get(cid) or []
    if not q:
        await _stop_chat(cid)
        return None
    item = q.pop(0)
    prev = JK_NOW.get(cid)
    loop = _aio.get_running_loop()
    if item.get("query") and not item.get("local"):
        try:
            fresh = await loop.run_in_executor(None, jk_resolve, item["query"], item["video"])
            item["stream"] = fresh["stream"] or item["stream"]
            item["audio"] = fresh.get("audio")
            item["headers"] = fresh.get("headers")
        except Exception:
            pass
    await _play_item(cid, item)
    if prev is not item:
        jk_cleanup_item(prev)
    await loop.run_in_executor(None, jk_announce, cid, item)
    return item

def jk_load_calls(cli):
    """يحمّل py-tgcalls وينشئ PyTgCalls. لو ناقص اسم خطأ في pyrogram.errors بيتعمل تلقائي"""
    import pyrogram.errors as _pe
    last = None
    for _ in range(25):
        try:
            from pytgcalls import PyTgCalls
            return PyTgCalls(cli)
        except ImportError as ie:
            mm = _re.search(r"cannot import name '(\w+)' from 'pyrogram\.errors'", str(ie))
            if not mm:
                raise
            nm = mm.group(1)
            setattr(_pe, nm, type(nm, (_pe.RPCError,), {"ID": nm.upper(), "CODE": 400, "MESSAGE": nm}))
            last = ie
    raise last

async def jk_ensure_assist_dev_group(cli, assistant_id):
    """ينشئ مجموعة المطور مرة واحدة لكل حساب مساعد ويضبطها كوجهة سجلات البوت."""
    global JK_ASSIST_GROUP_NOTICE
    JK_ASSIST_GROUP_NOTICE = ""
    JK_ASSIST_OWNER_INVITE.update(link="", group=0)
    owner_uid = int(jk_owner_id())
    bot_uid = int(jk_bot_id())
    bot_username = str(globals().get("botUsername") or "").strip().lstrip("@")
    bot_peer = f"@{bot_username}" if bot_username else bot_uid
    group_key = f"{hmshelp}:AssistDevGroup"
    account_key = f"{hmshelp}:AssistDevGroupAccount"
    saved_group = r.get(group_key)
    saved_account = r.get(account_key)
    group = None
    created = False

    try:
        same_assistant = int(saved_account or 0) == int(assistant_id)
    except Exception:
        same_assistant = False
    async def to_supergroup(chat):
        """promote_chat_member (channels.EditAdmin) بيشتغل على السوبر جروب بس؛ الجروب العادي بيدّي CHANNEL_INVALID."""
        try:
            if getattr(chat, "type", None) != enums.ChatType.GROUP:
                return chat
            from pyrogram import raw as _raw, utils as _pu
            res = await cli.invoke(_raw.functions.messages.MigrateChat(chat_id=abs(int(chat.id))))
            for ch in getattr(res, "chats", []) or []:
                if isinstance(ch, _raw.types.Channel):
                    return await cli.get_chat(_pu.get_channel_id(ch.id))
        except Exception as exc:
            print(f"dev group migrate: {type(exc).__name__}: {exc}")
        return chat

    if saved_group and same_assistant:
        try:
            group = await cli.get_chat(int(saved_group))
            group = await to_supergroup(group)
        except Exception:
            group = None

    if group is None:
        name = str(get_bot_name() or bot_username or "البوت").strip()[:70]
        title = f"جروب تخزين ومطور {name}"[:128]
        try:
            group = await cli.create_supergroup(title, "جروب تخزين ومطور البوت")
        except Exception as first_error:
            try:
                group = await to_supergroup(await cli.create_group(title, users=[bot_peer]))
            except Exception as second_error:
                raise RuntimeError(
                    f"تعذر إنشاء مجموعة المطور (سوبر جروب: {type(first_error).__name__}; "
                    f"جروب عادي: {type(second_error).__name__})"
                ) from second_error
        created = True

    group_id = int(group.id)
    # احفظ المجموعة قبل بقية الخطوات حتى لا تتكرر إذا فشل ترقية أحد الأعضاء.
    r.set(group_key, group_id)
    r.set(account_key, assistant_id)
    r.set(f"DevGroup:{hmshelp}", group_id)

    async def ensure_member(user_ref, label, add_ref=None):
        member = None
        try:
            member = await cli.get_chat_member(group_id, user_ref)
        except Exception:
            pass
        if member is not None:
            status = getattr(member, "status", "")
            status = str(getattr(status, "value", status)).lower().split(".")[-1]
            still_member = status not in ("left", "kicked")
            if status == "restricted" and getattr(member, "is_member", True) is False:
                still_member = False
            if still_member:
                return True, ""
            if status == "kicked":
                try:
                    await cli.unban_chat_member(group_id, user_ref, only_if_banned=True)
                except Exception:
                    pass
        refs = [add_ref if add_ref is not None else user_ref]
        if label != "البوت":
            # حساب المساعد ممكن ما يعرفش المالك بالايدي (PEER_ID_INVALID)، فنجرب اليوزر من Bot API
            try:
                info = await asyncio.to_thread(jk_api, "getChat", {"chat_id": int(user_ref)})
                uname = ((info or {}).get("result") or {}).get("username")
                if uname:
                    refs.insert(0, "@" + uname)
            except Exception:
                pass
        last_exc = None
        for ref in refs:
            try:
                await cli.add_chat_members(group_id, ref)
                return True, ""
            except Exception as exc:
                last_exc = exc
        return False, f"تعذر إضافة {label}: {type(last_exc).__name__}: {str(last_exc)[:120]}"

    bot_added, bot_error = await ensure_member(bot_uid, "البوت", bot_peer)
    owner_added, owner_error = await ensure_member(owner_uid, "مالك البوت")
    problems = [x for x in (bot_error, owner_error) if x]

    try:
        from pyrogram.types import ChatPrivileges
        if bot_added:
            bot_privs = ChatPrivileges(can_manage_chat=True, can_change_info=True,
                can_delete_messages=True, can_restrict_members=True, can_invite_users=True,
                can_pin_messages=True, can_manage_video_chats=True, can_promote_members=True,
                is_anonymous=False)
            promoted = False
            bot_exc = None
            for ref in (bot_uid, bot_peer):
                try:
                    await cli.promote_chat_member(group_id, ref, privileges=bot_privs)
                    promoted = True
                    break
                except Exception as exc:
                    bot_exc = exc
            if not promoted and bot_exc is not None:
                problems.append(f"تعذر ترقية البوت: {type(bot_exc).__name__}: {str(bot_exc)[:120]}")
        if owner_added:
            try:
                await cli.promote_chat_member(
                    group_id, owner_uid,
                    privileges=ChatPrivileges(can_manage_chat=True, can_change_info=True,
                        can_delete_messages=True, can_restrict_members=True, can_invite_users=True,
                        can_pin_messages=True, can_manage_video_chats=True, can_promote_members=True,
                        is_anonymous=False))
            except Exception as exc:
                problems.append(f"تعذر ترقية مالك البوت: {type(exc).__name__}: {str(exc)[:120]}")
    except Exception as exc:
        problems.append(f"تعذر تحميل صلاحيات المشرف: {type(exc).__name__}: {str(exc)[:150]}")

    owner_invite = ""
    if not owner_added:
        try:
            owner_invite = str(await cli.export_chat_invite_link(group_id) or "")
        except Exception:
            try:
                invite = await cli.create_chat_invite_link(group_id, name="مالك البوت")
                owner_invite = str(getattr(invite, "invite_link", "") or "")
            except Exception:
                owner_invite = ""
        if owner_invite:
            # البوت هو اللي هيبعت الرابط للمالك في الخاص (jk_assist_boot) بدل رسالة الخطأ
            JK_ASSIST_OWNER_INVITE.update(link=owner_invite, group=group_id)
            problems = [x for x in problems if x != owner_error]

    if created:
        try:
            await cli.send_message(group_id, f"تم تجهيز جروب المطور والتخزين لبوت {get_bot_name()}.")
        except Exception:
            pass

    if problems:
        details = "\n".join(problems)
        JK_ASSIST_GROUP_NOTICE = (
            "تم إنشاء مجموعة المطور، لكن بعض الخطوات لم تكتمل تلقائيًا:\n" + details
        )
    else:
        r.delete(f"{hmshelp}:AssistGroupSetupWarning")

async def _boot():
    global JK_ASSIST_GROUP_NOTICE
    JK_ASSIST_GROUP_NOTICE = ""
    sess = r.get(f"{hmshelp}:AssistSession")
    if not sess:
        return False, "no-session"
    # redis-py commonly returns bytes; Pyrogram's session_string parser expects
    # a text string.  Without this conversion login succeeds but the assistant
    # immediately fails to start on the next step.
    if isinstance(sess, bytes):
        try:
            sess = sess.decode("utf-8", "strict")
        except UnicodeDecodeError:
            return False, "جلسة الحساب المساعد تالفة، أعد الربط"
    if not isinstance(sess, str) or not sess.strip():
        return False, "جلسة الحساب المساعد تالفة، أعد الربط"
    sess = sess.strip()
    await _shutdown()
    cli = Client("jk_assist", api_id=app.api_id, api_hash=app.api_hash, session_string=sess, in_memory=True)

    async def _abort(stage, exc):
        """يسجّل السبب الحقيقي في السجل ويقفل العميل نص المشغّل عشان المحاولة الجاية تبدأ نضيفة."""
        import traceback as _tb
        print(f"assistant boot [{stage}]: {type(exc).__name__}: {exc}", flush=True)
        try:
            _tb.print_exception(type(exc), exc, exc.__traceback__)
        except Exception:
            pass
        JK_ASSIST.update(cli=None, calls=None, me=None)
        try:
            await cli.stop()
        except Exception:
            pass
        if isinstance(exc, ImportError):
            return False, jk_err_text(exc)
        return False, f"{stage}: {type(exc).__name__}: {str(exc)[:150]}"

    try:
        await cli.start()
        me = await cli.get_me()
    except Exception as e:
        return await _abort("start", e)
    JK_ASSIST.update(cli=cli, me=me, calls=None)
    try:
        r.set(f"{hmshelp}:AssistId", me.id)
    except Exception:
        pass
    try:
        await jk_ensure_assist_dev_group(cli, me.id)
    except Exception as e:
        JK_ASSIST_GROUP_NOTICE = (
            f"تعذر إنشاء جروب المطور تلقائيًا: {type(e).__name__}: {str(e)[:180]}"
        )
        print(f"assistant developer group: {JK_ASSIST_GROUP_NOTICE}")
    try:
        try:
            calls = jk_load_calls(cli)
        except ImportError as first_import_error:
            # مكتبة ناقصة (مثلا ntgcalls): نثبتها تلقائي مرة واحدة ونعيد المحاولة
            from bot import deps as _jk_deps
            installed = await asyncio.get_running_loop().run_in_executor(None, _jk_deps.ensure)
            if not installed:
                why = _jk_deps.last_error()
                raise ImportError(f"{first_import_error}" + (f" | pip: {why[:120]}" if why else "")) from first_import_error
            calls = jk_load_calls(cli)
    except ImportError as e:
        return await _abort("py-tgcalls import", e)
    except Exception as e:
        return await _abort("py-tgcalls init", e)

    async def _on_update(_, update):
        try:
            if type(update).__name__ in ("StreamEnded", "StreamAudioEnded"):
                cid = getattr(update, "chat_id", None)
                if cid:
                    await _next(cid)
        except Exception as ex:
            JK_LAST_ERR["call"] = f"next: {ex}"

    try:
        calls.on_update()(_on_update)
    except Exception:
        try:
            from pytgcalls import filters as _fl
            calls.on_update(_fl.stream_end())(_on_update)
        except Exception:
            try:
                calls.on_stream_end()(_on_update)
            except Exception as ex:
                JK_LAST_ERR["call"] = f"update hook: {ex}"
    try:
        await calls.start()
    except Exception as e:
        return await _abort("py-tgcalls start", e)
    JK_ASSIST["calls"] = calls
    return True, ""

async def _shutdown():
    cli = JK_ASSIST.get("cli")
    JK_ASSIST.update(cli=None, calls=None, me=None)
    JK_Q.clear()
    JK_NOW.clear()
    if cli:
        try:
            await cli.stop()
        except Exception:
            pass

def jk_friendly_assist_err(text):
    """يحوّل أخطاء تليجرام الخام لجملة مفهومة بدل ما تظهر للمستخدم، ويوضّح السبب الحقيقي لما يكون معروف."""
    t = str(text or "")
    up = t.upper()
    detail = " ".join(t.split())[:140]
    if any(k in up for k in ("AUTH_KEY", "SESSION_REVOKED", "SESSION_EXPIRED", "USER_DEACTIVATED", "401")):
        return "جلسة الحساب المساعد انتهت. اضغط «ربط الحساب المساعد» وسجّل مرة تانية."
    if "FLOOD" in up:
        return "تليجرام طلب انتظار قصير، هيتحاول تلقائيًا."
    if any(k in t for k in ("ModuleNotFoundError", "ImportError", "No module named", "cannot import name",
                            "مكتبة ناقصة", "py-tgcalls import", "ntgcalls")):
        return ("مكتبة تشغيل الصوت (py-tgcalls) مش متثبتة أو نسختها مش متوافقة على السيرفر.\n"
                "نفّذ: pip install -r requirements.txt وبعدها أعد تشغيل البوت."
                + (f"\n(التفاصيل: {detail})" if detail else ""))
    if "py-tgcalls" in t or "pytgcalls" in t:
        return "فشل تشغيل محرك المكالمات (py-tgcalls)." + (f"\n(التفاصيل: {detail})" if detail else "")
    if "TIMEOUT" in up or "TIMED OUT" in up:
        return "تليجرام اتأخر في الرد، حاول إعادة الربط بعد شوية."
    if any(k in up for k in ("CONNECTIONERROR", "CONNECTION RESET", "NETWORK", "OSERROR", "NAME RESOLUTION")):
        return "مشكلة اتصال بالانترنت من السيرفر، حاول إعادة الربط بعد شوية."
    return "تعذر تشغيل الحساب المساعد حاليًا، حاول إعادة الربط." + (f"\n(السبب: {detail})" if detail and t != "no-session" else "")


def jk_assist_boot():
    try:
        ok, msg = jk_run(_boot(), 90)
        invite = JK_ASSIST_OWNER_INVITE.get("link")
        if invite:
            sent_key = f"{hmshelp}:AssistOwnerInviteSent:{JK_ASSIST_OWNER_INVITE.get('group')}"
            if not r.get(sent_key):
                try:
                    app.send_message(
                        int(jk_owner_id()),
                        "- انضم هنا في جروب التخزين 👇.",
                        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("انضم في جروب التخزين", url=invite)]]))
                    r.set(sent_key, 1, ex=86400)
                except Exception as invite_error:
                    print(f"assistant owner invite delivery: {type(invite_error).__name__}: {invite_error}")
        if JK_ASSIST_GROUP_NOTICE:
            warning_key = f"{hmshelp}:AssistGroupSetupWarning"
            if not r.get(warning_key):
                r.set(warning_key, 1, ex=3600)
                try:
                    app.send_message(int(jk_owner_id()), "⚠️ " + JK_ASSIST_GROUP_NOTICE)
                except Exception as notify_error:
                    print(f"assistant group warning delivery: {type(notify_error).__name__}: {notify_error}")
        if not ok and msg != "no-session":
            JK_LAST_ERR["call"] = msg
            jk_dev_alert("assist-boot", "⚠️ مشكلة في الحساب المساعد", jk_friendly_assist_err(msg))
        return ok, msg
    except Exception as e:
        JK_LAST_ERR["call"] = f"boot: {e}"
        jk_dev_alert("assist-boot", "⚠️ مشكلة في الحساب المساعد", jk_friendly_assist_err(f"{type(e).__name__}: {e}"))
        return False, jk_err_text(e)

def jk_assist_stop(clear=True):
    try:
        jk_run(_shutdown(), 30)
    except Exception:
        pass
    if clear:
        r.delete(f"{hmshelp}:AssistSession")

def jk_assist_ready():
    return bool(JK_ASSIST.get("calls"))

def jk_assist_status():
    group_ready = bool(r.get(f"{hmshelp}:AssistDevGroup") and r.get(f"DevGroup:{hmshelp}"))
    group_line = "\nجروب المطور والتخزين: جاهز ✅" if group_ready else "\nجروب المطور والتخزين: غير مجهز ⚠️"
    if jk_assist_ready():
        me = JK_ASSIST["me"]
        return (f"شغال ✅\nالاسم: {me.first_name}\nاليوزر: @{me.username}\nالايدي: {me.id}" if me.username else
                f"شغال ✅\nالاسم: {me.first_name}\nالايدي: {me.id}") + group_line
    if r.get(f"{hmshelp}:AssistSession"):
        return f"مربوط لكن غير شغال ❌\n{jk_friendly_assist_err(JK_LAST_ERR['call'])}" + group_line
    return "غير مربوط ❌ (استخدم: ربط الحساب المساعد)"


def jk_resolve(q, video=False):
    import yt_dlp
    target = q if q.startswith("http") else f"ytsearch1:{q}"
    base = {**jk_ydl_base(), "skip_download": True}

    def has(f, k):
        return f.get(k) not in (None, "none")

    def pick(info):
        """اختيار الصيغة يدويا (من غير format selector) عشان ما يحصلش Requested format is not available"""
        fl = [f for f in (info.get("formats") or []) if f.get("url") and f.get("protocol") != "mhtml"
              and "storyboard" not in str(f.get("format_note") or "").lower()]
        comb = [f for f in fl if has(f, "vcodec") and has(f, "acodec")]
        vonly = [f for f in fl if has(f, "vcodec") and not has(f, "acodec")]
        aonly = [f for f in fl if has(f, "acodec") and not has(f, "vcodec")]
        key_v = lambda f: ((f.get("height") or 0), (f.get("tbr") or 0))
        key_a = lambda f: ((f.get("abr") or 0), (f.get("tbr") or 0))
        if video:
            c = [f for f in comb if (f.get("height") or 0) <= 720] or comb
            if c:
                f = max(c, key=key_v)
                return f["url"], None, f.get("http_headers")
            v = [f for f in vonly if (f.get("height") or 0) <= 480] or vonly
            if v and aonly:
                fv, fa = max(v, key=key_v), max(aonly, key=key_a)
                return fv["url"], fa["url"], fv.get("http_headers")
        else:
            if aonly:
                f = max(aonly, key=key_a)
                return f["url"], None, f.get("http_headers")
            if comb:
                f = min(comb, key=key_v)
                return f["url"], None, f.get("http_headers")
        if fl:
            f = fl[-1]
            return f["url"], None, f.get("http_headers")
        return info.get("url"), None, None

    info, last, picked = None, None, (None, None, None)
    for client in JK_CLIENTS:
        try:
            with yt_dlp.YoutubeDL(jk_with_client(base, client)) as ydl:
                i = ydl.extract_info(target, download=False)
            if i.get("entries"):
                i = i["entries"][0]
            p = pick(i)
            if p[0]:
                info, picked = i, p
                break
            last, info = RuntimeError("no playable formats"), (info or i)
        except Exception as e:
            last = e
    if info is None:
        raise last or RuntimeError("no info")
    stream, audio, hdrs = picked
    return {
        "title": info.get("title") or "Unknown", "dur": jk_fmt_dur(info.get("duration")),
        "url": info.get("webpage_url") or q, "stream": stream, "audio": audio, "headers": hdrs or info.get("http_headers"),
        "thumb": info.get("thumbnail"), "uploader": info.get("uploader") or info.get("channel") or "",
        "views": info.get("view_count"), "query": q, "video": video, "local": False,
    }

JK_CARD_NAME = "𓏺 𝗕𝗼𝘁 𝗟𝗼𝗹𝗮 .🎸"

JK_FONT_PATHS = ("/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf", "/usr/share/fonts/truetype/noto/NotoSansArabic-ExtraBold.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/dejavu/DejaVuSans.ttf", "DejaVuSans.ttf", "arial.ttf")

JK_SYM_FONTS = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/noto/NotoSansSymbols2-Regular.ttf",
                "/usr/share/fonts/truetype/noto/NotoSansEgyptianHieroglyphs-Regular.ttf",
                "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/truetype/freefont/FreeSans.ttf")

JK_EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

def jk_font(size):
    try:
        from PIL import ImageFont
    except Exception:
        return None
    for p in JK_FONT_PATHS:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    try:
        return ImageFont.load_default()
    except Exception:
        return None

def jk_raqm():
    try:
        from PIL import features
        return bool(features.check("raqm"))
    except Exception:
        return False

def jk_shape(text):
    """تجهيز النص العربي للرسم: لو PIL فيها raqm بتعمل التشكيل والاتجاه لوحدها (بدون عكس يدوي)"""
    if not _re.search(r"[\u0600-\u06FF]", text):
        return text
    if jk_raqm():
        return text
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return _re.sub(r"[\u0600-\u06FF]+", "♪", text)

def jk_draw_text(d, xy, text, font, fill):
    kw = {}
    if jk_raqm() and _re.search(r"[\u0600-\u06FF]", text):
        kw = {"direction": "rtl", "language": "ar"} if not _re.search(r"[A-Za-z]", text) else {"language": "ar"}
    try:
        d.text(xy, text, font=font, fill=fill, stroke_width=1, stroke_fill=fill, **kw)
    except Exception:
        d.text(xy, text, font=font, fill=fill, stroke_width=1, stroke_fill=fill)

def jk_draw_fancy(img, xy, text, size, fill=(255, 255, 255)):
    """يرسم اسم فيه حروف رياضية/هيروغليفي/ايموجي حرف حرف، ويتخطى اللي مفيش له خط"""
    from PIL import ImageFont, ImageDraw, Image
    d = ImageDraw.Draw(img)
    fonts = []
    for pth in JK_SYM_FONTS:
        try:
            fonts.append(ImageFont.truetype(pth, size))
        except Exception:
            continue
    if not fonts:
        return xy[0]
    try:
        blank = bytes(fonts[0].getmask("\U0010FFFF"))
    except Exception:
        blank = None
    emoji_font = None
    try:
        emoji_font = ImageFont.truetype(JK_EMOJI_FONT, 109)
    except Exception:
        pass
    x, y = xy
    for ch in text:
        if ch == " ":
            x += size * 0.3
            continue
        done = False
        if ord(ch) >= 0x1F000 and emoji_font:
            try:
                tile = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
                ImageDraw.Draw(tile).text((0, 0), ch, font=emoji_font, embedded_color=True)
                tile = tile.resize((int(136 * size / 109 * 0.9), int(128 * size / 109 * 0.9)))
                img.paste(tile, (int(x), int(y)), tile)
                x += tile.size[0]
                done = True
            except Exception:
                done = False
        if done:
            continue
        for f in fonts:
            try:
                if blank is not None and bytes(f.getmask(ch)) == bytes(f.getmask("\U0010FFFF")):
                    continue
                d.text((x, y), ch, font=f, fill=fill)
                x += f.getlength(ch) + 2
                break
            except Exception:
                continue
    return x

def jk_owner_id():
    """ايدي المطور الاساسي لهذا البوت (بيتقرأ من اعدادات البوت نفسه، فلو اتغير المطور الصورة تتغير تلقائي)"""
    try:
        return int(r.get(f"{hmshelp}botowner"))
    except Exception:
        return JK_DEV_ID

def jk_card_name():
    """اسم البوت اللي بيتكتب في صورة التشغيل تلقائي: الاسم اللي المطور حطه، او اسم البوت في تيليجرام (بالزخرفة والايموجي زي ما هو)"""
    try:
        v = r.get(f"{hmshelp}:BotName")
        if isinstance(v, bytes):
            v = v.decode("utf-8", "ignore")
        if v and str(v).strip():
            return str(v).strip()
    except Exception:
        pass
    try:
        nm = getattr(app.me, "first_name", None)
        if nm and nm.strip():
            return nm.strip()
    except Exception:
        pass
    return JK_CARD_NAME

_JK_DEVLBL = {"t": 0, "id": None, "name": None}

def jk_dev_label():
    """اسم المطور على زر المطور تحت كارت التشغيل (تلقائي من حساب المطور)"""
    try:
        oid = jk_owner_id()
        if _JK_DEVLBL["id"] == oid and _tm.time() - _JK_DEVLBL["t"] < 3600 and _JK_DEVLBL["name"]:
            return _JK_DEVLBL["name"]
        ch = app.get_chat(oid)
        nm = " ".join(x for x in (getattr(ch, "first_name", None), getattr(ch, "last_name", None)) if x).strip()
        if nm:
            _JK_DEVLBL.update(t=_tm.time(), id=oid, name=nm[:40])
            return nm[:40]
    except Exception:
        pass
    return JK_DEV_BTN_PLAYER

def jk_draw_heading(bg, d, x, y, name, maxw=640):
    """العنوان الكبير في الكارت: اسم البوت (بالزخرفة والايموجي) + PlAYiNg ، والحجم بيصغر لو الاسم طويل"""
    from PIL import ImageFont, Image
    play = "PlAYiNg"
    ar = bool(_re.search(r"[\u0600-\u06FF]", name)) and not _re.search(r"[^\u0000-\u06FF\s]", name)
    size = 54
    for size in (54, 48, 42, 36, 30):
        try:
            bf = ImageFont.truetype(JK_SYM_FONTS[0], size)
        except Exception:
            bf = jk_font(size)
        pw = bf.getlength(" " + play)
        if ar:
            nw = jk_font(size).getlength(jk_shape(name))
        else:
            nw = jk_draw_fancy(Image.new("RGB", (2400, 220)), (0, 0), name, size)
        if nw + pw <= maxw:
            break
    if ar:
        jk_draw_text(d, (x, y), jk_shape(name), jk_font(size), (255, 255, 255))
        nx = x + nw
    else:
        nx = jk_draw_fancy(bg, (x, y), name, size, (255, 255, 255))
    d.text((nx + size * 0.3, y), play, font=bf, fill=(255, 255, 255), stroke_width=1, stroke_fill=(255, 255, 255))

def jk_make_card(item, cid):
    """كارت التشغيل (صورة الغلاف + العنوان + شريط التقدم)"""
    try:
        from PIL import Image, ImageDraw, ImageFilter, ImageOps
        dev_path = None
        try:
            dev_path = jk_user_photo(app, jk_owner_id())      # الصورة المربعة في كارت التشغيل = صورة المطور دايما
        except Exception:
            pass
        if not dev_path:
            try:
                dev_path = jk_bot_photo_path(app)         # احتياطي لو صورة المطور مش متاحة
            except Exception:
                pass
        dev_im = Image.open(dev_path).convert("RGB") if dev_path else None
        im = None
        if item.get("thumb"):
            try:
                im = Image.open(_io.BytesIO(requests.get(item["thumb"], timeout=3).content)).convert("RGB")
            except Exception:
                im = None
        if im is None:
            im = dev_im
        if im is None:
            return None
        W, H = 1280, 720
        bg = ImageOps.fit(im, (W, H)).filter(ImageFilter.GaussianBlur(28))
        bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.42)
        cover = ImageOps.fit(dev_im or im, (360, 360))   # تكبير صورة المطور في كارت التشغيل
        frame = Image.new("RGB", (376, 376), (255, 255, 255))
        frame.paste(cover, (8, 8))
        bg.paste(frame, (150, 166))
        d = ImageDraw.Draw(bg)
        f1, f2, f3 = jk_font(54), jk_font(34), jk_font(30)
        try:
            jk_draw_heading(bg, d, 600, 170, jk_card_name())
        except Exception as e:
            print(f"card name: {e}")
            jk_draw_text(d, (600, 170), "PlAYiNg", f1, (255, 255, 255))
        title_raw = str(item["title"])
        if len(title_raw) > 34:
            title_raw = title_raw[:33] + "…"
        jk_draw_text(d, (600, 270), jk_shape(title_raw), f2, (235, 235, 235))
        sub_raw = str(item.get("uploader", ""))[:30]
        sub = jk_shape(sub_raw)
        if item.get("views"):
            sub += f" - {item['views']:,} views"
        jk_draw_text(d, (600, 330), sub, f3, (200, 200, 200))
        d.line((600, 450, 1180, 450), fill=(120, 120, 120), width=5)
        d.ellipse((592, 442, 608, 458), fill=(255, 255, 255))
        d.text((600, 475), "00:00", font=f3, fill=(255, 255, 255))
        d.text((1080, 475), item["dur"], font=f3, fill=(255, 255, 255))
        _os.makedirs(JK_TMP, exist_ok=True)
        path = _os.path.join(JK_TMP, f"card_{cid}.jpg")
        bg.save(path, "JPEG", quality=88)
        return path
    except Exception as e:
        JK_LAST_ERR["call"] = f"card: {e}"
        return None

def jk_announce(cid, item, reply_to=None, to=None):
    src = "YouTube" if (item.get("url") and not item.get("local")) else "Telegram"
    cap = (f"<b>➲ Sᴛᴀʀᴛᴇᴅ Sᴛʀᴇᴀᴍɪɴɢ | ▶️ {src}</b>\n\n<b>▸ Tɪᴛʟᴇ: {_html.escape(str(item['title'])[:120])}</b>\n"
           f"<b>▸ Dᴜʀᴀᴛɪᴏɴ: {item['dur']} ◂</b>\n<b>▸ Rᴇǫᴜᴇsᴛᴇᴅ ʙʏ: {item['by']}</b>")
    photo = jk_make_card(item, cid) or item.get("thumb")
    return jk_send(to or cid, cap, rows=jk_player_rows(cid), photo=photo, reply_to=reply_to, html_mode=True)

JK_JOIN_LOCKS = {}

async def _jk_fresh_link(cid):
    """رابط دعوة جديد بدون ما نلغي الرابط الاساسي للجروب (export_chat_invite_link بيلغي القديم وده سبب INVITE_HASH_EXPIRED)"""
    try:
        lk = await app.create_chat_invite_link(cid, name="assist", expire_date=datetime.now() + timedelta(minutes=10))
        if lk and lk.invite_link:
            return lk.invite_link
    except Exception:
        pass
    try:
        full = await app.get_chat(cid)
        if getattr(full, "invite_link", None):
            return full.invite_link
    except Exception:
        pass
    return await app.export_chat_invite_link(cid)

async def _ensure_in_chat(cid, username):
    lock = JK_JOIN_LOCKS.setdefault(cid, _aio.Lock())
    async with lock:
        return await _ensure_in_chat_inner(cid, username)

async def _ensure_in_chat_inner(cid, username):
    cli = JK_ASSIST["cli"]
    me = JK_ASSIST["me"]
    try:
        mem = await cli.get_chat_member(cid, "me")
        if mem.status not in (ChatMemberStatus.BANNED, ChatMemberStatus.LEFT):
            return None
    except Exception:
        pass
    # لو البوت حظره قبل كده نفك الحظر قبل الانضمام
    try:
        bm = await app.get_chat_member(cid, me.id)
        if bm.status == ChatMemberStatus.BANNED:
            await app.unban_chat_member(cid, me.id)
    except Exception:
        pass
    last = "unknown"
    use_username = username
    for attempt in range(3):
        try:
            target = use_username or await _jk_fresh_link(cid)
        except Exception as e:
            return f"invite: {e}"
        try:
            await cli.join_chat(target)
            return None
        except Exception as e:
            n = type(e).__name__
            last = f"{n}: {e}"
            if n == "UserAlreadyParticipant":
                return None
            if n == "InviteRequestSent":
                try:
                    await app.approve_chat_join_request(cid, me.id)
                    return None
                except Exception as e2:
                    return f"approve: {e2}"
            if n in ("InviteHashExpired", "InviteHashInvalid", "UsernameInvalid", "UsernameNotOccupied"):
                use_username = None          # نجيب رابط دعوة جديد ونحاول تاني
                await _aio.sleep(1)
                continue
            if n in ("UserBannedInChannel", "ChannelBanned"):
                try:
                    await app.unban_chat_member(cid, me.id)
                except Exception:
                    pass
                await _aio.sleep(1)
                continue
            if n == "FloodWait":
                return last
            return last
    return last

def jk_support_text(extra=""):
    return f"حدث خطأ اثناء انضمام الحساب المساعد\nتواصل مع الدعم لحل المشكلة\n\n{jk_group_url()}" + (f"\n\n{extra}" if extra else "")

class JKNeedAdmin(Exception):
    pass

def jk_play_safe(cid, item, un):
    """تشغيل مع اعادة محاولة واحدة (يتأكد ان الحساب المساعد داخل الجروب) لو حصل TimeoutError.
    ChatAdminRequired = مفيش كول نشط والمساعد مش مشرف يفتحه -> بنرد برسالة بس (من غير ما نرفعه مشرف)"""
    try:
        return jk_run(_play_item(cid, item), 90)
    except Exception as e0:
        n0 = type(e0).__name__
        if n0 == "ChatAdminRequired":
            # The call may already be open while the assistant is not a
            # participant/admin yet.  Join it first instead of reporting a
            # misleading "start the call" message.
            err = jk_run(_ensure_in_chat(cid, un), 60)
            if err:
                raise JKNeedAdmin(err)
            return jk_run(_play_item(cid, item), 90)
        if n0 != "TimeoutError":
            raise
        err = jk_run(_ensure_in_chat(cid, un), 60)
        if err:
            raise RuntimeError(err)
        return jk_run(_play_item(cid, item), 90)

def jk_cmd_play(c, m, query, video, tgt=None):
    cid = tgt.id if tgt else m.chat.id
    k = jk_k()
    if not jk_assist_ready():
        return m.reply(jk_assist_unavailable_text(), quote=True)
    _H = _enums.ParseMode.HTML
    if jk_is_nsfw(query) or (m.text and jk_is_nsfw(m.text)):
        return m.reply(f"<b>{JK_NSFW_MSG}</b>", quote=True, parse_mode=_H)
    wait = m.reply("<b>جاري التشغيل انتظر قليلاً ..🚦</b>", parse_mode=_H)
    try:
        item = None
        rm = m.reply_to_message
        media = None
        if rm:
            media = rm.audio or rm.voice or rm.video or rm.document or rm.video_note
        if media and not query:
            path = c.download_media(rm, file_name=_os.path.join(JK_TMP, f"{cid}_{rm.id}_"))
            title = getattr(media, "title", None) or getattr(media, "file_name", None) or "Telegram File"
            item = {"title": title, "dur": jk_fmt_dur(getattr(media, "duration", 0)), "url": "", "stream": path,
                    "audio": None, "headers": None, "thumb": None, "uploader": "", "views": None, "query": None,
                    "video": bool(video or rm.video or rm.video_note), "local": True, "tmpfile": path}
        elif query:
            item = jk_resolve(query, video)
        else:
            wait.edit_text(f"{k} اكتب اسم الاغنية بعد الامر او رد على ملف صوتي/فيديو")
            return
        if jk_is_nsfw(item.get("title")):
            wait.edit_text(f"<b>{JK_NSFW_MSG}</b>", parse_mode=_H)
            return
        if not item.get("stream"):
            wait.edit_text(f"{k} ما قدرت اجيب رابط التشغيل (يوتيوب حاجب الطلب؟ جرب تحط cookies.txt)")
            return
        item["by"] = _html.escape(tgt.title or "Channel") if tgt else jk_sender_name(m)
        un = getattr(tgt or m.chat, "username", None)
        err = jk_run(_ensure_in_chat(cid, un), 60)
        if err:
            JK_LAST_ERR["call"] = err
            jk_dev_alert(f"assist-join:{cid}", "⚠️ الحساب المساعد ما قدر ينضم", f"الجروب/القناة: {tgt.title if tgt else m.chat.title}\nالايدي: {cid}\nالخطأ: {str(err)[:300]}")
            wait.edit_text(jk_support_text())
            return
        if cid in JK_NOW:
            # بدل رسالة "تمت الاضافة لقائمة التشغيل" بنظهر كارت التشغيل بالازرار زي البوتات التانية
            JK_Q.setdefault(cid, []).append(item)
            try:
                wait.delete()
            except Exception:
                pass
            if tgt:
                sent = None
                try:
                    sent = jk_announce(cid, item)
                except Exception as e3:
                    print(f"announce channel queue: {e3}")
                if not sent:
                    jk_announce(cid, item, reply_to=m.id, to=m.chat.id)
            else:
                jk_announce(cid, item, reply_to=m.id)
            return
        try:
            try:
                jk_play_safe(cid, item, un)
            except Exception as e0:
                n0 = type(e0).__name__
                if not item.get("local") and item.get("query") and n0 not in ("NoActiveGroupCall", "AlreadyJoinedError", "JKNeedAdmin"):
                    wait.edit_text("<b>جاري التشغيل انتظر قليلاً ..🚦</b>", parse_mode=_H)
                    if item["video"]:
                        path = jk_download_local(item["query"])
                    else:
                        _, path = jk_ydl_download(item["query"], ["bestaudio/best", "b", "best"],
                                                   {"max_filesize": 150 * 1024 * 1024})
                    item.update(stream=path, audio=None, headers=None, local=True, tmpfile=path)
                    jk_run(_play_item(cid, item), 90)
                else:
                    raise
        except Exception as e:
            n = type(e).__name__
            JK_LAST_ERR["call"] = f"{n}: {e}"
            if n not in ("NoActiveGroupCall", "AlreadyJoinedError", "JKNeedAdmin"):
                jk_dev_alert(f"assist-play:{n}", "⚠️ مشكلة في تشغيل الحساب المساعد", f"الجروب/القناة: {tgt.title if tgt else m.chat.title}\nالايدي: {cid}\nالخطأ: {n}: {str(e)[:300]}")
            if n == "NoActiveGroupCall":
                wait.edit_text("قم بتشغيل المكالمة أولاً ..🚦")
                return
            elif n == "JKNeedAdmin":
                detail = str(e).strip()
                if detail and detail != "no-active-call":
                    wait.edit_text(jk_support_text(detail))
                else:
                    wait.edit_text("قم بتشغيل المكالمة أولاً ..🚦")
                return
            elif n == "AlreadyJoinedError":
                JK_NOW[cid] = item
            else:
                wait.edit_text(jk_support_text(jk_clean_err(e)))
                return
        try:
            wait.delete()
        except Exception:
            pass
        if tgt:
            sent = None
            try:
                sent = jk_announce(cid, item)
            except Exception as e3:
                print(f"announce channel: {e3}")
            if not sent:
                jk_announce(cid, item, reply_to=m.id, to=m.chat.id)
        else:
            jk_announce(cid, item, reply_to=m.id)
    except Exception as e:
        JK_LAST_ERR["call"] = f"play: {e}"
        try:
            wait.edit_text(f"{k} حصل خطأ: {jk_clean_err(e)}")
        except Exception:
            pass

def jk_cmd_search(m, q):
    k = jk_k()
    try:
        import yt_dlp
        with yt_dlp.YoutubeDL({"quiet": True, "extract_flat": True, "skip_download": True}) as ydl:
            info = ydl.extract_info(f"ytsearch5:{q}", download=False)
        lines = []
        for i, e in enumerate(info.get("entries", [])[:5], 1):
            lines.append(f"{i}) {e.get('title')} ({jk_fmt_dur(e.get('duration'))})\n{e.get('url')}")
        m.reply((f"{k} نتائج البحث عن: {q}\n\n" + "\n\n".join(lines)) if lines else f"{k} مفيش نتائج", quote=True,
                disable_web_page_preview=True)
    except Exception as e:
        m.reply(f"{k} خطأ في البحث: {str(e)[:120]}", quote=True)

def jk_cmd_download(c, m, q, video):
    k = jk_k()
    _H = _enums.ParseMode.HTML
    if jk_is_nsfw(q):
        return m.reply(f"<b>{JK_NSFW_MSG}</b>", quote=True, parse_mode=_H)
    wait = m.reply("<b>جاري البحث انتظر قليلاً .🚦</b>", quote=True, parse_mode=_H)
    path = None
    try:
        if video:
            fmts = ["best[height<=480][ext=mp4]", "best[height<=480]", "bv*[height<=480]+ba/b[height<=480]", "b", "best", "worst"]
            extra = {"max_filesize": 150 * 1024 * 1024, "merge_output_format": "mp4"}
        else:
            fmts = ["bestaudio/best", "b", "best", "worst"]
            extra = {"max_filesize": 150 * 1024 * 1024,
                     "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "128"}]}
        info, path = jk_ydl_download(q, fmts, extra)
        if not video:
            mp3 = _os.path.splitext(path)[0] + ".mp3"
            if _os.path.exists(mp3):
                path = mp3
        if jk_is_nsfw(info.get("title")):
            return wait.edit_text(f"<b>{JK_NSFW_MSG}</b>", parse_mode=_H)
        if not _os.path.exists(path):
            return wait.edit_text(f"{k} الملف كبير او ما اتحملش")
        cap = f"{k} {info.get('title')}\n{k} بواسطة {_html.unescape(jk_sender_name(m))}"
        if video:
            m.reply_video(path, caption=cap, duration=int(info.get("duration") or 0), quote=True)
        else:
            m.reply_audio(path, caption=cap, title=info.get("title"), performer=info.get("uploader"),
                          duration=int(info.get("duration") or 0), quote=True)
        wait.delete()
    except Exception as e:
        try:
            wait.edit_text(f"{k} حصل خطأ في التحميل: {jk_clean_err(e)}")
        except Exception:
            pass
    finally:
        if path and _os.path.exists(path):
            try:
                _os.remove(path)
            except Exception:
                pass

JK_YT_ASK = "عاوز تنزل اي ؟"

JK_YT_SRC = {}

def jk_bot_username(c=None):
    """يوزر البوت متاخد من التوكن (getMe) - مفيش يوزر ثابت في الكود"""
    un = globals().get("botUsername") or ""
    if not un and c is not None:
        try:
            un = c.get_me().username or ""
        except Exception:
            un = ""
    return un

class _JkMsgProxy:
    """نفس الرسالة بس المرسل = اللي ضغط الزر (عشان التشغيل يتسجل باسمه)"""
    def __init__(self, msg, user):
        self._m = msg
        self.from_user = user
        self.text = None
        self.reply_to_message = None

    def __getattr__(self, name):
        return getattr(self._m, name)

def jk_cmd_yt(c, m, q):
    k = jk_k()
    _H = _enums.ParseMode.HTML
    if jk_is_nsfw(q):
        return m.reply(f"<b>{JK_NSFW_MSG}</b>", quote=True, parse_mode=_H)
    wait = m.reply("<b>جاري البحث انتظر قليلاً .🚦</b>", quote=True, parse_mode=_H)
    path = None
    try:
        # m4a مباشرة من غير تحويل mp3 بـ ffmpeg (التحويل كان بياخد ثواني اضافية قبل الارسال)
        fmts = ["bestaudio[ext=m4a]/bestaudio/best", "b", "best", "worst"]
        extra = {"max_filesize": 150 * 1024 * 1024}
        info, path = jk_ydl_download(q, fmts, extra)
        mp3 = _os.path.splitext(path)[0] + ".mp3"
        if _os.path.exists(mp3):
            path = mp3
        if jk_is_nsfw(info.get("title")):
            return wait.edit_text(f"<b>{JK_NSFW_MSG}</b>", parse_mode=_H)
        if not _os.path.exists(path):
            return wait.edit_text(f"{k} الملف كبير او ما اتحملش")
        un = jk_bot_username(c)
        cap = f"• uploader @{_html.escape(un)}" if un else "• uploader"
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("⚡ بدء التشغيل", callback_data="jkyt:p")]])
        sent = m.reply_audio(path, caption=cap, parse_mode=_H, title=info.get("title"),
                             performer=info.get("uploader") or info.get("channel"),
                             duration=int(info.get("duration") or 0), quote=True, reply_markup=kb)
        try:        # زر ازرق (style=primary) - بايروجرام مايدعمش الالوان فنعدل الزر بـ Bot API
            jk_api("editMessageReplyMarkup", {
                "chat_id": sent.chat.id, "message_id": sent.id,
                "reply_markup": _json.dumps(jk_kb([[("⚡ بدء التشغيل", "cb", "jkyt:p", "primary")]]))})
        except Exception as _e:
            print(f"jkyt blue button: {_e}")
        JK_YT_SRC[(sent.chat.id, sent.id)] = info.get("webpage_url") or info.get("original_url") or q
        if len(JK_YT_SRC) > 500:
            for kk in list(JK_YT_SRC)[:100]:
                JK_YT_SRC.pop(kk, None)
        wait.delete()
    except Exception as e:
        try:
            wait.edit_text(f"{k} حصل خطأ في التحميل: {jk_clean_err(e)}")
        except Exception:
            pass
    finally:
        if path and _os.path.exists(path):
            try:
                _os.remove(path)
            except Exception:
                pass

@app.on_callback_query(filters.regex(r"^jkyt:p$"), group=-47)
def jk_yt_play_cb(c, cq):
    msg = cq.message
    try:
        src = JK_YT_SRC.get((msg.chat.id, msg.id))
        if not src and msg.audio:
            src = f"{msg.audio.title or ''} {msg.audio.performer or ''}".strip()
        if not src:
            cq.answer("مقدرتش اعرف الاغنية، اكتب يوت من جديد", show_alert=True)
        elif not jk_assist_ready():
            cq.answer(jk_assist_unavailable_text(), show_alert=True)
        else:
            cq.answer("جاري التشغيل ⚡")
            _th.Thread(target=jk_cmd_play, args=(c, _JkMsgProxy(msg, cq.from_user), src, False), daemon=True).start()
    except Exception as e:
        print(f"jk_yt_play_cb: {e}")
        try:
            cq.answer("حصل خطأ، جرب تاني", show_alert=True)
        except Exception:
            pass
    cq.stop_propagation()

JK_PAUSE = ("ايقاف مؤقت", "مؤقت", "وقف مؤقت")

JK_RESUME = ("استكمال", "كمل", "استمرار")

JK_QUEUE_EMPTY = "قائمة التشغيل فارغة . ⚡"

JK_SKIP = ("تخطي", "التالي")

JK_STOP = ("ايقاف", "انهاء", "وقف", "اسكت")

def jk_control(cid, action):
    if action in ("pause", "resume"):
        jk_run(_ctl(cid, action), 30)
    elif action == "skip":
        return jk_run(_next(cid), 90) is not None
    elif action == "stop":
        jk_run(_stop_chat(cid))
    elif action == "replay":
        it = JK_NOW.get(cid)
        if it:
            jk_run(_play_item(cid, it), 90)
    return True

JK_CH_SEEN = {}

JK_CH_LOCK = _th.Lock()

JK_CH_IDS = set()

JK_CH_WORDS = ("شغل", "تشغيل", "فيد", "فيديو", "بحث", "تحميل", "نزل", "بنج")

def jk_claim(chid, mid, t):
    """نسخة القناة الاصلية ونسخة الجروب (التحويل التلقائي) لازم تتنفذ مرة واحدة بس"""
    now = _tm.time()
    with JK_CH_LOCK:
        for kk in [x for x, v in JK_CH_SEEN.items() if now - v > 60]:
            JK_CH_SEEN.pop(kk, None)
        tk = (chid, "t", t)
        if mid:
            if (chid, mid) in JK_CH_SEEN:
                return False
            JK_CH_SEEN[(chid, mid)] = now
        elif tk in JK_CH_SEEN and now - JK_CH_SEEN[tk] < 8:
            return False
        JK_CH_SEEN[tk] = now
        return True

def jk_voice_duration_text(seconds):
    """تنسيق مدة مكالمة المجموعة مع إظهار عدد الأيام دائمًا."""
    try:
        total = max(0, int(seconds))
    except Exception:
        total = 0
    days, rem = divmod(total, 86400)
    hours, rem = divmod(rem, 3600)
    minutes = rem // 60

    def unit(value, one, two, few, many):
        if value == 1:
            return one
        if value == 2:
            return two
        if 3 <= value <= 10:
            return f"{value} {few}"
        return f"{value} {many}"

    parts = [unit(days, "يوم واحد", "يومين", "أيام", "يوم")]
    if hours:
        parts.append(unit(hours, "ساعة واحدة", "ساعتين", "ساعات", "ساعة"))
    if minutes:
        parts.append(unit(minutes, "دقيقة واحدة", "دقيقتين", "دقائق", "دقيقة"))
    if len(parts) == 1:
        parts.append("0 دقيقة")
    return " و ".join(parts)

@app.on_message(filters.group & filters.service, group=-399)
def jk_voice_chat_ended(c, m):
    """يرد على خدمة انتهاء مكالمة الفيديو/الصوت بمدة المكالمة الحقيقية من تيليجرام."""
    try:
        ended = getattr(m, "video_chat_ended", None)
        if not ended:
            return
        duration = int(getattr(ended, "duration", 0) or 0)
        body = ("↵ تم إنهاء المكالمة الصوتية\n"
                f"↵ مدة استمرار المكالمة: {jk_voice_duration_text(duration)}")
        m.reply(body, quote=True)
    except Exception as e:
        print(f"jk_voice_chat_ended: {type(e).__name__}: {e}")

@app.on_message((filters.group | filters.channel) & filters.text, group=-400)
def jk_media_handler(c, m):
    t = (m.text or "").strip()
    if not t:
        return
    # لو الرسالة نسخة تلقائية في الجروب المربوط من منشور قناة، الامر لازم يتنفذ على القناة نفسها
    ch_src = None
    sc = getattr(m, "sender_chat", None)
    if sc and sc.type == _enums.ChatType.CHANNEL and m.chat.type != _enums.ChatType.CHANNEL and sc.id != m.chat.id:
        ch_src = sc
    cid = ch_src.id if ch_src else m.chat.id
    if r.get(f"{cid}:musicOff:{hmshelp}"):
        return
    is_chan = m.chat.type == _enums.ChatType.CHANNEL or bool(ch_src)
    if is_chan:
        JK_CH_IDS.add(cid)
        try:
            if not r.sismember(f'jk_channels:{hmshelp}', cid):
                r.sadd(f'jk_channels:{hmshelp}', cid)
        except Exception:
            pass
    if not is_chan and not r.get(f"{cid}:enable:{hmshelp}"):
        return
    nm = get_bot_name()
    if nm and t.startswith(nm + " "):
        t = t[len(nm) + 1:].strip()
    k = jk_k()
    word, _, rest = t.partition(" ")
    rest = rest.strip()
    uid = m.from_user.id if m.from_user else 0

    def is_admin():
        return is_chan or admin_pls(uid, cid)

    if is_chan and (word in JK_CH_WORDS or t in JK_PAUSE or t in JK_RESUME or t in JK_SKIP or t in JK_STOP
                    or t in ("القائمة", "قائمة التشغيل")):
        if ch_src:
            _tm.sleep(1.5)  # نخلي نسخة القناة الاصلية تسبق (لو البوت مشرف في القناة)
        mid = m.id if m.chat.type == _enums.ChatType.CHANNEL else getattr(m, "forward_from_message_id", None)
        if not jk_claim(cid, mid, t):
            m.stop_propagation()

    if word in ("شغل", "تشغيل", "فيد", "فيديو"):
        if not rest and not m.reply_to_message:
            return
        video = word in ("فيد", "فيديو")
        _th.Thread(target=jk_cmd_play, args=(c, m, rest, video, ch_src), daemon=True).start()
        m.stop_propagation()
    if t in JK_PAUSE or t in JK_RESUME or t in JK_SKIP or t in JK_STOP or t in ("القائمة", "قائمة التشغيل"):
        if cid not in JK_NOW:
            m.reply("<b>لا يوجد شئ قيد التشغيل الان 🖱️</b>", quote=True, parse_mode=_enums.ParseMode.HTML)
            m.stop_propagation()
        if t in ("القائمة", "قائمة التشغيل"):
            q = JK_Q.get(cid) or []
            now = JK_NOW[cid]
            body = f"{k} يشغل الان: {now['title']}\n" + "".join(f"{i}) {x['title']}\n" for i, x in enumerate(q, 1))
            m.reply(body, quote=True)
            m.stop_propagation()
        if not is_admin():
            m.reply("يجب انت تكون ادمن للقيام بذلك", quote=True)
            m.stop_propagation()
        act = "pause" if t in JK_PAUSE else "resume" if t in JK_RESUME else "skip" if t in JK_SKIP else "stop"

        def w():
            try:
                ok = jk_control(cid, act)
                msg = {"pause": "ايقاف مؤقت ⏸", "resume": "تم الاستكمال ▶️", "skip": "تم التخطي ⏭" if ok else "خلصت القائمة ⏹",
                       "stop": "تم ايقاف التشغيل ⏹"}[act]
                who = jk_actor(m.from_user) if m.from_user else "المشرف"
                if act == "stop":
                    m.reply("⚡ تم انهاء التشغيل بنجاح", quote=True)
                elif act in ("pause", "resume"):
                    m.reply(f"{'تم ايقاف التشغيل' if act == 'pause' else 'تم إستكمال التشغيل'} بواسطه {who}",
                            quote=True, parse_mode=_enums.ParseMode.HTML)
                elif act == "skip" and not ok:
                    m.reply(JK_QUEUE_EMPTY, quote=True)
                else:
                    m.reply(f"{k} {msg} بواسطة {who}", quote=True, parse_mode=_enums.ParseMode.HTML)
            except Exception as e:
                m.reply(f"{k} خطأ: {str(e)[:100]}", quote=True)

        _th.Thread(target=w, daemon=True).start()
        m.stop_propagation()
    if not is_chan:     # يوت : اسم الاغنية بعد الكلمة، او رد على سؤال البوت بالاسم بس
        _rm = m.reply_to_message
        _ask_reply = bool(_rm and _rm.from_user and _rm.from_user.id == int(hmshelp) and (_rm.text or "").strip() == JK_YT_ASK)
        if word == "يوت" and not rest:
            m.reply(JK_YT_ASK, quote=True)
            m.stop_propagation()
        elif word == "يوت" or _ask_reply:
            _th.Thread(target=jk_cmd_yt, args=(c, m, rest if word == "يوت" else t), daemon=True).start()
            m.stop_propagation()
    if word == "بحث" and rest:
        _th.Thread(target=jk_cmd_search, args=(m, rest), daemon=True).start()
        m.stop_propagation()
    if word in ("تحميل", "نزل") and rest:
        video = word == "تحميل"
        if rest.startswith("صوت "):
            video, rest = False, rest[4:].strip()
        elif rest.startswith("فيديو "):
            video, rest = True, rest[6:].strip()
        _th.Thread(target=jk_cmd_download, args=(c, m, rest, video), daemon=True).start()
        m.stop_propagation()
    if t == "بنج":
        t0 = _tm.time()
        msg = m.reply("🏓 ...", quote=True)
        try:
            msg.edit_text(f"🏓 Pong: {int((_tm.time() - t0) * 1000)}ms")
        except Exception:
            pass
        m.stop_propagation()

JK_ACT_TXT = {"pause": "تم ايقاف التشغيل مؤقتا ⏸", "resume": "تم إستكمال التشغيل ▶️", "replay": "تم اعادة التشغيل 🔁",
              "skip": "تم تخطي التشغيل ⏭", "stop": "تم ايقاف التشغيل ⏹"}

def jk_actor(u):
    """اسم الادمن اللي ضغط (منشن)"""
    try:
        nm = " ".join(x for x in (u.first_name, u.last_name) if x) or u.username or str(u.id)
        return f'<a href="tg://user?id={u.id}">{_html.escape(nm)}</a>'
    except Exception:
        return "المشرف"

@app.on_callback_query(filters.regex(r"^jkc:"), group=-48)
def jk_control_cb(c, m):
    try:
        _, act, cid = m.data.split(":")
        cid = int(cid)
    except Exception:
        return
    if not jk_assist_ready() or cid not in JK_NOW:
        m.answer("لا يوجد شئ قيد التشغيل الان 🖱️", show_alert=True)
        m.stop_propagation()
    _uid = m.from_user.id if m.from_user else 0
    _ok_admin = bool(_uid) and admin_pls(_uid, cid)
    if not _ok_admin and (m.message.chat.type == _enums.ChatType.CHANNEL or cid in JK_CH_IDS) and _uid:
        try:
            _mem = c.get_chat_member(cid, _uid)
            _ok_admin = _mem.status in (_enums.ChatMemberStatus.ADMINISTRATOR, _enums.ChatMemberStatus.OWNER)
        except Exception:
            _ok_admin = False
    if not _ok_admin:
        if m.message.chat.type == _enums.ChatType.CHANNEL or cid in JK_CH_IDS:
            m.answer("بس كخ روح العب بعيد 😂😁", show_alert=True)
        else:
            m.answer("يجب انت تكون ادمن للقيام بذلك", show_alert=True)
        m.stop_propagation()
    try:
        ok = jk_control(cid, act)
        m.answer({"pause": "تم ايقاف التشغيل موقتا ☕🍀", "resume": "تم استكمال التشغيل ☕🍀", "replay": "اعادة التشغيل 🔁",
                  "skip": "تم التخطي ⏭" if ok else "خلصت القائمة ⏹", "stop": "تم انهاء التشغيل بنجاح ⚡"}.get(act, "تم"))
        txt = JK_ACT_TXT.get(act, "تم")
        if act == "skip" and not ok:
            txt = "خلصت القائمة ⏹"
        who = jk_actor(m.from_user) if m.from_user else "المشرف"
        try:
            if act == "stop":
                m.message.reply("⚡ تم انهاء التشغيل بنجاح", quote=True)
            elif act in ("pause", "resume"):
                m.message.reply(f"{'تم ايقاف التشغيل' if act == 'pause' else 'تم إستكمال التشغيل'} بواسطه {who}",
                                quote=True, parse_mode=_enums.ParseMode.HTML)
            elif act == "skip" and not ok:
                m.message.reply(JK_QUEUE_EMPTY, quote=True)
            else:
                m.message.reply(f"<b>{txt} بواسطة</b> {who}", quote=True, parse_mode=_enums.ParseMode.HTML)
        except Exception as e2:
            print(f"jk_control_cb reply: {e2}")
    except Exception as e:
        m.answer(f"خطأ: {str(e)[:100]}", show_alert=True)
    m.stop_propagation()

JK_LOCKS = {
    "السب": ("sb", "منع الاسائة", "رسائل مسيئه", "السب هنا", "mod", "lockSHTM"),
    "الاباحي": ("nsfw", "منع المحتوى الاباحي", "محتوى اباحي", "ترسل محتوى اباحي", "owner", "lockNSFW"),
    "الإباحي": ("nsfw", "منع المحتوى الاباحي", "محتوى اباحي", "ترسل محتوى اباحي", "owner", "lockNSFW"),
    "الاباحية": ("nsfw", "منع المحتوى الاباحي", "محتوى اباحي", "ترسل محتوى اباحي", "owner", "lockNSFW"),
    "الروابط": ("url", "منع الروابط", "روابط", "ترسل روابط", "mod", "lockUrls"),
    "التوجيه": ("fwd", "منع التوجيه", "رسائل موجهه", "ترسل توجيه", "mod", "lockForward"),
}

JK_LOCK_BY_KIND = {v[0]: v for v in JK_LOCKS.values()}

JK_LOCK_ORDER = ("sb", "url", "fwd", "nsfw")

def jk_lock_key(cid, kind):
    return f"{cid}:jklock:{kind}:{hmshelp}"
