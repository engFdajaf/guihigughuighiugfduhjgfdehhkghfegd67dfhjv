# -*- coding: utf-8 -*-
"""Bank game as its own menu (photo + buttons).

* «البنك» / «بنك» open the menu: bot photo, title, and one button per section.
* Every section button opens a page explaining its commands (with a red «رجوع» button).
* The DEV button shows the source-developer commands, the last (red) button opens the source channel.
* Only commands that really exist in this bot are listed.
"""
import html as _jk122_html

JK122_NAMES = {"بنك", "البنك", "لعبه البنك", "لعبة البنك", "اوامر البنك", "أوامر البنك",
               "اوامر لعبه البنك", "اوامر لعبة البنك", "أوامر لعبة البنك"}

JK122_HOME_TITLE = "أوامر لعبة البنك"
JK122_HOME_BODY = "اختر القسم اللي عايز تعرف أوامره من الأزرار 👇"

# key: (button label, page title, ((command, explanation), ...))
JK122_SECTIONS = {
    "ac": ("اوامر الحساب", "اوامر الحساب", (
        ("انشاء حساب بنكي", "فتح حساب جديد (بتختار البنك من الأزرار)"),
        ("حسابي", "عرض بيانات الحساب"),
        ("فلوسي", "عرض الرصيد"),
        ("فلوسه", "بالرد على شخص تعرف رصيده"),
        ("مسح حسابي", "حذف الحساب البنكي"),
    )),
    "ea": ("ربح فلوس", "ربح فلوس", (
        ("راتب", "راتبك كل 5 دقايق"),
        ("بخشيش", "بخشيش كل 5 دقايق"),
        ("كنز", "كنز كل 10 دقايق"),
        ("استثمار + مبلغ", "استثمر وربح، كل 5 دقايق (الحد الأدنى 200)"),
        ("حظ + مبلغ", "تضاعف المبلغ أو تخسره، كل 10 دقايق"),
        ("عجله", "لف العجلة كل 5 دقايق واكسب جوايز"),
    )),
    "ln": ("القروض والسجن", "القروض والسجن", (
        ("قرض", "طلب قرض عشوائي ومهلة للسداد"),
        ("سداد ديوني", "سداد القرض (أو ديون غيرك بالرد)"),
        ("ديوني", "عرض المديونية"),
        ("سجني", "حالة السجن، ولو اتسجنت مش هتلعب لحد ما تسدد"),
    )),
    "zr": ("الزرف", "الزرف", (
        ("زرف", "بالرد على شخص تسحب من فلوسه كل 5 دقايق"),
        ("توب الحراميه", "أكتر ناس زرفوا"),
    )),
    "tr": ("التحويل والتوب", "التحويل و التوب", (
        ("تحويل + مبلغ", "تحويل فلوس لشخص برقم حسابه (الحد الأدنى 200)"),
        ("توب الفلوس", "أكتر ناس معاهم فلوس"),
        ("توب", "كل التوبات بالأزرار"),
        ("توب جروبات الالعاب", "أكتر 20 جروب بيلعبوا"),
        ("توب 10 متفاعلين", "أكتر 10 متفاعلين في الجروب"),
    )),
    "sh": ("المتجر والممتلكات", "المتجر والممتلكات", (
        ("ممتلكاتي", "ممتلكاتك وقيمتها"),
        ("ممتلكاته", "بالرد على شخص تشوف ممتلكاته"),
        ("شراء + اسم الشيء + العدد", "سيارة - منزل - سفينة"),
        ("بيع + اسم الشيء + العدد", "بيع ممتلكاتك"),
        ("اهداء + اسم الشيء + العدد", "بالرد على شخص تهديه"),
        ("سعر الاسهم", "سعر السهم الحالي"),
        ("شراء اسهم + العدد", "شراء أسهم"),
        ("بيع اسهم + العدد", "بيع أسهم"),
        ("اسهمي", "أسهمك وقيمتها"),
    )),
    "cd": ("الاكواد والهدايا", "أكواد الهدايا", (
        ("كشط + الكود", "ادخل الكود واكسب فلوس (كل ساعتين)"),
        ("اهداء + اسم الشيء + العدد", "بالرد على شخص تهديه من ممتلكاتك"),
    )),
    "dv": ("DEV", "اوامر مطور السورس", (
        ("انشاء اكواد", "إنشاء 10 أكواد كشط صالحة لساعتين"),
        ("اضف فلوس + مبلغ", "بالرد على شخص تضيف له فلوس"),
        ("تصفير البنك", "تصفير فلوس البنك كله"),
        ("تصفير التوب", "تصفير قوائم التوب"),
    )),
}

# rows of section keys, in the order shown on screen
JK122_LAYOUT = (("ac",), ("ea", "ln"), ("zr",), ("tr", "sh"), ("cd",), ("dv",))


def jk122_norm(t):
    t = " ".join((t or "").split())
    return t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")


def jk122_home_text():
    return f"<b>- {_jk122_html.escape(JK122_HOME_TITLE)}</b>\n\n{_jk122_html.escape(JK122_HOME_BODY)}"


def jk122_page_text(key):
    sec = JK122_SECTIONS.get(key)
    if not sec:
        return jk122_home_text()
    _, title, items = sec
    lines = [f"↜ ( {_jk122_html.escape(c)} ) {_jk122_html.escape(d)}" for c, d in items]
    return f"<b>- {_jk122_html.escape(title)}</b>\n\n" + "\n".join(lines)


def jk122_home_rows(uid):
    rows = [[(JK122_SECTIONS[k][0], "cb", f"jkbk:{k}:{uid}") for k in row] for row in JK122_LAYOUT]
    try:
        rows.append([("SOURCE", "url", jk_chan_url(), "danger")])
    except Exception:
        pass
    return rows


def jk122_page_rows(uid):
    return [[("رجوع", "cb", f"jkbk:home:{uid}", "danger")]]


def jk122_rows(uid, key):
    return jk122_home_rows(uid) if key == "home" else jk122_page_rows(uid)


def jk122_text(key):
    return jk122_home_text() if key == "home" else jk122_page_text(key)


def jk122_photo():
    try:
        return jk_menu_photo()
    except Exception:
        return None


def jk122_send(chat_id, uid, reply_to=None):
    """Send the bank menu as a new message (photo if the bot has one)."""
    text, rows = jk122_home_text(), jk122_home_rows(uid)
    photo = jk122_photo()
    res = None
    try:
        res = jk_send(chat_id, text, rows=rows, style="primary", photo=photo, reply_to=reply_to, html_mode=True)
    except Exception as e:
        print(f"jk122 send: {type(e).__name__}: {e}")
    if res is None and photo:
        try:
            res = jk_send(chat_id, text, rows=rows, style="primary", reply_to=reply_to, html_mode=True)
        except Exception as e:
            print(f"jk122 send text: {type(e).__name__}: {e}")
    return res


def jk122_edit(chat_id, message_id, text, rows, caption):
    method, key = ("editMessageCaption", "caption") if caption else ("editMessageText", "text")

    def _call(use_rows):
        p = {"chat_id": chat_id, "message_id": message_id, key: text, "parse_mode": "HTML",
             "reply_markup": _json.dumps(jk_kb(use_rows, "primary"))}
        if not caption:
            p["disable_web_page_preview"] = "true"
        return jk_api(method, p)

    res = _call(rows)
    if not res.get("ok"):
        desc = str(res.get("description") or "").lower()
        if "not modified" in desc:
            return True
        try:
            res = _call(_jk29_safe_rows(rows))
        except Exception:
            pass
    return bool(res.get("ok"))


@app.on_message(filters.text & filters.group, group=-898)
def jk122_bank_cmd(c, m):
    if not m.from_user:
        return
    if jk122_norm(m.text) not in {jk122_norm(x) for x in JK122_NAMES}:
        return
    if not r.get(f"{m.chat.id}:enable:{hmshelp}"):
        return
    jk122_send(m.chat.id, m.from_user.id, reply_to=m.id)
    m.stop_propagation()


def jk122_show(q, key, uid):
    """Edit the pressed message in place; if it is not a photo message (opened from a long text page) resend."""
    msg = q.message
    text, rows = jk122_text(key), jk122_rows(uid, key)
    if getattr(msg, "photo", None):
        return jk122_edit(msg.chat.id, msg.id, text, rows, True)
    if key == "home":
        res = jk122_send(msg.chat.id, uid, reply_to=getattr(msg, "reply_to_message_id", None))
        if res is not None:
            try:
                msg.delete()
            except Exception:
                pass
            return True
    return jk122_edit(msg.chat.id, msg.id, text, rows, False)


@app.on_callback_query(filters.regex(r"^jkbk:"), group=-61)
def jk122_cb(c, q):
    try:
        parts = q.data.split(":")
        key, uid = parts[1], int(parts[-1])
        if key != "home" and key not in JK122_SECTIONS:
            key = "home"
        jk122_show(q, key, uid)
        q.answer()
    except Exception as e:
        print(f"jk122 cb: {type(e).__name__}: {e}")
        try:
            q.answer()
        except Exception:
            pass
    q.stop_propagation()
