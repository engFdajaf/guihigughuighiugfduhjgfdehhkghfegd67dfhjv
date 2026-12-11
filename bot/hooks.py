# -*- coding: utf-8 -*-
"""Factory-wide policy hooks applied after the legacy bot modules are loaded."""
import json
import os
import random
import time


FACTORY_SOURCE_CONTROL_TEXTS = {
    "مسح قناة السورس", "مسح جروب السورس",
    "تعيين قناة البوت", "وضع قناة البوت", "مسح قناة البوت",
    "وضع فيديو السورس", "مسح فيديو السورس", "اضافة صور", "مسح صور", "عدد الرمزيات",
}
BOT_OPERATION_LINK_TEXTS = {
    "تعيين قناة السورس", "وضع قناة السورس", "تغيير قناة السورس",
    "تعيين جروب السورس", "وضع جروب السورس", "تغيير جروب السورس",
}
PAID_SUB_TEXTS = {
    "تفعيل الاشتراك", "تعطيل الاشتراك", "تفعيل الاشتراك الإجباري",
    "تعطيل الاشتراك الإجباري", "تفعيل الاشتراك الاجباري", "تعطيل الاشتراك الاجباري",
    "اضافة قناة اشتراك", "حذف قناة اشتراك", "قنوات الاشتراك",
}


def _clean(text):
    return " ".join(str(text or "").replace("ـ", "").split()).strip()



def _factory_promo_text(ns, kind, bot, owner_id):
    """Include the actual factory-bot developer ID; the sender adds a username when available."""
    owner_label = f"ID: {int(owner_id)}"
    tail = (f'معرف البوت [ @{bot} ] 🎸\n\n'
            f'➤ Bot to play songs in voice chats ♩🎸\n\n'
            f'-BOT » [ @{bot} ]\n'
            f'-DEV » [ {owner_label} ]')
    if kind == "music":
        intro = ('افضل بوت ميوزك قنوات و جروبات سرعه وجوده وبدون تقطيع .❤️⚡\n\n'
                 'ضيف البوت في جروبك او قناتك واستمتع بمميزات البوت ❤️⚡\n\n')
    elif kind == "prot":
        intro = ('- البوت ده من افضل بوتات التليجرام الموجوده\n\n'
                 'البوت دا يقدر يحمي مجموعتك او قناتك من كل انواع الازعاج\n\n'
                 'تقدر من خلال اوامر البوت تمنع الحاجات دي\n\n'
                 '- الروابط - الاباحي - التوجيه - الاسائه - الميديا\n\n'
                 '- منع التوجيه تحذف الاستوري أيضاً\n\n'
                 '- بالاضافه الي منع التصفيه مفعله تلقائياً\n\n'
                 'تكتب الامر وتختار العقوبه المناسبه وتحدد بعد كدا العقوبه هتكون لمين\n\n')
    else:
        intro = ('- بوت حمايه وميوزك في بوت واحد ❤️⚡\n\n'
                 'يحمي جروبك او قناتك من الروابط والاباحي والتوجيه والاسائه والميديا\n'
                 'وكمان يشغل الاغاني في المكالمات بسرعه وجوده وبدون تقطيع\n\n'
                 '- منع التوجيه تحذف الاستوري أيضاً\n'
                 '- منع التصفيه مفعله تلقائياً\n\n'
                 'ضيف البوت في جروبك او قناتك واستمتع بالحمايه والميوزك مع بعض ❤️⚡\n\n')
    return intro + tail

def install(ns):
    cfg = ns["RUNTIME_CONFIG"]
    programmer_id = ns["PROGRAMMER_ID"]
    paid = str(cfg.get("plan") or "").lower() == "paid"
    try:
        factory_devs = {int(uid) for uid in (cfg.get("factory_developer_ids") or [])}
    except Exception:
        factory_devs = set()
    ns["FACTORY_DEVELOPER_IDS"] = factory_devs

    def is_factory_dev(uid):
        try:
            return int(uid) in factory_devs
        except Exception:
            return False

    # Factory developers receive the same group-control permission level as
    # the source programmer, without granting source-programmer-only controls.
    for perm_name in ("admin_pls", "mod_pls", "owner_pls", "gowner_pls",
                      "dev_pls", "dev2_pls", "pre_pls"):
        old_perm = ns.get(perm_name)
        if callable(old_perm):
            def factory_perm(uid, cid, _old=old_perm):
                return is_factory_dev(uid) or bool(_old(uid, cid))
            ns[perm_name] = factory_perm

    def factory_dev_ensure(client, chat_id, uid):
        """لا يرفع المطور تلقائيا؛ الرفع يتم فقط بأمره الصريح."""
        return False
        # Kept below for compatibility with older callers; intentionally unreachable.
        try:
            member = client.get_chat_member(chat_id, uid)
            status = getattr(member, "status", None)
            statuses = ns.get("ChatMemberStatus")
            if statuses and status in (statuses.OWNER, statuses.ADMINISTRATOR):
                return
            bot_privs_fn = ns.get("jk_p_bot_privs")
            apply_fn = ns.get("jk_p_apply")
            order = ns.get("JK_P_ORDER") or []
            bot_privs = bot_privs_fn(client, chat_id) if bot_privs_fn else None
            if bot_privs and bot_privs.get("can_promote_members") and apply_fn and order:
                apply_fn(client, chat_id, uid, {flag: True for flag in order}, bot_privs)
                try:
                    client.set_administrator_title(chat_id, uid, "مطور المصنع")
                except Exception:
                    pass
        except Exception as exc:
            print(f"factory developer promotion: {type(exc).__name__}: {exc}", flush=True)

    def factory_dev_welcome(client, message, user):
        """Post a personal welcome card for a factory developer joining a group."""
        uid, chat_id = int(user.id), message.chat.id
        if not is_factory_dev(uid):
            return
        try:
            ns["r"].set(f"{chat_id}:enable:{ns['hmshelp']}", 1)
            ns["r"].set(f"{chat_id}:rankOWNER:{uid}{ns['hmshelp']}", 1)
        except Exception:
            pass
        # دخول المطور لا يرفع رتبته تلقائيا؛ يكتب «رفع ادمن» بنفسه إذا أراد.

        name = " ".join(x for x in (getattr(user, "first_name", None),
                                     getattr(user, "last_name", None)) if x).strip() or str(uid)
        caption = f"- انضم مطور المصنع {name} إلى المجموعة\n\nيرجى من الأعضاء احترام وجوده ❤️⚡"
        username = getattr(user, "username", None)
        profile_url = f"https://t.me/{username}" if username else f"tg://user?id={uid}"
        try:
            from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
            markup = InlineKeyboardMarkup([[InlineKeyboardButton(name[:40], url=profile_url)]])
        except Exception:
            markup = None

        photo = None
        try:
            photo_fn = ns.get("jk_user_photo")
            photo = photo_fn(client, uid) if photo_fn else None
        except Exception:
            photo = None
        try:
            if photo:
                client.send_photo(chat_id, photo, caption=caption, reply_markup=markup)
            else:
                client.send_message(chat_id, caption, reply_markup=markup)
        except Exception as exc:
            print(f"factory developer welcome: {type(exc).__name__}: {exc}", flush=True)

    ns["jk_factory_dev_ensure"] = factory_dev_ensure
    ns["jk_factory_dev_welcome"] = factory_dev_welcome

    # In factory-created bots, promotion ads must point to that bot's creator,
    # not the source programmer baked into the original template.
    try:
        owner_id = int(cfg.get("owner_id") or ns["owner_id"])
        ns["owner_id"] = owner_id
        ns["JK_DEV_ID"] = owner_id
        ns["jk_promo_build_text"] = lambda kind, bot: _factory_promo_text(ns, kind, bot, owner_id)
    except Exception:
        pass

    # Factory-managed source channel, group, media and avatars are global to all child bots.
    channel = cfg.get("source_channel_url", ns["SOURCE_RIGHTS"].SOURCE_CHANNEL_URL)
    group = cfg.get("source_group_url", ns["SOURCE_RIGHTS"].SOURCE_GROUP_URL)
    ns["SOURCE_CHANNEL_URL"] = str(channel or "")
    ns["SOURCE_GROUP_URL"] = str(group or "")
    ns["SOURCE_VIDEO"] = str(cfg.get("source_video_path") or "")
    ns["jk_chan_url"] = lambda: ns["SOURCE_CHANNEL_URL"]
    ns["jk_group_url"] = lambda: ns["SOURCE_GROUP_URL"] or ns["jk_chan_url"]()

    # صورة البوت (بدون أي اختيار عشوائي). الترتيب:
    #   1) الصورة اللي المطور حطها بزر ( اضف صورة البوت )
    #   2) صورة بروفايل البوت نفسه في تليجرام
    #   3) صورة حساب المطور الاساسي (من الايدي)
    #   4) صورة مبرمج السورس (اخر حاجة) (من الايدي، أو من نسخة المصنع المحفوظة لو البوت ما يقدرش يوصله)
    old_user_photo = ns.get("jk_user_photo")
    old_bot_photo = ns.get("jk_bot_photo")
    programmer_photo_file = str(cfg.get("programmer_photo_path") or "")

    def person_photo(client, uid):
        if not uid or not old_user_photo:
            return None
        try:
            return old_user_photo(client, uid) or None
        except Exception:
            return None

    def own_profile_photo(client):
        """صورة بروفايل البوت نفسه في تليجرام (get_chat ثم Bot API لو فشل)."""
        try:
            me_id = client.me.id
        except Exception:
            me_id = None
        photo = person_photo(client, me_id)
        if photo:
            return photo
        api_photo = ns.get("jk55_api_self_photo")
        if callable(api_photo):
            try:
                return api_photo(client) or None
            except Exception:
                return None
        return None

    def fallback_photo(client):
        photo = own_profile_photo(client)          # 2) صورة بروفايل البوت نفسه
        if photo:
            return photo
        photo = person_photo(client, ns.get("owner_id"))   # 3) صورة صاحب البوت
        if photo:
            return photo
        photo = person_photo(client, programmer_id)
        if photo:
            return photo
        if programmer_photo_file and os.path.isfile(programmer_photo_file):
            return programmer_photo_file
        return None

    def factory_bot_photo(client):
        try:
            fid = ns["r"].get(f"{ns['hmshelp']}:BotPhoto")
            if isinstance(fid, bytes):
                fid = fid.decode()
            if fid:
                return fid
        except Exception:
            pass
        return fallback_photo(client)

    if old_user_photo:
        def factory_user_photo(client, uid):
            photo = person_photo(client, uid)
            if photo:
                return photo
            if uid == programmer_id and programmer_photo_file and os.path.isfile(programmer_photo_file):
                return programmer_photo_file
            return None
        ns["jk_user_photo"] = factory_user_photo

    if old_bot_photo:
        ns["jk_bot_photo"] = factory_bot_photo

        def factory_bot_photo_path(client):
            """نفس الصورة كملف محلي (لكارت التشغيل)"""
            fid = factory_bot_photo(client)
            try:
                if fid and not os.path.exists(str(fid)):
                    cache = ns.setdefault("JK_BOTPIC_PATH", {})
                    path = cache.get(fid)
                    if not (path and os.path.exists(path)):
                        path = client.download_media(fid, file_name=f"jk_botpic_{abs(hash(fid))}.jpg")
                        cache[fid] = path
                    return path
            except Exception as e:
                print(f"bot photo path: {e}")
                return fallback_photo(client)
            return fid
        ns["jk_bot_photo_path"] = factory_bot_photo_path

    # Remove source-media controls from child-bot developer keyboards.
    def keep_non_source(rows):
        kept = []
        source_labels = FACTORY_SOURCE_CONTROL_TEXTS
        for row in rows or []:
            clean_row = [label for label in row if _clean(label) not in source_labels]
            # أزرار الاشتراك الإجباري بتظهر في المجاني كمان (والرد عليها برسالة التفعيل)
            if clean_row:
                kept.append(clean_row)
        return kept

    if "FP_OWNER_ROWS" in ns:
        ns["FP_OWNER_ROWS"] = keep_non_source(ns["FP_OWNER_ROWS"])
    if "FP_FACTORY_ROWS" in ns:
        ns["FP_FACTORY_ROWS"] = []
    if "FP_LABELS" in ns:
        ns["FP_LABELS"] = set(label for row in (
            ns.get("FP_OWNER_ROWS", []) + ns.get("FP_PROG_ROWS", []) + ns.get("FP_DEV2_ROWS", [])
        ) for label in row)
    if "FP_ALIAS" in ns:
        ns["FP_ALIAS"] = {
            key: val for key, val in ns["FP_ALIAS"].items()
            if _clean(val) not in FACTORY_SOURCE_CONTROL_TEXTS
        }
    if "_DV_CMDS" in ns:
        ns["_DV_CMDS"] = {
            key: val for key, val in ns["_DV_CMDS"].items()
            if val not in {"setchan", "setgrp"}
        }
    # Bot picture is set by each child-bot developer via the "اضف صورة البوت" button.

    old_fs_load = ns.get("fs_load")
    if old_fs_load:
        def fs_load_with_factory_channel():
            channels = list(old_fs_load())
            force = cfg.get("force_sub") or {}
            channel = str(force.get("channel") or "").strip()
            if force.get("enabled") and channel:
                ref = channel
                if ref.startswith("https://t.me/"):
                    ref = ref.rsplit("/", 1)[-1]
                if ref and not any(str(item.get("id")) == ref or str(item.get("username", "")).lstrip("@") == ref.lstrip("@") for item in channels):
                    link = channel if channel.startswith("http") else f"https://t.me/{channel.lstrip('@')}"
                    channels.append({"id": ref if ref.startswith("@") else "@" + ref, "title": ref, "username": ref.lstrip("@"), "link": link, "factory": True})
            return channels
        ns["fs_load"] = fs_load_with_factory_channel

    old_fs_enabled = ns.get("fs_enabled")
    if old_fs_enabled:
        def fs_enabled_with_factory_rule():
            force = cfg.get("force_sub") or {}
            return bool(force.get("enabled") and force.get("channel")) or bool(old_fs_enabled())
        ns["fs_enabled"] = fs_enabled_with_factory_rule

    old_panel_flow = ns.get("fs_panel_flow")
    if old_panel_flow:
        def gated_panel_flow(client, message, uid, text):
            label = _clean(text)
            if label in BOT_OPERATION_LINK_TEXTS and not paid:
                message.reply(ns.get("FP_PAID_MSG", "هذا الامر في وضع المدفوع"), quote=True)
                return True
            if label in FACTORY_SOURCE_CONTROL_TEXTS:
                message.reply("إعدادات السورس والصور والفيديو تُدار من لوحة الصانع فقط.", quote=True)
                return True
            if label in PAID_SUB_TEXTS and not paid:
                message.reply(ns.get("FP_PAID_MSG", "هذا الامر في وضع المدفوع"), quote=True)
                return True
            return old_panel_flow(client, message, uid, text)
        ns["fs_panel_flow"] = gated_panel_flow

    old_fp_state_step = ns.get("_fp_state_step")
    if old_fp_state_step:
        def gated_fp_state_step(client, message, uid, state):
            if state in {"src_chan", "src_grp"} and not paid:
                try:
                    ns["r"].delete(ns["_fp_skey"](uid))
                except Exception:
                    pass
                return message.reply(ns.get("FP_PAID_MSG", "هذا الامر في وضع المدفوع"), quote=True)
            return old_fp_state_step(client, message, uid, state)
        ns["_fp_state_step"] = gated_fp_state_step

    old_sudos = ns.get("SudosCommandsFunc")
    if old_sudos:
        def guarded_sudos(client, message, key, db, channel):
            text = _clean(getattr(message, "text", ""))
            bot_name = ns.get("get_bot_name", lambda: "")()
            if bot_name and text.startswith(bot_name + " "):
                text = text[len(bot_name) + 1:].strip()
            if text in BOT_OPERATION_LINK_TEXTS and not paid:
                try:
                    message.reply(ns.get("FP_PAID_MSG", "هذا الامر في وضع المدفوع"), quote=True)
                    message.stop_propagation()
                except Exception:
                    pass
                return
            if text in FACTORY_SOURCE_CONTROL_TEXTS:
                try:
                    message.reply("إعدادات السورس تُدار من لوحة الصانع فقط.", quote=True)
                    message.stop_propagation()
                except Exception:
                    pass
                return
            if text in PAID_SUB_TEXTS and not paid:
                try:
                    message.reply(ns.get("FP_PAID_MSG", "هذا الامر في وضع المدفوع"), quote=True)
                    message.stop_propagation()
                except Exception:
                    pass
                return
            if text == "قناة السورس":
                value = ns.get("SOURCE_CHANNEL_URL", "")
                message.reply(value or "قناة السورس غير معيّنة من لوحة الصانع.", quote=True)
                message.stop_propagation()
                return
            uid = getattr(getattr(message, "from_user", None), "id", None)
            chat_id = getattr(getattr(message, "chat", None), "id", None)
            if uid is not None and chat_id is not None:
                legacy_pending = (
                    f"{chat_id}:setBotChannel:{uid}{ns['hmshelp']}",
                    f"{chat_id}:setSourceVideo:{uid}{ns['hmshelp']}",
                )
                if any(ns["r"].get(k) for k in legacy_pending):
                    for k in legacy_pending:
                        ns["r"].delete(k)
                    message.reply("إعدادات السورس والصور والفيديو تُدار من لوحة الصانع فقط.", quote=True)
                    message.stop_propagation()
                    return
            return old_sudos(client, message, key, db, channel)
        ns["SudosCommandsFunc"] = guarded_sudos

    # The old source video fallback belongs to each bot's database; never use it over
    # the factory-managed value. Empty factory media means no video is configured.
    # (The legacy handler is gone from the generated source modules.)
    # Private/preview purge flow disabled: purge is direct-command only (fs_fast_purge_control).
    _install_dev_reply_guard(ns, programmer_id, factory_devs)


def _install_purge_controls(ns):
    """Source-programmer-only member cleanup, with a preview and explicit confirmation."""
    app = ns["app"]
    filters = ns["filters"]
    from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
    from pyrogram.enums import ChatType, ChatMemberStatus
    from pyrogram.errors import FloodWait
    from pyrogram import filters as pg_filters
    import threading
    import uuid

    programmer_id = ns["PROGRAMMER_ID"]
    waiting = {}
    pending = {}
    lifetime = 300
    scan_limit = 300
    commands = {}
    for label, kind in (
        ("بوت صفي القناة", "channel"), ("بوت صفي القناه", "channel"),
        ("بوتي صفي القناة", "channel"), ("بوتي صفي القناه", "channel"),
        ("بوت صفي الجروب", "group"), ("بوت صفي المجموعة", "group"),
        ("بوت صفي المجموعه", "group"), ("بوتي صفي الجروب", "group"),
        ("بوتي صفي المجموعة", "group"), ("بوتي صفي المجموعه", "group"),
        ("بوت صفي الأعضاء", "current"), ("بوت صفي الاعضاء", "current"),
        ("بوتي صفي الأعضاء", "current"), ("بوتي صفي الاعضاء", "current"),
    ):
        commands[_clean(label)] = kind

    def scan_chat(client, message, chat, requested_kind):
        actual_kind = "channel" if chat.type == ChatType.CHANNEL else "group"
        if requested_kind not in ("current", "target", actual_kind):
            expected = "القناة" if requested_kind == "channel" else "المجموعة"
            raise ValueError(f"الأمر ده خاص بـ{expected}.")
        bot_member = client.get_chat_member(chat.id, "me")
        if bot_member.status not in (ChatMemberStatus.OWNER, ChatMemberStatus.ADMINISTRATOR):
            raise ValueError("لازم البوت يكون مشرفًا في المكان")
        privileges = getattr(bot_member, "privileges", None)
        if bot_member.status != ChatMemberStatus.OWNER and not getattr(privileges, "can_restrict_members", False):
            raise ValueError("البوت محتاج صلاحية حظر الأعضاء")
        user_ids = []
        scanned = 0
        for member in client.get_chat_members(chat.id, limit=scan_limit):
            scanned += 1
            if member.status in (ChatMemberStatus.OWNER, ChatMemberStatus.ADMINISTRATOR):
                continue
            user = member.user
            if not user or user.is_bot or user.id == programmer_id:
                continue
            user_ids.append(user.id)
        if not user_ids:
            raise ValueError("ما لقيتش أعضاء عاديين في أول 300 عضو. لو تيليجرام منع قراءة القائمة، مش هيتنفذ أي حذف.")
        key = uuid.uuid4().hex[:12]
        pending[key] = {
            "chat_id": chat.id, "title": chat.title or str(chat.id),
            "user_ids": user_ids, "owner_id": programmer_id, "created": time.time(),
            "scanned": scanned, "kind": actual_kind,
        }
        keyboard = InlineKeyboardMarkup([[
            InlineKeyboardButton("تأكيد تصفية الأعضاء", callback_data=f"srcpurge:confirm:{key}"),
            InlineKeyboardButton("إلغاء", callback_data=f"srcpurge:cancel:{key}"),
        ]])
        lead = random.choice(("معاينة التصفية قبل التنفيذ:", "دي نتيجة الفحص قبل التصفية:", "راجع الأعداد قبل ما أبدأ:"))
        message.reply(
            f"{lead}\n• المكان: {chat.title or chat.id}\n"
            f"• الأعضاء العاديون: {len(user_ids)} (تم فحص أول {scanned})\n"
            "• المالك والمشرفون والبوتات مستثنون. التنفيذ يبدأ بعد ضغط تأكيد.",
            quote=True, reply_markup=keyboard,
        )

    def purge_start(client, message):
        if not message.from_user:
            return
        uid = message.from_user.id
        text = _clean(message.text)
        if text in commands and uid != programmer_id:
            # الأمر يمرّ بصمت، ولا نكشف أن هناك نظام تصفية مخصصًا للمبرمج.
            message.stop_propagation()
            return
        if uid != programmer_id:
            return
        if text in commands:
            kind = commands[text]
            if message.chat.type in (ChatType.GROUP, ChatType.SUPERGROUP, ChatType.CHANNEL):
                try:
                    scan_chat(client, message, message.chat, kind)
                except Exception as e:
                    message.reply(f"ما نفذتش أي تغيير: {str(e)[:220]}", quote=True)
                message.stop_propagation()
                return
            waiting[uid] = ("target" if kind == "current" else kind, time.time())
            message.reply("ابعت رابط أو يوزر أو ايدي القناة/المجموعة المستهدفة. المعاينة والتأكيد هيظهروا قبل أي إجراء.", quote=True)
            message.stop_propagation()
            return
        state = waiting.get(uid)
        if not state:
            return
        kind, started = state
        if time.time() - started > lifetime or text in {"الغاء", "إلغاء", "/cancel"}:
            waiting.pop(uid, None)
            message.reply(random.choice(("تم إلغاء طلب التصفية.", "حاضر، ألغيت المعاينة من غير أي تغيير.", "اتلغى الطلب؛ ما اتشالش أي عضو.")), quote=True)
            message.stop_propagation()
            return
        try:
            chat = client.get_chat(text)
            if chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP, ChatType.CHANNEL):
                raise ValueError("المكان مش قناة أو مجموعة")
            scan_chat(client, message, chat, kind)
        except Exception as e:
            message.reply(f"ما نفذتش أي تغيير: {str(e)[:220]}", quote=True)
        finally:
            waiting.pop(uid, None)
            message.stop_propagation()

    @app.on_message((pg_filters.private | pg_filters.group | pg_filters.channel) & pg_filters.text,
                    group=-1000000000)
    def source_purge_message(client, message):
        try:
            purge_start(client, message)
        except Exception as e:
            print(f"source purge request: {type(e).__name__}: {e}")

    @app.on_callback_query(pg_filters.regex(r"^srcpurge:(confirm|cancel):([a-f0-9]+)$"), group=-1000000000)
    def source_purge_callback(client, query):
        if not query.from_user or query.from_user.id != programmer_id:
            # أجب دون نص حتى لا يظهر تنبيه يكشف سياسة الصلاحيات.
            query.answer()
            query.stop_propagation()
            return
        action, key = query.matches[0].group(1), query.matches[0].group(2)
        data = pending.get(key)
        if not data or data["owner_id"] != programmer_id or time.time() - data["created"] > lifetime:
            pending.pop(key, None)
            query.answer("انتهت صلاحية المعاينة. ابدأ الطلب من جديد.", show_alert=True)
            return
        pending.pop(key, None)
        if action == "cancel":
            query.answer("تم الإلغاء.")
            query.message.edit_text(random.choice(("تم إلغاء التصفية. ما اتشالش أي عضو.", "ألغيت الطلب؛ الأعضاء زي ما هم.", "تم الإلغاء قبل التنفيذ.")))
            return
        query.answer("بدأ التنفيذ.")
        query.message.edit_text(random.choice((f"بدأت تصفية الأعضاء العاديين في {data['title']}…", f"جاري تنفيذ التصفية في {data['title']}…", f"بدأ إخراج الأعضاء المحددين من {data['title']}…")))

        def worker():
            removed = 0
            failed = 0
            for uid in data["user_ids"]:
                try:
                    client.ban_chat_member(data["chat_id"], uid)
                    client.unban_chat_member(data["chat_id"], uid)
                    removed += 1
                    time.sleep(0.35)
                except FloodWait as e:
                    time.sleep(max(1, int(getattr(e, "value", 1))) + 1)
                    try:
                        client.ban_chat_member(data["chat_id"], uid)
                        client.unban_chat_member(data["chat_id"], uid)
                        removed += 1
                    except Exception:
                        failed += 1
                except Exception:
                    failed += 1
            try:
                lead = random.choice(("اكتملت التصفية", "خلص الفحص والتنفيذ", "انتهى الإجراء"))
                client.send_message(programmer_id, f"{lead} في {data['title']}.\n• تم الطرد: {removed}\n• تعذر: {failed}\n• الفحص محدود بأول {scan_limit} عضو.")
            except Exception as e:
                print(f"source purge report: {e}")
        threading.Thread(target=worker, daemon=True).start()


def _install_dev_reply_guard(ns, programmer_id, factory_devs):
    """Delete profane replies aimed at protected developers and apply a short mute."""
    app = ns["app"]
    pg_filters = ns["filters"]
    targets = {int(programmer_id)}
    targets.update(int(uid) for uid in factory_devs)
    has_swear = ns.get("jk_has_swear")
    if not callable(has_swear):
        return
    try:
        from pyrogram.types import ChatPermissions
        from datetime import datetime, timedelta, timezone
    except Exception as exc:
        print(f"developer reply guard unavailable: {type(exc).__name__}", flush=True)
        return

    warnings_done = {}
    warnings_both = [
        "يُرجى احترام مبرمج السورس والمطورين. حُذفت الرسالة، وسيُطبّق الحظر بعد دقيقة.",
        "الإهانة غير مقبولة هنا؛ تم حذف الرد وسيُحظر الحساب بعد مهلة دقيقة.",
        "النقاش مرحّب، والإساءة لا. حُذفت الرسالة وبدأت مهلة دقيقة قبل الحظر.",
        "من فضلك التزم بالاحترام. حُذف الرد، وسيتم الحظر بعد انتهاء الدقيقة.",
        "تنبيه: احترم الآخرين. حُذفت الرسالة وبدأت مهلة دقيقة قبل تنفيذ الحظر.",
    ]
    warnings_delete = [
        "يُرجى احترام مبرمج السورس والمطورين. حُذفت الرسالة، لكن تعذر التقييد.",
        "الإهانة غير مقبولة. تم حذف الرد، ولا يملك البوت صلاحية التقييد هنا.",
        "من فضلك التزم بالاحترام؛ أزلنا الرسالة، وتعذر تطبيق التقييد.",
    ]
    warnings_restrict = [
        "تم تقييد الإرسال دقيقة بسبب رد مسيء، وسيُنفّذ الحظر بعدها؛ تعذر حذف الرسالة.",
        "احترم الآخرين من فضلك. بدأ تقييد الدقيقة قبل الحظر، لكن تعذر حذف الرد.",
    ]
    warnings_none = [
        "الردود المسيئة غير مقبولة. يُرجى الالتزام بالاحترام؛ تعذر على البوت تطبيق الإجراء.",
        "من فضلك تجنب الإهانة. صلاحيات البوت لا تسمح حاليًا بحذف الرسالة أو تقييدك.",
    ]

    def choose(chat_id, options):
        previous = warnings_done.get(chat_id)
        pool = [item for item in options if item != previous] or options
        item = random.choice(pool)
        warnings_done[chat_id] = item
        return item

    def ban_after_minute(client, chat_id, user_id):
        time.sleep(60)
        try:
            client.ban_chat_member(chat_id, user_id)
        except Exception as exc:
            print(f"developer reply delayed ban failed: {type(exc).__name__}: {exc}", flush=True)
            try:
                client.send_message(chat_id, "انتهت مهلة الدقيقة، لكن تعذر تنفيذ الحظر. تحقق من صلاحيات البوت.")
            except Exception:
                pass
            return
        try:
            client.send_message(chat_id, "تم حظر العضو لمخالفته قواعد الاحترام.")
        except Exception as exc:
            print(f"developer reply ban notice failed: {type(exc).__name__}: {exc}", flush=True)

    @app.on_message(pg_filters.group & (pg_filters.text | pg_filters.caption), group=-1655)
    def moderate_dev_reply(client, message):
        try:
            offender = getattr(message, "from_user", None)
            reply = getattr(message, "reply_to_message", None)
            target = getattr(reply, "from_user", None) if reply else None
            if not offender or getattr(offender, "is_bot", False) or not target:
                return
            if int(target.id) not in targets or int(offender.id) in targets:
                return
            text = getattr(message, "text", None) or getattr(message, "caption", None) or ""
            if not has_swear(text, message.chat.id):
                return

            deleted = restricted = False
            try:
                client.delete_messages(message.chat.id, message.id)
                deleted = True
            except Exception as exc:
                print(f"dev reply delete failed: {type(exc).__name__}", flush=True)
            try:
                member = client.get_chat_member(message.chat.id, offender.id)
                status = getattr(member, "status", None)
                status_enum = ns.get("ChatMemberStatus")
                if not status_enum or status not in (status_enum.OWNER, status_enum.ADMINISTRATOR):
                    client.restrict_chat_member(
                        message.chat.id,
                        offender.id,
                        ChatPermissions(can_send_messages=False),
                        until_date=datetime.now(timezone.utc) + timedelta(minutes=1),
                    )
                    restricted = True
            except Exception as exc:
                print(f"dev reply restrict failed: {type(exc).__name__}", flush=True)

            if deleted and restricted:
                response = choose(message.chat.id, warnings_both)
            elif deleted:
                response = choose(message.chat.id, warnings_delete)
            elif restricted:
                response = choose(message.chat.id, warnings_restrict)
            else:
                response = choose(message.chat.id, warnings_none)
            try:
                client.send_message(message.chat.id, response)
            except Exception as exc:
                print(f"dev reply warning failed: {type(exc).__name__}", flush=True)
            if restricted:
                import threading
                threading.Thread(target=ban_after_minute,
                                 args=(client, message.chat.id, offender.id), daemon=True).start()
            # Prevent the legacy swear handler from sending a second, unrelated reply.
            message.stop_propagation()
        except Exception as exc:
            if type(exc).__name__ == "StopPropagation":
                raise
            print(f"developer reply moderation: {type(exc).__name__}: {exc}", flush=True)
