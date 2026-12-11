# -*- coding: utf-8 -*-
"""Fixed source-programmer role and controls. Generated from the supplied bot source; loaded in manifest order."""

import io as _dv_io

import shutil as _dv_shutil

import unicodedata as _dv_ud

def _dv_norm(t):
    t = _dv_ud.normalize("NFKC", t or "")
    t = _re.sub(r"[ً-ٟـ]", "", t)
    t = t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه")
    t = t.replace("تعيين", "تعين")
    return " ".join(t.split())

def _dv_val(key):
    v = r.get(key)
    if isinstance(v, bytes):
        v = v.decode("utf-8", "ignore")
    return v

def _dv_state_key(uid):
    return f"{uid}:dvstate:{hmshelp}"

def _dv_set_state(uid, val, ex=600):
    r.set(_dv_state_key(uid), val, ex=ex)

def _dv_clear_state(uid):
    try:
        r.delete(_dv_state_key(uid))
    except Exception:
        pass

def _dv_back_kb(uid):
    return fs_panel_markup(uid, jk_dev_base_markup())

def _dv_home(m, uid, text=None):
    m.reply(text or "- مرحباً بك عزيزي المطور\n- يمكنك التحكم ف البوت من خلال الازرار",
            quote=True, reply_markup=_dv_back_kb(uid))

BTN_BACK = "رجوع للوحة التحكم"

_dv_orig_chan_url = jk_chan_url

_dv_orig_group_url = jk_group_url

def jk_chan_url():
    return _dv_val(f"{hmshelp}:BotChannelUrl") or _dv_orig_chan_url()

def jk_group_url():
    return _dv_val(f"{hmshelp}:BotGroupUrl") or _dv_orig_group_url()

def _dv_to_url(t):
    t = (t or "").strip()
    if t.startswith("@"):
        return "https://t.me/" + t[1:]
    if t.startswith("t.me/"):
        return "https://" + t
    if t.startswith("http://") or t.startswith("https://"):
        return t
    if _re.fullmatch(r"[A-Za-z0-9_]{4,32}", t):
        return "https://t.me/" + t
    return None

_dv_orig_announce = jk_announce

def _dv_contact_skip(m):
    t = (m.text or "").strip()
    if t.startswith("/"):
        return True
    try:
        if t in {b for row in JK_ENT_ROWS for b in row}:
            return True
    except Exception:
        pass
    if t in ("سورس", "السورس", "الاوامر", "الأوامر", "بنج"):
        return True
    try:
        if wsdb.get(f"hmsa-{m.from_user.id}"):
            return True
    except Exception:
        pass
    return False

def _dv_user_contact(c, m, uid):
    if not _dv_val(f"{hmshelp}:ContactOn"):
        return
    if m.from_user.is_bot or _dv_contact_skip(m):
        return
    owner = int(r.get(f"{hmshelp}botowner"))
    try:
        fwd = m.forward(owner)
        r.set(f"{hmshelp}:dvc:{owner}:{fwd.id}", uid)
        who = f"{m.from_user.first_name or ''} @{m.from_user.username}" if m.from_user.username else (m.from_user.first_name or str(uid))
        note = c.send_message(owner, f"📩 رسالة جديدة من {who}\n▸ الايدي: {uid}\n▸ ارد على الرسالة دي عشان توصله", reply_to_message_id=fwd.id)
        r.set(f"{hmshelp}:dvc:{owner}:{note.id}", uid)
        if not r.get(f"{uid}:dvc_ack:{hmshelp}"):
            r.set(f"{uid}:dvc_ack:{hmshelp}", 1, ex=600)
            m.reply("✅ تم ارسال رسالتك للمطور وهيرد عليك قريب", quote=True)
    except Exception as e:
        print(f"_dv_user_contact: {e}")

def _dv_dev_reply(c, m, uid):
    rm = m.reply_to_message
    if not rm:
        return False
    to = _dv_val(f"{hmshelp}:dvc:{uid}:{rm.id}")
    if not to:
        return False
    try:
        m.copy(int(to))
        m.reply("✅ تم ارسال ردك للمستخدم", quote=True)
    except Exception as e:
        m.reply(f"❌ ما قدرت اوصل الرد: {str(e)[:100]}", quote=True)
    return True

def _dv_send_long(m, text, fname):
    if len(text) <= 3500:
        m.reply(text, quote=True, disable_web_page_preview=True)
    else:
        bio = _dv_io.BytesIO(text.encode("utf-8"))
        bio.name = fname
        m.reply_document(bio, quote=True)

def _dv_users(c, m):
    ids = []
    for x in (r.smembers(f"{hmshelp}:UsersList") or []):
        try:
            ids.append(int(x))
        except Exception:
            pass
    if not ids:
        return m.reply("- مفيش مستخدمين لسه", quote=True)
    names = {}
    for i in range(0, min(len(ids), 300), 100):
        try:
            for u in c.get_users(ids[i:i + 100]):
                nm = " ".join(x for x in (u.first_name, u.last_name) if x) or "-"
                names[u.id] = (nm, u.username)
        except Exception:
            for uid in ids[i:i + 100]:
                try:
                    u = c.get_users(uid)
                    names[u.id] = (" ".join(x for x in (u.first_name, u.last_name) if x) or "-", u.username)
                except Exception:
                    pass
    out = [f"قائمة مستخدمين البوت ({len(ids)}) :\n"]
    for n, uid in enumerate(ids, 1):
        nm, un = names.get(uid, ("-", None))
        out.append(f"{n}- {nm} | {uid}" + (f" | @{un}" if un else ""))
    _dv_send_long(m, "\n".join(out), "users.txt")

def _dv_active_calls(c, m):
    ids = list(JK_NOW.keys())
    if not ids:
        return m.reply("- مفيش مكالمات نشطه حالياً", quote=True)
    out = [f"المكالمات النشطه ({len(ids)}) :\n"]
    for n, cid in enumerate(ids, 1):
        try:
            title = c.get_chat(cid).title or str(cid)
        except Exception:
            title = str(cid)
        it = JK_NOW.get(cid) or {}
        out.append(f"{n}- {title} | {cid}\n   ▸ {str(it.get('title', ''))[:60]}\n   ▸ في القائمة: {len(JK_Q.get(cid) or [])}")
    _dv_send_long(m, "\n".join(out), "calls.txt")

def _dv_bcast_section(m, uid):
    kb = _FpBlue([
        [("اذاعة بالخاص"), ("اذاعة بالجروبات")],
        [("اذاعه بالتوجيه بالخاص"), ("اذاعه بالتوجيه بالجروبات")],
        [("اذاعه صوتيه")],
        [(BTN_BACK)],
    ], resize_keyboard=True)
    m.reply("- أهلا بك عزيزي المطور .\n- هنا قسم الاذاعه، اختار الطريقة .", quote=True, reply_markup=kb)

def _dv_assist_section(m, uid):
    kb = _FpBlue([
        [("ربط الحساب المساعد"), ("فصل الحساب المساعد")],
        [("حالة الحساب المساعد")],
        [("تغيير اسم المساعد"), ("تغيير بايو المساعد")],
        [("تغيير يوزر المساعد"), ("تغيير صوره المساعد")],
        [("انهاء كل المكالمات")],
        [(BTN_BACK)],
    ], resize_keyboard=True)
    m.reply("- أهلا بك عزيزي المطور .\n- هنا قسم التحكم في الحساب المساعد .", quote=True, reply_markup=kb)

async def _dv_assist_call(name, *a, **kw):
    return await getattr(JK_ASSIST["cli"], name)(*a, **kw)

def _dv_assist_ok(m):
    if JK_ASSIST.get("cli") is None:
        m.reply(jk_assist_unavailable_text(), quote=True)
        return False
    return True

def _dv_voice_broadcast(c, m, uid):
    ids = list(JK_NOW.keys())
    if not ids:
        return m.reply("- مفيش مكالمات نشطه دلوقتي عشان اذيع فيها", quote=True)
    if not jk_assist_ready():
        return m.reply(jk_assist_unavailable_text(), quote=True)
    wait = m.reply("- جاري تجهيز الاذاعه الصوتيه ...", quote=True)
    base = None
    try:
        media = m.audio or m.voice or m.video or m.document or m.video_note
        if media:
            path = c.download_media(m, file_name=_os.path.join(JK_TMP, f"bc_{m.id}_"))
            base = {"title": getattr(media, "title", None) or getattr(media, "file_name", None) or "اذاعه صوتيه",
                    "dur": jk_fmt_dur(getattr(media, "duration", 0)), "url": "", "stream": path, "audio": None,
                    "headers": None, "thumb": None, "uploader": "", "views": None, "query": None,
                    "video": False, "local": True, "tmpfile": path}
        elif m.text:
            base = jk_resolve(m.text.strip(), False)
            base["video"] = False
        if not base or not base.get("stream"):
            return wait.edit_text("- ابعت ملف صوتي/فويس او اسم اغنية او رابط")
        ok = 0
        for n, cid in enumerate(ids):
            try:
                it = dict(base)
                it["by"] = "اذاعه من المطور"
                if base.get("tmpfile"):
                    p = base["tmpfile"] + f".{n}"
                    _dv_shutil.copyfile(base["tmpfile"], p)
                    it.update(stream=p, tmpfile=p)
                JK_Q.setdefault(cid, []).insert(0, it)
                jk_run(_next(cid), 90)
                ok += 1
            except Exception as e:
                print(f"voice bc {cid}: {e}")
        if base.get("tmpfile"):
            try:
                _os.remove(base["tmpfile"])
            except Exception:
                pass
        wait.edit_text(f"- تمت الاذاعه الصوتيه ✅\n- وصلت لـ {ok} من {len(ids)} مكالمة")
    except Exception as e:
        try:
            wait.edit_text(f"- حصل خطأ: {str(e)[:150]}")
        except Exception:
            pass

def _dv_forward_broadcast(c, m, uid, kind):
    if m.text and m.text.strip() == "الغاء":
        return m.reply("تم الالغاء ✅", quote=True)
    if kind == "pv":
        targets = r.smembers(f"{hmshelp}:UsersList") or []
    else:
        targets = r.smembers(f"enablelist:{hmshelp}") or []
    rep = m.reply("- جار الاذاعة بالتوجيه ..", quote=True)
    ok = bad = 0
    for t in targets:
        try:
            m.forward(int(t))
            ok += 1
        except FloodWait as f:
            time.sleep(min(int(getattr(f, "value", 3) or 3), 30) + 1)
        except Exception:
            bad += 1
    rep.edit_text(f"- اذاعة بالتوجيه ناجحة ✅\n- وصلت: {ok}\n- فشلت: {bad}")

def _dv_resolve_chat(c, text):
    t = (text or "").strip()
    t = t.replace("https://t.me/", "").replace("http://t.me/", "").replace("t.me/", "").lstrip("@").strip("/")
    try:
        return c.get_chat(int(t))
    except Exception:
        pass
    return c.get_chat(t)

def _dv_custom_play(c, m, uid, cid):
    try:
        tgt = c.get_chat(cid)
    except Exception as e:
        return m.reply(f"- ما قدرت الاقي الجروب/القناة: {str(e)[:100]}", quote=True)
    media = m.audio or m.voice or m.video or m.document or m.video_note
    q = (m.text or "").strip()
    video = False
    if q.startswith("فيد "):
        video, q = True, q[4:].strip()
    elif q.startswith("شغل "):
        q = q[4:].strip()
    if media and not q:
        m.reply_to_message = m
    jk_cmd_play(c, m, q, video, tgt=tgt)

_DV_CMDS = {
    "المكالمات النشطه": "calls", "تشغيل مخصص": "custom", "اذاعه صوتيه": "vbc",
    "تعين قناه البوت": "setchan", "وضع قناه البوت": "setchan",
    "تعين مجموعه البوت": "setgrp", "وضع مجموعه البوت": "setgrp",
    "تعين اسم البوت": "setname",
    "المستخدمين": "users", "المجموعات": "groups",
    "قسم الاذاعه": "bsec", "قسم التحكم المساعد": "asec", "قسم الترويج": "promo",
    "تفعيل سجل التشغيل": "log1", "تعطيل سجل التشغيل": "log0",
    "تفعيل التواصل": "ct1", "تعطيل التواصل": "ct0",
    "اذاعه بالتوجيه بالخاص": "fpv", "اذاعه بالتوجيه بالجروبات": "fgp",
    "تغيير اسم المساعد": "an", "تغيير بايو المساعد": "ab",
    "تغيير يوزر المساعد": "au", "تغيير صوره المساعد": "ap",
    "انهاء كل المكالمات": "endall", "رجوع للوحه التحكم": "home",
}

def _dv_run_command(c, m, uid, cmd):
    k = jk_k()
    if cmd == "home":
        _dv_clear_state(uid)
        return _dv_home(m, uid)
    if cmd == "calls":
        return _dv_active_calls(c, m)
    if cmd == "users":
        return _dv_users(c, m)
    if cmd == "groups":
        return _dv_groups(c, m)
    if cmd == "bsec":
        return _dv_bcast_section(m, uid)
    if cmd == "asec":
        return _dv_assist_section(m, uid)
    if cmd == "promo":
        if not devp_pls(uid, uid):
            return m.reply("هذا القسم ليس ضمن صلاحياتك", quote=True)
        return m.reply("- أهلا بك عزيزي المطور .\n- هنا قسم الترويج .", quote=True, reply_markup=jk_promo_menu_markup())
    if cmd == "custom":
        _dv_set_state(uid, "cp_target")
        return m.reply("- ارسل ايدي او يوزر او رابط الجروب/القناة اللي عايز تشغل فيها\n- (البوت والمساعد لازم يكونوا فيها وفي محادثة صوتيه مفتوحة)\n- او ارسل (الغاء)", quote=True)
    if cmd == "vbc":
        if not JK_NOW:
            return m.reply("- مفيش مكالمات نشطه دلوقتي عشان اذيع فيها", quote=True)
        _dv_set_state(uid, "vbc")
        return m.reply(f"- ارسل ملف صوتي/فويس او اسم اغنية او رابط\n- هيتذاع في {len(JK_NOW)} مكالمة نشطه\n- او ارسل (الغاء)", quote=True)
    if cmd == "setname":
        r.set(f"{m.chat.id}:setBotName:{uid}{hmshelp}", 1, ex=600)
        return m.reply("ابعت اسم البوت الجديد", quote=True)
    if cmd == "setchan":
        _dv_set_state(uid, "set_chan")
        return m.reply("- ارسل يوزر او رابط قناة البوت الجديدة\n- او ارسل (الغاء)", quote=True)
    if cmd == "setgrp":
        _dv_set_state(uid, "set_grp")
        return m.reply("- ارسل يوزر او رابط مجموعة البوت الجديدة\n- او ارسل (الغاء)", quote=True)
    if cmd in ("log1", "log0"):
        if cmd == "log1":
            r.set(f"{hmshelp}:PlayLog", 1)
            r.set(f"{hmshelp}:PlayLogTo", uid)
            where = "جروب المطور" if jk_dev_group_id() else "الخاص (لان جروب المطور مش معين)"
            return m.reply(f"✅ تم تفعيل سجل التشغيل\n- هيوصلك كل تشغيل في {where}", quote=True)
        r.delete(f"{hmshelp}:PlayLog")
        return m.reply("✅ تم تعطيل سجل التشغيل", quote=True)
    if cmd in ("ct1", "ct0"):
        if cmd == "ct1":
            r.set(f"{hmshelp}:ContactOn", 1)
            return m.reply("✅ تم تفعيل التواصل داخل البوت\n- رسائل المستخدمين في الخاص هتوصلك، وارد عليها بالرد (Reply) عشان توصلهم", quote=True)
        r.delete(f"{hmshelp}:ContactOn")
        return m.reply("✅ تم تعطيل التواصل داخل البوت", quote=True)
    if cmd in ("fpv", "fgp"):
        _dv_set_state(uid, "f" + cmd[1:])
        return m.reply("- ارسل الرسالة اللي عايز توجهها الان\n- او ارسل (الغاء)", quote=True)
    if cmd in ("an", "ab", "au", "ap"):
        if not _dv_assist_ok(m):
            return
        _dv_set_state(uid, cmd)
        what = {"an": "الاسم الجديد", "ab": "البايو الجديد", "au": "اليوزر الجديد (من غير @)", "ap": "الصورة الجديدة"}[cmd]
        return m.reply(f"- ارسل {what} للحساب المساعد\n- او ارسل (الغاء)", quote=True)
    if cmd == "endall":
        ids = list(JK_NOW.keys())
        for cid in ids:
            try:
                jk_run(_stop_chat(cid), 30)
            except Exception:
                pass
        return m.reply(f"✅ تم انهاء {len(ids)} مكالمة", quote=True)

def _dv_state_step(c, m, uid, st):
    """الخطوة التالية بعد ما المطور ضغط على امر محتاج رد"""
    k = jk_k()
    txt = (m.text or "").strip()
    if st in ("set_chan", "set_grp"):
        _dv_clear_state(uid)
        return m.reply("روابط السورس يديرها مبرمج السورس من لوحة المصنع فقط.", quote=True)
    if txt == "الغاء":
        _dv_clear_state(uid)
        m.reply(f"تم الالغاء ✅", quote=True)
        return
    if st == "cp_target":
        try:
            ch = _dv_resolve_chat(c, txt)
        except Exception as e:
            m.reply(f"- ما قدرت الاقي الجروب/القناة: {str(e)[:100]}\n- جرب تاني او ارسل (الغاء)", quote=True)
            return
        _dv_set_state(uid, f"cp_play:{ch.id}")
        m.reply(f"- تمام ✅ {ch.title}\n- ارسل اسم الاغنية او رابط (للفيديو اكتب: فيد + الاسم) او ملف صوتي/فيديو", quote=True)
        return
    if st.startswith("cp_play:"):
        _dv_clear_state(uid)
        _dv_custom_play(c, m, uid, int(st.split(":", 1)[1]))
        return
    if st == "vbc":
        _dv_clear_state(uid)
        _dv_voice_broadcast(c, m, uid)
        return
    if st in ("set_chan", "set_grp"):
        url = _dv_to_url(txt)
        if not url:
            m.reply("- الرابط/اليوزر غلط، ارسله تاني او (الغاء)", quote=True)
            return
        _dv_clear_state(uid)
        if st == "set_chan":
            r.set(f"{hmshelp}:BotChannelUrl", url)
            un = url.rsplit("/", 1)[-1]
            if _re.fullmatch(r"[A-Za-z0-9_]{4,32}", un):
                r.set(f"{hmshelp}:BotChannel", un)
            m.reply(f"{k} تم غيرت قناة البوت لـ {url}", quote=True)
        else:
            r.set(f"{hmshelp}:BotGroupUrl", url)
            m.reply(f"{k} تم غيرت مجموعة البوت لـ {url}", quote=True)
        return
    if st in ("fpv", "fgp"):
        _dv_clear_state(uid)
        _dv_forward_broadcast(c, m, uid, st[1:])
        return
    if st in ("an", "ab", "au", "ap"):
        _dv_clear_state(uid)
        if not _dv_assist_ok(m):
            return
        try:
            if st == "an":
                jk_run(_dv_assist_call("update_profile", first_name=txt[:64]), 30)
            elif st == "ab":
                jk_run(_dv_assist_call("update_profile", bio=txt[:70]), 30)
            elif st == "au":
                jk_run(_dv_assist_call("set_username", txt.lstrip("@")), 30)
            else:
                if not m.photo:
                    return m.reply("- لازم تبعت صورة", quote=True)
                p = c.download_media(m, file_name=_os.path.join(JK_TMP, f"as_{m.id}_"))
                jk_run(_dv_assist_call("set_profile_photo", photo=p), 60)
                try:
                    _os.remove(p)
                except Exception:
                    pass
            m.reply("✅ تم تغيير بيانات الحساب المساعد", quote=True)
        except Exception as e:
            m.reply(f"❌ فشل التغيير: {type(e).__name__}: {str(e)[:120]}", quote=True)
        return

@app.on_message(filters.private & ~filters.service, group=-2100)
def jk_dv_private(c, m):
    handled = False
    try:
        if not m.from_user:
            return
        uid = m.from_user.id
        if not jk_is_dev(uid):
            _dv_user_contact(c, m, uid)
            return
        st = _dv_val(_dv_state_key(uid))
        if st:
            if (m.text or "").strip() and _dv_norm(m.text) in _DV_CMDS and _DV_CMDS[_dv_norm(m.text)] in ("home",):
                pass   # رجوع للوحة بيلغي اي خطوة
            else:
                _dv_state_step(c, m, uid, st)
                handled = True
        if not handled and m.reply_to_message and _dv_dev_reply(c, m, uid):
            handled = True
        if not handled and m.text:
            cmd = _DV_CMDS.get(_dv_norm(m.text))
            if cmd:
                _dv_run_command(c, m, uid, cmd)
                handled = True
    except Exception as e:
        print(f"jk_dv_private: {type(e).__name__}: {e}")
        traceback.print_exc()
    if handled:
        m.stop_propagation()

JK_FUN = {
    "كلب": {
        "word": "كلب", "art": "الكلب", "emoji": "🦮", "key": "DOG",
        "up": ["يلا ياكلب اجري هات العظمه 🦴👉😹😹😹",
               "هو هو هووو 🐕 حد يديله عضمة بسرعه قبل ما يعض حد 😹",
               "اقعد يا كلب.. كويس، اتعلمت 🦴 دلوقتي ادي له بسكوتة 😂",
               "الكلب ده حارس المجموعة الجديد 🐶 بس بيهوهو على الكل 😹😹",
               "شكله جاي من حارة الكلاب وعامل فيها دلع 🐩 هات رجلك يا بطل 🤝😂"],
        "down": ["تم تنزيله من الكلاب 🐕 وراح يدور على عظمة تانية 🦴😹",
                 "خلاص اتحرر من الطوق يا كلب 😂 اتفضل عيش حياتك",
                 "رجع بني آدم تاني.. بس لسه بيهوهو في سره 🐶😹"],
    },
    "حمار": {
        "word": "حمار", "art": "الحمار", "emoji": "🦓", "key": "7MR",
        "up": ["ااااه ااااه 🫏 يلا يا حمار شيل الحمولة 😂😂",
               "الحمار ده رسمي بقى 🦓 ومحدش يزعله لحسن يرفس 😹",
               "هيييح هييح! 🐴 جهزوا له الجزرة والشوال 🥕😂",
               "اتفضل يا حمار الشغل مستنيك 🧺 والعليق على الحساب 😹",
               "مبروك الحميرية 🎉 ورقة التعيين هتوصلك مع الشوال 😂🦓"],
        "down": ["تم تنزيله من الحمير 🦓 ارتاح من الشيل 😂",
                 "اتفك الرسن يا حمار 😹 حر نفسك دلوقتي",
                 "رجع انسان تاني.. بس الودان لسه طويلة 😂🫏"],
    },
    "قرد": {
        "word": "قرد", "art": "القرد", "emoji": "🐒", "key": "MON",
        "up": ["اوووو اااا 🍌 يلا يا قرد اطلع الشجرة 😹🌴",
               "القرد وصل المجموعة 🐵 اخبي الموز يا جماعة 🍌😂",
               "بينط من هنا لهنا 🙈 حد يمسكه قبل ما يخطف الموبايل 😹",
               "مبروك يا قرد 🐒 الشجرة الجديدة بتاعتك والموز ببلاش 😂🍌",
               "ابو القرود وصل 🙉 ومعاه شلته كلها 😹😹"],
        "down": ["تم تنزيله من القرود 🍌 ونزل من فوق الشجرة 😹",
                 "خلص مسرح القرود يا حبيبي 🐵 اتفرج بقى 😂",
                 "اتشال ذيله 🐒 وبقى بني آدم تقريباً 😹"],
    },
    "بقره": {
        "word": "بقره", "art": "البقره", "emoji": "🐄", "key": "COW",
        "up": ["موووو 🐮 يلا يا بقرة روحي اتحلبي 🥛😂",
               "البقرة دي هتولع المجموعة لبن 🐄🥛 كله يجيب كوباية 😹",
               "مبروك يا بقرة 🐮 المرعى بتاعك والبرسيم ببلاش 🌿😂",
               "موووو! 🐄 حد يجيب الجرس ويربطه في رقبتها 🔔😹",
               "بقرة ام لبن وصلت 🥛 الدور يا جماعة على اللبن الطازة 😂"],
        "down": ["تم تنزيلها من البقر 🐄 كفاية لبن النهاردة 🥛😂",
                 "اتفضلي ارتاحي من الحلب يا بقرة 😹",
                 "رجعت انسانة تانية.. بس لسه بتقول موو في سرها 🐮😂"],
    },
    "تيس": {
        "word": "تيس", "art": "التيس", "emoji": "🐐", "key": "TES",
        "up": ["ميييه 🐐 حد يلم التيس ده قبل ما ينطح حد 😂",
               "التيس نزل الساحة 🐐 والكل يبعد عن قرونه 😹",
               "مبروك يا تيس 🐐 القرون بتاعتك والعنزات جايين 😂😂",
               "ميييه ميييه 🐏 اللي هيقرب هياخد نطحة 😹",
               "تيس اصيل من بلاد الجبال 🏔️ ورثة النطح عن جدوده 😂"],
        "down": ["تم تنزيله من التيوس 🐐 وقصوا له القرون 😹",
                 "خلاص يا تيس ارتاح من النطح 😂",
                 "رجع بني آدم.. بس لسه بيبص للعنزات 🐐😹"],
    },
    "ثور": {
        "word": "ثور", "art": "الثور", "emoji": "🐂", "key": "TOR",
        "up": ["موووووو 🐂 حد يرفع القماش الاحمر بسرعه 🚩😂",
               "الثور الهائج وصل 🐂💨 الكل يتخبى ورا الكراسي 😹",
               "مبروك يا ثور 🐂 المصارعة بتاعتك والسيرك مستنيك 🎪😂",
               "ثور اصيل 🐃 بيحرث الارض ويأكل بدل التلاتة 🌾😹",
               "الثور ده لو زعل المجموعة كلها هتتهز 🐂💥😂"],
        "down": ["تم تنزيله من الثيران 🐂 وهدي القماش الاحمر 😹",
                 "نزل عن الحلبة يا ثور 😂 الجمهور مشي",
                 "رجع هادي ومسالم.. تقريباً 🐃😹"],
    },
    "دجاجه": {
        "word": "دجاجه", "art": "الدجاجه", "emoji": "🐓", "key": "DJJ",
        "up": ["كوووك كوك 🐔 يلا يا دجاجة بيضة النهاردة 🥚😂",
               "الدجاجة دي بتبيض دهب 🥚✨ بس بتنقنق طول اليوم 😹",
               "مبروك يا فرخة 🐔 القن بتاعك جاهز والحب ببلاش 🌾😂",
               "كوك كوك! 🐓 حد يلحقها قبل ما تهرب من القن 😹🏃",
               "فرخة بلدي اصلية 🍗 بس اللي هيقرب هياخد نقرة 😂"],
        "down": ["تم تنزيلها من الدجاج 🐔 وراحت تدور على بيضتها 🥚😹",
                 "خلاص يا فرخة اتحررتي من القن 😂",
                 "رجعت انسانة تاني.. بس لسه بتنقنق 🐓😹"],
    },
    "خروف": {
        "word": "خروف", "art": "الخروف", "emoji": "🐏", "key": "5RF",
        "up": ["بااااع 🐑 يلا يا خروف روح مع القطيع 😂",
               "الخروف ده جاي مخصوص للعيد 🐏 كله يحجز نصيبه 🍖😹",
               "مبروك يا خروف 🐑 الصوف بتاعك والبرسيم ببلاش 🌿😂",
               "باااع باااع 🐏 حد يمسكه لحسن يهرب قبل العيد 😹🏃",
               "خروف عيد ملوكي 👑🐑 اتغذى على اللوز والعسل 😂"],
        "down": ["تم تنزيله من الخرفان 🐑 وقصوا له الصوف 😹",
                 "نجا من العيد يا خروف 😂 اتفضل عيش",
                 "رجع انسان.. بس لسه بيقول باااع 🐏😹"],
    },
    "كيكه": {
        "word": "كيكه", "art": "الكيكه", "emoji": "🍰", "key": "Cake",
        "up": ["يا حلاوتها 🍰 حد يجيب سكينة نقسمها 🔪😂",
               "كيكة محشية قشطة 🍰 اللي هيقرب هياخد حتة 😋😹",
               "مبروك يا كيكة 🎂 الشمعة بتاعتك ولازم تتطفي 🕯️😂",
               "ريحة الكيكة ملت المجموعة 🍰✨ كله يجيب شوكة 😹",
               "كيكة بالشوكولاتة وصلت 🍫🍰 بس حاسبوا لتخسسوا 😂"],
        "down": ["تم تنزيلها من الكيك 🍰 اتاكلت خلاص 😹",
                 "اتقسمت واتوزعت.. مفيش كيكة تاني 🍰😂",
                 "رجعت انسانة تاني بعد ما فرحنا بيها 🍰😹"],
    },
    "عسل": {
        "word": "عسل", "art": "العسل", "emoji": "🍯", "key": "3SL",
        "up": ["يا عسل يا عسل 🍯 حد يجيب خبز نغمسه 😋😂",
               "قطرة عسل وصلت المجموعة 🍯 والنحل كله ورا 🐝😹",
               "مبروك يا عسل 🍯 جرة العسل بتاعتك والنحل خدامك 🐝😂",
               "حلاوة قوي 🍯✨ بس حاسب لتتلزق في حد 😹",
               "عسل نحل اصلي 🐝 مش مغشوش ولا بيتاع السوق 😂🍯"],
        "down": ["تم تنزيله من العسل 🍯 وخلصت الجرة 😹",
                 "ادلق العسل واتفرط 🐝 النحل زعلان 😂",
                 "رجع انسان عادي.. مش حلو زي الاول 🍯😹"],
    },
    "نصاب": {
        "word": "نصاب", "art": "النصاب", "emoji": "🤡", "key": "ZQ",
        "up": ["حد يمسك النصاب ده 🤡 هيبيعلنا الترام 🚋😂",
               "نصاب درجة اولى 🕵️ عنده مشروع هيخليك مليونير في اسبوع 💰😹",
               "مبروك يا نصاب 🤡 شهادة الخبرة جاهزة بس الدفع كاش 😂",
               "احذروا من النصاب 🚨 هيقولك سلفني 100 ونرجعها بكرة 😹",
               "نصاب اصيل من الصغر 🤥 اللي هيصدقه هيندم 😂"],
        "down": ["تم تنزيله من النصابين 🤡 وبقى امين شويتين 😹",
                 "اتفضح النصاب 😂 وفلوسنا فين؟",
                 "رجع محترم.. تقريباً 🤥😹"],
    },
    "هكر": {
        "word": "هكر", "art": "الهكر", "emoji": "👨‍💻", "key": "B3S",
        "up": ["الهكر وصل 👨‍💻 كله يقفل الواي فاي 😂",
               "هكر محترف 🕶️ بيهكر على سكر الشاي بس 🍵😹",
               "مبروك يا هكر 💻 شهادة الاختراق جاهزة وقهوتك على الشاشة ☕😂",
               "تحذير 🚨 هكر في المجموعة، اخفوا الباسوردات 🔐😹",
               "هكر من الزمن الجميل 👾 دخل على الفيس بباسورد 123456 😂"],
        "down": ["تم تنزيله من الهكر 👨‍💻 واتقفل جهازه 😹",
                 "اتمسك الهكر 🚔 وبقى مبرمج بمرتب 😂",
                 "رجع مستخدم عادي.. ونسي الباسورد 💻😹"],
    },
    "ملكه": {
        "word": "ملكه", "art": "الملكه", "emoji": "👑", "key": "HTF",
        "up": ["افسحوا للملكة 👑 والكل يحني راسه 😂",
               "الملكة وصلت 👸✨ والحراس عند الباب 😹",
               "مبروك يا ملكة 👑 التاج بتاعك والكرسي مستنيكي 🪑😂",
               "يا ملكة الزمان 💎 المجموعة كلها في خدمتك 😹",
               "ملكة جمال المجموعة 👸 بس لازم تدفع الضريبة 💰😂"],
        "down": ["تم تنزيلها من العرش 👑 وسحبوا التاج 😹",
                 "انتهى عهد الملكة 😂 اتفضلي الخدم مستنين",
                 "رجعت مواطنة عادية.. والتاج للمزاد 👑😹"],
    },
    "صياد": {
        "word": "صياد", "art": "الصياد", "emoji": "🔫", "key": "SYD",
        "up": ["الصياد وصل 🎯 وكل الطيور هربت 😂",
               "صياد ماهر 🔫 صاد سمكة وحدة من يومين 🐟😹",
               "مبروك يا صياد 🎯 البندقية بتاعتك والغنيمة في السوق 😂",
               "حاسبوا الصياد 🪤 بيصطاد كل حاجة بتتحرك 😹",
               "صياد من الدرجة الاولى 🏹 بس بيفتح النار على نفسه 😂"],
        "down": ["تم تنزيله من الصيادين 🔫 وسلم السلاح 😹",
                 "اتسحبت منه الرخصة 🎯 ارجع البيت 😂",
                 "رجع مواطن عادي.. والطيور ارتاحت 🐦😹"],
    },
}

JK_FUN_ALIAS = {
    "كيك": "كيكه", "كيكة": "كيكه", "كيكه": "كيكه", "عسل": "عسل", "نصاب": "نصاب", "زق": "نصاب",
    "حمار": "حمار", "بقره": "بقره", "بقرة": "بقره", "كلب": "كلب", "قرد": "قرد", "تيس": "تيس",
    "ثور": "ثور", "هكر": "هكر", "دجاجه": "دجاجه", "دجاجة": "دجاجه", "ملكه": "ملكه", "ملكة": "ملكه",
    "صياد": "صياد", "خروف": "خروف", "خاروف": "خروف",
}

JK_FUN_HEART_UP = [
    "رفعته لقلبك 🥰\nاللهم حسد 😔",
    "دخل قلبك من غير استئذان ❤️ والله يستر على الباقي 😹",
    "اتحط في القلب وقفلنا عليه 💘 محدش يقرب 😂",
    "خلاص بقى ساكن قلبك ❤️‍🔥 ومعاه عقد ايجار 😹",
    "قلبك فتح له باب الشرف 💖 والبوابة اتقفلت وراه 😂",
]

JK_FUN_HEART_DOWN = [
    "ماتوصل 💔 اترمي بره القلب 😹",
    "اتشال من القلب بقرار رسمي 📜😂",
    "خرج من القلب والباب اتقفل وراه 🚪😹",
]

JK_FUN_PROG_UP = [
    "👑 {mention} مطور السورس وصاحب الفخامة، مقامه اعلى من اي رتبة ❤️⚡",
    "حاشا لله 🙏 ده مبرمج السورس {mention}، تاج راس البوت وملك الملوك 👑",
    "فخامة المبرمج {mention} فوق كل الالقاب 💎 والرتب كلها تحت رجليه 🔥",
    "انتبه يا عزيزي 🚫 الكلام ده مع مطور السورس {mention} 👑 احترم نفسك واتأدب",
    "مبرمج السورس {mention} اصل البوت وروحه ⚡ ولا يُقارن بحد 👑",
    "الفخامة كلها عند {mention} 👑✨ ومحدش يقدر يدّي لمقامه رتبة",
]

JK_FUN_PROG_DOWN = [
    "مطور السورس {mention} 👑 مفيش حد يقدر يمس مقامه ❤️⚡",
    "التنزيل ده مش لمقام فخامة {mention} 💎 هو الاصل وكلنا بنتعلم منه 🔥",
    "حاسب 🚫 ده مبرمج السورس {mention} 👑 اللي هيقرب من مقامه هيندم",
    "{mention} فوق الرتب والالقاب 👑 ولا يُرفع ولا يُنزل، هو القمة ⚡",
]

JK_FUN_BOT_UP = [
    "{who} بتحاول ترفعني {art}؟ 😂 ده انت {art} الاصلي يا حبيبي",
    "انا البوت يا {art} 🤖 روح ارفع نفسك الاول 😹",
    "{who} حاول يرفعني {word} 😹 شكله محتاج ينزل هو من الاول",
    "اتأدب يا {who} 🙄 انت اللي {word} هنا وبشهادة الجميع",
    "رجعتها ليك يا {who} 🔁 انت {word} بدرجة امتياز 🏆😂",
    "ده طموح زيادة عن اللزوم 😏 {who} {word} وعايز يخلي غيره {word} كمان 😹",
]

JK_FUN_BOT_DOWN = [
    "{who} بتنزلني من ايه؟ 😂 انا اصلا فوق، انت اللي تحت يا {word}",
    "انا ما اتحطيتش في الرتبة دي عشان تنزلني يا {art} 😹",
    "{who} حاول ينزلني 😹 ماشي يا {word}، دورك جاي",
    "حاول تنزل نفسك الاول يا {who} 🙄 انت لسه {word} من يوم ما جيت",
]

JK_FUN_BOT_FROM_PROG = [
    "حاضر يا فخامة المطور 👑 البوت تحت امرك ❤️⚡",
    "تؤمر يا باشا 👑 انا وروحي في خدمتك 🔥",
]

def jk_fun_try(c, m, text):
    """أوامر الألقاب الترفيهية: الاسم في سطر مستقل والتعليق العشوائي في نهاية الرد."""
    try:
        import html as _html
        def display_mention(user):
            if not user:
                return "عضو"
            label = " ".join(x.strip() for x in
                             (getattr(user, "first_name", None), getattr(user, "last_name", None)) if x and x.strip()) or "عضو"
            return f'<a href="tg://user?id={user.id}">{_html.escape(label[:50])}</a>'
        t = " ".join((text or "").split())
        if t in ("رفع لقلبي", "تنزيل من قلبي") and m.reply_to_message and m.reply_to_message.from_user \
                and m.reply_to_message.from_user.id == JK_PROG_ID:
            _pl = JK_FUN_PROG_UP if t == "رفع لقلبي" else JK_FUN_PROG_DOWN
            m.reply(_rnd.choice(_pl).format(mention=display_mention(m.reply_to_message.from_user)), quote=True, parse_mode="html")
            return True
        if t == "رفع لقلبي" and m.reply_to_message:
            m.reply(f"رفع لقلبي {display_mention(m.reply_to_message.from_user)} 💗\n\n{_rnd.choice(JK_FUN_HEART_UP)}",
                    quote=True, parse_mode="html")
            return True
        if t == "تنزيل من قلبي" and m.reply_to_message:
            m.reply(f"تنزيل من قلبي {display_mention(m.reply_to_message.from_user)} 💔\n\n{_rnd.choice(JK_FUN_HEART_DOWN)}",
                    quote=True, parse_mode="html")
            return True
        return False
    except Exception as e:
        print(f"jk_fun_try: {e}")
        return False

JK_NAME_REPLIES = [
    "ها حبيبي؟", "نعم؟", "ايوه يا قلبي، عايز ايه؟", "تعالى قولي محتاج ايه 😁",
    "حبيبي اسمي {الاسم}", "مرة كمان... بقولك اسمي {الاسم}", "هو اسمي صعب للدرجة دي؟ 😂",
    "يسطا اسمي {الاسم} ركز 😂", "نادييني {الاسم} وكله هيبقى تمام", "ايوه يا {الاسم} الي بيدلع عليها ✨",
    "عايزني اشقطلك مين؟", "قولي مين مزعلك وعايزك تقعد وتتفرج 😎", "شكلها منكدة عليك وجاي تطلعها علينا 😂",
    "ايوه يا روحي، اؤمرني 💅", "في ايه يا قمر مالك؟ 🥺", "لا ده انت واحشني اوي النهاردة 😁",
    "قول يا عسل، سمعاك 🎸", "انا هنا اهو، بطل تنادي كتير هتوحشني 😂", "اه يا بيبي؟ عايز تتفرج ولا تتخانق؟ 😏",
    "ما تقول يا حبيبي في ايه؟ مش وقت هزار 😅", "خير يا باشا؟ مين الي ضايقك؟",
    "هتفضل تنادي كدا كتير؟ قول عايز ايه 😒", "انت بتنادي عشان تتسلى ولا في حاجة فعلا؟ 😂",
    "ياعم اهدى انا سامعاك 😌", "مفيش راحة خالص في الدنيا دي 😩 ايوه؟",
    "لو دي مزحة فانا مش بضحك 😐 بس قول عايز ايه", "يا رب دايما تنادي عليا كدا 😍",
    "ايوه يا غالي، انا تحت امرك", "عيون {الاسم}، اؤمر 🎸", "في خدمتك يا ملك 👑",
    "يا ابو الذوق كله، قول ايه الحكاية؟", "انا جاهز يا نجم، قول 😎", "بتنادي عليا ليه يا جميل؟ 🥰",
    "لسه صاحي ولا انت كمان؟ 😂", "يا عم انا مش بنام اصلا، قول عايز ايه", "ايه يا باشا نورت 🌹",
    "اتفضل يا فندم، تحب اعملك ايه؟", "قلبي معاك، قول بس 💙", "ايه الحلاوة دي يا عم 😂 عايز ايه؟",
    "وحشتني يا صاحبي، قول في ايه 😁", "اطلب وتمنى 🧞", "سامعك يا كبير، اتكلم",
    "ايوه يا معلم", "يا مسهل، ايه اللي جابك؟ 😂", "انت تؤمر يا غالي 💪",
    "اللي يناديني مرة يناديني مليون مرة 😂 ايوه؟", "هنا يا حبيبي، متقلقش",
    "مين اللي بيدور عليا؟ انا اهو 😎", "ايوه يا دكتور، حالة ايه؟ 😂",
    "ياخي اهدى شوية، انا موجود", "بخير يا باشا، قول",
]

_JK_EMOJI_RE = _re.compile("[\U0001F000-\U0001FAFF\u2190-\u21FF\u2300-\u23FF\u2460-\u24FF\u25A0-\u27BF\u2900-\u297F\u2B00-\u2BFF"
                           "\u3030\u303D\u3297\u3299\uFE0E\uFE0F\u200D\u20E3\u00A9\u00AE\u203C\u2049\u2122\u2139]")

def jk_no_emoji(text):
    """يشيل اي ايموجي من النص ويظبط المسافات."""
    t = _JK_EMOJI_RE.sub("", str(text or ""))
    return _re.sub(r"[ \t]{2,}", " ", t).strip()

def jk_name_reply(name):
    """رد نداء الاسم (بوت / اسم البوت): نص من غير اي ايموجي."""
    return jk_no_emoji(random.choice(JK_NAME_REPLIES).replace("{الاسم}", jk_no_emoji(name)))

def jk_is_name_call (text ,cur_name ):
    t =(text or '').strip ().lower ()
    if not t :
        return False
    # لا تستخدم أسماء ثابتة مشتركة مثل «بوت/لوله/lola»؛ كل نسخة
    # تستجيب فقط للاسم الذي ضبطه صاحبها في إعدادات هذه النسخة.
    names =set()
    try :
        if cur_name :
            names .add (str (cur_name ).strip ().lower ())
    except Exception :
        pass
    return t in names

JK_QURAN_REPLIES = [
    "﴿ إِنَّ الَّذِينَ يَرْمُونَ الْمُحْصَنَاتِ الْغَافِلَاتِ الْمُؤْمِنَاتِ لُعِنُوا فِي الدُّنْيَا وَالْآخِرَةِ وَلَهُمْ عَذَابٌ عَظِيمٌ ﴾\n[النور : 23]",
    "﴿ وَالَّذِينَ يَرْمُونَ الْمُحْصَنَاتِ ثُمَّ لَمْ يَأْتُوا بِأَرْبَعَةِ شُهَدَاءَ فَاجْلِدُوهُمْ ثَمَانِينَ جَلْدَةً وَلَا تَقْبَلُوا لَهُمْ شَهَادَةً أَبَدًا وَأُولَٰئِكَ هُمُ الْفَاسِقُونَ ﴾\n[النور : 4]",
    "﴿ مَا يَلْفِظُ مِنْ قَوْلٍ إِلَّا لَدَيْهِ رَقِيبٌ عَتِيدٌ ﴾\n[ق : 18]",
    "﴿ قُلْ لِلْمُؤْمِنِينَ يَغُضُّوا مِنْ أَبْصَارِهِمْ وَيَحْفَظُوا فُرُوجَهُمْ ۚ ذَٰلِكَ أَزْكَىٰ لَهُمْ ۗ إِنَّ اللَّهَ خَبِيرٌ بِمَا يَصْنَعُونَ ﴾\n[النور : 30]",
    "﴿ وَلَا تَقْرَبُوا الزِّنَىٰ ۖ إِنَّهُ كَانَ فَاحِشَةً وَسَاءَ سَبِيلًا ﴾\n[الاسراء : 32]",
    "﴿ وَالَّذِينَ يُؤْذُونَ الْمُؤْمِنِينَ وَالْمُؤْمِنَاتِ بِغَيْرِ مَا اكْتَسَبُوا فَقَدِ احْتَمَلُوا بُهْتَانًا وَإِثْمًا مُبِينًا ﴾\n[الاحزاب : 58]",
]

JK_PROG_RESPECT = [
    "عيب كدا، احترم نفسك واتكلم عدل عن مطور السورس 🚫",
    "ملكش دعوة بالمطور يا باشا، اتأدب 🚫",
    "الكلام ده ميصحش، احترم نفسك واحترم الناس 🚫",
    "﴿ مَا يَلْفِظُ مِنْ قَوْلٍ إِلَّا لَدَيْهِ رَقِيبٌ عَتِيدٌ ﴾\n[ق : 18]",
]

_JK_SW_CACHE ={}

_JK_SW_AMBIG =("فرخ","فروخ","لبوه","العلق","العلوق","العلقه","لباوي","عير")

def _jk_sw_norm (x ):
    x =re .sub (r"[\u064B-\u0652\u0640\u061c\ufe0f\u200f\u200e]","",str (x or ""))
    for a ,b in (("أ","ا"),("إ","ا"),("آ","ا"),("ى","ي"),("ة","ه")):
        x =x .replace (a ,b )
    x =re .sub (r"(.)\1+",r"\1",x .lower ())            # كسسسمك -> كسمك
    return x

def _jk_sw_data ():
    """يبني مرة واحدة: كلمات السب (قصيرة/طويلة) + قايمة الكلمات الآمنة (اسماء الدول والعواصم وكلمات شائعة)"""
    d =_JK_SW_CACHE .get ("d")
    if d is not None :
        return d
    short ,long_ ,phrases =set (),set (),set ()
    ambig ={_jk_sw_norm (w )for w in _JK_SW_AMBIG }
    for w in list_UwU :
        n =_jk_sw_norm (w ).strip ()
        if not n :
            continue
        if ' 'in n :
            phrases .add (n )
        elif len (n )<=3 or n in ambig :
            short .add (n )
        else :
            long_ .add (n )
    safe =set ("""المكسيك مكسيك لوكسمبورغ لكسمبورغ كسر كسب كسوه كسول كسله دخول خروج مكس مكسات تكسي تكسير
    كسارة مكسرات كسره كسبان كسم الكسيكي المكسيكي مكسيكي جكس ماكس ماكسيكو ليكس اليكس اليكسا بوكس بوكسر
    ريكس فيكس كسوف كسوة""".split ())
    for lst_name in ("countries","countries_"):
        try :
            for x in globals ()[lst_name ]:
                for key in ("name","capital"):
                    v =x .get (key )
                    if v :
                        for tok in re .findall (r"[\w\u0600-\u06FF]+",str (v )):
                            safe .add (_jk_sw_norm (tok ))
        except Exception :
            pass
    try :
        for _f ,_n in JK_FLAGS :
            for tok in re .findall (r"[\w\u0600-\u06FF]+",_n ):
                safe .add (_jk_sw_norm (tok ))
    except Exception :
        pass
    # لو كلمة سب نفسها طلعت جوه اسم دولة نشيلها من الآمن (حماية من الغلط العكسي)
    safe -=short |long_
    d ={"short":short ,"long":long_ ,"phr":phrases ,"safe":safe }
    _JK_SW_CACHE ["d"]=d
    return d

def jk_swear_ok_words (cid ):
    try :
        return {_jk_sw_norm (x )for x in (r .smembers (f"{cid }:jkSwearOK:{hmshelp }")or [])}
    except Exception :
        return set ()

def jk_has_swear (txt ,cid =None ):
    """كشف السب بدون غلط:
    - الكلمة القصيرة (كس/خول/عرص...) لازم تتكتب لوحدها (او بعد يا) → المكسيك/دخول مش سب
    - الكلمة الطويلة المميزة (شرموط/كسمك...) جزئي
    - اسماء الدول والعواصم + كلمات المجموعة المسموحة (اوامر سماح) بتتجاهل دايما"""
    try :
        txt =txt or ''
        d =_jk_sw_data ()
        ok =d ["safe"]|(jk_swear_ok_words (cid )if cid is not None else set ())
        norm =_jk_sw_norm (txt )
        toks =re .findall (r"[\w\u0600-\u06FF]+",norm )
        toks =[t for t in toks if t not in ok ]
        clean =" ".join (toks )
        if not clean :
            return False
        for t in toks :
            if t in d ["short"]:
                return True
            if t .startswith ("يا")and t [2 :]in d ["short"]:
                return True
        padded =f" {clean } "
        for ph in d ["phr"]:
            if f" {ph } "in padded or ph in clean :
                return True
        for w in d ["long"]:
            if w in clean :
                return True
    except Exception :
        pass
    return False

@app .on_message (filters .text &filters .group ,group =-1653 )
def jk_words_guard (c ,m ):
    try :
        if not m .from_user or m .from_user .is_bot :
            return
        txt =m .text or ''
        if not jk_has_swear (txt ):
            return
        # 1) شتيمة تخص مبرمج السورس: رد محترم بدون ما البوت يشتم
        rt =m .reply_to_message
        to_prog =bool (rt and rt .from_user and rt .from_user .id ==JK_PROG_ID )
        if 'جوكر' in txt or to_prog :
            return m .reply (random .choice (JK_PROG_RESPECT ),quote =True )
        # 2) كلام اباحي/سب في الرد على البوت: آيات قرآنية
        if rt and rt .from_user and rt .from_user .id ==int (hmshelp ):
            return m .reply (random .choice (JK_QURAN_REPLIES ),quote =True )
    except Exception as e :
        print (f'[words_guard] {type (e ).__name__}: {e }')

@app .on_message (filters .text &filters .group ,group =-1654 )
def jk_swear_allow_cmds (c ,m ):
    """الادمن بيحدد بنفسه الكلمات اللي مش سب في مجموعته:
    اسمح بكلمة <كلمة> | الغاء سماح كلمة <كلمة> | الكلمات المسموحة"""
    try :
        if not m .from_user or m .from_user .is_bot :
            return
        t =(m .text or '').strip ()
        key =f"{m .chat .id }:jkSwearOK:{hmshelp }"
        is_list =t =="الكلمات المسموحة"
        add =t .startswith ("اسمح بكلمة ")
        rem =t .startswith ("الغاء سماح كلمة ")
        if not (is_list or add or rem ):
            return
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply ("الامر ده للادمنية بس",quote =True )
        if is_list :
            ws =sorted (r .smembers (key )or [])
            return m .reply ("الكلمات المسموحة في المجموعة:\n"+"\n".join (f"• {w }"for w in ws )if ws else "مفيش كلمات مسموحة مضافة",quote =True )
        word =t .split (None ,2 )[2 ].strip ()if add else t .split (None ,3 )[3 ].strip ()
        if not word or len (word )>25 or ' 'in word :
            return m .reply ("اكتب كلمة واحدة بس",quote =True )
        if add :
            r .sadd (key ,word )
            m .reply (f"تمام، كلمة ( {word } ) مش هتتحسب سب في المجموعة دي ✅",quote =True )
        else :
            r .srem (key ,word )
            m .reply (f"تم الغاء السماح بكلمة ( {word } )",quote =True )
        m .stop_propagation ()
    except Exception as e :
        if type (e ).__name__ =="StopPropagation":
            raise
        print (f"jk_swear_allow_cmds: {e }")

@app .on_message (filters .channel ,group =-1652 )
def jk_channel_seen (c ,m ):
    try :
        key =f'jk_channels:{hmshelp }'
        if not r .sismember (key ,m .chat .id ):
            r .sadd (key ,m .chat .id )
    except Exception :
        pass
