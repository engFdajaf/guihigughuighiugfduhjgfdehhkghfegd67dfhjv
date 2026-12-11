# -*- coding: utf-8 -*-
"""ترتيب الصور: صورة البوت، وصورة قناة السورس لو مفيش فيديو سورس.

صورة البوت (كارت /start، قائمة السورس لو مفيش فيديو، ...) بتتختار بالترتيب ده:
  1) الصورة اللي صاحب البوت حطها للبوت (BotPhoto)
  2) صورة بروفايل البوت نفسه في تليجرام
  3) صورة صاحب البوت (المطور اللي صنعه) الشخصية
  4) صورة مبرمج السورس (لحد ما صاحب البوت يضيف صورة)
قائمة السورس: فيديو السورس لو متحط، وإلا صورة قناة السورس، وإلا صورة البوت (الترتيب اعلاه)، وإلا نص بس.
ملف 07 و12 مختومين فالدوال بتتعرف تاني هنا.
"""
import time as _pf_tm

JK55_CACHE = {}          # بنحفظ نتيجة الخطوات 2-4 دقيقة عشان مانسألش تليجرام مع كل /start
JK55_TTL = 60


def _jk55_username(url):
    tail = str(url or "").strip().rstrip("/").rsplit("/", 1)[-1].lstrip("@")
    if not tail or tail.startswith("+") or tail.lower() in ("joinchat", "t.me") or "." in tail:
        return ""
    return tail


def jk55_programmer_photo(c):
    for ident in (_jk55_username(SOURCE_DEV_URL), PROGRAMMER_ID):
        if not ident:
            continue
        try:
            p = jk_user_photo(c, ident)
            if p:
                return p
        except Exception:
            pass
    return None


def jk55_channel_photo(c):
    name = _jk55_username(SOURCE_CHANNEL_URL)
    if not name:
        return None
    try:
        return jk_user_photo(c, name)
    except Exception:
        return None


def jk55_api_self_photo(c):
    """صورة بروفايل البوت من Bot API (getUserProfilePhotos) لو get_chat فشل. بيرجع file_id."""
    try:
        res = jk_api("getUserProfilePhotos", {"user_id": c.me.id, "limit": 1})
        photos = (res.get("result") or {}).get("photos") or []
        if photos and photos[0]:
            return photos[0][-1]["file_id"]       # اكبر مقاس
    except Exception as e:
        print(f"jk55 self photo: {type(e).__name__}: {e}")
    return None


def jk_bot_photo(c):
    """صورة البوت: المعينة > بروفايل البوت > صاحب البوت > مبرمج السورس."""
    try:
        fid = r.get(f"{hmshelp}:BotPhoto")
        if isinstance(fid, bytes):
            fid = fid.decode()
        if fid:
            return fid
    except Exception:
        pass
    hit = JK55_CACHE.get("bot")
    if hit and _pf_tm.time() - hit[0] < JK55_TTL and (not hit[1] or not str(hit[1]).endswith(".jpg") or _pf_os_exists(hit[1])):
        return hit[1]
    photo = None
    try:
        photo = jk_user_photo(c, c.me.id)
    except Exception:
        photo = None
    if not photo:
        photo = jk55_api_self_photo(c)          # بروفايل البوت عن طريق Bot API
    if not photo:
        try:
            photo = jk_user_photo(c, int(jk_owner_id()))
        except Exception:
            photo = None
    if not photo:
        photo = jk55_programmer_photo(c)
    JK55_CACHE["bot"] = (_pf_tm.time(), photo)
    return photo


def _pf_os_exists(path):
    try:
        return os.path.exists(str(path))
    except Exception:
        return False


def _send_source_menu_orig(c, m):
    rows = []
    top = []
    if SOURCE_GROUP_URL:
        top.append(InlineKeyboardButton("𓏺 𝗚𝗥𝗢𝗨𝗣 .", url=SOURCE_GROUP_URL))
    if SOURCE_CHANNEL_URL:
        top.append(InlineKeyboardButton("𓏺 𝗖𝗛𝗔𝗡𝗡𝗘𝗟 .", url=SOURCE_CHANNEL_URL))
    if top:
        rows.append(top)
    rows.append([InlineKeyboardButton(SOURCE_DEV_NAME, url=SOURCE_DEV_URL)])
    add_url = (f'https://t.me/{botUsername}?startgroup=Commands&admin=ban_users+restrict_members+delete_messages+add_admins+'
               f'change_info+invite_users+pin_messages+manage_call+manage_chat+manage_video_chats+promote_members')
    rows.append([InlineKeyboardButton("❤️ اضف البوت الي مجموعتك", url=add_url)])
    markup = InlineKeyboardMarkup(rows)

    media = jk_live_source_video()
    if media and not media.startswith(("animation:", "video:")) and not os.path.isfile(media):
        media = ""
    if media:
        if media.startswith("animation:"):
            attempts = [(m.reply_animation, "animation", media[10:])]
        elif media.startswith("video:"):
            attempts = [(m.reply_video, "video", media[6:])]
        else:
            attempts = [(m.reply_animation, "animation", media), (m.reply_video, "video", media)]
        for send, arg, val in attempts:
            try:
                try:
                    return send(**{arg: val}, caption=SOURCE_CAPTION, reply_markup=markup, quote=True)
                except TypeError:
                    return send(**{arg: val}, caption=SOURCE_CAPTION, reply_markup=markup, reply_to_message_id=m.id)
            except Exception as e:
                print(f"source menu media error: {e}")
    # مفيش فيديو سورس: صورة قناة السورس، وبعدها صورة البوت
    for getter in (jk55_channel_photo, jk_bot_photo):
        try:
            photo = getter(c)
            if photo:
                return m.reply_photo(photo, caption=SOURCE_CAPTION, reply_markup=markup, quote=True)
        except Exception as e:
            print(f"source menu photo error: {e}")
    return m.reply(SOURCE_CAPTION, reply_markup=markup, quote=True)
