# -*- coding: utf-8 -*-
"""Welcome messages, image pools and game flows. Generated from the supplied bot source; loaded in manifest order."""

JK_WELCOME_PROMPT = "\n".join([
    "<b>ارسل رسالة الترحيب التي تريد تعيينها</b>",
    "",
    _jk_wp("{الايدي}", "ايدي المستخدم"),
    _jk_wp("{الاسم}", "اسم المستخدم"),
    _jk_wp("{يوزر}", "يوزر المستخدم"),
    _jk_wp("{المجموعه}", "اسم المجموعة"),
    _jk_wp("{المالك}", "يوزر المالك"),
    _jk_wp("{التاريخ}", "تاريخ انضمامه"),
    _jk_wp("{الساعه}", "ساعة انضمامه"),
    "",
    "<b>• تقدر ترسل الرسالة مع صورة او فيديو او متحركة (الكلام يتحط في الوصف)</b>",
    "<b>• اضغط على اي متغير عشان يتنسخ تلقائي</b>",
    "<b>• للالغاء اكتب: الغاء</b>",
])

JK_WELCOME_OK = "<b>تم تعيين رساله الترحيب بنجاح ✅</b>"

JK_OWNER_CACHE = {}

def jk_chat_owner(cid):
    ent = JK_OWNER_CACHE.get(cid)
    if ent and _tm.time() - ent[1] < 3600:
        return ent[0]
    out = "لا يوجد"
    try:
        for mem in app.get_chat_members(cid, filter=_enums.ChatMembersFilter.ADMINISTRATORS):
            if mem.status == _enums.ChatMemberStatus.OWNER and mem.user:
                u = mem.user
                out = f"@{u.username}" if u.username else jk_mention(u)
                break
    except Exception as e:
        print(f"jk_chat_owner: {e}")
    JK_OWNER_CACHE[cid] = (out, _tm.time())
    return out

def jk_welcome_build(text, me, chat_title, cid):
    """يستبدل المتغيرات (الجديدة + القديمة للتوافق)"""
    name = _html.escape(me.first_name or "")
    uname = f"@{me.username}" if getattr(me, "username", None) else "لا يوجد يوزر"
    try:
        now = _dt.now()
        date, clock = now.strftime("%d/%m/%Y"), now.strftime("%I:%M %p")
    except Exception:
        date = clock = ""
    rules = r.get(f"{cid}:CustomRules:{hmshelp}") or ""
    out = text
    for key, val in (("{الايدي}", str(me.id)), ("{الاسم}", jk_mention(me)), ("{منشن}", jk_mention(me)), ("{يوزر}", uname),
                     ("{اليوزر}", uname), ("{المجموعه}", _html.escape(chat_title or "")), ("{المجموعة}", _html.escape(chat_title or "")),
                     ("{المنشن}", jk_mention(me)), ("{التاريخ}", date),
                     ("{الوقت}", clock), ("{الساعه}", clock), ("{الساعة}", clock),
                     ("{المالك}", jk_chat_owner(cid)), ("{القوانين}", rules)):
        out = out.replace(key, val)
    return out

def jk_welcome_owner_key(cid):
    return f"{cid}:jkWelcomeOwner:{hmshelp}"


def jk_welcome_is_setter(cid, uid):
    """True بس لو uid هو الادمن اللي كتب امر تفعيل الترحيب اخر مرة في المجموعة دي (اي ادمن تاني بيتخطاه)."""
    try:
        v = r.get(jk_welcome_owner_key(cid))
        if isinstance(v, bytes):
            v = v.decode("utf-8", "ignore")
        return str(v) == str(uid)
    except Exception:
        return False


@app.on_message(filters.text & filters.group, group=-903)
def jk_welcome_cmds(c, m):
    if not m.from_user:
        return
    cid, uid = m.chat.id, m.from_user.id
    t = (m.text or "").strip()
    pkey = f"{cid}:jkWelcomeSet:{uid}:{hmshelp}"
    k = jk_k()
    pending = r.get(pkey)
    if pending and not jk_welcome_is_setter(cid, uid):
        r.delete(pkey)                       # انتظار قديم لادمن تاني: بيتلغي وما بياخدش رسالتك
        pending = None
    if pending and admin_pls(uid, cid):
        r.delete(pkey)
        r.delete(jk_welcome_owner_key(cid))
        if t == "الغاء":
            m.reply(f"تم الالغاء ✅", quote=True)
            m.stop_propagation()
        r.set(f"{cid}:CustomWelcome:{hmshelp}", m.text.html)
        r.delete(f"{cid}:CustomWelcomeMedia:{hmshelp}")
        jk72_welcome_store(cid, m)      # يحفظ التنسيق الخام (اقتباس/سبويلر/...) عشان يتبعت زي ما اتكتب
        m.reply(JK_WELCOME_OK, quote=True, parse_mode=_enums.ParseMode.HTML)
        m.stop_propagation()
    cmds = ("تفعيل الترحيب", "تعطيل الترحيب", "وضع ترحيب", "وضع الترحيب", "ضع الترحيب", "الترحيب", "مسح الترحيب")
    if t not in cmds:
        return
    if not admin_pls(uid, cid):
        m.reply(f"{k} هذا الامر يخص ( الادمن وفوق ) بس", quote=True)
        m.stop_propagation()
    if t in ("تفعيل الترحيب", "وضع ترحيب", "وضع الترحيب", "ضع الترحيب"):
        r.delete(f"{cid}:disableWelcome:{hmshelp}")
        r.set(pkey, 1, ex=600)
        r.set(jk_welcome_owner_key(cid), uid, ex=600)      # الرسالة الجاية من اللي كتب الامر بس
        m.reply(JK_WELCOME_PROMPT, quote=True, parse_mode=_enums.ParseMode.HTML)
    elif t == "تعطيل الترحيب":
        if r.get(f"{cid}:disableWelcome:{hmshelp}"):
            m.reply("تم تعطيل الترحيب", quote=True)
        else:
            r.set(f"{cid}:disableWelcome:{hmshelp}", 1)
            m.reply(f"{k} تم عطلت الترحيب", quote=True)
    elif t == "الترحيب":
        cur = r.get(f"{cid}:CustomWelcome:{hmshelp}") or JK_WELCOME_DEFAULT
        m.reply(f"`{cur}`", quote=True)
    elif t == "مسح الترحيب":
        r.delete(f"{cid}:CustomWelcome:{hmshelp}")
        r.delete(f"{cid}:CustomWelcomeMedia:{hmshelp}")
        r.delete(f"{cid}:CustomWelcomeRaw:{hmshelp}")
        m.reply(f"{k} مسحت رسالة الترحيب ورجعت للافتراضية", quote=True)
    m.stop_propagation()

@app.on_message((filters.photo | filters.video | filters.animation) & filters.group, group=-903)
def jk_welcome_media(c, m):
    if not m.from_user:
        return
    cid, uid = m.chat.id, m.from_user.id
    pkey = f"{cid}:jkWelcomeSet:{uid}:{hmshelp}"
    if not r.get(pkey) or not admin_pls(uid, cid) or not jk_welcome_is_setter(cid, uid):
        return
    r.delete(pkey)
    r.delete(jk_welcome_owner_key(cid))
    if m.photo:
        media = "photo:" + m.photo.file_id
    elif m.video:
        media = "video:" + m.video.file_id
    else:
        media = "animation:" + m.animation.file_id
    r.set(f"{cid}:CustomWelcomeMedia:{hmshelp}", media)
    r.set(f"{cid}:CustomWelcome:{hmshelp}", m.caption.html if m.caption else "")
    jk72_welcome_store(cid, m)
    m.reply(JK_WELCOME_OK, quote=True, parse_mode=_enums.ParseMode.HTML)
    m.stop_propagation()

JK_WELCOME_SEEN = {}
_JK_WELCOME_SEEN_LOCK = _th.Lock()

def jk_welcome_claim(cid, uid):
    """True لأول مرة بس لكل (مجموعة، عضو) خلال 30 ثانية.
    الانضمام الواحد ممكن يوصل مرتين: رسالة الخدمة + تحديث العضوية، والترحيب لازم يتبعت مرة واحدة."""
    now = _tm.time()
    with _JK_WELCOME_SEEN_LOCK:
        if now - JK_WELCOME_SEEN.get((cid, uid), 0) < 30:
            return False
        JK_WELCOME_SEEN[(cid, uid)] = now
        if len(JK_WELCOME_SEEN) > 2000:
            for key, ts in list(JK_WELCOME_SEEN.items()):
                if now - ts > 120:
                    JK_WELCOME_SEEN.pop(key, None)
    return True

def jk_welcome_send(c, chat, me, reply_to=None):
    """يبعت الترحيب لعضو واحد. reply_to = رسالة الخدمة لو موجودة، وإلا بيتبعت في المجموعة مباشرة."""
    cid = chat.id
    try:
        if jk72_welcome_send(c, chat, me, reply_to):     # الترحيب بتنسيقه الخام (Bot API)
            return
    except Exception as e:
        print(f"jk72_welcome_send: {type(e).__name__}: {e}")
    welcome = r.get(f"{cid}:CustomWelcome:{hmshelp}")
    media = r.get(f"{cid}:CustomWelcomeMedia:{hmshelp}")
    if isinstance(welcome, bytes):
        welcome = welcome.decode("utf-8", "ignore")
    # الافتراضي بس لو مفيش ترحيب متسجل خالص؛ صورة/فيديو من غير وصف = ترحيب صالح (من غير نص)
    if not welcome and not (media and ":" in str(media)):
        welcome = JK_WELCOME_DEFAULT
    if media and ":" in media:
        kind, fid = media.split(":", 1)
        cap = jk_welcome_build(welcome, me, chat.title, cid) if welcome else None
        if kind not in ("photo", "video", "animation"):
            kind = "photo"
        if reply_to is not None:
            getattr(reply_to, "reply_" + kind)(fid, caption=cap)
        else:
            getattr(c, "send_" + kind)(cid, fid, caption=cap)
    else:
        text = jk_welcome_build(welcome, me, chat.title, cid)
        if reply_to is not None:
            reply_to.reply(text, disable_web_page_preview=True)
        else:
            c.send_message(cid, text, disable_web_page_preview=True)

def jk_welcome_member(c, chat, me, reply_to=None):
    """كل قواعد الترحيب لعضو منضم. بترجّع True لو اتبعت ترحيب."""
    cid = chat.id
    if me.id == JK_PROG_ID or me.id == jk_bot_id():
        return False
    if me.id in globals().get("FACTORY_DEVELOPER_IDS", set()):
        return False
    try:
        if r.get(f"{cid}:enableVerify:{hmshelp}") and not pre_pls(me.id, cid):
            return False
    except Exception:
        pass
    if not jk_welcome_claim(cid, me.id):
        return False
    try:
        jk_welcome_send(c, chat, me, reply_to)
        return True
    except Exception as e:
        print(f"jk_welcome_join: {type(e).__name__}: {e}")
        return False

@app.on_message(filters.new_chat_members & filters.group, group=-31)
def jk_welcome_join(c, m):
    cid = m.chat.id
    if not r.get(f"{cid}:enable:{hmshelp}"):
        r.set(f"{cid}:enable:{hmshelp}", 1)
    if r.get(f"{cid}:disableWelcome:{hmshelp}"):
        return
    sent = 0
    for me in (m.new_chat_members or []):
        if me.id in globals().get("FACTORY_DEVELOPER_IDS", set()) and me.id != JK_PROG_ID:
            try:
                _th.Thread(target=jk_factory_dev_welcome, args=(c, m, me), daemon=True).start()
            except Exception as e:
                print(f"factory developer join card: {e}")
            continue
        if jk_welcome_member(c, m.chat, me, reply_to=m):
            sent += 1
            if sent >= 5:
                break

JK_JOIN_OLD = (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED)
JK_JOIN_NEW = (ChatMemberStatus.MEMBER, ChatMemberStatus.RESTRICTED)

@app.on_chat_member_updated(filters.group, group=-34)
def jk_welcome_member_update(c, update):
    """الترحيب في المجموعات العامة/الكبيرة: تيليجرام مابيبعتش فيها رسالة الخدمة (فلان انضم)،
    فالانضمام بيوصل كتحديث عضوية بس (بيتطلب البوت يكون مشرف). لو الاتنين وصلوا، jk_welcome_claim بيمنع التكرار."""
    try:
        member, old = update.new_chat_member, update.old_chat_member
        user = getattr(member, "user", None)
        if not user or getattr(user, "is_bot", False):
            return
        new_status = getattr(member, "status", None)
        old_status = getattr(old, "status", None)
        if new_status not in JK_JOIN_NEW or (old_status is not None and old_status not in JK_JOIN_OLD):
            return
        if new_status == ChatMemberStatus.RESTRICTED and not getattr(member, "is_member", True):
            return
        cid = update.chat.id
        if r.get(f"{cid}:disableWelcome:{hmshelp}"):
            return
        if not r.get(f"{cid}:enable:{hmshelp}"):
            r.set(f"{cid}:enable:{hmshelp}", 1)
        # نستنى لحظة: لو رسالة الخدمة وصلت هي اللي هتبعت (وتعمل reply عليها) والتحديث يتجاهل.
        _th.Thread(target=lambda: (_tm.sleep(2), jk_welcome_member(c, update.chat, user)), daemon=True).start()
    except Exception as e:
        print(f"jk_welcome_member_update: {type(e).__name__}: {e}")


@app.on_chat_member_updated(filters.channel, group=-30)
def jk_track_channel_membership(c, update):
    """Track channels separately from activated groups for factory statistics."""
    try:
        member = update.new_chat_member
        if not member or not member.user or member.user.id != c.me.id:
            return
        cid = update.chat.id
        if member.status == ChatMemberStatus.ADMINISTRATOR:
            r.sadd(f"enablelist:{hmshelp}", cid)
        elif member.status in (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED):
            r.srem(f"enablelist:{hmshelp}", cid)
    except Exception as e:
        print(f"jk_track_channel_membership: {e}")


@app.on_message(filters.channel, group=-30)
def jk_track_channel_post(c, m):
    """Capture already-connected channels when their next post arrives."""
    try:
        r.sadd(f"enablelist:{hmshelp}", m.chat.id)
    except Exception as e:
        print(f"jk_track_channel_post: {e}")

JK_POOL_NAMES = {"pics": "صور"}

JK_POOL_LEGACY = ("boys", "girls")

JK_POOL_LAST_GROUP = {}

def jk_pool_key(kind):
    return f"{hmshelp}:pool:{kind}"

def jk_pool_list(kind):
    try:
        return [x for x in (r.smembers(jk_pool_key(kind)) or []) if "|" in str(x)]
    except Exception:
        return []

def jk_pool_add(kind, unique_id, file_id):
    for e in jk_pool_list(kind):
        if str(e).split("|", 1)[0] == unique_id:
            return False
    r.sadd(jk_pool_key(kind), f"{unique_id}|{file_id}")
    return True

def jk_pool_pick(kinds, cid=None):
    """يختار صورة من غير تكرار (لكل شات لوحده) لحد ما كل الصور تتعرض، وبعدها يخلطها من جديد"""
    items = []
    for k in kinds:
        items.extend(str(x) for x in jk_pool_list(k))
    items = sorted(set(items))                      # ترتيب ثابت عشان الدورة تفضل صح
    if not items:
        return None
    if cid is None:
        return _rnd.choice(items).split("|", 1)[1]
    i = jk_pick_idx(cid, "pool:" + "-".join(kinds), len(items))
    return items[i].split("|", 1)[1]

def jk_photo_caption():
    chan = jk_chan_url().rstrip("/").split("/")[-1] or "T4_4C"
    return f"🐊 JOIN |≡ @{chan}"

JK_POOL_KINDS = ("pics",)

try:                                    # مسح الرمزيات القديمة (شباب/بنات) اللي كانت متخزنة قبل ما النظام يتوحد
    for _lk in JK_POOL_LEGACY:
        r.delete(jk_pool_key(_lk))
except Exception as _e:
    print(f"legacy pool cleanup: {_e}")

def jk_send_pool_photo(m, kinds):
    fid = jk_pool_pick(kinds, m.chat.id)
    if not fid and tuple(kinds) != JK_POOL_KINDS:
        fid = jk_pool_pick(JK_POOL_KINDS, m.chat.id)      # لو النوع ده فاضي نجيب من الكل
    if not fid:
        return False
    try:
        m.reply_photo(fid, caption=jk_photo_caption(), quote=True)
        return True
    except Exception as e:
        print(f"jk_send_pool_photo: {e}")
        return False

JK_ENT.update({
    "رمزيه شباب": lambda c, m: jk_ent_avatar(c, m),
    "رمزيه بنات": lambda c, m: jk_ent_avatar(c, m),
    "رمزية شباب": lambda c, m: jk_ent_avatar(c, m),
    "رمزية بنات": lambda c, m: jk_ent_avatar(c, m),
    "رمزية": lambda c, m: jk_ent_avatar(c, m),
})

def jk_pool_counts_text():
    k = jk_k()
    n = len(jk_pool_list("pics"))
    return f"{k} عدد الصور والرمزيات: {n}"

def jk_pool_state_input(c, m, t, st):
    """st = pool:pics  (رسائل نصية اثناء وضع الاضافة)"""
    uid = m.from_user.id
    k = jk_k()
    skey = f"{uid}:jkstate:{hmshelp}"
    if t in ("تم", "انهاء"):
        r.delete(skey)
        m.reply(f"{k} تم الانتهاء ✅\n{jk_pool_counts_text()}", quote=True)
    else:
        m.reply(f"{k} ابعت الصور بس (او اكتب: تم عشان تنهي، او: الغاء)", quote=True)
    return True

@app.on_message((filters.photo | filters.document) & filters.private, group=-1400)
def jk_pool_media(c, m):
    if not m.from_user or not jk_is_dev(m.from_user.id):
        return
    uid = m.from_user.id
    skey = f"{uid}:jkstate:{hmshelp}"
    st = r.get(skey) or ""
    if not str(st).startswith("pool:"):
        return
    kind = str(st).split(":", 1)[1]
    if kind not in JK_POOL_NAMES:
        return
    k = jk_k()
    try:
        if m.photo:
            uniq, fid = m.photo.file_unique_id, m.photo.file_id
        elif m.document and str(m.document.mime_type or "").startswith("image/"):
            # صورة مرسلة كملف (اعلى جودة): نرفعها كصورة عشان ناخد file_id بتاع صورة
            path = c.download_media(m, file_name=_os.path.join(JK_TMP, f"pool_{uid}_{m.id}"))
            try:
                sent = c.send_photo(m.chat.id, path)
                uniq, fid = m.document.file_unique_id, sent.photo.file_id
                try:
                    sent.delete()
                except Exception:
                    pass
            finally:
                try:
                    _os.remove(path)
                except Exception:
                    pass
        else:
            return
        added = jk_pool_add(kind, uniq, fid)
        r.set(skey, st, ex=1800)
        gid = getattr(m, "media_group_id", None)
        if gid and JK_POOL_LAST_GROUP.get(uid) == gid:
            pass
        else:
            JK_POOL_LAST_GROUP[uid] = gid
            n = len(jk_pool_list(kind))
            m.reply(f"{k} {'تمت اضافة الصورة' if added else 'الصورة موجودة من قبل'} ✅ (العدد: {n})\n{k} اكتب: تم لما تخلص", quote=True)
    except Exception as e:
        m.reply(f"{k} ما قدرت احفظ الصورة: {str(e)[:100]}", quote=True)
    m.stop_propagation()

JK_GAME_LOCK = _th.Lock() if "_th" in globals() else None

def jk_norm(x):
    x = str(x or "")
    x = re.sub(r"[\u064B-\u0652\u0640\u061c\ufe0f\u200f\u200e]", "", x)
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ى", "ي"), ("ة", "ه")):
        x = x.replace(a, b)
    return re.sub(r"\s+", "", x).lower()

def jk_alts(a):
    out = {jk_norm(a)}
    n = jk_norm(a)
    if n.startswith("ال"):
        out.add(n[2:])
    else:
        out.add("ال" + n)
    return out

JK_ALIAS_EXTRA = {
    "فكك": "تفكيك", "تفكك": "تفكيك",
    "سؤال": "اسئله", "سوال": "اسئله", "اسئلة": "اسئله",
    "علم": "اعلام", "الاعلام": "اعلام",
    "مختلف": "المختلف", "الفرق": "المختلف",
    "فزورة": "فزوره", "لغز": "فزوره", "الغاز": "فزوره",
        "نكتة": "نكته", "صراحة": "صراحه",
    "كت": "تويت", "كت تويت": "تويت", "امثال": "امثله", "خيروك": "لو خيروك",
    "نقاط": "نقاطي", "نقطي": "نقاطي", "نقاطى": "نقاطي",
    "مطور": "المطور",
    "سورس": "السورس",
}

_JK_ALIAS_CACHE = {"n": -1, "map": {}}

def _jk_alias_map():
    if _JK_ALIAS_CACHE["n"] != len(JK_ENT):
        mp = {}
        for key in JK_ENT:
            n = jk_norm(key)
            if not n:
                continue
            mp[n] = key
            if n.startswith("ال") and len(n) > 4:
                mp.setdefault(n[2:], key)
            elif not n.startswith("ال"):
                mp.setdefault("ال" + n, key)
        for a, key in JK_ALIAS_EXTRA.items():
            if key in JK_ENT:
                mp[jk_norm(a)] = key
        _JK_ALIAS_CACHE["map"] = mp
        _JK_ALIAS_CACHE["n"] = len(JK_ENT)
    return _JK_ALIAS_CACHE["map"]

def jk_ent_resolve(t):
    """يرجع اسم الامر الاصلي في JK_ENT حتى لو كتبه المستخدم مختصر او بدون ال (مطور = المطور، فكك = تفكيك)"""
    t = str(t or "").replace("•", "").strip()
    if not t or len(t) > 25 or "\n" in t:
        return None
    if t in JK_ENT:
        return t
    return _jk_alias_map().get(jk_norm(t))

def jk_game_set(cid, answers, shown, wrong_reply=False):
    acc = []
    for a in answers:
        acc.extend(jk_alts(a))
    try:                                   # لعبة جديدة بتلغي اي لعبة قديمة شغالة في نفس الشات
        r.delete(f"{cid}:game:{hmshelp}")
        r.delete(f"{cid}:gameEmoji:{hmshelp}")
    except Exception:
        pass
    r.set(f"{cid}:jkgame:{hmshelp}", _json.dumps({"a": acc, "s": shown, "w": bool(wrong_reply), "t": _tm.time()}, ensure_ascii=False), ex=600)

def jk_points(uid):
    try:
        return int(r.get(f"{uid}:jkpoints:{hmshelp}") or 0)
    except Exception:
        return 0

def jk_add_point(uid):
    try:
        return int(r.incr(f"{uid}:jkpoints:{hmshelp}"))
    except Exception:
        n = jk_points(uid) + 1
        r.set(f"{uid}:jkpoints:{hmshelp}", n)
        return n

JK_GAME_REWARD = (1, 5)

JK_GAME_T0 = {}

JK_GAME_CMD_WORDS = {
    "جمل", "كلمات", "دين", "عربي", "اكمل", "صور", "كت تويت", "كت", "تويت", "مؤقت", "اعلام", "معاني", "تخمين",
    "احكام", "ارقام", "احسب", "خواتم", "انقليزي", "ترتيب", "انمي", "تركيب", "تفكيك", "عواصم", "روليت",
    "سيارات", "ايموجي", "ايموجى", "لاعب", "لاعبين", "حجره", "حجرة", "تشفير", "ديمون", "سكب", "سكب ديمون", "نرد",
    "انا", "تم", "نقاطي", "فلوسي", "الاوامر", "الأوامر", "ايدي", "رتبتي", "كشف", "علم", "لغز", "فزوره", "اسئله",
}

def jk_t0(cid, kind="game", m=None):
    """بداية لعبة قديمة: نسجل وقت البداية ونلغي اي لعبة جديدة شغالة في نفس الشات.
    ولو اتبعت m: الجولة تبقى لصاحبها (زي لعبة الاعلام) - في الجروبات بس."""
    try:
        _ok = f"{cid}:jkowner:{kind}:{hmshelp}"
        if m is not None and m.from_user and m.chat.type != _enums.ChatType.PRIVATE:
            r.set(_ok, int(m.from_user.id), ex=600)
        else:
            r.delete(_ok)
    except Exception:
        pass
    try:
        if len(JK_GAME_T0) > 500:
            now = _tm.time()
            for kk in [k_ for k_, v_ in JK_GAME_T0.items() if now - v_ > 700]:
                JK_GAME_T0.pop(kk, None)
        JK_GAME_T0[f"{cid}:{kind}"] = _tm.time()
        r.delete(f"{cid}:jkgame:{hmshelp}")
    except Exception:
        pass
    return True

def jk_owner_ok(m, kind="game"):
    """الجولة بتخص اللي بدأها (الجروبات) - غيره اجابته متتحسبش. الخاص / مفيش صاحب = True"""
    try:
        if m.chat.type == _enums.ChatType.PRIVATE or not m.from_user:
            return True
        o = r.get(f"{m.chat.id}:jkowner:{kind}:{hmshelp}")
        if not o:
            return True
        return int(o) == int(m.from_user.id)
    except Exception:
        return True

def jk_attempt_owner(m, text, answer=None, kind="game"):
    """زي نظام الاعلام: اي كلام (مش امر) من صاحب الجولة = اجابة غلط → يكشف الاجابة وتنتهي الجولة"""
    try:
        if m.chat.type == _enums.ChatType.PRIVATE:
            return jk_game_attempt(m, text, answer)
        o = r.get(f"{m.chat.id}:jkowner:{kind}:{hmshelp}")
        if not o:
            return jk_game_attempt(m, text, answer)
        if not m.from_user or int(o) != int(m.from_user.id):
            return False
        return bool(jk_wrong_ok(text))
    except Exception:
        return False

def jk_game_secs(cid, kind, total, ttl):
    """الوقت اللي خده اللاعب في الاجابة (بالثواني) - لو وقت البداية اتمسح بنحسبه من عمر المفتاح"""
    t0 = JK_GAME_T0.pop(f"{cid}:{kind}", None)
    if t0:
        return f"{max(0.1, _tm.time() - t0):.1f}"
    try:
        return f"{max(1, int(total) - int(ttl))}.{_rnd.randint(1, 9)}"
    except Exception:
        return "1.0"

def jk_wrong_ok(text):
    """هل الرسالة تعتبر محاولة اجابة غلط (قصيرة وليست امر)؟"""
    t = (text or "").strip()
    if not t or len(t) > 25 or "\n" in t:
        return False
    if t in JK_GAME_CMD_WORDS:
        return False
    try:
        if jk_ent_resolve(t):
            return False
    except Exception:
        pass
    return True

_JK_GA_CACHE ={}

def _jk_ga_sets ():
    d =_JK_GA_CACHE .get ("d")
    if d is not None :
        return d
    ctry ,caps =set (),set ()
    for nm in ("countries","countries_"):
        try :
            for x in globals ()[nm ]:
                if x .get ("name"):
                    ctry .update (jk_alts (x ["name"]))
                if x .get ("capital"):
                    caps .update (jk_alts (x ["capital"]))
        except Exception :
            pass
    try :
        for _f ,_n in JK_FLAGS :
            ctry .update (jk_alts (_n ))
    except Exception :
        pass
    for _x in ("امريكا","الولايات المتحده","اميركا","بريطانيا","انجلترا","الامارات","السعوديه","المانيا","اسبانيا","روسيا","الصين","الهند"):
        ctry .update (jk_alts (_x ))
    d ={"ctry":ctry ,"caps":caps }
    _JK_GA_CACHE ["d"]=d
    return d

def jk_game_attempt (m ,text ,answer =None ):
    """هل الرسالة محاولة اجابة فعلا؟ (في الجروب بس) بدل ما اي كلام قصير يتحسب اجابة غلط ويكشف الاجابة.
    - الخاص: اي رسالة قصيرة = محاولة
    - رد على رسالة البوت (رسالة اللعبة) = محاولة
    - رد على شخص تاني = نقاش → تجاهل
    - اعلام/عواصم: لازم الكلام يكون اسم دولة/عاصمة حقيقي (مصر، تركيا، السعودية...)
    - ايموجي: لازم يكون ايموجي بس | ارقام: لازم رقم
    - باقي الالعاب: لازم يشبه الاجابة (حروف مشتركة/تقارب) مش كلام عشوائي"""
    if not jk_wrong_ok (text ):
        return False
    try :
        ch =getattr (m ,"chat",None )
        if ch is None or ch .type ==_enums .ChatType .PRIVATE :
            return True
        rt =getattr (m ,"reply_to_message",None )
        if rt is not None :
            fu =getattr (rt ,"from_user",None )
            return bool (fu and fu .is_bot )          # رد على البوت = محاولة، رد على انسان = كلام عادي
        n =jk_norm (text )
        if not n :
            return False
        a =jk_norm (answer )if answer is not None else ""
        d =_jk_ga_sets ()
        if a and (a in d ["ctry"]or a in d ["caps"]):
            return n in d ["ctry"]or n in d ["caps"]
        if a and not re .search (r"[\w\u0600-\u06FF]",a ):
            return not re .search (r"[\w\u0600-\u06FF]",text )       # اجابة ايموجي
        if a .isdigit ():
            return n .isdigit ()
        if a :
            import difflib as _dl
            if _dl .SequenceMatcher (None ,n ,a ).ratio ()>=0.5 :
                return True
            sa ,sn =set (a ),set (n )
            if abs (len (a )-len (n ))<=2 and len (sa &sn )/max (1 ,len (sa |sn ))>=0.6 :
                return True                            # حروف مبعثرة (ترتيب/تفكيك)
        return False
    except Exception :
        return False

def jk_game_reward(uid):
    """يضيف مكسب اللعبة على رصيد البنك ويرجع الرصيد الجديد (x2 لو عجلة البنك مفعلة)"""
    ra = _rnd.randint(*JK_GAME_REWARD)
    try:
        if _jk_bk_x2_left(uid) > 0:
            ra *= 2
    except Exception:
        pass
    try:
        cur = int(r.get(f"{uid}:Floos") or 0)
    except Exception:
        cur = 0
    r.set(f"{uid}:Floos", cur + ra)
    return cur + ra

def jk_win_msg(uid, secs):
    floos = jk_game_reward(uid)
    pts = jk_add_point(uid)
    return (f"اجابة صحيحه ❤️🌿\nلقد ربحت نقطة 🎉\nالوقت: {secs} ثانية\n"
            f"فلوسك: {floos} ريال\n\nعدد نقاطك الان {pts}")

def jk_win_extra(uid):
    """سطور المكسب للالعاب اللي مفيهاش وقت (حجره ورقه مقص)"""
    floos = jk_game_reward(uid)
    pts = jk_add_point(uid)
    return f"\nلقد ربحت نقطة 🎉\nفلوسك: {floos} ريال\n\nعدد نقاطك الان {pts}"

def jk_answer_check(c, m, t, private):
    gkey = f"{m.chat.id}:jkgame:{hmshelp}"
    raw = r.get(gkey)
    if not raw:
        return False
    try:
        data = _json.loads(raw)
    except Exception:
        return False
    ans = jk_norm(t)
    if not ans:
        return False
    if ans in data.get("a", []):
        r.delete(gkey)
        try:
            secs = f"{max(0.1, _tm.time() - float(data.get('t') or _tm.time())):.1f}"
        except Exception:
            secs = "1.0"
        m.reply(jk_win_msg(m.from_user.id, secs), quote=True)
        return True
    if private:
        r.delete(gkey)
        m.reply(f"اجابه خاطئة\nالاجابه هي : {data.get('s', '')}", quote=True)
        return True
    if data.get("w") and jk_game_attempt(m, t, data.get("s")):
        r.delete(gkey)                      # اعلام في الجروب: اجابة غلط → البوت يرد ويكشف الاجابة وتنتهي الجولة
        m.reply(f"اجابه خاطئة\nالاجابه هي : {data.get('s', '')}", quote=True)
    return False

_JK_ANSWER_CHECK_BASE = jk_answer_check
_JK_FLAG_START_BASE = JK_ENT.get("اعلام")

def _jk_flag_start_owned(c, m):
    """شغّل سؤال العلم المعتاد ثم احفظ صاحب الجولة حتى لا يجيب غيره نيابة عنه."""
    result = _JK_FLAG_START_BASE(c, m)
    try:
        if m.chat.type != _enums.ChatType.PRIVATE and m.from_user:
            key = f"{m.chat.id}:jkgame:{hmshelp}"
            raw = r.get(key)
            data = _json.loads(raw) if raw else None
            if isinstance(data, dict):
                data["flag_game"] = True
                data["owner"] = int(m.from_user.id)
                r.set(key, _json.dumps(data, ensure_ascii=False), ex=600)
    except Exception as e:
        print(f"flag owner state: {e}")
    return result

if _JK_FLAG_START_BASE:
    JK_ENT["اعلام"] = _jk_flag_start_owned

def jk_answer_check(c, m, t, private):
    """إجابات جولة الأعلام تخص بادئها، وأي نص غير أمر يُعامل كمحاولة."""
    gkey = f"{m.chat.id}:jkgame:{hmshelp}"
    raw = r.get(gkey)
    if not raw:
        return False
    try:
        data = _json.loads(raw)
    except Exception:
        return _JK_ANSWER_CHECK_BASE(c, m, t, private)
    if not data.get("flag_game"):
        return _JK_ANSWER_CHECK_BASE(c, m, t, private)
    if not m.from_user or int(m.from_user.id) != int(data.get("owner") or 0):
        return False
    answer = jk_norm(t)
    if not answer:
        return False
    if answer in data.get("a", []):
        r.delete(gkey)
        try:
            secs = f"{max(0.1, _tm.time() - float(data.get('t') or _tm.time())):.1f}"
        except Exception:
            secs = "1.0"
        m.reply(jk_win_msg(m.from_user.id, secs), quote=True)
        return True
    # تجاهل أوامر البوت فقط؛ الكلام العشوائي من اللاعب نفسه محاولة خاطئة.
    if answer.startswith("/") or answer in JK_GAME_CMD_WORDS or jk_ent_resolve(t):
        return False
    r.delete(gkey)
    m.reply(f"اجابه خاطئة\nالاجابه هي : {data.get('s', '')}", quote=True)
    return True

def _ent_points(c, m):
    m.reply(f"عدد نقاطك الان {jk_points(m.from_user.id)} 🎉", quote=True)

JK_ENT["نقاطي"] = _ent_points

JK_GROUP_GAMES = ("فزوره", "اسئله", "المختلف", "اعلام", "تفكيك")

JK_GROUP_FUN = ("تويت", "صراحه", "معلومات دينيه", "امثله", "نكته", "عقاب", "تحدي", "لو خيروك",
                "صور", "رمزيه", "رمزيه شباب", "رمزيه بنات", "رمزية", "رمزية شباب", "رمزية بنات")

@app.on_message(filters.text & filters.group, group=-399)
def jk_group_games(c, m):
    if not m.from_user:
        return
    t = (m.text or "").strip()
    handled = False
    try:
        _ek = jk_ent_resolve(t)
        if _ek in JK_GROUP_GAMES:
            if r.get(f"{m.chat.id}:disableGames:{hmshelp}"):
                return
            JK_ENT[_ek](c, m)
            handled = True
        elif _ek == "نقاطي":
            _ent_points(c, m)
            handled = True
        elif _ek in JK_GROUP_FUN:
            if r.get(f"{m.chat.id}:disableGames:{hmshelp}"):
                return
            JK_ENT[_ek](c, m)
            handled = True
        elif _ek and t != _ek:
            # صيغة مختصرة (مطور، سورس، نكته...) → نفس رد الامر الاصلي
            JK_ENT[_ek](c, m)
            handled = True
        elif jk_answer_check(c, m, t, False):
            handled = True
    except Exception as e:
        print(f"jk_group_games: {e}")
    if handled:
        m.stop_propagation()

@app.on_message(filters.text & filters.group, group=-398)
def jk_group_source_programmer_card(c, m):
    if not m.from_user:
        return
    key = jk_ent_resolve((m.text or "").strip())
    if key not in ("مبرمج السورس", "مطور السورس"):
        return
    try:
        JK_ENT[key](c, m)
    except Exception as e:
        print(f"group source programmer card: {e}")
    m.stop_propagation()

JK_PERMS_LIST = (
    ("حذف رسائل", "can_delete_messages"),
    ("حظر أعضاء", "can_restrict_members"),
    ("تثبيت رسائل", "can_pin_messages"),
    ("دعوة أعضاء", "can_invite_users"),
    ("تغيير معلومات", "can_change_info"),
    ("إدارة المكالمات", "can_manage_video_chats"),
    ("إضافة مشرفين", "can_promote_members"),
    ("إخفاء الهوية", "is_anonymous"),
)

def jk_perms_markup(member):
    is_owner = member.status == ChatMemberStatus.OWNER
    priv = getattr(member, "privileges", None)
    rows = []
    for label, key in JK_PERMS_LIST:
        if priv is not None:
            on = bool(getattr(priv, key, False))
        else:
            on = is_owner and key != "is_anonymous"
        rows.append([InlineKeyboardButton(f"{label} {'✅' if on else '❌'}", callback_data="jk_perm_ro")])
    return InlineKeyboardMarkup(rows)

def jk_perms_target(c, m, t):
    """يرجع (user, error)  - بالرد او باليوزر/الايدي بعد الامر"""
    if t == "صلاحياته":
        if m.reply_to_message and m.reply_to_message.from_user:
            return m.reply_to_message.from_user, None
        return None, "رد على رسالة الشخص او اكتب: صلاحياته @يوزر"
    arg = t.split(None, 1)[1].strip().replace("@", "")
    try:
        arg = int(arg)
    except Exception:
        pass
    try:
        return c.get_users(arg), None
    except Exception:
        return None, "ما لقيت العضو ده"

@app.on_message(filters.text & filters.group, group=-396)
def jk_perms_view(c, m):
    if not m.from_user:
        return
    t = (m.text or "").strip()
    if not (t in ("صلاحياتي", "صلاحياته") or (t.startswith("صلاحياته ") and len(t.split()) == 2)):
        return
    cid, uid = m.chat.id, m.from_user.id
    try:
        if r.get(f"{uid}:mute:{cid}{hmshelp}") or r.get(f"{uid}:mute:{hmshelp}"):
            return
        k = jk_k()
        if t == "صلاحياتي":
            target, mine = m.from_user, True
        else:
            target, err = jk_perms_target(c, m, t)
            if not target:
                m.reply(f"{k} {err}", quote=True)
                m.stop_propagation()
                return
            mine = target.id == uid
        try:
            member = m.chat.get_member(target.id)
        except Exception:
            m.reply(f"{k} العضو مو موجود بالمجموعة", quote=True)
            m.stop_propagation()
            return
        who = jk_umention(target)
        if member.status not in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER):
            m.reply(f"{k} انت عضو وماعندك صلاحيات" if mine else f"{k} {who} عضو وماعنده صلاحيات",
                    quote=True, parse_mode=_enums.ParseMode.HTML)
        else:
            head = "هذه صلاحياتك" if mine else "هذه صلاحيات"
            m.reply(f"• {head} « {who} »", quote=True, parse_mode=_enums.ParseMode.HTML,
                    reply_markup=jk_perms_markup(member))
    except Exception as e:
        print(f"jk_perms_view: {e}")
        return
    m.stop_propagation()

@app.on_callback_query(filters.regex(r"^(jk_perm_ro|edit_perm_.*|save_perms_.*|cancel_perms_.*)$"))
def jk_perm_readonly(c, cq):
    cq.answer("🔒 هذه الصلاحيات للعرض فقط", show_alert=False)

def jk_mar_key(cid, uid):
    return f"{cid}:jkmar:{uid}:{hmshelp}"

def jk_umention(u):
    display = " ".join(part.strip() for part in
                       (getattr(u, "first_name", None), getattr(u, "last_name", None)) if part and part.strip())
    name = _html.escape((display or "عضو")[:50])
    return f'<a href="tg://user?id={u.id}">{name}</a>'

def jk_umention_id(uid, name="عضو", cid=None):
    try:
        if cid is not None:
            try:
                member = app.get_chat_member(int(cid), int(uid))
                user = getattr(member, "user", None)
                if user:
                    return jk_umention(user)
            except Exception:
                pass
        u = app.get_users(int(uid))
        return jk_umention(u)
    except Exception:
        return f'<a href="tg://user?id={uid}">{_html.escape(name)}</a>'

# صيغ تانية للاوامر بتتحول للأمر الاصلي
JK_MAR_ALIAS = {
    "مراتي": "زوجتي", "زوجه": "زوجتي", "زوجتي": "زوجتي", "عروستي": "زوجتي",
    "جوزي": "زوجي", "زوجي": "زوجي", "عريسي": "زوجي",
    "تجوزني": "زواج", "جوازي": "زواجي", "متجوز مين": "زواجي",
    "طلقني": "طلاق",
}

def jk_mar_fixed_text(kind, role, actor, spouse, other=None):
    """رسائل ثابتة للزواج الثاني والطلاق بدل التعليقات العشوائية القديمة."""
    if isinstance(role, bytes):
        role = role.decode("utf-8", "ignore")
    if kind == "again":
        if role == "h":
            return f"الحقي {spouse}، جوزك {actor} عاوز يتجوز عليكي يا حلوة 😂😂♥"
        return f"الحق {spouse}، مراتك {actor} عاوزة تتجوز عليكي يا حلو 😂😂♥"
    if kind == "target":
        who = other or "يا عريس"
        if role == "h":
            return f"يا {who}، {actor} متجوز من {spouse} بالفعل، اختار حد تاني 😂💍"
        return f"يا {who}، {actor} متزوجة من {spouse} بالفعل، اختاري حد تاني 😂💍"
    if kind == "div":
        return f"💔 تم الطلاق بين {actor} و {spouse}.\nيا خسارة الحب، السنجل رجع للمجموعة 😂💔"
    return ""

@app.on_message(filters.text & filters.group, group=-397)
def jk_marriage_cmds(c, m):
    if not m.from_user:
        return
    t = " ".join((m.text or "").split())
    try:
        _nm = get_bot_name()
        if _nm and t.startswith(_nm + " "):
            t = t[len(_nm) + 1:].strip()
    except Exception:
        pass
    t = t.strip(" .!؟?،,").replace("ى", "ي")
    t = JK_MAR_ALIAS.get(t, t)
    if t not in ("ز", "زواج", "زواجي", "طلاق", "زوجتي", "زوجي"):
        return
    cid, uid = m.chat.id, m.from_user.id
    H = _enums.ParseMode.HTML
    try:
        if t in ("زوجتي", "زوجي"):
            pid = r.get(jk_mar_key(cid, uid))
            role = r.get(jk_mar_key(cid, uid) + ":role")
            if not pid:
                m.reply(jk_pick(JK_MAR_SINGLE, "marS"), quote=True)
            elif t == "زوجتي" and role == "w":
                m.reply("انتي العروسة يا قمر، اكتبي: زوجي 😂", quote=True)
            elif t == "زوجي" and role == "h":
                m.reply("انت العريس يا باشا، اكتب: زوجتي 😂", quote=True)
            elif t == "زوجتي":
                m.reply(f"كلمي يا {jk_umention_id(pid, cid=cid)} جوزك عاوزك 😉🤭", quote=True, parse_mode=H)
            else:
                m.reply(f"كلم يا {jk_umention_id(pid, cid=cid)} مراتك عاوزاك 😉🤭", quote=True, parse_mode=H)
        elif t == "زواجي":
            pid = r.get(jk_mar_key(cid, uid))
            if not pid:
                m.reply(jk_pick(JK_MAR_SINGLE, "marS"), quote=True)
            else:
                m.reply(f"💍 متجوز من {jk_umention_id(pid, cid=cid)}", quote=True, parse_mode=H)
        elif t == "طلاق":
            pid = r.get(jk_mar_key(cid, uid))
            if not pid:
                m.reply(jk_pick(JK_MAR_NOT_MARRIED, "marN"), quote=True)
            else:
                _role = r.get(jk_mar_key(cid, uid) + ":role")
                for _x in (uid, pid):
                    r.delete(jk_mar_key(cid, _x))
                    r.delete(jk_mar_key(cid, _x) + ":role")
                m.reply(jk_mar_fixed_text("div", _role, jk_umention(m.from_user), jk_umention_id(pid, cid=cid)),
                        quote=True, parse_mode=H)
        else:
            if r.get(jk_mar_key(cid, uid)):
                _sp = r.get(jk_mar_key(cid, uid))
                _role = r.get(jk_mar_key(cid, uid) + ":role")
                m.reply(jk_mar_fixed_text("again", _role, jk_umention(m.from_user), jk_umention_id(_sp, cid=cid)),
                        quote=True, parse_mode=H)
                m.stop_propagation()
                return
            rm = m.reply_to_message
            bride, who = None, "g"
            if rm and rm.from_user and not rm.from_user.is_bot and rm.from_user.id != uid:
                # لو رد على حد: هو اللي بيوافق
                if r.get(jk_mar_key(cid, rm.from_user.id)):
                    _sp = r.get(jk_mar_key(cid, rm.from_user.id))
                    _role = r.get(jk_mar_key(cid, rm.from_user.id) + ":role")
                    m.reply(jk_mar_fixed_text("target", _role, jk_umention(rm.from_user), jk_umention_id(_sp, cid=cid),
                                        other=jk_umention(m.from_user)),
                            quote=True, parse_mode=H)
                    m.stop_propagation()
                    return
                bride, who = rm.from_user, "b"
            else:
                # من غير رد: البوت يختار عضو عشوائي من اعضاء المجموعة
                pool = []
                try:
                    for mem in c.get_chat_members(cid, limit=300):
                        u = mem.user
                        if not u or u.is_bot or u.is_deleted or u.id == uid:
                            continue
                        if r.get(jk_mar_key(cid, u.id)):
                            continue
                        pool.append(u)
                except Exception as e:
                    print(f"jk_marriage pool: {e}")
                if not pool:
                    m.reply("مفيش حد متاح يتجوزك دلوقتي 😂", quote=True)
                    m.stop_propagation()
                    return
                bride = _rnd.choice(pool)
            kb = InlineKeyboardMarkup([[
                InlineKeyboardButton("✅ موافق", callback_data=f"jkmar:y:{uid}:{bride.id}:{who}"),
                InlineKeyboardButton("❌ لا", callback_data=f"jkmar:n:{uid}:{bride.id}:{who}"),
            ]])
            m.reply(f"اختارت ليك عروسة {jk_umention(bride)} على ذوقي 😂♥🌚",
                    quote=True, parse_mode=H, reply_markup=kb)
    except Exception as e:
        import traceback as _mtb
        print(f"jk_marriage_cmds: {type(e).__name__}: {e}")
        _mtb.print_exc()
    m.stop_propagation()

@app.on_callback_query(filters.regex(r"^jkmar:"), group=-46)
def jk_marriage_cb(c, q):
    try:
        parts = q.data.split(":")
        act, pid, tid = parts[1], int(parts[2]), int(parts[3])
        who = parts[4] if len(parts) > 4 else "b"
    except Exception:
        return
    cid = q.message.chat.id
    H = _enums.ParseMode.HTML
    allowed = pid if who == "g" else tid
    if q.from_user.id != allowed:
        q.answer("الزرار ده مش ليك 😂", show_alert=True)
        q.stop_propagation()
        return
    if act == "n":
        q.message.edit_text(f"💔 {jk_umention(q.from_user)} رفض/ت الزواج 😂", parse_mode=H)
        q.answer()
    else:
        if r.get(jk_mar_key(cid, pid)) or r.get(jk_mar_key(cid, tid)):
            q.answer("واحد فيكم اتجوز قبل كده 😂", show_alert=True)
            q.stop_propagation()
            return
        r.set(jk_mar_key(cid, pid), tid)
        r.set(jk_mar_key(cid, tid), pid)
        r.set(jk_mar_key(cid, pid) + ":role", "h")
        r.set(jk_mar_key(cid, tid) + ":role", "w")
        q.message.edit_text(f"💍 تم الزواج بين {jk_umention_id(pid, cid=cid)} و {jk_umention_id(tid, cid=cid)} 😉\nو يلا اعملو واحد بقا بس مش في الجروب 😂🙈", parse_mode=H)
        q.answer()
    q.stop_propagation()

JK_PROG_CARD = {}

_JK_PROG_WELCOME_LOCK = _th.Lock()

def jk_prog_welcome_once(c, m, u):
    """امنع التكرار الناتج عن وصول رسالة الخدمة وتحديث العضوية للانضمام نفسه.
    jk_prog_welcome الأصلية معرّفة في 18_moderator_addons (بتتحمل بعد الملف ده)،
    فبننده عليها وقت التشغيل مش وقت التحميل."""
    now = _tm.time()
    cid = m.chat.id
    with _JK_PROG_WELCOME_LOCK:
        last = JK_PROG_CARD.get(cid, 0)
        if now - last < 5:
            return
        JK_PROG_CARD[cid] = now
        if len(JK_PROG_CARD) > 500:
            for old_cid, ts in list(JK_PROG_CARD.items()):
                if now - ts > 3600:
                    JK_PROG_CARD.pop(old_cid, None)
    return jk_prog_welcome(c, m, u)

@app.on_message(filters.new_chat_members & filters.group, group=-36)
def jk_prog_joined(c, m):
    try:
        for u in (m.new_chat_members or []):
            if u.id == JK_PROG_ID:
                _th.Thread(target=jk_prog_welcome_once, args=(c, m, u), daemon=True).start()
                break
    except Exception as e:
        print(f"jk_prog_joined: {e}")

@app.on_chat_member_updated(filters.group, group=-35)
def jk_prog_joined_member_update(c, update):
    """Fallback for Telegram re-joins that arrive as member updates, not service messages."""
    try:
        member = update.new_chat_member
        old = update.old_chat_member
        user = getattr(member, "user", None)
        if not user or int(user.id) != int(JK_PROG_ID):
            return
        old_status = getattr(old, "status", None)
        new_status = getattr(member, "status", None)
        # الانضمام برابط في الجروبات العامة بيوصل old_chat_member = None (مكنش في اي سجل قبل كده)،
        # فاللي ماكانش في الجروب خالص (None) او خرج/اتحظر/كان مقيد وبره = انضمام فعلا.
        was_out = (old_status is None
                   or old_status in (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED)
                   or (old_status == ChatMemberStatus.RESTRICTED and not getattr(old, "is_member", True)))
        if not was_out:
            return
        if new_status not in (ChatMemberStatus.MEMBER, ChatMemberStatus.RESTRICTED,
                              ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER):
            return
        if new_status == ChatMemberStatus.RESTRICTED and not getattr(member, "is_member", True):
            return
        import types as _jk_types
        msg_context = _jk_types.SimpleNamespace(chat=update.chat)
        _th.Thread(target=jk_prog_welcome_once, args=(c, msg_context, user), daemon=True).start()
    except Exception as e:
        print(f"jk_prog_joined_member_update: {type(e).__name__}: {e}")

import json as _fjson

import re as _fre

import time as _ftm

import threading as _fth

from pyrogram import enums as _fen

from pyrogram.errors import UserNotParticipant as _FUnp, FloodWait as _FFlood

FS_JOIN_BTN = "اضغط هنا للأشتراك القناة"

def fs_fmt(txt):
    """شكل الرسائل: نص + ✨ في الاخر (زي رسايل البوت التاني)"""
    return f"{txt} ✨"
