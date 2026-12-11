# -*- coding: utf-8 -*-
"""Games menu: typing «العاب» / «الالعاب» opens one menu (photo + buttons).

Main menu : الزواج • البنك • الالعاب
الالعاب   : games grouped by type, every group button opens a page that explains each game.
البنك     : opens the standalone bank menu (122_bank_menu.py).
Only commands that really exist in this bot are listed. Pages share the look of the bank menu.
"""
import html as _jk123_html

JK123_NAMES = {"العاب", "الالعاب", "اوامر الالعاب", "اوامر العاب", "قائمة الالعاب", "قائمه الالعاب"}

# key: (button label, page title, ((command, explanation), ...))
JK123_GROUPS = {
    "sp": ("سرعة الكتابة", "العاب سرعة الكتابة", (
        ("جمل", "اكتب الجملة بدون فواصل بأسرع ما تقدر"),
        ("كلمات", "اكتب الكلمة اللي البوت بيبعتها بسرعة"),
        ("ارقام", "اكتب الرقم اللي البوت بيبعته بسرعة"),
        ("ايموجي", "اكتب الايموجي اللي في الصورة (سكب لإلغاء اللعبة)"),
    )),
    "wd": ("الحروف والكلمات", "العاب الحروف والكلمات", (
        ("ترتيب", "رتب الحروف المتلخبطة وكوّن الكلمة"),
        ("تركيب", "ركّب الكلمة من حروفها المفرقة"),
        ("تفكيك", "كلمة مقلوبة رتّبها"),
        ("عربي", "اكتب جمع الكلمة أو مفردها"),
        ("انقليزي", "اكتب معنى الكلمة الانجليزي بالعربي"),
    )),
    "kn": ("معلومات وثقافة", "العاب المعلومات والثقافة", (
        ("دين", "اسئلة دينية جاوب عليها"),
        ("معلومات دينيه", "معلومة دينية عشوائية"),
        ("اعلام", "شوف صورة العلم واكتب اسم الدولة"),
        ("عواصم", "اكتب عاصمة الدولة اللي البوت يسأل عنها"),
        ("معاني", "اكتب اسم الايموجي"),
        ("اكمل", "اكمل المثل الشعبي"),
        ("امثله", "مثل شعبي ناقص كمّله"),
        ("اسئله", "اسئلة عامة تختبر معلوماتك"),
        ("فزوره", "فزورة مشهورة جاوب عليها (أو لغز)"),
        ("المختلف", "شوف الرموز واختار المختلف (أو مختلف)"),
    )),
    "pc": ("صور وتخمين", "العاب الصور والتخمين", (
        ("سيارات", "اكتب اسم السيارة من صورتها"),
        ("لاعب", "اعرف اللاعب من صورته"),
        ("انمي", "اكتب اسم شخصية الانمي من الصورة"),
        ("تشفير", "فك التشفير اللي في الصورة"),
        ("ديمون", "فكر في شخصية والبوت يخمنها بالأسئلة (سكب ديمون لإلغاء اللعبة)"),
    )),
    "lk": ("ذكاء وحظ", "العاب الذكاء والحظ", (
        ("احسب", "حل المسألة الحسابية بسرعة"),
        ("خواتم", "اختار رقم من 1 لـ 6 وخمّن مكان الخاتم"),
        ("حجره", "حجرة ورقة مقص بالأزرار"),
    )),
    "gp": ("العاب جماعية", "العاب جماعية", (
        ("احكام", "اللي عايز يلعب يكتب ( انا ) وصاحب اللعبة يكتب ( تم ) لما العدد يكتمل"),
        ("روليت", "نفس الطريقة: ( انا ) للتسجيل و ( تم ) لبدء اللعبة"),
    )),
    "fn": ("تسلية وصراحة", "تسلية وصراحة", (
        ("تويت", "اسئلة سخيفة تضحك عليها (أو كت)"),
        ("صراحه", "سؤال تجاوب عليه بصراحة"),
        ("لو خيروك", "اختار من اتنين"),
        ("تحدي", "البوت هيديك تحدي تعمله"),
        ("عقاب", "عقاب عشوائي تنفذه"),
        ("نكته", "نكتة عشوائية"),
        ("صور", "صور عشوائية"),
        ("رمزيه شباب / رمزيه بنات", "رمزيات عشوائية"),
        ("صارحني", "رابط خاص يبعتولك عليه رسايل من غير ما يعرفوك"),
    )),
    "bs": ("الاساسيات", "اساسيات الالعاب", (
        ("نقاطي", "عدد نقاطك في الالعاب"),
        ("فلوسي", "رصيدك (بتكسبه من الالعاب)"),
        ("بيع فلوسي + العدد", "استبدل فلوسك برسايل"),
        ("تفعيل الالعاب", "تشغيل الالعاب في الجروب (الادمن وفوق)"),
        ("تعطيل الالعاب", "ايقاف الالعاب في الجروب (الادمن وفوق)"),
    )),
}

JK123_GROUP_LAYOUT = (("sp", "wd"), ("kn",), ("pc", "lk"), ("gp", "fn"), ("bs",))

JK123_MARRIAGE = ("الزواج", "الزواج", (
    ("ز او زواج", "البوت يختارلك عروسة عشوائي من اعضاء الجروب (أو رد على شخص)"),
    ("زواجي", "يقولك متجوز مين"),
    ("زوجتي", "ينادي زوجتك"),
    ("زوجي", "ينادي زوجك"),
    ("طلاق", "يطلقك لو متزوج"),
))

JK123_HOME_TITLE = "أوامر الالعاب"
JK123_HOME_BODY = "اختر القسم اللي عايز تعرف أوامره من الأزرار 👇"
JK123_GAMES_TITLE = "الالعاب"
JK123_GAMES_BODY = "اختر نوع اللعبة من الأزرار 👇"


def jk123_lookup(key):
    if key == "mr":
        return JK123_MARRIAGE
    return JK123_GROUPS.get(key)


def jk123_esc(t):
    return _jk123_html.escape(t)


def jk123_text(key):
    if key == "home":
        return f"<b>- {jk123_esc(JK123_HOME_TITLE)}</b>\n\n{jk123_esc(JK123_HOME_BODY)}"
    if key == "ga":
        return f"<b>- {jk123_esc(JK123_GAMES_TITLE)}</b>\n\n{jk123_esc(JK123_GAMES_BODY)}"
    sec = jk123_lookup(key)
    if not sec:
        return jk123_text("home")
    _, title, items = sec
    lines = [f"↜ ( {jk123_esc(c)} ) {jk123_esc(d)}" for c, d in items]
    return f"<b>- {jk123_esc(title)}</b>\n\n" + "\n".join(lines)


def jk123_rows(uid, key):
    def cb(label, k, style=None):
        b = (label, "cb", f"jkgm:{k}:{uid}")
        return b + (style,) if style else b

    if key == "home":
        return [[cb("الزواج", "mr"), ("البنك", "cb", f"jkbk:home:{uid}")], [cb("الالعاب", "ga")]]
    if key == "ga":
        rows = [[cb(JK123_GROUPS[k][0], k) for k in row] for row in JK123_GROUP_LAYOUT]
        rows.append([cb("رجوع", "home", "danger")])
        return rows
    parent = "ga" if key in JK123_GROUPS else "home"
    return [[cb("رجوع", parent, "danger")]]


def jk123_photo():
    try:
        return jk_menu_photo()
    except Exception:
        return None


def jk123_send(chat_id, uid, reply_to=None):
    text, rows = jk123_text("home"), jk123_rows(uid, "home")
    photo = jk123_photo()
    res = None
    try:
        res = jk_send(chat_id, text, rows=rows, style="primary", photo=photo, reply_to=reply_to, html_mode=True)
    except Exception as e:
        print(f"jk123 send: {type(e).__name__}: {e}")
    if res is None and photo:
        try:
            res = jk_send(chat_id, text, rows=rows, style="primary", reply_to=reply_to, html_mode=True)
        except Exception as e:
            print(f"jk123 send text: {type(e).__name__}: {e}")
    return res


def jk123_edit(chat_id, message_id, text, rows, caption):
    method, key = ("editMessageCaption", "caption") if caption else ("editMessageText", "text")

    def _call(use_rows):
        p = {"chat_id": chat_id, "message_id": message_id, key: text, "parse_mode": "HTML",
             "reply_markup": _json.dumps(jk_kb(use_rows, "primary"))}
        if not caption:
            p["disable_web_page_preview"] = "true"
        return jk_api(method, p)

    res = _call(rows)
    if not res.get("ok"):
        if "not modified" in str(res.get("description") or "").lower():
            return True
        try:
            res = _call(_jk29_safe_rows(rows))
        except Exception:
            pass
    return bool(res.get("ok"))


@app.on_message(filters.text & filters.group, group=-897)
def jk123_games_cmd(c, m):
    if not m.from_user:
        return
    t = " ".join((m.text or "").split()).replace("أ", "ا").replace("إ", "ا")
    if t not in JK123_NAMES:
        return
    if not r.get(f"{m.chat.id}:enable:{hmshelp}"):
        return
    jk123_send(m.chat.id, m.from_user.id, reply_to=m.id)
    m.stop_propagation()


@app.on_callback_query(filters.regex(r"^jkgm:"), group=-62)
def jk123_cb(c, q):
    try:
        parts = q.data.split(":")
        key, uid = parts[1], int(parts[-1])
        if key not in ("home", "ga") and not jk123_lookup(key):
            key = "home"
        msg = q.message
        text, rows = jk123_text(key), jk123_rows(uid, key)
        jk123_edit(msg.chat.id, msg.id, text, rows, bool(getattr(msg, "photo", None)))
        q.answer()
    except Exception as e:
        print(f"jk123 cb: {type(e).__name__}: {e}")
        try:
            q.answer()
        except Exception:
            pass
    q.stop_propagation()
