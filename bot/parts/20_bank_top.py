# -*- coding: utf-8 -*-
"""Bank, top lists and group-specific systems. Generated from the supplied bot source; loaded in manifest order."""

import random as _bk_rnd

import re as _bk_re

import time as _bk_tm

import threading as _bk_th

from bot.shared_bank import install_shared_bank as _install_shared_bank

# كل نسخ البوت تعمل على قاعدة المصنع نفسها؛ استخدمها مباشرة للأرصدة والحسابات
# حتى تظهر التغييرات فورًا في العمليات الأخرى، مع بقاء باقي بيانات البوت معزولة.
_jk_factory_db_path = str(RUNTIME_CONFIG.get("factory_db_path") or os.path.join(ROOT, "data", "factory.db"))
JK_SHARED_BANK = _install_shared_bank(
    r, _jk_factory_db_path,
    log=lambda msg: print(f"shared bank: {msg}", flush=True),
)

JK_BK_ITEMS = {      # key: (الاسم, الايموجي, السعر, ينشرى؟)
    "car":     ("سيارة", "🚗", 100_000, True),
    "house":   ("منزل", "🏠", 1_000_000, True),
    "ship":    ("سفينة", "🚢", 5_000_000, True),
    "diamond": ("ماسة", "💎", 2_000_000, False),      # الماسة بتيجي من العجلة بس
}

JK_BK_ALIAS = {
    "سياره": "car", "سيارات": "car", "عربيه": "car", "عربية": "car", "عربيات": "car",
    "منزل": "house", "منازل": "house", "بيت": "house", "بيوت": "house", "فيلا": "house",
    "سفينه": "ship", "سفن": "ship", "سفينات": "ship", "مركب": "ship", "مراكب": "ship", "يخت": "ship",
    "ماسه": "diamond", "ماسات": "diamond", "الماس": "diamond",
}

JK_BK_SELL_RATE = 0.8

JK_BK_LOAN_MINUTES = 60

JK_BK_LOAN_INTEREST = 0.10

JK_BK_X2_SECONDS = 180

JK_BK_MIN_BET = 200

JK_BK_WHEEL_COOLDOWN = 300

JK_BK_STOCK_STEP = 300

JK_BK_LOCKS = {}

JK_BK_LOCKS_G = _bk_th.Lock()

_JK_BK_DIG = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

def _jk_bk_norm(t):
    t = (t or "").translate(_JK_BK_DIG).strip()
    t = t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")
    return _bk_re.sub(r"\s+", " ", t)

def _jk_bk_lock(uid):
    with JK_BK_LOCKS_G:
        return JK_BK_LOCKS.setdefault(uid, _bk_th.Lock())

def _jk_bk_floos(uid):
    try:
        return int(r.get(f"{uid}:Floos") or 0)
    except Exception:
        return 0

def _jk_bk_set_floos(uid, v):
    v = max(0, int(v))
    if v == 0:
        r.delete(f"{uid}:Floos")
    else:
        r.set(f"{uid}:Floos", v)

def _jk_bk_get(uid, what):
    try:
        return int(r.get(f"{uid}:Bk{what}:{hmshelp}") or 0)
    except Exception:
        return 0

def _jk_bk_set(uid, what, v):
    v = max(0, int(v))
    if v == 0:
        r.delete(f"{uid}:Bk{what}:{hmshelp}")
    else:
        r.set(f"{uid}:Bk{what}:{hmshelp}", v)

def _jk_bk_has_acc(uid):
    return bool(r.sismember("BankList", uid))

def _jk_bk_debt(uid):
    return _jk_bk_get(uid, "Debt"), _jk_bk_get(uid, "DebtDue")

def _jk_bk_jailed(uid):
    d, due = _jk_bk_debt(uid)
    return d > 0 and due and _bk_tm.time() > due

def _jk_bk_dur(sec):
    sec = max(0, int(sec))
    h, rem = divmod(sec, 3600)
    mi, s = divmod(rem, 60)
    if h:
        return f"{h} ساعة و {mi} دقيقة"
    return f"{mi:02d}:{s:02d} دقيقة"

def _jk_bk_x2_left(uid):
    t = r.ttl(f"{uid}:BkX2:{hmshelp}")
    return t if t and t > 0 else 0

def _jk_bk_name(u):
    try:
        return u.mention(u.first_name[:12] if u.first_name else str(u.id))
    except Exception:
        return str(getattr(u, "id", ""))

def _jk_bk_k():
    return r.get(f"{hmshelp}:botkey") or "«"

JK_BK_STK_LOCK = _bk_th.Lock()

def _jk_bk_stock():
    """يرجع (السعر, نسبة اخر تغير) ويحدث السعر لو عدى وقت"""
    with JK_BK_STK_LOCK:
        now = int(_bk_tm.time())
        price = int(r.get(f"{hmshelp}:BkStockPrice") or 0) or 1000
        ts = int(r.get(f"{hmshelp}:BkStockTs") or 0) or now
        last = float(r.get(f"{hmshelp}:BkStockLast") or 0)
        steps = min((now - ts) // JK_BK_STOCK_STEP, 60)
        for _ in range(steps):
            pull = (1000 - price) / price * 0.03
            ch = _bk_rnd.uniform(-0.12, 0.12) + pull
            new = int(max(100, min(10_000, price * (1 + ch))))
            last = (new - price) / price * 100
            price = new
        if steps or not r.get(f"{hmshelp}:BkStockPrice"):
            r.set(f"{hmshelp}:BkStockPrice", price)
            r.set(f"{hmshelp}:BkStockTs", ts + steps * JK_BK_STOCK_STEP if steps else now)
            r.set(f"{hmshelp}:BkStockLast", round(last, 2))
        return price, last

def _jk_bk_parse_trade(t):
    """شراء 2 سيارة / شراء سيارة 2 / شراء سيارة -> (verb, key, count)"""
    m = _bk_re.match(r"^(شراء|اشتري|بيع|اهداء|اهدي) (?:(\d+) )?(\S+)(?: (\d+))?$", t)
    if not m:
        return None
    verb, n1, word, n2 = m.groups()
    verb = {"اشتري": "شراء", "اهدي": "اهداء"}.get(verb, verb)
    if word in ("اسهم", "سهم"):
        return verb, "stock", int(n1 or n2 or 1)
    key = JK_BK_ALIAS.get(word)
    if not key:
        return None
    return verb, key, int(n1 or n2 or 1)

_JK_BK_NEW = [   # (regex, handler)
    (r"^ممتلكاتي$", "own"), (r"^ممتلكاته$", "own_other"), (r"^ممتلكات$", "own"),
    (r"^سعر الاسهم$|^الاسهم$|^سعر السهم$", "stock_price"), (r"^اسهمي$", "my_stock"),
    (r"^قرض$", "loan"), (r"^سجني$", "jail"), (r"^ديوني$", "debt"), (r"^ديونه$", "debt_other"),
    (r"^سداد ديوني(?: (\d+))?$", "pay"), (r"^سداد ديونه(?: (\d+))?$", "pay_other"),
    (r"^(?:ال)?عجله(?: الحظ)?(?: ب ?5 مليون)?$", "wheel"),
    (r"^توب جروبات (?:البنك|الالعاب)$|^توب الجروبات الالعاب$|^توب الالعاب$", "top_groups"),
    (r"^توب 10 متفاعلين$|^توب ?10$|^اكثر 10 متفاعلين$", "top10"),
]

def _jk_bk_route(t):
    for pat, name in _JK_BK_NEW:
        mm = _bk_re.match(pat, t)
        if mm:
            return name, mm.groups()
    tr = _jk_bk_parse_trade(t)
    if tr:
        return "trade", tr
    return None

_JK_BK_OLD_EXACT = {"فلوسي", "فلوس", "راتب", "بخشيش", "زرف", "كنز", "حظ فلوسي", "حظ", "استثمار فلوسي", "حسابي"}

_JK_BK_EARN_EXACT = {"راتب", "بخشيش", "كنز", "زرف", "حظ فلوسي", "استثمار فلوسي"}

_JK_BK_JAIL_OK = {"فلوسي", "فلوس", "حسابي"}

def _jk_bk_is_old(t):
    if t in _JK_BK_OLD_EXACT:
        return True
    return bool(_bk_re.match(r"^(استثمار|حظ|تحويل|بيع فلوسي) \d+", t))

def _jk_bk_is_earn(t):
    return t in _JK_BK_EARN_EXACT or bool(_bk_re.match(r"^(استثمار|حظ) \d+", t))

def _jk_bk_need_acc(m, k, uid):
    if not _jk_bk_has_acc(uid):
        m.reply(f"{k} ماعندك حساب بنكي ارسل ↢ ( `انشاء حساب بنكي` )")
        return False
    return True

def _jk_bk_own_text(uid, who):
    lines, total = [], 0
    for key, (nm, em, price, _) in JK_BK_ITEMS.items():
        n = _jk_bk_get(uid, "I_" + key)
        if n:
            lines.append(f"{em} {nm}: {n:,}  ( {n * price:,} ريال )")
            total += n * price
    sh = _jk_bk_get(uid, "Stocks")
    if sh:
        pr, _ = _jk_bk_stock()
        lines.append(f"📊 اسهم: {sh:,}  ( {sh * pr:,} ريال )")
        total += sh * pr
    if not lines:
        return None
    return f"ممتلكات {who}:\n\n" + "\n".join(lines) + f"\n\n💰 اجمالي قيمة الممتلكات: {total:,} ريال"

def _jk_bk_h_own(c, m, k, uid, a):
    if not _jk_bk_need_acc(m, k, uid):
        return
    txt = _jk_bk_own_text(uid, "ك")
    m.reply(txt or f"{k} ماعندك ممتلكات\n{k} اكتب ( `شراء سيارة` ) او ( `شراء منزل` ) او ( `شراء سفينة` )")

def _jk_bk_h_own_other(c, m, k, uid, a):
    rm = m.reply_to_message
    if not rm or not rm.from_user:
        return m.reply(f"{k} رد على الشخص عشان تشوف ممتلكاته")
    tid = rm.from_user.id
    txt = _jk_bk_own_text(tid, "ه")
    m.reply(txt or f"{k} ماعنده ممتلكات")

def _jk_bk_h_trade(c, m, k, uid, a):
    verb, key, n = a
    if n <= 0:
        return m.reply(f"{k} العدد لازم يكون اكبر من صفر")
    if not _jk_bk_need_acc(m, k, uid):
        return
    with _jk_bk_lock(uid):
        if key == "stock":
            return _jk_bk_stock_trade(m, k, uid, verb, n)
        nm, em, price, buyable = JK_BK_ITEMS[key]
        have = _jk_bk_get(uid, "I_" + key)
        floos = _jk_bk_floos(uid)
        if verb == "شراء":
            if not buyable:
                return m.reply(f"{k} {nm} مينفعش تتشرى، بتيجي من العجلة بس 🎡")
            cost = price * n
            if cost > floos:
                return m.reply(f"{k} فلوسك ماتكفي\n{k} سعر {n:,} {nm} ↢ {cost:,} ريال\n{k} فلوسك ↢ {floos:,} ريال")
            _jk_bk_set_floos(uid, floos - cost)
            _jk_bk_set(uid, "I_" + key, have + n)
            return m.reply(f"{em} تم شراء {n:,} {nm}\n{k} المبلغ ↢ {cost:,} ريال\n{k} فلوسك الحين ↢ {floos - cost:,} ريال 💸")
        if verb == "بيع":
            if have < n:
                return m.reply(f"{k} ماعندك {n:,} {nm}\n{k} عندك ↢ {have:,}")
            gain = int(price * JK_BK_SELL_RATE) * n
            _jk_bk_set(uid, "I_" + key, have - n)
            _jk_bk_set_floos(uid, floos + gain)
            return m.reply(f"{em} تم بيع {n:,} {nm}\n{k} المبلغ ↢ {gain:,} ريال\n{k} فلوسك الحين ↢ {floos + gain:,} ريال 💸")
        # اهداء
        rm = m.reply_to_message
        if not rm or not rm.from_user:
            return m.reply(f"{k} رد على الشخص اللي تبي تهديه")
        tid = rm.from_user.id
        if tid == uid:
            return m.reply(f"{k} تهدي نفسك؟ 😂")
        if getattr(rm.from_user, "is_bot", False):
            return m.reply(f"{k} ما تقدر تهدي بوت")
        if not _jk_bk_has_acc(tid):
            return m.reply(f"{k} ماعنده حساب بنكي")
        if have < n:
            return m.reply(f"{k} ماعندك {n:,} {nm}\n{k} عندك ↢ {have:,}")
        _jk_bk_set(uid, "I_" + key, have - n)
        _jk_bk_set(tid, "I_" + key, _jk_bk_get(tid, "I_" + key) + n)
        return m.reply(f"{em} تم اهداء {n:,} {nm} الى {_jk_bk_name(rm.from_user)} 🎁")

def _jk_bk_stock_trade(m, k, uid, verb, n):
    price, _ = _jk_bk_stock()
    floos = _jk_bk_floos(uid)
    have = _jk_bk_get(uid, "Stocks")
    if verb == "شراء":
        cost = price * n
        if cost > floos:
            return m.reply(f"{k} فلوسك ماتكفي\n{k} سعر السهم ↢ {price:,}\n{k} سعر {n:,} سهم ↢ {cost:,} ريال")
        _jk_bk_set_floos(uid, floos - cost)
        _jk_bk_set(uid, "Stocks", have + n)
        return m.reply(f"📈 تم شراء {n:,} سهم بسعر {price:,}\n{k} المبلغ ↢ {cost:,} ريال\n{k} فلوسك الحين ↢ {floos - cost:,} ريال 💸")
    if verb == "بيع":
        if have < n:
            return m.reply(f"{k} ماعندك {n:,} سهم\n{k} عندك ↢ {have:,}")
        gain = price * n
        _jk_bk_set(uid, "Stocks", have - n)
        _jk_bk_set_floos(uid, floos + gain)
        return m.reply(f"📉 تم بيع {n:,} سهم بسعر {price:,}\n{k} المبلغ ↢ {gain:,} ريال\n{k} فلوسك الحين ↢ {floos + gain:,} ريال 💸")
    return m.reply(f"{k} الاسهم ما تتهدى، بس تتباع وتتشرى")

def _jk_bk_h_stock_price(c, m, k, uid, a):
    price, last = _jk_bk_stock()
    now = int(_bk_tm.time())
    ts = int(r.get(f"{hmshelp}:BkStockTs") or now)
    nxt = max(0, JK_BK_STOCK_STEP - (now - ts))
    arrow = "🟢 ↗" if last > 0 else "🔴 ↘" if last < 0 else "⚪"
    txt = (f"📊 سعر السهم الحين ↢ {price:,} ريال\n{k} اخر تغيير ↢ {last:+.2f}% {arrow}\n"
           f"{k} التحديث الجاي بعد ↢ {_jk_bk_dur(nxt)}")
    sh = _jk_bk_get(uid, "Stocks")
    if sh:
        txt += f"\n{k} اسهمك ↢ {sh:,} ( {sh * price:,} ريال )"
    txt += f"\n\n{k} `شراء اسهم 2` ↢ لشراء سهمين\n{k} `بيع اسهم 2` ↢ لبيع سهمين"
    m.reply(txt)

def _jk_bk_h_my_stock(c, m, k, uid, a):
    price, _ = _jk_bk_stock()
    sh = _jk_bk_get(uid, "Stocks")
    if not sh:
        return m.reply(f"{k} ماعندك اسهم\n{k} سعر السهم الحين ↢ {price:,}")
    m.reply(f"📊 اسهمك ↢ {sh:,}\n{k} قيمتها الحين ↢ {sh * price:,} ريال")

def _jk_bk_jail_msg(uid, k, who="انت"):
    d, due = _jk_bk_debt(uid)
    return (f"🚔 {who} مسجون بسبب عدم سداد القرض!\n{k} الدين ↢ {d:,} ريال\n"
            f"{k} ما تقدر تلعب بشي من البنك لين تسدد او حد يسدد عنك\n"
            f"{k} `سداد ديوني` ↢ تسدد بنفسك\n{k} `سداد ديونه` ↢ بالرد، حد يسدد عنك")

def _jk_bk_h_loan(c, m, k, uid, a):
    if not _jk_bk_need_acc(m, k, uid):
        return
    with _jk_bk_lock(uid):
        d, due = _jk_bk_debt(uid)
        if d > 0:
            return m.reply(f"{k} عليك دين قديم ↢ {d:,} ريال\n{k} سدده الاول بـ ( `سداد ديوني` )")
        amt = _bk_rnd.randint(50, 1000) * 1000
        owe = int(amt * (1 + JK_BK_LOAN_INTEREST))
        due = int(_bk_tm.time()) + JK_BK_LOAN_MINUTES * 60
        _jk_bk_set(uid, "Debt", owe)
        _jk_bk_set(uid, "DebtDue", due)
        fl = _jk_bk_floos(uid)
        _jk_bk_set_floos(uid, fl + amt)
    m.reply(f"🏦 تم منحك قرض\n\n{k} المبلغ ↢ {amt:,} ريال\n{k} المطلوب سداده ↢ {owe:,} ريال ( فايدة {int(JK_BK_LOAN_INTEREST * 100)}% )\n"
            f"{k} مهلة السداد ↢ {JK_BK_LOAN_MINUTES} دقيقة\n{k} فلوسك الحين ↢ {fl + amt:,} ريال 💸\n\n"
            f"⚠️ لو ما سددت في الوقت تنسجن وما تقدر تلعب بالبنك!")

def _jk_bk_debt_text(uid, k, who_you=True):
    d, due = _jk_bk_debt(uid)
    if d <= 0:
        return f"{k} {'ماعليك' if who_you else 'ماعليه'} ديون ✅"
    left = due - _bk_tm.time()
    if left <= 0:
        return _jk_bk_jail_msg(uid, k, "انت" if who_you else "هو")
    return f"💳 {'ديونك' if who_you else 'ديونه'} ↢ {d:,} ريال\n{k} باقي على السجن ↢ {_jk_bk_dur(left)}"

def _jk_bk_h_debt(c, m, k, uid, a):
    m.reply(_jk_bk_debt_text(uid, k, True))

def _jk_bk_h_debt_other(c, m, k, uid, a):
    rm = m.reply_to_message
    if not rm or not rm.from_user:
        return m.reply(f"{k} رد على الشخص عشان تشوف ديونه")
    m.reply(_jk_bk_debt_text(rm.from_user.id, k, False))

def _jk_bk_h_jail(c, m, k, uid, a):
    if _jk_bk_jailed(uid):
        return m.reply(_jk_bk_jail_msg(uid, k))
    d, due = _jk_bk_debt(uid)
    if d > 0:
        return m.reply(f"{k} انت مو مسجون، بس عليك دين ↢ {d:,} ريال\n{k} باقي على السجن ↢ {_jk_bk_dur(due - _bk_tm.time())}")
    m.reply(f"{k} انت حر طليق 😎 ماعليك ديون")

JK_BK_PAY_LOCK = _bk_th.Lock()

def _jk_bk_pay(c, m, k, payer, target, amount_txt, other):
    with JK_BK_PAY_LOCK, _jk_bk_lock(target):
        d, due = _jk_bk_debt(target)
        if d <= 0:
            return m.reply(f"{k} {'ماعليه' if other else 'ماعليك'} ديون")
        amt = min(int(amount_txt), d) if amount_txt else d
        if amt <= 0:
            return m.reply(f"{k} المبلغ غلط")
        with _jk_bk_lock(payer) if payer != target else _NullCtx():
            fl = _jk_bk_floos(payer)
            if amt > fl:
                return m.reply(f"{k} فلوسك ماتكفي\n{k} المطلوب ↢ {amt:,} ريال\n{k} فلوسك ↢ {fl:,} ريال\n"
                               f"{k} تقدر تسدد جزء: `{'سداد ديونه' if other else 'سداد ديوني'} 5000`")
            _jk_bk_set_floos(payer, fl - amt)
        rest = d - amt
        was_jailed = _jk_bk_jailed(target)
        _jk_bk_set(target, "Debt", rest)
        if rest <= 0:
            r.delete(f"{target}:BkDebtDue:{hmshelp}")
    if rest <= 0:
        extra = "\n🔓 وطلع من السجن!" if was_jailed else ""
        return m.reply(f"✅ تم سداد الدين كامل ↢ {amt:,} ريال{extra}")
    m.reply(f"✅ تم سداد {amt:,} ريال\n{k} المتبقي ↢ {rest:,} ريال")

class _NullCtx:
    def __enter__(self): return self
    def __exit__(self, *a): return False

def _jk_bk_h_pay(c, m, k, uid, a):
    if not _jk_bk_need_acc(m, k, uid):
        return
    _jk_bk_pay(c, m, k, uid, uid, a[0] if a else None, False)

def _jk_bk_h_pay_other(c, m, k, uid, a):
    rm = m.reply_to_message
    if not rm or not rm.from_user:
        return m.reply(f"{k} رد على الشخص اللي تبي تسدد ديونه")
    if rm.from_user.id == uid:
        return m.reply(f"{k} للسداد عن نفسك اكتب ( `سداد ديوني` )")
    if not _jk_bk_need_acc(m, k, uid):
        return
    _jk_bk_pay(c, m, k, uid, rm.from_user.id, a[0] if a else None, True)

def _jk_bk_h_wheel(c, m, k, uid, a):
    if not _jk_bk_need_acc(m, k, uid):
        return
    if r.get(f"{uid}:BankWait3JL"):
        w = r.ttl(f"{uid}:BankWait3JL")
        return m.reply(f"{k} مايمديك تلعب عجلة الحين !\n{k} تعال بعد {_jk_bk_dur(w)}")
    r.set(f"{uid}:BankWait3JL", 1, ex=JK_BK_WHEEL_COOLDOWN)
    kind = _bk_rnd.choices(
        ["small", "mid", "big", "jackpot", "car", "diamond", "x2", "none"],
        weights=[30, 22, 6, 1, 8, 3, 6, 24])[0]
    rows = {"small": "💸", "mid": "💰", "big": "🤑", "jackpot": "👑", "car": "🚗", "diamond": "💎", "x2": "⚡"}
    if kind == "none":
        e = _bk_rnd.sample(["💣", "🍒", "💸", "⚡", "💎"], 3)
    else:
        e = [rows[kind]] * 3
    rep = m.reply(f"{k} 🎡 العجلة تلف ...", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🎡", callback_data="None")]]))
    _bk_tm.sleep(2)
    kb = InlineKeyboardMarkup([[InlineKeyboardButton(x, callback_data="None") for x in e]])
    x2 = _jk_bk_x2_left(uid) > 0
    with _jk_bk_lock(uid):
        fl = _jk_bk_floos(uid)
        if kind in ("small", "mid", "big", "jackpot"):
            amt = {"small": _bk_rnd.randint(5, 100) * 1000, "mid": _bk_rnd.randint(100, 1000) * 1000,
                   "big": _bk_rnd.randint(1000, 4999) * 1000, "jackpot": 5_000_000}[kind]
            if x2:
                amt *= 2
            _jk_bk_set_floos(uid, fl + amt)
            title = "🎉 الجاكبوت الكبير! 5 مليون" if kind == "jackpot" else "🎉 فزت بعجلة الحظ!"
            txt = (f"{title}\n\n{k} مبلغ الربح ( {amt:,} ريال 💸 ){' ⚡x2' if x2 else ''}\n"
                   f"{k} فلوسك قبل ( `{fl:,}` ريال )\n{k} فلوسك الحين ( `{fl + amt:,}` ريال 💸 )")
        elif kind == "car":
            _jk_bk_set(uid, "I_car", _jk_bk_get(uid, "I_car") + 1)
            txt = f"🎉 فزت بـ سيارة 🚗\n\n{k} اكتب ( `ممتلكاتي` ) تشوفها او بيعها بـ ( `بيع سيارة` )"
        elif kind == "diamond":
            _jk_bk_set(uid, "I_diamond", _jk_bk_get(uid, "I_diamond") + 1)
            txt = f"🎉 فزت بـ ماسة 💎\n\n{k} قيمتها {JK_BK_ITEMS['diamond'][2]:,} ريال، بيعها بـ ( `بيع ماسة` )"
        elif kind == "x2":
            r.set(f"{uid}:BkX2:{hmshelp}", 1, ex=JK_BK_X2_SECONDS)
            txt = (f"⚡ فزت بـ x2!\n\n{k} كل ارباحك من ( راتب - بخشيش - كنز - زرف - استثمار - حظ - عجله )\n"
                   f"{k} بتتضاعف لمدة {JK_BK_X2_SECONDS // 60} دقايق 🔥")
        else:
            txt = f"💣 للأسف ما طلعلك شي!\n\n{k} حاول بعد {JK_BK_WHEEL_COOLDOWN // 60} دقايق"
    rep.edit_text(txt, reply_markup=kb)

def _jk_bk_h_top_groups(c, m, k, uid, a):
    res = []
    for key in r.keys(f"{hmshelp}:BkGroupPlays:*"):
        try:
            cid = int(key.split("BkGroupPlays:")[1])
            n = int(r.get(key) or 0)
            try:
                title = c.get_chat(cid).title
            except Exception:
                title = str(cid)
            res.append({"title": title, "msgs": n})
        except Exception:
            pass
    if not res:
        return m.reply(f"{k} مافيه جروبات لعبت لسا")
    top = get_top(res)
    txt = "- توب اكثر 20 جروب يلعبون العاب:\n━━━━━━━━━\n"
    for i, g in enumerate(top[:20], 1):
        txt += f"{get_emoji_bank(i)}{g['msgs']:,} l {g['title']}\n"
    c.send_message(m.chat.id, txt, disable_web_page_preview=True, reply_to_message_id=m.id)

def _jk_bk_h_top10(c, m, k, uid, a):
    jj = []
    for key in r.keys(f"{hmshelp}{m.chat.id}:TotalMsgs:*"):
        try:
            i = int(key.split("TotalMsgs:")[1])
            jj.append({"name": r.get(f"{i}:bankName") or str(i), "id": i, "msgs": int(r.get(key))})
        except Exception:
            pass
    if not jj:
        return m.reply(f"{k} مافيه تفاعل لسا")
    txt = "- توب اكثر 10 متفاعلين :\n━━━━━━━━━\n"
    for n, i in enumerate(get_top(jj)[:10], 1):
        txt += f"{get_emoji_bank(n)}{i['msgs']:,} l [{i['name']}](tg://user?id={i['id']})\n"
    c.send_message(m.chat.id, txt, disable_web_page_preview=True, reply_to_message_id=m.id)

def _jk_bk_x2_watch(m, uid, before):
    key = f"{uid}:BkX2W:{hmshelp}"
    if r.get(key):
        return
    r.set(key, 1, ex=15)
    try:
        for _ in range(40):
            _bk_tm.sleep(0.25)
            now = _jk_bk_floos(uid)
            if now != before:
                if now > before:
                    with _jk_bk_lock(uid):
                        now = _jk_bk_floos(uid)
                        bonus = now - before
                        _jk_bk_set_floos(uid, now + bonus)
                    m.reply(f"⚡ x2 ↢ ضاعفنا ربحك! +{bonus:,} ريال\n{_jk_bk_k()} فلوسك الحين ↢ ( `{now + bonus:,}` ريال 💸 )")
                return
    finally:
        r.delete(key)

JK_BK_HANDLERS = {
    "own": _jk_bk_h_own, "own_other": _jk_bk_h_own_other, "trade": _jk_bk_h_trade,
    "stock_price": _jk_bk_h_stock_price, "my_stock": _jk_bk_h_my_stock,
    "loan": _jk_bk_h_loan, "jail": _jk_bk_h_jail, "debt": _jk_bk_h_debt, "debt_other": _jk_bk_h_debt_other,
    "pay": _jk_bk_h_pay, "pay_other": _jk_bk_h_pay_other, "wheel": _jk_bk_h_wheel,
    "top_groups": _jk_bk_h_top_groups, "top10": _jk_bk_h_top10,
}

_JK_BK_NO_PLAY_COUNT = {"top_groups", "top10", "own_other", "debt_other", "stock_price", "jail", "debt", "own", "my_stock"}

def _jk_bk_run(c, m, name, args, uid, k):
    try:
        JK_BK_HANDLERS[name](c, m, k, uid, args)
    except Exception as e:
        print(f"bank_plus {name}: {e}")

def _jk_bk_jail_reply(m, uid, k):
    try:
        m.reply(_jk_bk_jail_msg(uid, k), quote=True)
    except Exception as e:
        print(f"bank_plus jail reply: {e}")

@app.on_message(filters.text & filters.group, group=-4100)
def jk_bank_plus(c, m):
    if not m.from_user:
        return
    t = _jk_bk_norm(m.text)
    nm = get_bot_name()
    if nm and t.startswith(nm + " "):
        t = t[len(nm) + 1:].strip()
    route = _jk_bk_route(t)
    old = (not route) and _jk_bk_is_old(t)
    if not route and not old:
        return
    uid, cid = m.from_user.id, m.chat.id
    if r.get(f"{cid}:disableGames:{hmshelp}") or r.get(f"{uid}:gbangames:{hmshelp}") or r.get(f"{uid}:mute:{cid}{hmshelp}"):
        return
    k = _jk_bk_k()
    jailed = _jk_bk_jailed(uid)
    name = route[0] if route else None
    counts = (old or name not in _JK_BK_NO_PLAY_COUNT)
    if counts and not (jailed and not (name in ("pay", "pay_other", "jail", "debt", "debt_other") or t in _JK_BK_JAIL_OK)):
        try:
            r.incr(f"{hmshelp}:BkGroupPlays:{cid}")
        except Exception:
            pass
    # المسجون ممنوع من كل اوامر البنك (ماعدا السداد ومعرفة حالته)
    if jailed and not (name in ("pay", "pay_other", "jail", "debt", "debt_other", "own_other", "debt_other",
                                "top_groups", "top10", "top_menu", "stock_price") or t in _JK_BK_JAIL_OK):
        _th.Thread(target=_jk_bk_jail_reply, args=(m, uid, k), daemon=True).start()
        m.stop_propagation()
    mb = _bk_re.match(r"^(استثمار|حظ) (\d+)$", t)
    if mb and int(mb.group(2)) < JK_BK_MIN_BET and not jailed:
        _th.Thread(target=lambda: m.reply(f"💸 ↜ الحد الادنى المسموح هو {JK_BK_MIN_BET} ريال", quote=True), daemon=True).start()
        m.stop_propagation()
    if route:
        _th.Thread(target=_jk_bk_run, args=(c, m, route[0], route[1], uid, k), daemon=True).start()
        m.stop_propagation()
    if _jk_bk_is_earn(t) and _jk_bk_has_acc(uid) and _jk_bk_x2_left(uid) > 0:
        _th.Thread(target=_jk_bk_x2_watch, args=(m, uid, _jk_bk_floos(uid)), daemon=True).start()

JK_TOP_TTL = 120

JK_TOP_KINDS = {
    "floos": "توب الفلوس 💸", "zrf": "توب الحراميه 💰", "msgs": "توب المتفاعلين",
    "married": "توب المتزوجين", "groups": "توب الجروبات", "games": "توب جروبات الالعاب",
}

def _jk_tp_clean(n):
    n = "".join(ch for ch in str(n) if ch not in "*`_[]<>|#~")[:14]
    return n or "؟"

def _jk_tp_name(c, uid):
    n = r.get(f"{uid}:bankName")
    if n:
        return _jk_tp_clean(n)
    try:
        n = c.get_chat(uid).first_name or str(uid)
    except Exception:
        n = str(uid)
    r.set(f"{uid}:bankName", n)
    return _jk_tp_clean(n)

def _jk_tp_rank(title, rows, unit=""):
    rows = sorted(rows, key=lambda x: x[1], reverse=True)[:20]
    if not rows:
        return None
    txt = f"{title}\n━━━━━━━━━\n"
    for i, (nm, v) in enumerate(rows, 1):
        txt += f"{get_emoji_bank(i)}{v:,}{unit} l {nm}\n"
    return txt

def _jk_tp_build(c, kind, cid):
    """يرجع (نص التوب, نص 'انت' او None)"""
    rows = []
    if kind in ("floos", "zrf"):
        field = "Floos" if kind == "floos" else "Zrf"
        for u in r.smembers("BankList"):
            uid = int(u)
            v = int(r.get(f"{uid}:{field}") or 0)
            if kind == "zrf" and v <= 0:
                continue
            rows.append((_jk_tp_name(c, uid), v))
        title = "توب 20 اغنى اشخاص:" if kind == "floos" else "توب 20 اكثر الحراميه زرفًا:"
        return _jk_tp_rank(title, rows, " 💸" if kind == "floos" else " 💰")
    if kind == "msgs":
        for key in r.keys(f"{hmshelp}{cid}:TotalMsgs:*"):
            try:
                uid = int(key.split("TotalMsgs:")[1])
                rows.append((_jk_tp_name(c, uid), int(r.get(key))))
            except Exception:
                pass
        return _jk_tp_rank("- توب اكثر 20 متفاعل :", rows)
    if kind in ("groups", "games"):
        pat = "TotalGroupMsgs" if kind == "groups" else "BkGroupPlays"
        for key in r.keys(f"{hmshelp}:{pat}:*"):
            try:
                gid = int(key.split(f"{pat}:")[1])
                try:
                    title = c.get_chat(gid).title
                except Exception:
                    title = str(gid)
                rows.append((_jk_tp_clean(title), int(r.get(key))))
            except Exception:
                pass
        return _jk_tp_rank("- توب اكثر 20 جروب متفاعل:" if kind == "groups" else "- توب اكثر 20 جروب يلعبون العاب:", rows)
    if kind == "married":
        seen, lines = set(), []
        for key in r.keys(f"{cid}:jkmar:*:{hmshelp}"):
            if key.endswith(":role"):
                continue
            try:
                a = int(key.split(":jkmar:")[1].split(":")[0])
                b = int(r.get(key))
            except Exception:
                continue
            pair = (min(a, b), max(a, b))
            if pair in seen:
                continue
            seen.add(pair)
            lines.append(f"{_jk_tp_name(c, a)} ❤️ {_jk_tp_name(c, b)}")
        if not lines:
            return None
        txt = "- المتزوجين في الجروب:\n━━━━━━━━━\n"
        for i, ln in enumerate(lines[:20], 1):
            txt += f"{get_emoji_bank(i)}{ln}\n"
        return txt
    return None

def _jk_tp_text(c, kind, cid, uid, name):
    ck = f"{hmshelp}:JkTop:{kind}:{cid}"
    txt = r.get(ck)
    if not txt:
        txt = _jk_tp_build(c, kind, cid)
        if not txt:
            return "ماحد دخل التوب لسا 🤷‍♂️"
        r.set(ck, txt, ex=JK_TOP_TTL)
    txt = txt.rstrip("\n")
    if kind in ("floos", "zrf"):
        v = int(r.get(f"{uid}:{'Floos' if kind == 'floos' else 'Zrf'}") or 0)
        txt += f"\n━━━━━━━━━\n# You ) {v:,} {'💸' if kind == 'floos' else '💰'} l {_jk_tp_clean(name)}"
    return txt + "\n\nالقائمة تتحدث كل دقيقتين"

def _jk_tp_rows(uid, back=False):
    """صفوف الازرار ( زر قناة السورس ازرق بالـ API الملون )"""
    def b(kind):
        return (JK_TOP_KINDS[kind], "cb", f"jktop:{kind}:{uid}")
    chan = ("قناة السورس", "url", jk_chan_url(), "primary")
    if back:
        return [[("‹ رجوع ›", "cb", f"jktop:menu:{uid}")], [chan]]
    return [[b("floos"), b("zrf")], [b("msgs"), b("married")], [b("groups"), b("games")], [chan]]

JK_TOP_MENU_TXT = "- اهلا بك عزيزي في قوائم التوب :\n↜ اختر نوع التوب من الازرار"

def _jk_bk_h_top_menu(c, m, k, uid, a):
    if not jk_send(m.chat.id, JK_TOP_MENU_TXT, _jk_tp_rows(uid), reply_to=m.id):
        m.reply(JK_TOP_MENU_TXT, reply_markup=jk_py_kb(_jk_tp_rows(uid)), quote=True)

JK_BK_HANDLERS["top_menu"] = _jk_bk_h_top_menu

_JK_BK_NEW.append((r"^(?:ال)?توب$", "top_menu"))

_JK_BK_NO_PLAY_COUNT.add("top_menu")

def _jk_top_show(c, q, kind, owner):
    try:
        if kind == "menu":
            txt, rows = JK_TOP_MENU_TXT, _jk_tp_rows(owner)
        else:
            txt = _jk_tp_text(c, kind, q.message.chat.id, owner, q.from_user.first_name or "")
            rows = _jk_tp_rows(owner, back=True)
        if not jk_edit(q.message.chat.id, q.message.id, txt, rows):
            q.message.edit_text(txt, reply_markup=jk_py_kb(rows), disable_web_page_preview=True,
                                parse_mode=_enums.ParseMode.DISABLED)
    except Exception as e:
        if "MESSAGE_NOT_MODIFIED" not in str(e).upper():
            print(f"jk_top_show: {e}")

@app.on_callback_query(filters.regex(r"^jktop:"), group=-61)
def jk_top_cb(c, q):
    try:
        _, kind, owner = q.data.split(":")
        owner = int(owner)
    except Exception:
        return
    if q.from_user.id != owner:
        q.answer("هذا الزر مش ليك، اكتب ( توب ) وجرب بنفسك", show_alert=True)
        q.stop_propagation()
    q.answer()
    _th.Thread(target=_jk_top_show, args=(c, q, kind, owner), daemon=True).start()
    q.stop_propagation()

JK_QRB_MAP = {t: t.replace("قروب", "جروب") for t in (
    "القروبات", "توب القروبات", "مسح القروبات", "تصفير القروبات", "اذاعة بالقروبات", "نسخة القروبات",
    "توب قروبات الالعاب", "توب قروبات البنك", "توب القروبات الالعاب")}

@app.on_message(filters.text, group=-1000)
def jk_qrb_norm(c, m):
    t = (m.text or "").strip()
    if t in JK_QRB_MAP:
        m.text = JK_QRB_MAP[t]

JK_LEAVE_RE = _re.compile(
    r"^بوت(?:ي)?\s+(?:اخرج|اطلع|غادر|اخرجي|اطلعي|امشي|امش)(?:\s+من)?(?:\s+(?:هذا|هذه|ال)?\s*(?:الجروب|جروب|المجموعه|المجموعة|القروب|قروب))?$")

JK_OWNER_LEAVE_REPLIES = (
    "حاضر يا مطور البوت، تم خروجي بأمرك 🤐",
    "أوامرك يا صاحب البوت، غادرت المجموعة 🫡",
    "تم الخروج بطلب من مطور البوت 😶",
    "ماشي يا مطور، البوت ساب الجروب زي ما طلبت 🤖",
)
JK_SOURCE_LEAVE_REPLIES = (
    "حاضر يا مبرمج السورس، تم خروجي بأمرك 🤐",
    "أوامرك يا مبرمج السورس، غادرت المجموعة 🫡",
    "تم الخروج بأمر مبرمج السورس 👑",
    "سامع كلامك يا مبرمج السورس، البوت خارج دلوقتي 😶",
)

def _jk_leave_run(c, m):
    k = r.get(f"{hmshelp}:botkey") or "«"
    cid = m.chat.id
    if cid == jk_dev_group_id():
        m.reply(f"{k} هذا جروب المطور، ما اقدر اخرج منه 🫡", quote=True)
        return
    try:
        is_source_programmer = int(m.from_user.id) == int(PROGRAMMER_ID)
        replies = JK_SOURCE_LEAVE_REPLIES if is_source_programmer else JK_OWNER_LEAVE_REPLIES
        m.reply(_bk_rnd.choice(replies), quote=True)
    except Exception as e:
        print(f"leave reply: {e}")
    try:
        usr = "@" + m.from_user.username if m.from_user.username else "مافيه"
        cu = "@" + m.chat.username if m.chat.username else "مافيه"
        text = (f"{k} من「 {m.from_user.mention} 」\n"
                f"{k} يوزره : {usr}\n"
                f"{k} ايديه : `{m.from_user.id}`\n\n"
                f"{k} طلعت من المجموعة بأمر منه :\n\n"
                f"{k} اسم المجموعة : {m.chat.title}\n"
                f"{k} يوزر المجموعة : {cu}\n"
                f"{k} ايدي المجموعة : `{cid}`")
        jk_dev_notify(c, text)
    except Exception as e:
        print(f"leave notify: {e}")
    try:
        r.delete(f"{cid}:enable:{hmshelp}")
        r.srem(f"enablelist:{hmshelp}", cid)
    except Exception as e:
        print(f"leave cleanup: {e}")
    try:
        c.leave_chat(cid)
    except Exception as e:
        print(f"leave_chat: {e}")
        try:
            m.reply(f"{k} ما قدرت اخرج: {str(e)[:150]}", quote=True)
        except Exception:
            pass

@app.on_message(filters.group & filters.text, group=-3600)
def jk_leave_cmd(c, m):
    if not m.from_user:
        return
    t = " ".join((m.text or "").split())
    if not JK_LEAVE_RE.match(t):
        return
    uid = int(m.from_user.id)
    try:
        owner_id_for_bot = int(jk_owner_id())
    except Exception:
        owner_id_for_bot = int(owner_id)
    if uid not in (int(PROGRAMMER_ID), owner_id_for_bot):
        m.stop_propagation()
        return
    _bk_th.Thread(target=_jk_leave_run, args=(c, m), daemon=True).start()
    m.stop_propagation()

JK_TAG_RUN = {}

JK_TAG_BATCH = 5

JK_TAG_CANCEL_RE = _re.compile(r"^/cancel(?:@(\w+))?$", _re.I)

def _jk_tag_reason(raw):
    """نص التاك زي ما الادمن كتبه (بالاسطر والنقط) بعد كلمة تاك / @all، من غير ما نلغي الاسطر."""
    mt = _re.match(r"^\s*(?:تاك|@all)\s*(.*)$", raw or "", _re.S | _re.I)
    return mt.group(1).strip() if mt else ""

def _jk_tag_can(cid, uid):
    """اي ادمن حقيقي يعمل تاك. لو الكاش قال «لا» بنسأل تيليجرام مرة واحدة بس (على امر تاك المرفوض، مش على كل رسالة)."""
    if admin_pls(uid, cid) or mod_pls(uid, cid):
        return True
    fn = getattr(globals().get("jk49_live"), "__wrapped__", None)
    try:
        live = fn(cid, uid) if fn else None
    except Exception:
        live = None
    return bool(live and live[0] in ("owner", "admin"))

def _jk_tag_name(u):
    n = (u.first_name or "").strip() or (u.username or "") or str(u.id)
    return f'<a href="tg://user?id={u.id}">{_html.escape(n[:25])}</a>'

def _jk_tag_run(c, m, token, reason):
    cid = m.chat.id
    try:
        batch = []
        for mm in c.get_chat_members(cid):
            if JK_TAG_RUN.get(cid) != token:
                return
            u = mm.user
            if not u or u.is_deleted:      # زي بوت النقيب: البوتات كمان بتتمنشن
                continue
            batch.append(_jk_tag_name(u))
            if len(batch) >= JK_TAG_BATCH:
                _jk_tag_send(c, cid, token, batch, reason)
                batch = []
        if batch and JK_TAG_RUN.get(cid) == token:
            _jk_tag_send(c, cid, token, batch, reason)
    except Exception as e:
        print(f"tag run: {e}")
    finally:
        if JK_TAG_RUN.get(cid) == token:
            JK_TAG_RUN.pop(cid, None)

def _jk_tag_send(c, cid, token, batch, reason):
    text = (f"{_html.escape(reason)}\n\n" if reason else "") + " , ".join(batch) + " ,"
    for _ in range(3):
        try:
            c.send_message(cid, text, parse_mode=enums.ParseMode.HTML,
                           disable_web_page_preview=True)
            break
        except FloodWait as e:
            _tm.sleep(min(int(getattr(e, "value", 5)), 30) + 1)
        except Exception as e:
            print(f"tag send: {e}")
            break
    for _ in range(15):  # فاصل ~1.5 ثانية مع متابعة الايقاف
        if JK_TAG_RUN.get(cid) != token:
            return
        _tm.sleep(0.1)

@app.on_message(filters.group & filters.text, group=-3601)
def jk_tag_cmd(c, m):
    if not m.from_user:
        return
    t = " ".join((m.text or "").split())
    tl = t.lower()
    if not (tl in ("تاك", "@all") or tl.startswith("تاك ") or tl.startswith("@all ")):
        return
    cid = m.chat.id
    if not r.get(f"{cid}:enable:{hmshelp}"):
        return
    k = jk_k()
    if not _jk_tag_can(cid, m.from_user.id):   # اي ادمن حقيقي في تيليجرام (حتى من غير صلاحية «اضافة مشرفين»)
        m.reply("يجب انت تكون مشرف لاستخدام الامر 🖱️", quote=True)
        m.stop_propagation()
        return
    if r.get(f"{cid}:disableALL:{hmshelp}"):
        m.reply("المنشن معطل", quote=True)
        m.stop_propagation()
        return
    if cid in JK_TAG_RUN or r.get(f"{cid}:inMention:{hmshelp}"):
        m.reply(f"{k} التاك شغال بالفعل", quote=True)
        m.stop_propagation()
        return
    reason = _jk_tag_reason(m.text)
    token = uuid.uuid4().hex
    JK_TAG_RUN[cid] = token
    m.reply("جاري بدأ المنشن ، لايقاف الامر اضغط\n/cancel", quote=True)   # زي بوت النقيب؛ كتابة «ايقاف التاك» بتوقفه برضو بس مش بتتكتب في اي رسالة
    Thread(target=_jk_tag_run, args=(c, m, token, reason), daemon=True).start()
    m.stop_propagation()

@app.on_message(filters.group & filters.text, group=-3602)
def jk_tag_cancel(c, m):
    if not m.from_user:
        return
    t = " ".join((m.text or "").split())
    mt = JK_TAG_CANCEL_RE.match(t)
    normalized = t.lower().replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    bot_name = (get_bot_name() or "").strip()
    if bot_name and normalized.startswith(bot_name.lower() + " "):
        normalized = normalized[len(bot_name) + 1:].strip()
    stop_alias = normalized in {"ايقاف التاك", "وقف التاك"}
    if not mt and not stop_alias:
        return
    if mt and mt.group(1) and mt.group(1).lower() != (botUsername or "").lower():
        return
    cid = m.chat.id
    if not r.get(f"{cid}:enable:{hmshelp}") or not _jk_tag_can(cid, m.from_user.id):
        return
    legacy_key = f"{cid}:inMention:{hmshelp}"
    if cid in JK_TAG_RUN or r.get(legacy_key):
        JK_TAG_RUN.pop(cid, None)
        r.delete(legacy_key)
        m.reply("تم إيقاف التاك بنجاح", quote=True)
    else:
        m.reply("التاك متوقف بالفعل", quote=True)
    m.stop_propagation()

def _jk_heart_react(c, m):
    # 1) Bot API مباشرة (الأضمن)
    try:
        res = jk_api("setMessageReaction", {
            "chat_id": m.chat.id,
            "message_id": m.id,
            "reaction": _json.dumps([{"type": "emoji", "emoji": "\u2764"}]),
        })
        if isinstance(res, dict) and res.get("ok"):
            return
        print(f"heart react (bot api): {str(res)[:200]}")
    except Exception as e:
        print(f"heart react (bot api) error: {str(e)[:200]}")
    # 2) Pyrogram كاحتياطي
    for emo in ("\u2764", "\u2764\ufe0f", "\U0001F44D"):
        try:
            c.send_reaction(m.chat.id, m.id, emo)
            return
        except Exception as e:
            print(f"heart react (pyrogram {emo!r}): {str(e)[:150]}")

@app.on_message(filters.group & filters.text, group=-3603)
def jk_heart_cmd(c, m):
    if not m.from_user or m.from_user.is_bot:
        return
    if " ".join((m.text or "").split()).lower() != "بوت":
        return
    Thread(target=_jk_heart_react, args=(c, m), daemon=True).start()
    # رد على نداء "بوت" (نفس رد النداء: نص ازرق بيفتح اضافة البوت للمجموعات)
    try:
        import html as _h_html
        from pyrogram import enums as _h_enums
        _nm = str(get_bot_name() or "")
        _txt = jk_name_reply(_nm)
        _link = f'<a href="{jk_add_url()}">{_h_html.escape(_txt)}</a>'
        m.reply(text=_link, parse_mode=_h_enums.ParseMode.HTML, disable_web_page_preview=True)
    except Exception as e:
        print(f"jk_heart_cmd reply: {str(e)[:200]}")


# ---------------------------------------------------------------
# رفع / تنزيل رتب التسلية (كلب، حمار، كيكه ...) — هاندلر مستقل ومبكر
# بيمنع تكرار التنفيذ في اكتر من مسار (اللي كان بيطلع "العضو X من قبل")
# ---------------------------------------------------------------
@app.on_message(filters.group & filters.text, group=-3604)
def jk_fun_rank_cmd(c, m):
    handled = False
    try:
        if not m.from_user or m.from_user.is_bot:
            return
        cid = m.chat.id
        t = " ".join((m.text or "").split())
        parts = t.split(" ", 1)
        if len(parts) != 2 or parts[0] not in ("رفع", "تنزيل") or parts[1] not in JK_FUN_ALIAS:
            return
        rm = m.reply_to_message
        if not (rm and rm.from_user):
            return
        if r.get(f"{cid}:disableFun:{hmshelp}"):
            return
        if r.get(f"{m.from_user.id}:mute:{cid}{hmshelp}") or r.get(f"{m.from_user.id}:mute:{hmshelp}"):
            return
        if isLockCommand(m.from_user.id, cid, t):
            return
        handled = True
        d = JK_FUN[JK_FUN_ALIAS[parts[1]]]
        up = parts[0] == "رفع"
        tid, mention = rm.from_user.id, rm.from_user.mention
        if tid == JK_PROG_ID:
            pool = JK_FUN_PROG_UP if up else JK_FUN_PROG_DOWN
            m.reply(random.choice(pool).format(mention=mention), quote=True)
        elif tid == int(hmshelp):
            if m.from_user.id == JK_PROG_ID:
                m.reply(random.choice(JK_FUN_BOT_FROM_PROG), quote=True)
            else:
                pool = JK_FUN_BOT_UP if up else JK_FUN_BOT_DOWN
                m.reply(random.choice(pool).format(who=m.from_user.mention, art=d["art"], word=d["word"]), quote=True)
        else:
            lst, nm = f"{hmshelp}:{d['key']}List:{cid}", f"{hmshelp}:{d['key']}Name:{tid}"
            if up:
                # بيرفع عادي كل مرة حتى لو العضو في القائمة (من غير رسالة "من قبل")
                r.sadd(lst, tid)
                r.set(nm, mention)
                txt = f"رفع {d['art']} {mention} {d['emoji']}\n\n{random.choice(d['up'])}"
                canonical = JK_FUN_ALIAS[parts[1]]
                sent = False
                media_category = JK_FUN_MEDIA_CATEGORY.get(canonical)
                if media_category:
                    try:
                        jk_fun_send_factory_media(c, m, media_category, txt)
                        sent = True
                    except Exception as e:
                        print(f"jk_fun_rank_cmd media: {type(e).__name__}: {e}")
                if not sent:
                    m.reply(txt, quote=True)
            else:
                if not r.sismember(lst, tid):
                    m.reply(f"العضو مو {d['word']} ⚠️", quote=True)
                else:
                    r.srem(lst, tid)
                    r.delete(nm)
                    m.reply(f"تنزيل {d['art']} {mention} {d['emoji']}\n\n{random.choice(d['down'])}", quote=True)
    except Exception as e:
        import traceback as _tb
        print(f"jk_fun_rank_cmd: {type(e).__name__}: {e}")
        _tb.print_exc()
    if handled:
        m.stop_propagation()


@app.on_callback_query(filters.regex(r"^create_bank_"), group=-100)
async def jk_shared_bank_create_account(c, query):
    """إنشاء الحساب في قاعدة البنك المشتركة مع منع تصادم أرقام الحسابات."""
    try:
        user_id = int(query.from_user.id)
        bank_type = query.data.split("_", 2)[2]
        already = None
        error = None
        with _jk_bk_lock(user_id):
            if r.sismember("BankList", user_id):
                bank = r.get(f"{user_id}:bankType") or "البنك"
                acc_id = r.get(f"{user_id}:bankID")
                already = f"لديك حساب بالفعل في بنك {bank}" + (f" — رقم {acc_id}" if acc_id else "")
            else:
                account_id = None
                for _ in range(100):
                    candidate = _bk_rnd.randint(1_111_111, 9_999_999)
                    if r.set(f"{candidate}:getAccBank", user_id, nx=True):
                        account_id = candidate
                        break
                if account_id is None:
                    error = "تعذر إنشاء رقم حساب فريد، حاول مرة أخرى"
                else:
                    card = _bk_rnd.choice(["الاهلي كارد", "الراجحي كارد", "الإنماء كارد", "مدى كارد"])
                    starting_balance = 1000 + _bk_rnd.randint(500, 5000)
                    balance = _jk_bk_floos(user_id) + starting_balance
                    r.set(f"{user_id}:bankType", bank_type)
                    r.set(f"{user_id}:bankID", account_id)
                    r.set(f"{user_id}:bankCard", card)
                    r.sadd("BankList", user_id)
                    r.set(f"{user_id}:Floos", balance)
        if already:
            await query.answer(already, show_alert=True)
            query.stop_propagation()
            return
        if error:
            await query.answer(error, show_alert=True)
            query.stop_propagation()
            return
        await query.answer()
        await query.message.edit_text(
            f"• وسوينا لك حساب في بنك {bank_type}\n\n"
            f"⌯ رقم حسابك ↢ ( `{account_id}` )\n"
            f"⌯ نوع البطاقة ↢ ( `{card}` )\n"
            f"⌯ فلوسك ↢ ( {balance} ريال 💸 )"
        )
        query.stop_propagation()
    except Exception as e:
        print(f"shared bank create account: {type(e).__name__}: {e}")
        try:
            await query.answer("حصل خطأ أثناء إنشاء الحساب، حاول مرة أخرى", show_alert=True)
        except Exception:
            pass
        query.stop_propagation()
