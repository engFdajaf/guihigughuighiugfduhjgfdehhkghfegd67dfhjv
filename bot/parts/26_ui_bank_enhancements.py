# -*- coding: utf-8 -*-
"""UI state toggles/navigation and a reply-based bank balance lookup."""
import re as _jk26_re


def jk_lock_markup(cid, page, uid):
    items = JK_LOCKS_P1 if page == 1 else JK_LOCKS_P2
    rows = []
    for label, key in items:
        locked = bool(r.get(f"{cid}:{key}:{hmshelp}"))
        status = "✅" if locked else "❌"
        rows.append([
            InlineKeyboardButton(status, callback_data=f"jkm:tg:{key}:{page}:{uid}"),
            InlineKeyboardButton(label, callback_data=f"jkm:nop:{uid}"),
        ])
    nav = (InlineKeyboardButton("التالي", callback_data=f"jkm:lk2:{uid}") if page == 1
           else InlineKeyboardButton("السابق", callback_data=f"jkm:lk1:{uid}"))
    rows.append([nav])
    rows.append([InlineKeyboardButton("رجوع", callback_data=f"jkm:prev:{uid}")])
    return InlineKeyboardMarkup(rows)


JK_LOCK_TEXT = "◂ إعدادات المجموعة\n◂ ✅ تعني أن النظام مقفول\n◂ ❌ تعني أن النظام مفتوح\n◂ اضغط على قيمة الحالة لتغييرها"
JK_EN_TEXT = "◂ التفعيل والتعطيل\n◂ ✅ تعني أن النظام مفعل\n◂ ❌ تعني أن النظام معطل\n◂ اضغط على قيمة الحالة لتغييرها"


def jk_enable_markup(cid, uid):
    rows = []
    for i, (label, key, mode) in enumerate(JK_ENABLES):
        enabled = jk_enable_state(cid, key, mode)
        status = "✅" if enabled else "❌"
        next_value = 0 if enabled else 1
        rows.append([
            InlineKeyboardButton(status, callback_data=f"jkm:es:{i}:{next_value}:{uid}"),
            InlineKeyboardButton(label, callback_data=f"jkm:nop:{uid}"),
        ])
    rows.append([InlineKeyboardButton("رجوع", callback_data=f"jkm:prev:{uid}")])
    return InlineKeyboardMarkup(rows)


def jk_tabs_markup(uid, active=None):
    def button(label, action):
        return InlineKeyboardButton(label, callback_data=f"jkm:{action}:{uid}")

    def tab(letter):
        return button(f"({letter})" if letter == active else letter, letter)

    origin = active if active in tuple("ABCDEFG") else "main"
    return InlineKeyboardMarkup([
        [tab("A"), tab("B"), tab("C")],
        [tab("D"), tab("E"), tab("F")],
        [tab("G")],
        [button("القفل والفتح", f"lk1:{origin}"), button("التفعيل والتعطيل", f"en:{origin}")],
        [button("اخفاء الاوامر", "hide")],
        [button("رجوع", "prev:main")],
    ])


def jk_np_markup(uid, key):
    def button(label, action):
        return InlineKeyboardButton(label, callback_data=f"jkm:{action}:{uid}")

    if key == "pr":
        rows = [[button("اوامر المنع", "bn"), button("اوامر الردود", "rd")],
                [button("اوامر الرتب", "rk")],
                [button("القفل والفتح", "lk1:pr"), button("التفعيل والتعطيل", "en:pr")],
                [button("رجوع", "prev:main")]]
    elif key == "ex":
        rows = [[button("اوامر الالعاب", "ex2"), button("اوامر التسليه", "ex1")],
                [button("الاعدادات والمعلومات", "ex6")],
                [button("الزواج", "ex5"), button("البنك", "ex4")],
                [button("رجوع", "prev:main")]]
    elif key in ("bn", "rd", "rk"):
        rows = [[button("رجوع", "prev:pr")]]
    elif key in ("ex1", "ex2", "ex4", "ex5", "ex6"):
        rows = [[button("رجوع", "prev:ex")]]
    else:
        rows = [[button("رجوع", "prev:main")]]
    return InlineKeyboardMarkup(rows)


JK_LOCK_TEXT = "◂ القفل والفتح\n◂ ✅ مفتوح\n◂ ❌ مقفول\n◂ اضغط على اسم النظام لتغيير حالته"
JK_EN_TEXT = "◂ التفعيل والتعطيل\n◂ ✅ مفعل\n◂ ❌ معطل\n◂ اضغط على اسم النظام لتغيير حالته"


def _jk26_screen(m, uid, screen):
    if screen == "base":
        return jk_home_restore(m, uid)
    if screen == "main":
        return jk_show_main(m, uid)
    if screen in JK_PAGES:
        return jk_edit_cb(m, JK_PAGES[screen], jk_tabs_markup(uid, screen))
    if screen in JK_NP_PAGES:
        return jk_edit_cb(m, jk_np_text(screen), jk_np_markup(uid, screen))
    return jk_show_main(m, uid)


@app.on_callback_query(filters.regex(r"^jkm:(lk1|en):"), group=-51)
def jk26_remember_previous(c, query):
    try:
        if not query.from_user or query.data.split(":")[-1] != str(query.from_user.id):
            return
        parts = query.data.split(":")
        if len(parts) >= 4 and parts[-2] in set("ABCDEFG") | {"pr", "ex", "main"}:
            r.set(f"{query.from_user.id}:jk_menu_previous:{hmshelp}", parts[-2], ex=3600)
    except Exception as exc:
        print(f"jk26 nav remember: {exc}")


@app.on_callback_query(filters.regex(r"^jkm:(base|prev):"), group=-52)
def jk26_navigation(c, query):
    try:
        parts = query.data.split(":")
        uid = int(parts[-1])
        if not query.from_user or query.from_user.id != uid:
            query.answer("هذه القائمة ليست لك.", show_alert=True)
            query.stop_propagation()
            return
        action = parts[1]
        if action == "base":
            screen = "base"
        elif len(parts) >= 4:
            screen = parts[-2]
        else:
            screen = r.get(f"{uid}:jk_menu_previous:{hmshelp}") or "main"
            if isinstance(screen, bytes):
                screen = screen.decode("utf-8", "ignore")
        _jk26_screen(query, uid, str(screen))
        query.answer()
        query.stop_propagation()
    except Exception as exc:
        print(f"jk26 navigation: {type(exc).__name__}: {exc}")
        try:
            query.answer()
        except Exception:
            pass
        query.stop_propagation()


# Keep command pairs compact and use a normal separator instead of leaving arrow-sized gaps.
def _jk26_clean_menu_arrows(text):
    return _jk26_re.sub(r"[ \t]*(?:↣[ \t]*↢|↢|↣)[ \t]*", " - ", text)


try:
    for _key, _value in list(JK_PAGES.items()):
        if isinstance(_value, str):
            JK_PAGES[_key] = _jk26_clean_menu_arrows(_value)
    for _key, _value in list(JK_NP_PAGES.items()):
        if isinstance(_value, str):
            JK_NP_PAGES[_key] = _jk26_clean_menu_arrows(_value)
    for _name, _value in list(globals().items()):
        if _name.startswith("JK_PAGE_") and isinstance(_value, str):
            globals()[_name] = _jk26_clean_menu_arrows(_value)
except Exception as _exc:
    print(f"jk26 arrow cleanup: {_exc}")


def _jk26_money_other(c, m, k, uid, args):
    reply = getattr(m, "reply_to_message", None)
    user = getattr(reply, "from_user", None) if reply else None
    if not user:
        return m.reply(f"{k} رد على رسالة الشخص ثم اكتب (فلوسه)")
    balance = max(0, _jk_bk_floos(user.id))
    try:
        name = _jk_bk_name(user)
    except Exception:
        name = str(user.id)
    if _jk_bk_has_acc(user.id):
        return m.reply(f"💰 رصيد {name}: {balance:,} ريال 💸")
    return m.reply(f"💰 {name} ماعنده حساب بنكي. رصيده الحالي: {balance:,} ريال 💸")


try:
    _JK_BK_NEW.insert(0, (r"^فلوسه$", "money_other"))
    JK_BK_HANDLERS["money_other"] = _jk26_money_other
    _JK_BK_NO_PLAY_COUNT.add("money_other")
    if "JK_PAGE_E" in globals() and isinstance(JK_PAGE_E, str):
        JK_PAGE_E = _jk26_re.sub(
            r"(?m)^⌯ اضافة صور[^\n]*\n⌯ عدد الرمزيات[^\n]*$",
            "⌯ الصور والرمزيات وفيديو السورس تُدار من المصنع الأم لجميع البوتات",
            JK_PAGE_E, count=1)
        JK_PAGES["E"] = _jk26_clean_menu_arrows(JK_PAGE_E)
    if "JK_PAGE_D" in globals() and isinstance(JK_PAGE_D, str):
        JK_PAGE_D = _jk26_re.sub(r"(?m)^[ \t]*⌯[ \t]+تف[^\n]*(?:\n|$)", "", JK_PAGE_D)
        if "⌯ قائمة القلوب" not in JK_PAGE_D:
            JK_PAGE_D = JK_PAGE_D.replace("⌯ قائمة الخرفان", "⌯ قائمة الخرفان\n⌯ قائمة القلوب", 1)
        JK_PAGE_D = _jk26_re.sub(r"\n[ \t]*\n+", "\n", JK_PAGE_D).strip()
        JK_PAGE_D = _jk26_clean_menu_arrows(JK_PAGE_D)
        JK_PAGES["D"] = JK_PAGE_D
    if "JK_PAGE_G" in globals() and isinstance(JK_PAGE_G, str):
        bank_marker = "❨ اوامر الزواج ❩"
        bank_entry = "⌯ فلوسه ↢ بالرد على رسالة الشخص لمعرفة رصيده"
        if bank_entry not in JK_PAGE_G and bank_marker in JK_PAGE_G:
            JK_PAGE_G = JK_PAGE_G.replace(bank_marker, bank_entry + "\n\n" + bank_marker, 1)
        JK_PAGE_G = _jk26_clean_menu_arrows(JK_PAGE_G)
        JK_PAGES["G"] = JK_PAGE_G
    if "jk_np_build" in globals():
        JK_NP_PAGES = jk_np_build()
except Exception as _exc:
    print(f"jk26 bank lookup: {_exc}")


@app.on_message(filters.text & filters.group, group=32)
def jk26_heart_list_handler(c, m):
    try:
        user = getattr(m, "from_user", None)
        if not user:
            return
        text = " ".join((getattr(m, "text", None) or "").split())
        cid = m.chat.id
        list_key = f"{hmshelp}:HeartList:{cid}"
        name_prefix = f"{hmshelp}:HeartName:"

        if text in ("قائمة القلوب", "قائمة قلبي", "قائمه القلوب", "قائمه قلبي"):
            if r.smembers(list_key):
                jk_fun_list(c, m, list_key, name_prefix, "القلوب", "❤️", "في القلب")
            else:
                m.reply("قائمة القلوب فاضية")
            m.stop_propagation()
            return

        if text in ("مسح قائمة القلوب", "مسح قائمه القلوب"):
            if not admin_pls(user.id, cid):
                m.reply("هذا الأمر للادمن وفوق فقط")
            else:
                for member_id in r.smembers(list_key):
                    r.delete(f"{name_prefix}{int(member_id)}")
                r.delete(list_key)
                m.reply("تم مسح قائمة القلوب ✅")
            m.stop_propagation()
            return

        if text not in ("رفع لقلبي", "تنزيل من قلبي"):
            return
        if r.get(f"{cid}:disableFun:{hmshelp}"):
            return
        reply = getattr(m, "reply_to_message", None)
        target = getattr(reply, "from_user", None) if reply else None
        if not target or getattr(target, "is_bot", False):
            return
        name = getattr(target, "mention", None) or str(target.id)
        if text == "رفع لقلبي":
            r.sadd(list_key, target.id)
            r.set(f"{name_prefix}{target.id}", name)
        else:
            r.srem(list_key, target.id)
            r.delete(f"{name_prefix}{target.id}")
    except Exception as _exc:
        print(f"jk26 heart list: {type(_exc).__name__}: {_exc}")


_jk26_original_fs_panel_markup = globals().get("fs_panel_markup")


def _jk26_plain_panel_button(item):
    text = str(item if isinstance(item, str) else getattr(item, "text", item)).strip()
    while len(text) >= 2 and text.startswith("•") and text.endswith("•"):
        inner = text[1:-1].strip()
        if not inner or inner == text:
            break
        text = inner
    return text


def jk26_owner_fs_panel_markup(uid, base=None):
    original = _jk26_original_fs_panel_markup
    if not callable(original):
        return base
    markup = original(uid, base)
    try:
        if devp_pls(uid, uid):
            allowed_rows = FP_PROG_ROWS
        elif dev2_pls(uid, uid):
            allowed_rows = FP_PROG_ROWS[1:]
        else:
            return fs_free_strip_rank_buttons(markup, uid)
        # فك الزخرفة القديمة قبل إعادة بناء اللوحة؛ _fp_markup يضيف النقاط
        # تلقائيًا، وإعادة تمرير الزر المزخرف كانت تنتج «• • الزر • •».
        rows = [[_jk26_plain_panel_button(item) for item in row]
                for row in markup.keyboard]
        current = {
            item for row in rows for item in row
        }
        extra_rows = [list(row) for row in allowed_rows
                      if not all(label in current for label in row)]
        builder = globals().get("_fp_markup")
        if callable(builder):
            return fs_free_strip_rank_buttons(builder(rows + extra_rows), uid)
        return fs_free_strip_rank_buttons(ReplyKeyboardMarkup(rows + extra_rows, resize_keyboard=True), uid)
    except Exception as _exc:
        print(f"jk26 owner panel: {type(_exc).__name__}: {_exc}")
        return fs_free_strip_rank_buttons(markup, uid)


fs_panel_markup = jk26_owner_fs_panel_markup


JK26_TARGET_PROMPTS = {
    "كتم": ("mod_pls", "المدير"),
    "الغاء الكتم": ("admin_pls", "الادمن"),
    "تحذير": ("mod_pls", "المدير"),
    "مسح تحذيرات": ("mod_pls", "المدير"),
    "كتم عام": ("dev_pls", "المطور"),
    "الغاء الكتم العام": ("dev_pls", "المطور"),
    "حظر عام": ("dev_pls", "المطور"),
    "الغاء الحظر العام": ("dev_pls", "المطور"),
    "حظر عام من الالعاب": ("dev_pls", "المطور"),
    "الغاء الحظر العام من الالعاب": ("dev_pls", "المطور"),
    "حظر": ("mod_pls", "المدير"),
    "طرد": ("mod_pls", "المدير"),
    "تقييد": ("mod_pls", "المدير"),
    "الغاء تقييد": ("mod_pls", "المدير"),
    "الغاء التقييد": ("mod_pls", "المدير"),
    "رفع الحظر": ("mod_pls", "المدير"),
    "الغاء الحظر": ("mod_pls", "المدير"),
    "رفع القيود": ("mod_pls", "المدير"),
    "تثبيت": ("mod_pls", "المدير"),
    "الغاء التثبيت": ("mod_pls", "المدير"),
    "منع": ("mod_pls", "المدير"),
    "الغاء منع": ("mod_pls", "المدير"),
    "مسح": ("admin_pls", "الادمن"),
    "رفع مالك اساسي": ("gowner_pls", "المالك الاساسي"),
    "تنزيل مالك اساسي": ("gowner_pls", "المالك الاساسي"),
    "رفع مالك": ("gowner_pls", "المالك الاساسي"),
    "تنزيل مالك": ("gowner_pls", "المالك الاساسي"),
    "رفع مدير": ("owner_pls", "المالك"),
    "تنزيل مدير": ("owner_pls", "المالك"),
    "رفع مميز": ("admin_pls", "الادمن"),
    "تنزيل مميز": ("admin_pls", "الادمن"),
    "تنزيل الكل": ("owner_pls", "المالك"),
}


@app.on_message(filters.text & filters.group, group=14)
def jk26_reply_required_target(c, m):
    user = getattr(m, "from_user", None)
    if not user or getattr(user, "is_bot", False):
        return
    text = " ".join((getattr(m, "text", None) or "").split())
    try:
        bot_name = get_bot_name()
        if bot_name and text.startswith(bot_name + " "):
            text = text[len(bot_name) + 1:].strip()
    except Exception:
        pass
    required = JK26_TARGET_PROMPTS.get(text)
    if not required:
        return
    reply = getattr(m, "reply_to_message", None)
    target = getattr(reply, "from_user", None) if reply else None
    if target:
        return
    permission_name, role = required
    checker = globals().get(permission_name)
    try:
        allowed = bool(checker and checker(user.id, m.chat.id))
    except Exception:
        allowed = False
    if not allowed:
        m.reply(f"{jk_k()} هذا الامر يخص ({role} وفوق) بس", quote=True)
    else:
        m.reply(f"{jk_k()} رد على رسالة العضو أو الرسالة المطلوب التعامل معها ثم أعد إرسال الأمر", quote=True)
    m.stop_propagation()


def jk26_fun_reply_target(c, m):
    replied = getattr(m, "reply_to_message", None)
    if replied is None:
        reply_id = getattr(m, "reply_to_message_id", None)
        reply_info = getattr(m, "reply_to", None)
        if not reply_id and reply_info is not None:
            reply_id = getattr(reply_info, "reply_to_msg_id", None)
        if reply_id:
            try:
                replied = c.get_messages(m.chat.id, int(reply_id))
            except Exception as exc:
                print(f"jk26 spit lookup: {type(exc).__name__}: {exc}", flush=True)
    if replied is None:
        replied = getattr(m, "external_reply", None)
    if replied is None:
        return None
    return (getattr(replied, "from_user", None)
            or getattr(replied, "sender_chat", None)
            or getattr(replied, "forward_from", None))


def jk26_fun_spit(c, m):
    import html as _html
    target = jk26_fun_reply_target(c, m)
    if not getattr(m, "from_user", None) or not target:
        return m.reply("رد على رسالة الشخص اللي عايز تتف عليه 😁", quote=True)
    try:
        config = globals().get("RUNTIME_CONFIG") or {}
        bot_owner = int(r.get(f"{hmshelp}botowner") or globals().get("owner_id") or config.get("owner_id") or 0)
        prog_id = int(globals().get("PROGRAMMER_ID") or globals().get("JK_PROG_ID") or 0)
        # مبرمج السورس بس هو اللي يقدر يتف على صاحب البوت.
        if bot_owner and int(target.id) == bot_owner and int(m.from_user.id) != prog_id:
            return m.reply("بسكخ ده مطور البوت روح العب بعيد 😂😂", quote=True)
    except Exception:
        pass
    try:
        if int(getattr(target, "id", 0)) == int(globals().get("JK_PROG_ID", 0)):
            return m.reply("خخخخ انت هتهزر ده مبرمج السورس ممكن يركبنا 😭", quote=True)
    except Exception:
        pass
    if int(target.id) == int(hmshelp):
        return m.reply("اصفخص عليك منتن ءتفووووو😹👅", quote=True)
    if int(target.id) == int(m.from_user.id):
        return m.reply("مش على نفسك يا نجم، اختار ضحية تانية 😂", quote=True)

    def display_name(user):
        return " ".join(part.strip() for part in
                        (getattr(user, "first_name", ""), getattr(user, "last_name", ""),
                         getattr(user, "title", "")) if part and part.strip()) or "عضو"

    def link_name(user):
        """اسم ازرق (لينك مباشر للخاص): يوزر -> t.me/username، غير كده -> tg://user?id=."""
        label = _html.escape(display_name(user))
        username = (getattr(user, "username", None) or "").strip().lstrip("@")
        uid = int(getattr(user, "id", 0) or 0)
        if username:
            return f'<a href="https://t.me/{_html.escape(username, quote=True)}">{label}</a>'
        if uid > 0:
            return f'<a href="tg://user?id={uid}">{label}</a>'
        return label  # قناة/حساب بدون يوزر: مفيش لينك خاص ممكن

    who = link_name(m.from_user)
    victim = link_name(target)
    reply_text = (f"˚‧Tune˳+\n"
                  f"• الفاعل هو : {who}\n"
                  f"• المعفن : {victim}\n\n"
                  "يععع روح اغسل وشك يامعفن 😂😂")
    # Prefer the configured animation when available, but never make the command
    # depend on a video/GIF file or on the media helper being present.
    try:
        send_media = globals().get("jk_fun_send_factory_media")
        if callable(send_media):
            sent = send_media(c, m, "spit", reply_text)
            if sent is not None:
                return sent
    except Exception as exc:
        print(f"jk26 spit media fallback: {type(exc).__name__}: {exc}", flush=True)
    return m.reply(reply_text, quote=True, parse_mode="html")


jk_fun_spit = jk26_fun_spit


def jk26_spit_direct_handler(c, m):
    user = getattr(m, "from_user", None)
    if not user or getattr(user, "is_bot", False):
        return False
    text = (getattr(m, "text", None) or "").strip()
    try:
        bot_name = (get_bot_name() or "").strip()
        for prefix in (bot_name, "@" + bot_name.lstrip("@")) if bot_name else ():
            if text.startswith(prefix + " "):
                text = text[len(prefix):].strip()
                break
    except Exception:
        pass
    if text.startswith("/"):
        text = text[1:].split("@", 1)[0].strip()
    if text not in ("تف", "تفل"):
        return False
    if r.get(f"{m.chat.id}:disableFun:{hmshelp}"):
        return True
    if (r.get(f"{user.id}:mute:{m.chat.id}{hmshelp}")
            or r.get(f"{user.id}:mute:{hmshelp}")):
        return True
    if r.get(f"{m.chat.id}:mute:{hmshelp}") and not admin_pls(user.id, m.chat.id):
        return True
    if isLockCommand(user.id, m.chat.id, text):
        return True
    try:
        jk_fun_spit(c, m)
    finally:
        m.stop_propagation()
    return True


def fs_factory_endpoints():
    """Factory verifier endpoints, freshest first.

    The running factory rewrites data/factory_fsub_proxy.json whenever its verifier starts, so reading it on
    every check keeps child bots working after a factory restart or a port change, without restarting them.
    The address copied into instance.json at start-up stays as a fallback.
    """
    import json as _json, os as _os
    cfg = globals().get("RUNTIME_CONFIG") or {}
    found = []
    try:
        data_dir = _os.path.dirname(str(cfg.get("factory_db_path") or ""))
        if data_dir:
            with open(_os.path.join(data_dir, "factory_fsub_proxy.json"), encoding="utf-8") as f:
                state = _json.load(f)
            port, key = int(state.get("port") or 0), str(state.get("key") or "")
            if port > 0 and key:
                found.append((f"http://127.0.0.1:{port}/check", key))
    except Exception:
        pass
    proxy = cfg.get("factory_fsub_proxy") or {}
    url, key = str(proxy.get("url") or ""), str(proxy.get("key") or "")
    if url.startswith("http://127.0.0.1:") and key and (url, key) not in found:
        found.append((url, key))
    return found


# Set (per thread) while a command / private message is being checked: the factory then re-asks Telegram
# instead of trusting a 30s "is a member" answer, so a user who just left is told to join again at once.
_JK26_FSUB_CTX = __import__("threading").local()


_JK26_FV_DOWN = {"until": 0.0}      # قاطع الدائرة: لو المصنع/تيليجرام مش بيردّوا، ما نحجزش كل الـworkers 8 ثواني لكل رسالة


def fs_factory_verify_member(channel, uid):
    """Use the factory's loopback verifier; never ask a child bot to check factory channels."""
    import time as _t26
    if _t26.time() < _JK26_FV_DOWN["until"]:
        raise RuntimeError("factory verifier unreachable: cooling down")      # رد فوري، الـcaller بيتعامل معاه زي اي فشل
    try:
        return _fs_factory_verify_member_once(channel, uid)
    except Exception:
        _JK26_FV_DOWN["until"] = _t26.time() + 4.0          # 4 ثواني راحة بعد اي فشل، بعدها نجرب تاني
        raise


def _fs_factory_verify_member_once(channel, uid):
    import json as _json
    from urllib.request import Request as _Request, ProxyHandler as _ProxyHandler, build_opener as _build_opener
    cfg = globals().get("RUNTIME_CONFIG") or {}
    endpoints = fs_factory_endpoints()
    if not endpoints:
        raise RuntimeError("factory verifier endpoint is not configured")
    payload = _json.dumps({
        "channel": str(channel.get("id") or ""),
        "user_id": int(uid),
        "plan": str(cfg.get("plan") or ""),
        "bot_id": str(cfg.get("bot_id") or ""),
        "fresh": bool(getattr(globals().get("_JK26_FSUB_CTX"), "fresh", False)),
    }, separators=(",", ":")).encode("utf-8")
    # Loopback traffic must never go through an HTTP(S)_PROXY configured for the server.
    opener = _build_opener(_ProxyHandler({}))
    last_error = None
    for url, key in endpoints:
        request = _Request(url, data=payload, method="POST",
                           headers={"Content-Type": "application/json", "X-Factory-FSub-Key": key})
        try:
            with opener.open(request, timeout=8) as response:
                result = _json.loads(response.read(8192).decode("utf-8"))
        except Exception as exc:          # refused port, stale key, 503 from the factory...
            last_error = exc
            continue
        if not result.get("ok"):
            last_error = RuntimeError("factory membership verification failed")
            continue
        if result.get("active") is False:
            return True
        return result.get("member") is True
    raise RuntimeError(f"factory verifier unreachable: {type(last_error).__name__}")


# Keep the forced-subscription gate: repeat its prompt in private, and show it in groups only on entry/help commands.
def _jk26_fsub_prompt_requested(message, private=False):
    import re as _re
    text = (getattr(message, "text", None) or getattr(message, "caption", None) or "").strip()
    if not text:
        return False
    raw_text = text

    # Accept addressing the bot by its configured display name or username.
    prefixes = []
    try:
        name = (get_bot_name() or "").strip()
        if name:
            prefixes.append(name)
    except Exception:
        pass
    username = str(globals().get("botUsername") or "").strip().lstrip("@")
    if username:
        prefixes.append("@" + username)
    for prefix in sorted(set(prefixes), key=len, reverse=True):
        if text.casefold().startswith(prefix.casefold() + " "):
            text = text[len(prefix):].strip()
            break

    if text.startswith("/"):
        head = text.split(None, 1)[0]
        command = head.split("@", 1)[0].lower()
        if not private and "@" in head:
            # /cmd@other_bot is addressed to a different bot: stay silent.
            return head.split("@", 1)[1].lower() == username.lower()
        # Like the classic bots: a non-subscriber who uses any slash command gets the join prompt.
        return True if not private else (command == "/commands" or command == "/start")

    text = _re.sub(r"[\u064b-\u065f\u0670\u0640]", "", text)
    text = text.translate(str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي"}))
    text = _re.sub(r"[؟?!.,،؛:]+$", "", text).strip()
    if " ".join(text.split()) in {"بوت", "البوت", "اوامر", "الاوامر"}:
        # "بوت" typed as a reply to another member is chat between them, not a call to the bot.
        kind = globals().get("fs_reply_kind")
        return not (not private and callable(kind) and kind(message) == "human")
    # Any group command (ايقاف / كتم / ثبت / تشغيل ...) from a non-subscriber is answered with the join
    # prompt instead of being swallowed silently. Ordinary chat messages stay silent (no group spam).
    if not private:
        try:
            checker = globals().get("fs_is_group_command")
            if not callable(checker):
                return False
            try:
                # context-aware: replies to other members / the bot, commands for other bots
                return bool(checker(raw_text, message))
            except TypeError:
                return bool(checker(raw_text))
        except Exception:
            return False
    return False


def _jk26_wrap_fsub_guard(original, private=False):
    def scoped_guard(client, message):
        user = getattr(message, "from_user", None)
        if (not user or getattr(user, "is_bot", False)
                or (not private and (getattr(message, "new_chat_members", None)
                                     or getattr(message, "left_chat_member", None)))):
            return original(client, message)
        if private or _jk26_fsub_prompt_requested(message, private=False):
            ctx = globals().get("_JK26_FSUB_CTX")
            if ctx is not None:
                ctx.fresh = True
            try:
                return original(client, message)
            finally:
                if ctx is not None:
                    ctx.fresh = False

        # Ordinary group chat is never gated: it passes on to the protection and the rest of the bot untouched.
        return None

    scoped_guard.__name__ = getattr(original, "__name__", "fs_guard")
    scoped_guard.__jk26_subscription_scope__ = True
    return scoped_guard


def jk26_scope_forced_subscription_prompts():
    """Wrap the already-registered guards without editing the sealed forced-sub source."""
    try:
        dispatcher = getattr(app, "dispatcher", None)
        groups = getattr(dispatcher, "groups", {}) or {}
        patched = 0
        for handlers in groups.values():
            for handler in handlers:
                callback = getattr(handler, "callback", None)
                name = getattr(callback, "__name__", "")
                if name not in {"fs_group_guard", "fs_private_guard"}:
                    continue
                if getattr(callback, "__jk26_subscription_scope__", False):
                    continue
                handler.callback = _jk26_wrap_fsub_guard(callback, private=(name == "fs_private_guard"))
                patched += 1
        if patched == 0:
            print("jk26 forced subscription scope: no registered guards found", flush=True)
    except Exception as _exc:
        print(f"jk26 forced subscription install: {type(_exc).__name__}: {_exc}", flush=True)


jk26_scope_forced_subscription_prompts()


# Private global replies: setup remains restricted by addreplyg/dev2_pls,
# while stored global text/media replies may also answer in the bot's private chat.
JK26_GLOBAL_REPLY_STATES = (
    "addFilterG", "addFilter2GG", "delFilterG",
    "addFilterRG", "addFilterRG2", "delFilterRG",
)
JK26_GLOBAL_REPLY_COMMANDS = {
    "اضف رد عام", "مسح رد عام", "الردود العامه", "مسح الردود العامه",
    "تعطيل ردود المطور", "تفعيل ردود المطور",
    "اضف رد متعدد عام", "مسح رد متعدد عام",
    "الردود المتعدده العامه", "مسح الردود المتعدده العامه",
}


def _jk26_global_reply_pending(chat_id, user_id):
    return any(r.get(f"{chat_id}:{state}:{user_id}{hmshelp}")
               for state in JK26_GLOBAL_REPLY_STATES)


def _jk26_normalize_reply_trigger(message):
    text = " ".join((getattr(message, "text", None) or "").split())
    try:
        name = (get_bot_name() or "").strip()
        if name and text.startswith(name + " "):
            text = text[len(name) + 1:].strip()
    except Exception:
        pass
    username = str(globals().get("botUsername") or "").strip().lstrip("@")
    if username and text.startswith("@" + username + " "):
        text = text[len(username) + 2:].strip()
    return text


def _jk26_private_global_filter(c, m):
    user = getattr(m, "from_user", None)
    text = _jk26_normalize_reply_trigger(m)
    if not user or not text:
        return None
    cid = m.chat.id
    if r.get(f"{cid}:lock_global:{hmshelp}"):
        return None
    if (r.get(f"{cid}:mute:{hmshelp}") and not admin_pls(user.id, cid)):
        return None
    if r.get(f"{user.id}:mute:{cid}{hmshelp}") or r.get(f"{user.id}:mute:{hmshelp}"):
        return None
    raw = r.get(f"{text}:filter:{hmshelp}")
    if not raw:
        return None
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8", "ignore")
    match = _jk26_re.search(r"type=([^&]+)", raw)
    if not match:
        return None
    kind = match.group(1)
    first_name = str(getattr(user, "first_name", ""))
    username = "@" + user.username if getattr(user, "username", None) else "مافي يوزر"
    mention = user.mention(first_name[:25])
    replacements = {
        "<USER_ID>": str(user.id), "<USER_NAME>": first_name,
        "<USER_USERNAME>": username, "<USER_MENTION>": mention,
    }
    if kind == "text":
        body = raw.split("&text=", 1)[1] if "&text=" in raw else ""
        for key, value in replacements.items():
            body = body.replace(key, value)
        return m.reply(body, disable_web_page_preview=True)
    if kind == "sticker":
        sticker = _jk26_re.search(r"sticker=([^&]+)", raw)
        return m.reply_sticker(sticker.group(1)) if sticker else None
    media_methods = {
        "photo": ("photo", m.reply_photo),
        "video": ("video", m.reply_video),
        "animation": ("animation", m.reply_animation),
        "audio": ("audio", m.reply_audio),
        "voice": ("voice", m.reply_voice),
        "doc": ("doc", m.reply_document),
    }
    if kind not in media_methods:
        return None
    field, send = media_methods[kind]
    media = _jk26_re.search(rf"{field}=([^&]+)", raw)
    if not media:
        return None
    caption = raw.split("&caption=", 1)[1] if "&caption=" in raw else "None"
    for key, value in replacements.items():
        caption = caption.replace(key, value)
    return send(media.group(1), caption=None if caption == "None" else caption)


def _jk26_private_global_multi(m):
    user = getattr(m, "from_user", None)
    text = _jk26_normalize_reply_trigger(m)
    if not user or not text:
        return None
    cid = m.chat.id
    if r.get(f"{cid}:lock_global:{hmshelp}"):
        return None
    if r.get(f"{user.id}:mute:{cid}{hmshelp}") or r.get(f"{user.id}:mute:{hmshelp}"):
        return None
    if not r.get(f"{text}:randomFilter:{hmshelp}"):
        return None
    values = r.smembers(f"{text}:randomfilter:{hmshelp}")
    if not values:
        return None
    import random as _jk26_random
    response = _jk26_random.choice(list(values))
    if isinstance(response, bytes):
        response = response.decode("utf-8", "ignore")
    try:
        name = get_bot_name()
    except Exception:
        name = ""
    first_name = str(getattr(user, "first_name", ""))
    username = "@" + user.username if getattr(user, "username", None) else "مافي يوزر"
    replacements = {
        "{اسم_البوت}": str(name), "<USER_ID>": str(user.id),
        "<USER_NAME>": first_name, "<USER_USERNAME>": username,
        "<USER_MENTION>": user.mention(first_name[:25]),
    }
    for key, value in replacements.items():
        response = response.replace(key, value)
    return m.reply(response, disable_web_page_preview=True)


@app.on_message(filters.private, group=-1600)
def jk26_private_global_replies(c, m):
    try:
        user = getattr(m, "from_user", None)
        if not user or getattr(user, "is_bot", False):
            return
        cid, uid = m.chat.id, user.id
        pending_before = _jk26_global_reply_pending(cid, uid)
        k = r.get(f"{hmshelp}:botkey")
        # Reuse the existing permission-checked workflow for add/list/delete and media setup.
        addreplyg(c, m, k)
        pending_after = _jk26_global_reply_pending(cid, uid)
        if pending_before or pending_after:
            m.stop_propagation()
            return
        if not getattr(m, "text", None):
            return
        trigger = _jk26_normalize_reply_trigger(m)
        if trigger in JK26_GLOBAL_REPLY_COMMANDS:
            m.stop_propagation()
            return
        sent = _jk26_private_global_filter(c, m)
        if sent is None:
            sent = _jk26_private_global_multi(m)
        if sent is not None:
            m.stop_propagation()
    except Exception as _exc:
        print(f"jk26 private global replies: {type(_exc).__name__}: {_exc}", flush=True)
