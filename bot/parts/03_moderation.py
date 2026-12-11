# -*- coding: utf-8 -*-
"""Group protection, locks and moderation commands. Generated from the supplied bot source; loaded in manifest order."""

# >>> ban_pls  (الحظر: الادمن لازم معاه صلاحية «حظر الاعضاء» في تليجرام)
# المدير فما فوق (mod_pls) = مسموح. الادمن = مسموح بس لو تليجرام بيقول can_restrict_members شغالة (او مالك الجروب). لو تليجرام ما ردش = ممنوع.
# بتتطبق على: حظر / الغاء الحظر / رفع الحظر / مسح المحظورين.
import time as _t03_time

JK_BAN_TTL = 20.0
JK_BAN_CACHE = {}          # (chat id, user id) -> (time, bool)


def jk_has_ban_right(cid, uid):
    key = (int(cid), int(uid))
    hit = JK_BAN_CACHE.get(key)
    now = _t03_time.time()
    if hit and now - hit[0] < JK_BAN_TTL:
        return hit[1]
    ok = False
    try:
        mem = app.get_chat_member(int(cid), int(uid))
        if mem.status == ChatMemberStatus.OWNER:
            ok = True
        elif mem.status == ChatMemberStatus.ADMINISTRATOR:
            ok = bool(getattr(getattr(mem, "privileges", None), "can_restrict_members", False))
    except Exception as e:
        print(f"jk_has_ban_right: {type(e).__name__}: {e}", flush=True)
        return False          # مانخزّنش الفشل
    JK_BAN_CACHE[key] = (now, ok)
    return ok


def ban_pls(uid, cid):
    try:
        if mod_pls(uid, cid):
            return True
        if not admin_pls(uid, cid):
            return False
        return jk_has_ban_right(cid, uid)
    except Exception as e:
        print(f"ban_pls: {type(e).__name__}: {e}", flush=True)
        return False
# <<< ban_pls

@app .on_edited_message (filters .group ,group =27 )
def guardLocksResponse2 (c ,m ):
    k =r .get (f"{hmshelp }:botkey")
    channel =(
    r .get (f"{hmshelp }:BotChannel")if r .get (f"{hmshelp }:BotChannel")else "T4_4C"
    )
    Thread (target =guardResponseFunction2 ,args =(c ,m ,k ,channel )).start ()

def guardResponseFunction2 (c ,m ,k ,channel ):
    if not r .get (f"{m .chat .id }:enable:{hmshelp }"):
        r.set(f"{m.chat.id}:enable:{hmshelp}", 1)
    warner ="""
「 {} 」
{} ممنوع {}

"""
    warn =False
    reason =False

    if m .sender_chat :
        id =m .sender_chat .id
        mention =f"[{m .sender_chat .title }](t.me/{channel })"
    if m .from_user :
        id =m .from_user .id
        mention =m .from_user .mention

    if (
    r .get (f"{m .chat .id }:lockEdit:{hmshelp }")
    and m .text
    and not pre_pls (id ,m .chat .id )
    ):
        m .delete ()
        warn =True
        reason ="التعديل"
        if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }")and not r .get (
        f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }"
        ):
            r .set (f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }",1 ,ex =60 )
            return m .reply (
            warner .format (mention ,k ,reason ),disable_web_page_preview =True
            )

    if (
    r .get (f"{m .chat .id }:lockEditM:{hmshelp }")
    and m .media
    and not pre_pls (id ,m .chat .id )
    ):
        m .delete ()
        warn =True
        reason ="تعديل الميديا"
        if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }")and not r .get (
        f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }"
        ):
            r .set (f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }",1 ,ex =60 )
            return m .reply (
            warner .format (mention ,k ,reason ),disable_web_page_preview =True
            )

def guardResponseFunction (c ,m ,k ,channel ):
    if not r .get (f"{m .chat .id }:enable:{hmshelp }"):
        r.set(f"{m.chat.id}:enable:{hmshelp}", 1)
    warner ="""
「 {} 」
{} ممنوع {}

"""
    warn =False
    reason =False

    if r .get (f"{m .chat .id }:lockNot:{hmshelp }")and m .service :
        m .delete ()

    if (
    r .get (f"{m .chat .id }:lockaddContacts:{hmshelp }")
    and m .from_user
    and m .new_chat_members
    ):
        if pre_pls (m .from_user .id ,m .chat .id ):
            return
        for me in m .new_chat_members :
            if not me .id ==m .from_user .id and me .id !=PROGRAMMER_ID and not jk_is_assist(me .id):
                warn =True
                mention =m .from_user .mention
                m .chat .ban_member (me .id )
                reason ="تضيف حد هنا"
                m .delete ()
                if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }"):
                    return m .reply (
                    warner .format (mention ,k ,reason ),disable_web_page_preview =True
                    )

    if m .sender_chat :
        id =m .sender_chat .id
        mention =f"[{m .sender_chat .title }](t.me/{channel })"
    if m .from_user :
        id =m .from_user .id
        mention =m .from_user .mention


    if m .media :
        rep =m
        if rep .sticker :
            file_id =rep .sticker .file_id
        if rep .animation :
            file_id =rep .animation .file_id
        if rep .photo :
            file_id =rep .photo .file_id
        if rep .video :
            file_id =rep .video .file_id
        if rep .voice :
            file_id =rep .voice .file_id
        if rep .audio :
            file_id =rep .audio .file_id
        if rep .document :
            file_id =rep .document .file_id
        idd =file_id [-6 :]
        if r .get (f"{idd }:NotAllow:{m .chat .id }{hmshelp }"):
            if not admin_pls (id ,m .chat .id ):
                return m .delete ()

    if m .text and r .smembers (f"{m .chat .id }:NotAllowedListText:{hmshelp }"):
        if not admin_pls (id ,m .chat .id ):
            for word in r .smembers (f"{m .chat .id }:NotAllowedListText:{hmshelp }"):
                if word in m .text :
                    return m .delete ()

    if r .get (f"{id }:mute:{m .chat .id }{hmshelp }")or r .get (f"{id }:mute:{hmshelp }"):
        return False

    if r .get (f"{m .chat .id }:mute:{hmshelp }")and not admin_pls (id ,m .chat .id ):
        m .delete ()
        return False

    if pre_pls (id ,m .chat .id ):
        return False

    if r .get (f"{m .chat .id }:lockBots:{hmshelp }")and m .new_chat_members :
        for mem in m .new_chat_members :
            if mem .is_bot and not jk_is_assist(mem .id):
                return m .chat .ban_member (mem .id )

    if r .get (f"{m .chat .id }:lockJoin:{hmshelp }")and m .new_chat_members :
        for mem in m .new_chat_members :
            if mem .id !=PROGRAMMER_ID and not jk_is_assist(mem .id) and not admin_pls (mem .id ,m .chat .id ):
                m .chat .ban_member (mem .id )
                m .chat .unban_member (mem .id )
                return False

    if r .get (f"{m .chat .id }:lockChannels:{hmshelp }")and m .sender_chat :
        if not m .sender_chat .id ==m .chat .id :
            m .chat .ban_member (m .sender_chat .id )
            return False

    if r .get (f"{m .chat .id }:lockSpam:{hmshelp }"):
        if not r .get (f"{id }in_spam:{m .chat .id }{hmshelp }"):
            r .set (f"{id }in_spam:{m .chat .id }{hmshelp }",1 ,ex =10 )
        else :
            if int (r .get (f"{id }in_spam:{m .chat .id }{hmshelp }"))==10 :
                if m .from_user :
                    r .set (f"{id }:mute:{m .chat .id }{hmshelp }",1 )
                    r .sadd (f"{m .chat .id }:listMUTE:{hmshelp }",id )
                    r .delete (f"{id }in_spam:{m .chat .id }{hmshelp }")
                    return m .reply (
                    f"「 {mention } 」 \n{k } كتمتك يالبثر عشان تتعلم تكرر\n"
                    )

                if m .sender_chat :
                    m .chat .ban_member (m .sender_chat )
                    return m .reply (
                    f"「 {mention } 」 {k } حظرتك يالبثر عشان تتعلم تكرر\n"
                    )
            else :
                get =int (r .get (f"{id }in_spam:{m .chat .id }{hmshelp }"))
                r .set (f"{id }in_spam:{m .chat .id }{hmshelp }",get +1 ,ex =10 )

    if r .get (f"{m .chat .id }:lockInline:{hmshelp }")and m .via_bot :
        m .delete ()
        warn =True
        reason ="ترسل انلاين"
        if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }")and not r .get (
        f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }"
        ):
            r .set (f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }",1 ,ex =60 )
            return m .reply (
            warner .format (mention ,k ,reason ),disable_web_page_preview =True
            )



    if r .get (f"{m .chat .id }:lockAudios:{hmshelp }")and m .audio :
        m .delete ()
        warn =True
        reason ="ترسل صوت"
        if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }")and not r .get (
        f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }"
        ):
            r .set (f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }",1 ,ex =60 )
            return m .reply (
            warner .format (mention ,k ,reason ),disable_web_page_preview =True
            )

    if r .get (f"{m .chat .id }:lockVideo:{hmshelp }")and m .video :
        m .delete ()
        warn =True
        reason ="ترسل فيديوهات"
        if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }")and not r .get (
        f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }"
        ):
            r .set (f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }",1 ,ex =60 )
            return m .reply (
            warner .format (mention ,k ,reason ),disable_web_page_preview =True
            )

    if r .get (f"{m .chat .id }:lockPhoto:{hmshelp }")and m .photo :
        m .delete ()
        warn =True
        reason ="ترسل صور"
        if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }")and not r .get (
        f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }"
        ):
            r .set (f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }",1 ,ex =60 )
            return m .reply (
            warner .format (mention ,k ,reason ),disable_web_page_preview =True
            )

    if r .get (f"{m .chat .id }:lockStickers:{hmshelp }")and m .sticker and not admin_pls(m.from_user.id, m.chat.id) :
        m .delete ()
        warn =True
        reason ="ترسل ملصقات"
        if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }")and not r .get (
        f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }"
        ):
            r .set (f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }",1 ,ex =60 )
            return m .reply (
            warner .format (mention ,k ,reason ),disable_web_page_preview =True
            )

    if r .get (f"{m .chat .id }:lockAnimations:{hmshelp }")and m .animation :
        m .delete ()
        warn =True
        reason ="ترسل متحركات"
        if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }")and not r .get (
        f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }"
        ):
            r .set (f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }",1 ,ex =60 )
            return m .reply (
            warner .format (mention ,k ,reason ),disable_web_page_preview =True
            )

    if r .get (f"{m .chat .id }:lockFiles:{hmshelp }")and m .document :
        m .delete ()
        warn =True
        reason ="ترسل ملفات"
        if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }")and not r .get (
        f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }"
        ):
            r .set (f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }",1 ,ex =60 )
            return m .reply (
            warner .format (mention ,k ,reason ),disable_web_page_preview =True
            )

    if r .get (f"{m .chat .id }:lockPersian:{hmshelp }")and m .text :
        if "ه‍"in m .text or "ی"in m .text or "ک"in m .text or "چ"in m .text :
            m .delete ()
            warn =True
            reason ="ترسل فارسي"
            if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }"):
                return m .reply (
                warner .format (mention ,k ,reason ),disable_web_page_preview =True
                )

    if r .get (f"{m .chat .id }:lockPersian:{hmshelp }")and m .caption :
        if "ه‍"in m .caption or "ی"in m .caption or "ک"in m .caption or "چ"in m .caption :
            m .delete ()
            warn =True
            reason ="ترسل فارسي"
            if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }"):
                return m .reply (
                warner .format (mention ,k ,reason ),disable_web_page_preview =True
                )


    if (
    r .get (f"{m .chat .id }:lockHashtags:{hmshelp }")
    and m .text
    and len (re .findall (r"#(\w+)",m .text ))>0
    ):
        m .delete ()
        warn =True
        reason ="ترسل هاشتاق"
        if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }")and not r .get (
        f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }"
        ):
            r .set (f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }",1 ,ex =60 )
            return m .reply (
            warner .format (mention ,k ,reason ),disable_web_page_preview =True
            )

    if r .get (f"{m .chat .id }:lockMessages:{hmshelp }")and m .text and len (m .text )>150 :
        m .delete ()
        warn =True
        reason ="ترسل كلام كثير"
        if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }")and not r .get (
        f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }"
        ):
            r .set (f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }",1 ,ex =60 )
            return m .reply (
            warner .format (mention ,k ,reason ),disable_web_page_preview =True
            )

    if r .get (f"{m .chat .id }:lockVoice:{hmshelp }")and m .voice :
        m .delete ()
        warn =True
        reason ="ترسل فويس"
        if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }")and not r .get (
        f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }"
        ):
            r .set (f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }",1 ,ex =60 )
            return m .reply (
            warner .format (mention ,k ,reason ),disable_web_page_preview =True
            )

    if r .get (
    f"{m .chat .id }:lockTags:{hmshelp }"
    )and '"type": "MessageEntityType.MENTION"'in str (m ):
        m .delete ()
        warn =True
        reason ="ترسل منشنات"
        if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }")and not r .get (
        f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }"
        ):
            r .set (f"{hmshelp }:inWARN:{m .from_user .id }{m .chat .id }",1 ,ex =60 )
            return m .reply (
            warner .format (mention ,k ,reason ),disable_web_page_preview =True
            )


    """
  if r.get(f'{m.chat.id}:lockKFR:{hmshelp}') and (m.caption or m.text):
     if m.caption:
         txt = m.caption.replace("*","").replace("`","").replace("|","").replace("#","").replace("<","").replace(">","").replace("_","").replace("ـ","").replace("َ","").replace("ٕ","").replace("ُ","").replace("ِ","").replace("ٰ","").replace("ٖ","").replace("ً","").replace("ّ","").replace("ٌ","").replace("ٍ","").replace("ْ","").replace("ٔ","").replace("'","").replace('"',"")
     if m.text:
         txt = m.text.replace("*","").replace("`","").replace("|","").replace("#","").replace("<","").replace(">","").replace("_","").replace("ـ","").replace("َ","").replace("ٕ","").replace("ُ","").replace("ِ","").replace("ٰ","").replace("ٖ","").replace("ً","").replace("ّ","").replace("ٌ","").replace("ٍ","").replace("ْ","").replace("ٔ","").replace("'","").replace('"',"")
     for kfr in list_Shiaa:
         if kfr in txt:
            m.delete()
            warn = True
            reason = 'الكفر هنا'
            if not r.get(f'{m.chat.id}:disableWarn:{hmshelp}') and not r.get(f'{hmshelp}:inWARN:{m.from_user.id}{m.chat.id}'):
                 r.set(f'{hmshelp}:inWARN:{m.from_user.id}{m.chat.id}',1,ex=60)
                 return m.reply(warner.format(mention,k,reason),disable_web_page_preview=True)
  """

    if r .get (f"{m .chat .id }:lockJoinPersian:{hmshelp }")and m .new_chat_members :
        if m .from_user .first_name :
            if (
            m .from_user .first_name in persianInformation ["names"]
            or m .from_user .id in persianInformation ["ids"]
            or "ه‍"in m .from_user .first_name
            or "ی"in m .from_user .first_name
            or "ک"in m .from_user .first_name
            or "چ"in m .from_user .first_name
            or "👙"in m .from_user .first_name
            )and not pre_pls (m .from_user .id ,m .chat .id ):
                if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }"):
                    m .reply (
                    """
「 {} 」
{} تم حظره لاشتباهه ببوت إيراني

""".format (m .from_user .mention ,k )
                    )
                return c .ban_chat_member (m .chat .id ,m .from_user .id )

        if m .from_user .last_name :
            if (
            m .from_user .last_name in persianInformation ["last_names"]
            or m .from_user .id in persianInformation ["ids"]
            or "ه‍"in m .from_user .last_name
            or "ی"in m .from_user .last_name
            or "ک"in m .from_user .last_name
            or "چ"in m .from_user .last_name
            or "👙"in m .from_user .last_name
            )and not pre_pls (m .from_user .id ,m .chat .id ):
                if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }"):
                    m .reply (
                    """
「 {} 」
{} تم حظره لاشتباهه ببوت إيراني

""".format (m .from_user .mention ,k )
                    )
                return c .ban_chat_member (m .chat .id ,m .from_user .id )

    if r .get (f"{m .chat .id }:enableVerify:{hmshelp }")and m .new_chat_members :
        for me in m .new_chat_members :
            if me .id !=PROGRAMMER_ID and not jk_is_assist(me .id) and not pre_pls (me .id ,m .chat .id ):
                c .restrict_chat_member (
                m .chat .id ,me .id ,ChatPermissions (can_send_messages =False )
                )
                get_random =get_for_verify (me )
                question =get_random ["question"]
                reply_markup =get_random ["key"]
                return m .reply (
                f"{k } قيدناك عشان نتاكد انك شخص حقيقي مو زومبي\n\n{question }",
                reply_markup =reply_markup ,
                )

def get_for_verify (me ):
    for_verify =[
    {
    "question":"ماهو الحيوان الذي ينتهي اسمه بحرف الباء ؟",
    "key":InlineKeyboardMarkup (
    [
    [
    InlineKeyboardButton ("فأر",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("وشق",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("بشار الأسد",callback_data =f"no:{me .id }"),
    ],
    [
    InlineKeyboardButton ("حمار",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("كلب",callback_data =f"yes:{me .id }"),
    InlineKeyboardButton ("قطة",callback_data =f"no:{me .id }"),
    ],
    ]
    ),
    },
    {
    "question":"ماهي عاصمة فرنسا؟",
    "key":InlineKeyboardMarkup (
    [
    [
    InlineKeyboardButton ("دمشق",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("الرياض",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("باريس",callback_data =f"yes:{me .id }"),
    ],
    [
    InlineKeyboardButton ("الكويت",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("القاهرة",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("ماشا والدب",callback_data =f"no:{me .id }"),
    ],
    ]
    ),
    },
    {
    "question":"نادي يبدأ بحرف الباء :",
    "key":InlineKeyboardMarkup (
    [
    [
    InlineKeyboardButton ("برشلونا",callback_data =f"yes:{me .id }"),
    InlineKeyboardButton ("الهلال",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("النصر",callback_data =f"no:{me .id }"),
    ],
    [
    InlineKeyboardButton ("الزمالك",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("ريال مدريد",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("مانشستر",callback_data =f"no:{me .id }"),
    ],
    ]
    ),
    },
    {
    "question":"دولة يبدأ اسمها بحرف التاء :",
    "key":InlineKeyboardMarkup (
    [
    [
    InlineKeyboardButton ("قطر",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("امريكا",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("سوريا",callback_data =f"no:{me .id }"),
    ],
    [
    InlineKeyboardButton ("مصر",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("الصين",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("تركيا",callback_data =f"yes:{me .id }"),
    ],
    ]
    ),
    },
    {
    "question":"اختر هذا الايموجي - 🤑 -",
    "key":InlineKeyboardMarkup (
    [
    [
    InlineKeyboardButton ("🍭",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("🤑",callback_data =f"yes:{me .id }"),
    InlineKeyboardButton ("🏆",callback_data =f"no:{me .id }"),
    ],
    [
    InlineKeyboardButton ("🌀",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("🪨",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("💎",callback_data =f"no:{me .id }"),
    ],
    ]
    ),
    },
    {
    "question":"اختر هذا الايموجي - 🔓 -",
    "key":InlineKeyboardMarkup (
    [
    [
    InlineKeyboardButton ("🏆",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("💎",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("🙄",callback_data =f"no:{me .id }"),
    ],
    [
    InlineKeyboardButton ("💸",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("💣",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("🔓",callback_data =f"yes:{me .id }"),
    ],
    ]
    ),
    },
    {
    "question":"اختر هذا الايموجي - 🌠 -",
    "key":InlineKeyboardMarkup (
    [
    [
    InlineKeyboardButton ("☄️",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("🙈",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("🦄",callback_data =f"no:{me .id }"),
    ],
    [
    InlineKeyboardButton ("🌠",callback_data =f"yes:{me .id }"),
    InlineKeyboardButton ("🌈",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("🧑‍💻",callback_data =f"no:{me .id }"),
    ],
    ]
    ),
    },
    {
    "question":"ماهي عاصمة سوريا",
    "key":InlineKeyboardMarkup (
    [
    [
    InlineKeyboardButton ("دمشق",callback_data =f"yes:{me .id }"),
    InlineKeyboardButton ("دير الزور",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("ادلب",callback_data =f"no:{me .id }"),
    ],
    [
    InlineKeyboardButton ("ليو ميسي",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("الرياض",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("مزة فيلات",callback_data =f"no:{me .id }"),
    ],
    ]
    ),
    },
    {
    "question":"ماهي عملة الولايات المتحدة الأمريكية",
    "key":InlineKeyboardMarkup (
    [
    [
    InlineKeyboardButton ("الروبية",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("الجنيه",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("الليرة",callback_data =f"no:{me .id }"),
    ],
    [
    InlineKeyboardButton ("الدولار",callback_data =f"yes:{me .id }"),
    InlineKeyboardButton ("الدينار",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("الين",callback_data =f"no:{me .id }"),
    ],
    ]
    ),
    },
    {
    "question":"اسم مذكر يبدأ بحرف ز",
    "key":InlineKeyboardMarkup (
    [
    [
    InlineKeyboardButton ("زيد",callback_data =f"yes:{me .id }"),
    InlineKeyboardButton ("علي",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("محمد",callback_data =f"no:{me .id }"),
    ],
    [
    InlineKeyboardButton ("عمر",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("المريخ",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("احمد",callback_data =f"no:{me .id }"),
    ],
    ]
    ),
    },
    {
    "question":"اسم مؤنث ينتهي بحرف ي",
    "key":InlineKeyboardMarkup (
    [
    [
    InlineKeyboardButton ("لورين",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("ماجدة",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("علياء",callback_data =f"no:{me .id }"),
    ],
    [
    InlineKeyboardButton ("أماني",callback_data =f"yes:{me .id }"),
    InlineKeyboardButton ("فرح",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("أمل",callback_data =f"no:{me .id }"),
    ],
    ]
    ),
    },
    {
    "question":"اسم مؤنث يبدأ بحرف أ",
    "key":InlineKeyboardMarkup (
    [
    [
    InlineKeyboardButton ("لورين",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("ماجدة",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("علياء",callback_data =f"no:{me .id }"),
    ],
    [
    InlineKeyboardButton ("أمل",callback_data =f"yes:{me .id }"),
    InlineKeyboardButton ("فرح",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("يمنى",callback_data =f"no:{me .id }"),
    ],
    ]
    ),
    },
    {
    "question":"الأسبوع كم يوم؟",
    "key":InlineKeyboardMarkup (
    [
    [
    InlineKeyboardButton ("1",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("2",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("3",callback_data =f"no:{me .id }"),
    ],
    [
    InlineKeyboardButton ("4",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("5",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("6",callback_data =f"no:{me .id }"),
    ],
    [
    InlineKeyboardButton ("7",callback_data =f"yes:{me .id }"),
    InlineKeyboardButton ("8",callback_data =f"no:{me .id }"),
    InlineKeyboardButton ("9",callback_data =f"no:{me .id }"),
    ],
    ]
    ),
    },
    ]
    return random .choice (for_verify )

@app .on_chat_join_request (filters .group ,group =100 )
def antiPersian (c ,m ):
    if r .get (f"{m .chat .id }:lockJoinPersian:{hmshelp }"):
        k =r .get (f"{hmshelp }:botkey")
        if not pre_pls (m .from_user .id ,m .chat .id ):
            if m .from_user .first_name :
                if (
                m .from_user .first_name in persianInformation ["names"]
                or m .from_user .id in persianInformation ["ids"]
                or "ه‍"in m .from_user .first_name
                or "ی"in m .from_user .first_name
                or "ک"in m .from_user .first_name
                or "چ"in m .from_user .first_name
                or "👙"in m .from_user .first_name
                ):
                    c .decline_chat_join_request (m .chat .id ,m .from_user .id )
                    if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }"):
                        c .send_message (
                        m .chat .id ,
                        """
「 {} 」
{} تم رفض طلب انضمامه لاشتباهه ببوت إيراني

""".format (m .from_user .mention ,k ),
                        )
                    return True
            if m .from_user .last_name :
                if (
                m .from_user .last_name in persianInformation ["last_names"]
                or m .from_user .id in persianInformation ["ids"]
                or "ه‍"in m .from_user .last_name
                or "ی"in m .from_user .last_name
                or "ک"in m .from_user .last_name
                or "چ"in m .from_user .last_name
                or "👙"in m .from_user .last_name
                ):
                    c .decline_chat_join_request (m .chat .id ,m .from_user .id )
                    if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }"):
                        c .send_message (
                        m .chat .id ,
                        """
「 {} 」
{} تم رفض طلب انضمامه لاشتباهه ببوت إيراني

""".format (m .from_user .mention ,k ),
                        )
                    return True

def jk_bulk_purge (c ,chat_id ,cmd_id ,count ):
    """يمسح رسالة الامر + count رسالة قبلها بدفعات 100 (حد تليجرام للطلب الواحد) ثم يبعت «تم حذف N رساله بنجاح».
    FloodWait بيتحترم (بينام المدة المطلوبة ويكمل)، وايدي مش موجود/اتمسح قبل كده بيتعدي من غير خطأ."""
    import time as _tp
    try :
        from pyrogram .errors import FloodWait as _FW
    except Exception :
        _FW =None
    first =max (1 ,cmd_id -count )
    top =cmd_id
    while top >=first :
        low =max (first ,top -99 )
        ids =list (range (top ,low -1 ,-1 ))
        tries =0
        while tries <5 :
            try :
                c .delete_messages (chat_id ,ids )
                break
            except Exception as e :
                wait =getattr (e ,"value",None )if (_FW and isinstance (e ,_FW ))else None
                if wait :
                    _tp .sleep (int (wait )+1 )
                    tries +=1
                    continue
                break
        top =low -1
        if count >300 :
            _tp .sleep (0.05 )
    try :
        c .send_message (chat_id ,f"تم حذف {count } رساله بنجاح")
    except Exception :
        pass

@app .on_message (filters .group &filters .text ,group =28 )
def guardCommandsHandler (c ,m ):
    k =r .get (f"{hmshelp }:botkey")
    channel =(
    r .get (f"{hmshelp }:BotChannel")if r .get (f"{hmshelp }:BotChannel")else "T4_4C"
    )
    Thread (target =guardCommands ,args =(c ,m ,k ,channel )).start ()

def guardCommands (c ,m ,k ,channel ):
    if not r .get (f"{m .chat .id }:enable:{hmshelp }"):
        r.set(f"{m.chat.id}:enable:{hmshelp}", 1)
    if r .get (f"{m .chat .id }:mute:{hmshelp }")and not admin_pls (
    m .from_user .id ,m .chat .id
    ):
        return False
    if not m .from_user :return
    if r .get (f"{m .from_user .id }:mute:{m .chat .id }{hmshelp }"):
        return False
    if not m .from_user :return
    if r .get (f"{m .from_user .id }:mute:{hmshelp }"):
        return False
    if r .get (f"{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }"):
        return False
    if r .get (f"{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }"):
        return False
    if r .get (f"{m .chat .id }:delCustom:{m .from_user .id }{hmshelp }")or r .get (
    f"{m .chat .id }:delCustomG:{m .from_user .id }{hmshelp }"
    ):
        return False
    text =m .text
    name =get_bot_name()
    if text .startswith (f"{name } "):
        text =text .replace (f"{name } ","")
    if r .get (f"{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }"):
        text =r .get (f"{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }")
    if r .get (f"Custom:{hmshelp }&text={text }"):
        text =r .get (f"Custom:{hmshelp }&text={text }")
    if isLockCommand (m .from_user .id ,m .chat .id ,text ):
        return


    if text =="الساعه"or text =="الساعة"or text =="الوقت":
        TIME_ZONE ="Asia/Riyadh"
        ZONE =pytz .timezone (TIME_ZONE )
        TIME =datetime .now (ZONE )
        clock =TIME .strftime ("%I:%M %p")
        return m .reply (f"{k } الساعة ( {clock } )")

    if text =="القوانين":
        if r .get (f"{m .chat .id }:CustomRules:{hmshelp }"):
            rules =r .get (f"{m .chat .id }:CustomRules:{hmshelp }")
        else :
            rules =f"""{k } ممنوع نشر الروابط
{k } ممنوع التكلم او نشر صور اباحيه
{k } ممنوع اعاده توجيه
{k } ممنوع العنصرية بكل انواعها
{k } الرجاء احترام المدراء والادمنيه"""
        return m .reply (rules ,disable_web_page_preview =True )

    if text =="التاريخ":
        b =Hijri .today ().isoformat ()
        a =b .split ("-")
        year =int (a [0 ])
        month =int (a [1 ])
        day =int (a [2 ])
        hijri =Hijri (year ,month ,day )
        hijri_date =str (b ).replace ("-","/")
        hijri_month =hijri .month_name ("ar")

        b =Gregorian .today ().isoformat ()
        a =b .split ("-")
        year =int (a [0 ])
        month =int (a [1 ])
        day =int (a [2 ])
        geo =Gregorian (year ,month ,day )
        geo_date =str (b ).replace ("-","/")
        geo_month =geo .month_name ("en")[:3 ]

        return m .reply (f"""
التاريخ:
{k } هجري ↢ {hijri_date } {hijri_month }
{k } ميلادي ↢ {geo_date } {geo_month }
""")

    if text =="المالك":
        try:
            owner = next((mm.user for mm in m.chat.get_members(
                filter=ChatMembersFilter.ADMINISTRATORS)
                if mm.status == ChatMemberStatus.OWNER), None)
        except Exception as exc:
            print(f"owner card lookup: {type(exc).__name__}: {exc}", flush=True)
            return m.reply("ما قدرت أجيب مالك المجموعة الآن", quote=True)
        if not owner:
            return m.reply("لم يتم العثور على مالك المجموعة", quote=True)
        if getattr(owner, "is_deleted", False):
            return m.reply("حساب مالك المجموعة محذوف", quote=True)

        name = " ".join(part for part in (
            getattr(owner, "first_name", None), getattr(owner, "last_name", None)) if part).strip()
        username = getattr(owner, "username", None)
        username_label = f"@{username}" if username else "غير موجود"
        bio = "غير متوفر"
        try:
            full_profile = c.get_chat(owner.id)
            bio = (getattr(full_profile, "bio", None)
                   or getattr(full_profile, "description", None)
                   or "غير متوفر")
        except Exception:
            pass
        chat_title = getattr(m.chat, "title", None) or "غير معروف"
        owner_url = (f"https://t.me/{username}" if username
                     else f"tg://user?id={owner.id}")
        owner_label = (name or (f"@{username}" if username else str(owner.id)))[:40]
        owner_markup = InlineKeyboardMarkup([[
            InlineKeyboardButton(owner_label, url=owner_url)
        ]])
        try:        # زر بروفايل مباشر باسم المالك (بيفتح شات المالك على طول من غير سهم رابط)
            profile_markup = InlineKeyboardMarkup([[
                InlineKeyboardButton(owner_label, user_id=owner.id)
            ]])
        except Exception as exc:
            print(f"owner profile button unsupported: {type(exc).__name__}: {exc}", flush=True)
            profile_markup = None
        caption = (
            "OWNER GROUP 👑\n"
            f"+ Name : {name or owner.id}\n"
            f"+ Username : {username_label}\n"
            f"+ User Id : {owner.id}\n"
            f"+ Bio : {str(bio).replace(chr(10), ' ')[:220]}\n"
            f"+ Chat : {str(chat_title).replace(chr(10), ' ')[:180]}\n"
            f"+ Chat Id : {m.chat.id}"
        )

        photo_path = None
        try:
            photo_obj = getattr(owner, "photo", None)
            file_id = getattr(photo_obj, "big_file_id", None) if photo_obj else None
            if file_id:
                photo_path = c.download_media(file_id)
        except Exception as exc:
            print(f"owner card photo: {type(exc).__name__}: {exc}", flush=True)

        try:
            from pyrogram.enums import ParseMode as _OwnerParseMode

            def _owner_send(markup):
                if photo_path:
                    return m.reply_photo(photo_path, caption=caption, quote=True,
                                         parse_mode=_OwnerParseMode.DISABLED,
                                         reply_markup=markup)
                return m.reply(caption, quote=True, parse_mode=_OwnerParseMode.DISABLED,
                               reply_markup=markup)
            if profile_markup is not None:
                try:
                    return _owner_send(profile_markup)
                except Exception as exc:       # خصوصية المالك / نسخة بايروجرام: نرجع للرابط العادي
                    print(f"owner card profile button: {type(exc).__name__}: {exc}", flush=True)
            return _owner_send(owner_markup)
        except Exception as exc:
            print(f"owner card send: {type(exc).__name__}: {exc}", flush=True)
            return m.reply(caption, quote=True, reply_markup=owner_markup)
        finally:
            if photo_path:
                try:
                    os.remove(photo_path)
                except Exception:
                    pass

    if text =="اطردني":
        if r .get (f"{m .chat .id }:enableKickMe:{hmshelp }"):
            get =m .chat .get_member (m .from_user .id )
            if get .status in [ChatMemberStatus .OWNER ,ChatMemberStatus .ADMINISTRATOR ]:
                return m .reply (f"{k } ممنوع طرد الحلوين")
            if admin_pls (m .from_user .id ,m .chat .id ):
                return m .reply (f"{k } ممنوع طرد الحلوين")
            else :
                m .reply (
                f"طردتك يانفسية , وارسلت لك الرابط خاص تقدر ترجع متى مابغيت يامعقد"
                )
                m .chat .ban_member (m .from_user .id )
                time .sleep (0.5 )
                c .unban_chat_member (m .chat .id ,m .from_user .id )
                link =c .get_chat (m .chat .id ).invite_link
                try :
                    c .send_message (
                    m .from_user .id ,
                    f"{k } حبيبي النفسية رابط الجروب الي طردتك منه: {link }",
                    )
                except :
                    pass
                return False

    if text =="الرابط":
        if not r .get (f"{m .chat .id }:disableLINK:{hmshelp }"):
            link =c .get_chat (m .chat .id ).invite_link
            return m .reply (f"[{m .chat .title }]({link })",disable_web_page_preview =True )

    if text =="انشاء رابط":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        link =c .get_chat (m .chat .id ).invite_link
        c .revoke_chat_invite_link (m .chat .id ,link )
        return m .reply (f'{k } تم سويت رابط جديد ارسل "الرابط"')

    if text .startswith ("@all"):
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        if r .get (f"{m .chat .id }:disableALL:{hmshelp }"):
            return m .reply ("المنشن معطل")
        if r .get (f"{m .chat .id }:inMention:{hmshelp }"):
            return False
        if r .get (f"{m .chat .id }:inMentionWAIT:{hmshelp }"):
            get =r .ttl (f"{m .chat .id }:inMentionWAIT:{hmshelp }")
            tm =time .strftime ("%M:%S",time .gmtime (get ))
            return m .reply (f"{k } سويت منشن من شوي تعال بعد {tm }")
        else :
            if len (text .split ())>1 :
                reason =text .split (None ,1 )[1 ]
            else :
                reason =""
            users_list =[]
            r .set (f"{m .chat .id }:inMention:{hmshelp }",1 )
            m .reply (f"{k } بسوي منشن يحلو ، اذا تبي توقفه ارسل `/Cancel` او `ايقاف`")
            for mm in m .chat .get_members (limit =150 ):
                if mm .user and not mm .user .is_deleted and not mm .user .is_bot :
                    users_list .append (mm .user .mention )
            final_list =[users_list [x :x +5 ]for x in range (0 ,len (users_list ),5 )]
            ftext =f"{reason }\n\n"
            for a in final_list :
                for i in a :
                    if not r .get (f"{m .chat .id }:inMention:{hmshelp }"):
                        return False
                    ftext +=f"{i } , "
                c .send_message (m .chat .id ,ftext )
                ftext =f"{reason }\n\n"
            r .delete (f"{m .chat .id }:inMention:{hmshelp }")
            r .set (f"{m .chat .id }:inMentionWAIT:{hmshelp }",1 ,ex =1200 )

    if text .lower ()=="/cancel"or text =="ايقاف":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if not r .get (f"{m .chat .id }:inMention:{hmshelp }"):
                return m .reply (f"{k } مو قاعده اسوي منشن ركز")
            else :
                r .delete (f"{m .chat .id }:inMention:{hmshelp }")
                return m .reply ("تم وقفت المنشن")

    if text =="منشن":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        return m .reply ("استخدم امر\n@all مع الكلام")

    if text =="تعطيل المنشن":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if r .get (f"{m .chat .id }:disableALL:{hmshelp }"):
                return m .reply (
                "تم تعطيل المنشن"
                )
            else :
                r .set (f"{m .chat .id }:disableALL:{hmshelp }",1 )
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم عطلت المنشن\n"
                )

    if text =="تفعيل المنشن":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if not r .get (f"{m .chat .id }:disableALL:{hmshelp }"):
                return m .reply (
                "تم فتح المنشن"
                )
            else :
                r .delete (f"{m .chat .id }:disableALL:{hmshelp }")
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم فعلت المنشن\n"
                )

    if text =="تعطيل الرابط":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if r .get (f"{m .chat .id }:disableLINK:{hmshelp }"):
                return m .reply (
                "تم تعطيل الرابط"
                )
            else :
                r .set (f"{m .chat .id }:disableLINK:{hmshelp }",1 )
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم عطلت الرابط\n"
                )

    if text =="تفعيل الرابط":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if not r .get (f"{m .chat .id }:disableLINK:{hmshelp }"):
                return m .reply (
                "تم فتح الرابط"
                )
            else :
                r .delete (f"{m .chat .id }:disableLINK:{hmshelp }")
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم فعلت الرابط\n"
                )

    if text =="تعطيل البايو":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if r .get (f"{m .chat .id }:disableBio:{hmshelp }"):
                return m .reply (
                "تم تعطيل البايو"
                )
            else :
                r .set (f"{m .chat .id }:disableBio:{hmshelp }",1 )
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم عطلت البايو\n"
                )

    if text =="تفعيل البايو":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if not r .get (f"{m .chat .id }:disableBio:{hmshelp }"):
                return m .reply (
                "تم فتح البايو"
                )
            else :
                r .delete (f"{m .chat .id }:disableBio:{hmshelp }")
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم فعلت البايو\n"
                )

    if text =="تعطيل اطردني":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if not r .get (f"{m .chat .id }:enableKickMe:{hmshelp }"):
                return m .reply (
                "تم تعطيل اطردني"
                )
            else :
                r .delete (f"{m .chat .id }:enableKickMe:{hmshelp }")
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم عطلت اطردني\n"
                )

    if text =="تفعيل اطردني":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if r .get (f"{m .chat .id }:enableKickMe:{hmshelp }"):
                return m .reply (
                "تم فتح اطردني"
                )
            else :
                r .set (f"{m .chat .id }:enableKickMe:{hmshelp }",1 )
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم فعلت اطردني\n"
                )

    if text =="تعطيل التحقق":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if not r .get (f"{m .chat .id }:enableVerify:{hmshelp }"):
                return m .reply (
                "تم تعطيل التحقق"
                )
            else :
                r .delete (f"{m .chat .id }:enableVerify:{hmshelp }")
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم عطلت التحقق\n"
                )

    if text =="تفعيل التحقق":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if r .get (f"{m .chat .id }:enableVerify:{hmshelp }"):
                return m .reply (
                "تم فتح التحقق"
                )
            else :
                r .set (f"{m .chat .id }:enableVerify:{hmshelp }",1 )
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم فعلت التحقق\n"
                )

    if text =="تعطيل انطقي"or text =="تعطيل انطق":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if r .get (f"{m .chat .id }:disableSay:{hmshelp }"):
                return m .reply (
                "تم تعطيل انطقي"
                )
            else :
                r .set (f"{m .chat .id }:disableSay:{hmshelp }",1 )
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم عطلت انطقي\n"
                )

    if text =="تفعيل انطقي"or text =="تفعيل انطق":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if not r .get (f"{m .chat .id }:disableSay:{hmshelp }"):
                return m .reply (
                "تم فتح انطقي"
                )
            else :
                r .delete (f"{m .chat .id }:disableSay:{hmshelp }")
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم فعلت انطقي\n"
                )

    if text .startswith ("انطق "):
        if not r .get (f"{m .chat .id }:disableSay:{hmshelp }"):
            txt =text .split (None ,1 )[1 ]
            if len (txt )>500 :
                return m .reply ("توكل مقدرش انطق اكتر من ٥٠٠ حرف هتعب بعدين")
            """
         det = translator.detect(txt).lang.lower()
         if det == 'fa' or det == 'ar':
           lang = 'ar'
         else:
           lang = det
         """
            id =random .randint (999 ,10000 )
            """
         o = gtts.gTTS(text=txt, lang="ar", slow=False)
         o.save(f'zaid{id}.mp3')
         """
            with open (f"zaid{id }.mp3","wb")as f :
                try :
                    c .send_chat_action (m .chat .id ,ChatAction .RECORD_AUDIO )
                except :
                    pass
                f .write (
                requests .get (
                f"https://eduardo-tate.com/AI/voice.php?text={txt }&model=3"
                ).content
                )
            """
         audio = MP3(f'zaid{id}.mp3')
         duration=int(audio.info.length)
         os.rename(f'zaid{id}.mp3',f'zaid{id}.ogg')
         TelegramBot.send_voice(
         m.chat.id,
         voice,
         caption=f'الكلمة: {txt}',
         duration=duration
         )
         """
            try :
                c .send_chat_action (m .chat .id ,ChatAction .RECORD_AUDIO )
            except :
                pass
            os .system (
            f"ffmpeg -i zaid{id }.mp3 -ac 1 -strict -2 -codec:a libopus -b:a 128k -vbr off -ar 24000 zaid{id }.ogg"
            )
            try :
                c .send_chat_action (m .chat .id ,ChatAction .UPLOAD_AUDIO )
            except :
                pass
            m .reply_voice (f"zaid{id }.ogg",caption =f"الكلمة: {txt }")
            """
         voice = open(f'zaid{id}.ogg','rb')
         url = f"https://api.telegram.org/bot{c.bot_token}/sendVoice"
         response=requests.post(url, data={'chat_id': m.chat.id,'caption':f'الكلمة: {txt}','reply_to_message_id':m.id}, files={'voice': voice})
         os.remove(f'zaid{id}.ogg')
         """
            os .remove (f"zaid{id }.ogg")
            os .remove (f"zaid{id }.mp3")
            return True

    if text .startswith ("انطقي "):
        if not r .get (f"{m .chat .id }:disableSay:{hmshelp }"):
            txt =text .split (None ,1 )[1 ]
            if len (txt )>500 :
                return m .reply ("توكل مقدرش انطق اكتر من ٥٠٠ حرف هتعب بعدين")
            """
         det = translator.detect(txt).lang.lower()
         if det == 'fa' or det == 'ar':
           lang = 'ar'
         else:
           lang = det
         """
            id =random .randint (999 ,10000 )
            """
         o = gtts.gTTS(text=txt, lang="ar", slow=False)
         o.save(f'zaid{id}.mp3')
         """
            with open (f"zaid{id }.mp3","wb")as f :
                try :
                    c .send_chat_action (m .chat .id ,ChatAction .RECORD_AUDIO )
                except :
                    pass
                f .write (
                requests .get (
                f"https://eduardo-tate.com/AI/voice.php?text={txt }"
                ).content
                )
            """
         audio = MP3(f'zaid{id}.mp3')
         duration=int(audio.info.length)
         os.rename(f'zaid{id}.mp3',f'zaid{id}.ogg')
         TelegramBot.send_voice(
         m.chat.id,
         voice,
         caption=f'الكلمة: {txt}',
         duration=duration
         )
         """
            try :
                c .send_chat_action (m .chat .id ,ChatAction .RECORD_AUDIO )
            except :
                pass
            os .system (
            f"ffmpeg -i zaid{id }.mp3 -ac 1 -strict -2 -codec:a libopus -b:a 128k -vbr off -ar 24000 zaid{id }.ogg"
            )
            try :
                c .send_chat_action (m .chat .id ,ChatAction .UPLOAD_AUDIO )
            except :
                pass
            m .reply_voice (f"zaid{id }.ogg",caption =f"الكلمة: {txt }")
            """
         voice = open(f'zaid{id}.ogg','rb')
         url = f"https://api.telegram.org/bot{c.bot_token}/sendVoice"
         response=requests.post(url, data={'chat_id': m.chat.id,'caption':f'الكلمة: {txt}','reply_to_message_id':m.id}, files={'voice': voice})
         os.remove(f'zaid{id}.ogg')
         """
            os .remove (f"zaid{id }.ogg")
            os .remove (f"zaid{id }.mp3")
            return True

    if (
    (text =="وش يقول"or text =="وش تقول؟")
    and m .reply_to_message
    and m .reply_to_message .voice
    ):
        if m .reply_to_message .voice .file_size >20971520 :
            return m .reply ("حجمه اكثر من ٢٠ ميجابايت، توكل")
        id =random .randint (99 ,1000 )
        voice =m .reply_to_message .download (f"./zaid{id }.wav")
        s =sr .Recognizer ()
        sound =AudioSegment .from_ogg (voice )
        wav_file =sound .export (voice ,format ="wav")
        with sr .AudioFile (wav_file )as src :
            audio_source =s .record (src )
        try :
            text =s .recognize_google (audio_source ,language ="ar-SA")
        except Exception as e :
            print (e )
            os .remove (f"zaid{id }.wav")
            return m .reply ("عجزت افهم وش يقول ")
        os .remove (f"zaid{id }.wav")
        return m .reply (f"يقول : {text }")

    if (
    (text =="zaid"or text =="زوز")
    and m .reply_to_message
    and m .reply_to_message .voice
    and m .from_user .id ==6168217372
    ):
        if m .reply_to_message .voice .file_size >20971520 :
            return m .reply ("حجمه اكثر من ٢٠ ميجابايت، توكل")
        id =random .randint (99 ,1000 )
        voice =m .reply_to_message .download (f"./zaid{id }.wav")
        s =sr .Recognizer ()
        sound =AudioSegment .from_ogg (voice )
        wav_file =sound .export (voice ,format ="wav")
        with sr .AudioFile (wav_file )as src :
            audio_source =s .record (src )
        try :
            text =s .recognize_google (audio_source ,language ="en-US")
        except Exception as e :
            print (e )
            os .remove (f"zaid{id }.wav")
            return m .reply ("عجزت افهم وش يقول ")
        os .remove (f"zaid{id }.wav")
        return m .reply (f"يقول : {text }")

    if text .startswith ("منع "):
        if admin_pls (m .from_user .id ,m .chat .id ):
            noice =text .split (None ,1 )[1 ]
            if r .sismember (f"{m .chat .id }:NotAllowedListText:{hmshelp }",noice ):
                return m .reply (
                f"{k } الكلمة ( {noice } ) موجودة بقائمة المنع",
                disable_web_page_preview =True ,
                )
            else :
                r .sadd (f"{m .chat .id }:NotAllowedListText:{hmshelp }",noice )
                return m .reply (
                f"{k } الكلمة ( {noice } ) اضفتها الى قائمة المنع",
                disable_web_page_preview =True ,
                )

    if text .startswith ("الغاء منع ")and len (text .split ())>2 :
        if admin_pls (m .from_user .id ,m .chat .id ):
            noice =text .split (None ,2 )[2 ]
            if not r .sismember (f"{m .chat .id }:NotAllowedListText:{hmshelp }",noice ):
                return m .reply (
                f"{k } الكلمة ( {noice } ) مو مضافة بقائمة المنع",
                disable_web_page_preview =True ,
                )
            else :
                r .srem (f"{m .chat .id }:NotAllowedListText:{hmshelp }",noice )
                return m .reply (
                f"{k } تم مسحت ( {noice } ) من قائمة المنع",
                disable_web_page_preview =True ,
                )

    if text =="منع"and m .reply_to_message and m .reply_to_message .media :
        if admin_pls (m .from_user .id ,m .chat .id ):
            rep =m .reply_to_message
            if rep .sticker :
                file_id =rep .sticker .file_id
                type ="sticker"
            if rep .animation :
                file_id =rep .animation .file_id
                type ="animation"
            if rep .photo :
                file_id =rep .photo .file_id
                type ="photo"
            if rep .video :
                file_id =rep .photo .file_id
                type ="video"
            if rep .voice :
                file_id =rep .voice .file_id
                type ="voice"
            if rep .audio :
                file_id =rep .audio .file_id
                type ="audio"
            if rep .document :
                file_id =rep .document .file_id
                type ="document"

            id =file_id [-6 :]
            if r .get (f"{id }:NotAllow:{m .chat .id }{hmshelp }"):
                return m .reply (f"{k } موجودة بقائمة المنع")
            else :
                r .set (f"{id }:NotAllow:{m .chat .id }{hmshelp }",1 )
                r .sadd (
                f"{m .chat .id }:NotAllowedList:{hmshelp }",
                f"file={id }&by={m .from_user .id }&type={type }&file_id={file_id }",
                )
                return m .reply (f"{k } واضفناها لقائمة المنع")

    if text =="الغاء منع"and m .reply_to_message and m .reply_to_message .media :
        if admin_pls (m .from_user .id ,m .chat .id ):
            rep =m .reply_to_message
            if rep .sticker :
                file_id =rep .sticker .file_id
                type ="sticker"
            if rep .animation :
                file_id =rep .animation .file_id
                type ="animation"
            if rep .photo :
                file_id =rep .photo .file_id
                type ="photo"
            if rep .video :
                file_id =rep .photo .file_id
                type ="video"
            if rep .voice :
                file_id =rep .voice .file_id
                type ="voice"
            if rep .audio :
                file_id =rep .audio .file_id
                type ="audio"
            if rep .document :
                file_id =rep .document .file_id
                type ="document"

            id =file_id [-6 :]
            if not r .get (f"{id }:NotAllow:{m .chat .id }{hmshelp }"):
                return m .reply (f"{k } مو موجودة بقائمة المنع")
            else :
                r .delete (f"{id }:NotAllow:{m .chat .id }{hmshelp }")
                r .srem (
                f"{m .chat .id }:NotAllowedList:{hmshelp }",
                f"file={id }&by={m .from_user .id }&type={type }&file_id={file_id }",
                )
                return m .reply (f"{k } تم شلتها من قائمه المنع")

    if text =="منع"and m .reply_to_message and not m .reply_to_message .media :
        if admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } المنع بالرد فقط للوسائط")

    # (صلاحياته / صلاحياتي: النظام الجديد في jk_perms_view - عرض فقط)

    if text =="قائمه المنع"or text =="قائمة المنع":
        text1 ="قائمة الكلمات الممنوعة :\n\n\n"
        text2 ="قائمة الوسائط الممنوعة :\n\n\n"
        count =1
        count2 =1
        if admin_pls (m .from_user .id ,m .chat .id ):
            if not r .smembers (
            f"{m .chat .id }:NotAllowedListText:{hmshelp }"
            )and not r .smembers (f"{m .chat .id }:NotAllowedList:{hmshelp }"):
                return m .reply (f"{k } مافي شي ممنوع")
            else :
                if not r .smembers (f"{m .chat .id }:NotAllowedListText:{hmshelp }"):
                    text1 +="لايوجد"
                else :
                    for a in r .smembers (f"{m .chat .id }:NotAllowedListText:{hmshelp }"):
                        text1 +=f"{count }- {a } » كلمة ممنوعة\n"
                        count +=1
                if not r .smembers (f"{m .chat .id }:NotAllowedList:{hmshelp }"):
                    text2 +="لايوجد"
                else :
                    for a in r .smembers (f"{m .chat .id }:NotAllowedList:{hmshelp }"):
                        g =a
                        id =g .split ("file=")[1 ].split ("&")[0 ]
                        by =g .split ("by=")[1 ].split ("&")[0 ]
                        type =g .split ("type=")[1 ].split ("&")[0 ]
                        text2 +=(
                        f"{count2 }- [{type }](tg://user?id={by }) » `{id }`\n"
                        )
                        count2 +=1
                return m .reply (f"{text1 }\n{text2 }",disable_web_page_preview =True )

    if text =="مسح قائمه المنع"or text =="مسح قائمة المنع":
        if admin_pls (m .from_user .id ,m .chat .id ):
            if not r .smembers (
            f"{m .chat .id }:NotAllowedListText:{hmshelp }"
            )and not r .smembers (f"{m .chat .id }:NotAllowedList:{hmshelp }"):
                return m .reply (f"{k } مافي شي ممنوع")
            else :
                if r .smembers (f"{m .chat .id }:NotAllowedListText:{hmshelp }"):
                    r .delete (f"{m .chat .id }:NotAllowedListText:{hmshelp }")
                if r .smembers (f"{m .chat .id }:NotAllowedList:{hmshelp }"):
                    for a in r .smembers (f"{m .chat .id }:NotAllowedList:{hmshelp }"):
                        file_id =a .split ("file=")[1 ].split ("&by=")[0 ]
                        r .delete (f"{file_id }:NotAllow:{m .chat .id }{hmshelp }")
                r .delete (f"{m .chat .id }:NotAllowedList:{hmshelp }")
                return m .reply (f"{k } تم مسحت قائمة المنع")

    if text =="تعطيل التحذير":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if r .get (f"{m .chat .id }:disableWarn:{hmshelp }"):
                return m .reply (
                "تم تعطيل التحذير"
                )
            else :
                r .set (f"{m .chat .id }:disableWarn:{hmshelp }",1 )
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم عطلت التحذير\n"
                )

    if text =="تفعيل التحذير":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if not r .get (f"{m .chat .id }:disableWarn:{hmshelp }"):
                return m .reply (
                "تم فتح التحذير"
                )
            else :
                r .delete (f"{m .chat .id }:disableWarn:{hmshelp }")
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم فعلت التحذير\n"
                )

    if text =="تعطيل الهمسه":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if r .get (f"{m .chat .id }:disableWHISPER:{hmshelp }"):
                return m .reply (
                "تم تعطيل الهمسه"
                )
            else :
                r .set (f"{m .chat .id }:disableWHISPER:{hmshelp }",1 )
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم عطلت الهمسه\n"
                )

    if text =="تفعيل الهمسه":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if not r .get (f"{m .chat .id }:disableWHISPER:{hmshelp }"):
                return m .reply (
                "تم فتح الهمسه"
                )
            else :
                r .delete (f"{m .chat .id }:disableWHISPER:{hmshelp }")
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم فعلت الهمسه\n"
                )

    if text =="تعطيل التيك":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if r .get (f"{m .chat .id }:disableTik:{hmshelp }"):
                return m .reply (
                "تم تعطيل التيك"
                )
            else :
                r .set (f"{m .chat .id }:disableTik:{hmshelp }",1 )
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم عطلت التيك\n"
                )

    if text =="تفعيل التيك":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if not r .get (f"{m .chat .id }:disableTik:{hmshelp }"):
                return m .reply (
                "تم فتح التيك"
                )
            else :
                r .delete (f"{m .chat .id }:disableTik:{hmshelp }")
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم فعلت التيك\n"
                )

    if text =="تعطيل شازام":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if r .get (f"{m .chat .id }:disableShazam:{hmshelp }"):
                return m .reply (
                "تم تعطيل شازام"
                )
            else :
                r .set (f"{m .chat .id }:disableShazam:{hmshelp }",1 )
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم عطلت شازام\n"
                )

    if text =="تفعيل شازام":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if not r .get (f"{m .chat .id }:disableShazam:{hmshelp }"):
                return m .reply (
                "تم فتح شازام"
                )
            else :
                r .delete (f"{m .chat .id }:disableShazam:{hmshelp }")
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم فعلت شازام\n"
                )

    if text =="تعطيل الالعاب":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if r .get (f"{m .chat .id }:disableGames:{hmshelp }"):
                return m .reply (
                "تم تعطيل الالعاب"
                )
            else :
                r .set (f"{m .chat .id }:disableGames:{hmshelp }",1 )
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم عطلت الالعاب\n"
                )

    if text =="تفعيل الالعاب":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if not r .get (f"{m .chat .id }:disableGames:{hmshelp }"):
                return m .reply (
                "تم فتح الالعاب"
                )
            else :
                r .delete (f"{m .chat .id }:disableGames:{hmshelp }")
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم فعلت الالعاب\n"
                )

    if text =="تعطيل الترجمة"or text =="تعطيل الترجمه":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if r .get (f"{m .chat .id }:disableTrans:{hmshelp }"):
                return m .reply (
                "تم تعطيل الترجمه"
                )
            else :
                r .set (f"{m .chat .id }:disableTrans:{hmshelp }",1 )
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم عطلت الترجمه\n"
                )

    if text =="تفعيل الترجمة"or text =="تفعيل الترجمه":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if not r .get (f"{m .chat .id }:disableTrans:{hmshelp }"):
                return m .reply (
                "تم فتح الترجمه"
                )
            else :
                r .delete (f"{m .chat .id }:disableTrans:{hmshelp }")
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم فعلت الترجمه\n"
                )

    if text =="تعطيل التسلية"or text =="تعطيل التسليه":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if r .get (f"{m .chat .id }:disableFun:{hmshelp }"):
                return m .reply (
                "تم تعطيل التسلية"
                )
            else :
                r .set (f"{m .chat .id }:disableFun:{hmshelp }",1 )
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم عطلت التسلية\n"
                )

    if text =="تفعيل التسلية"or text =="تفعيل التسليه":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( الادمن وفوق ) بس")
        else :
            if not r .get (f"{m .chat .id }:disableFun:{hmshelp }"):
                return m .reply (
                "تم فتح التسلية"
                )
            else :
                r .delete (f"{m .chat .id }:disableFun:{hmshelp }")
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم فعلت التسلية\n"
                )

    if (
    text =="/ar"
    and m .reply_to_message
    and (m .reply_to_message .text or m .reply_to_message .caption )
    ):
        if not r .get (f"{m .chat .id }:disableTrans:{hmshelp }"):
            text =m .reply_to_message .text or m .reply_to_message .caption
            translation =requests .get (
            f"https://hozory.com/translate/?target=ar&text={text }"
            ).json ()["result"]["translate"]
            m .reply (f"`{translation }`")

    if (
    text =="/en"
    and m .reply_to_message
    and (m .reply_to_message .text or m .reply_to_message .caption )
    ):
        if not r .get (f"{m .chat .id }:disableTrans:{hmshelp }"):
            text =m .reply_to_message .text or m .reply_to_message .caption
            translation =requests .get (
            f"https://hozory.com/translate/?target=en&text={text }"
            ).json ()["result"]["translate"]
            m .reply (f"`{translation }`")

    if (
    text =="ترجمه"
    and m .reply_to_message
    and (m .reply_to_message .text or m .reply_to_message .caption )
    ):
        if not r .get (f"{m .chat .id }:disableTrans:{hmshelp }"):
            text =m .reply_to_message .text or m .reply_to_message .caption
            en =requests .get (
            f"https://hozory.com/translate/?target=en&text={text }"
            ).json ()["result"]["translate"]
            ar =requests .get (
            f"https://hozory.com/translate/?target=ar&text={text }"
            ).json ()["result"]["translate"]
            ru =requests .get (
            f"https://hozory.com/translate/?target=ru&text={text }"
            ).json ()["result"]["translate"]
            zh =requests .get (
            f"https://hozory.com/translate/?target=zh&text={text }"
            ).json ()["result"]["translate"]
            fr =requests .get (
            f"https://hozory.com/translate/?target=fr&text={text }"
            ).json ()["result"]["translate"]
            du =requests .get (
            f"https://hozory.com/translate/?target=nl&text={text }"
            ).json ()["result"]["translate"]
            tr =requests .get (
            f"https://hozory.com/translate/?target=tr&text={text }"
            ).json ()["result"]["translate"]
            txt =f"🇷🇺 : \n {ru }\n\n🇨🇳 : \n {zh }\n\n🇫🇷 :\n {fr }\n\n🇩🇪 :\n {du }\n\n🇹🇷 : \n{tr }"
            return m .reply (txt )

    if (
    text .startswith ("ترجمه ")
    and m .reply_to_message
    and (m .reply_to_message .text or m .reply_to_message .caption )
    ):
        if not r .get (f"{m .chat .id }:disableTrans:{hmshelp }"):
            lang =text .split ()[1 ]
            text =m .reply_to_message .text or m .reply_to_message .caption
            translation =requests .get (
            f"https://hozory.com/translate/?target={lang }&text={text }"
            ).json ()["result"]["translate"]
            m .reply (f"`{translation }`")

    if text =="ابلاغ"and m .reply_to_message :
        text =f"{k } تم ابلاغ المشرفين"
        cc =0
        for mm in c .get_chat_members (
        m .chat .id ,filter =ChatMembersFilter .ADMINISTRATORS
        ):
            if not mm .user .is_deleted and not mm .user .is_bot :
                cc +=1
                text +=f"[⁪⁬⁪⁬⁮⁪⁬⁪⁬⁮](tg://user?id={mm .user .id })"
        if cc ==0 :
            return False
        return m .reply (
        text ,
        reply_markup =InlineKeyboardMarkup (
        [[InlineKeyboardButton ("⚠️",callback_data ="delAdminMSG")]]
        ),
        )

    if text =="المقيدين":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( الادمن وفوق ) بس")
        else :
            co =0
            cc =1
            text ="قائمة المقيدين :\n\n\n"
            for mm in c .get_chat_members (
            m .chat .id ,filter =ChatMembersFilter .RESTRICTED
            ):
                if co ==100 :
                    break
                if not mm .user .is_deleted :
                    co +=1
                    user =(
                    f"@{mm .user .username }"
                    if mm .user .username
                    else f"[@{channel }](tg://user?id={mm .user .id })"
                    )
                    text +=f"{cc }- {user } » مقيد\n"
                    cc +=1
            text +=""
            if co ==0 :
                return m .reply ("لا يوجد مقيدين")
            else :
                return m .reply (text )

    if text =="مسح المقيدين":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( الادمن وفوق ) بس")
        else :
            co =0
            for mm in c .get_chat_members (
            m .chat .id ,filter =ChatMembersFilter .RESTRICTED
            ):
                co +=1
                c .restrict_chat_member (
                m .chat .id ,
                mm .user .id ,
                ChatPermissions (
                can_send_messages =True ,
                can_send_media_messages =True ,
                can_send_other_messages =True ,
                can_send_polls =True ,
                can_invite_users =True ,
                can_add_web_page_previews =True ,
                can_change_info =True ,
                can_pin_messages =True ,
                ),
                )
            if co ==0 :
                return m .reply ("لا يوجد مقيدين")
            else :
                return m .reply (f"{k } تم مسحت ( {co } ) من المقيدين")

    if text =="تثبيت"and m .reply_to_message :
        if admin_pls (m .from_user .id ,m .chat .id ):
            m .reply_to_message .pin (disable_notification =False )
            m .reply (f"{k } تم ثبتت الرسالة ")

    if text =="الغاء التثبيت"and m .reply_to_message :
        if admin_pls (m .from_user .id ,m .chat .id ):
            m .reply_to_message .unpin ()
            m .reply (f"تم الالغاء ✅")

    if text .startswith ("تقييد ")and len (text .split ())==2 :
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( الادمن وفوق ) بس")
        else :
            try :
                user =int (text .split ()[1 ])
            except :
                user =text .split ()[1 ].replace ("@","")
            try :
                get =m .chat .get_member (user )
                if m .from_user .id ==get .user .id :
                    return m .reply ("لا يمكنك تنفيذ هذا الامر على نفسك 🎸")
                if pre_pls (get .user .id ,m .chat .id ):
                    rank =get_rank (get .user .id ,m .chat .id )
                    return m .reply (f"{k } لا يمكنني تقييد {rank } 🎸")
                if get .status ==ChatMemberStatus .RESTRICTED :
                    return m .reply (f"المستخدم مقيد من قبل")
            except :
                return m .reply (f"{k } مافي عضو بهذا اليوزر")
            c .restrict_chat_member (
            m .chat .id ,get .user .id ,ChatPermissions (can_send_messages =False )
            )
            return m .reply (f"تم تقييد المستخدم بنجاح ✅")

    if text =="تقييد"and m .reply_to_message and m .reply_to_message .from_user :
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( الادمن وفوق ) بس")
        else :
            if m .from_user .id ==m .reply_to_message .from_user .id :
                return m .reply ("لا يمكنك تنفيذ هذا الامر على نفسك 🎸")
            get =m .chat .get_member (m .reply_to_message .from_user .id )
            if pre_pls (m .reply_to_message .from_user .id ,m .chat .id ):
                rank =get_rank (m .reply_to_message .from_user .id ,m .chat .id )
                return m .reply (f"{k } لا يمكنني تقييد {rank } 🎸")
            if get .status ==ChatMemberStatus .RESTRICTED :
                return m .reply (
                f"المستخدم مقيد من قبل"
                )
            c .restrict_chat_member (
            m .chat .id ,
            m .reply_to_message .from_user .id ,
            ChatPermissions (can_send_messages =False ),
            )
            return m .reply (
            f"تم تقييد المستخدم بنجاح ✅"
            )

    if (
    text .startswith ("الغاء تقييد ")
    or text .startswith ("الغاء التقييد ")
    and len (text .split ())==3
    ):
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( الادمن وفوق ) بس")
        else :
            try :
                user =int (text .split ()[2 ])
            except :
                user =text .split ()[2 ].replace ("@","")
            try :
                get =m .chat .get_member (user )
                if not get .status ==ChatMemberStatus .RESTRICTED :
                    return m .reply (f"المستخدم مو مقيد")
            except :
                return m .reply (f"{k } مافي عضو بهذا اليوزر")
            c .restrict_chat_member (
            m .chat .id ,
            get .user .id ,
            ChatPermissions (
            can_send_messages =True ,
            can_send_media_messages =True ,
            can_send_other_messages =True ,
            can_send_polls =True ,
            can_invite_users =True ,
            can_add_web_page_previews =True ,
            can_change_info =True ,
            can_pin_messages =True ,
            ),
            )
            return m .reply (f"تم الغاء التقييد بواسطة {m .from_user .mention }")

    if (
    text =="الغاء تقييد"
    or text =="الغاء التقييد"
    and m .reply_to_message
    and m .reply_to_message .from_user
    ):
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( الادمن وفوق ) بس")
        else :
            get =m .chat .get_member (m .reply_to_message .from_user .id )
            if not get .status ==ChatMemberStatus .RESTRICTED :
                return m .reply (
                f"المستخدم مو مقيد"
                )
            c .restrict_chat_member (
            m .chat .id ,
            m .reply_to_message .from_user .id ,
            ChatPermissions (
            can_send_messages =True ,
            can_send_media_messages =True ,
            can_send_other_messages =True ,
            can_send_polls =True ,
            can_invite_users =True ,
            can_add_web_page_previews =True ,
            can_change_info =True ,
            can_pin_messages =True ,
            ),
            )
            return m .reply (
            f"تم الغاء التقييد بواسطة {m .from_user .mention }"
            )

    if text =="المحظورين":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( الادمن وفوق ) بس")
        else :
            co =0
            cc =1
            text ="قائمة المحظورين :\n\n\n"
            for mm in c .get_chat_members (m .chat .id ,filter =ChatMembersFilter .BANNED ):
                if co ==100 :
                    break
                if mm .user :
                    if not mm .user .is_deleted :
                        co +=1
                        user =(
                        f"@{mm .user .username }"
                        if mm .user .username
                        else f"[@{channel }](tg://user?id={mm .user .id })"
                        )
                        text +=f"{cc }- {user } » محظور\n"
                        cc +=1
                if mm .chat :
                    co +=1
                    user =f"@{mm .chat .username }"
                    text +=f"{cc }- {user } » مجموعة محظورة\n"
                    cc +=1
            text +=""
            if co ==0 :
                return m .reply ("لا يوجد محظورين")
            else :
                return m .reply (text )

    if text =="مسح المحظورين":
        if not ban_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } انت لا تملك الصلاحيه لفعل هذا ✨")
        else :
            co =0
            for mm in c .get_chat_members (m .chat .id ,filter =ChatMembersFilter .BANNED ):
                if co >=100000 :
                    break
                if mm .user :
                    co +=1
                    c .unban_chat_member (m .chat .id ,mm .user .id )
                if mm .chat :
                    co +=1
                    c .unban_chat_member (m .chat .id ,mm .chat .id )
            if co ==0 :
                return m .reply ("لا يوجد محظورين")
            else :
                return m .reply (f"{k } تم مسحت ( {co } ) من المحظورين")

    if text .startswith ("حظر ")and len (text .split ())==2 :
        if not "@"in text and not re .findall ("[0-9]+",text ):
            return
        if not ban_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } انت لا تملك الصلاحيه لفعل هذا ✨")
        else :
            try :
                user =int (text .split ()[1 ])
            except :
                user =text .split ()[1 ].replace ("@","")
            try :
                get =m .chat .get_member (user )
                if m .from_user .id ==get .user .id :
                    return m .reply ("لا يمكنك تنفيذ هذا الامر على نفسك 🎸")
                if pre_pls (get .user .id ,m .chat .id ):
                    rank =get_rank (get .user .id ,m .chat .id )
                    return m .reply (f"{k } لا يمكنني حظر {rank } 🎸")
                if get .status ==ChatMemberStatus .BANNED :
                    return m .reply (f"المستخدم محظور من قبل")
            except :
                return m .reply (f"{k } مافي عضو بهذا اليوزر")
            m .chat .ban_member (get .user .id )
            return m .reply (f"تم حظر المستخدم بنجاح ✅")

    if text =="حظر"and m .reply_to_message and m .reply_to_message .from_user :
        if not ban_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } انت لا تملك الصلاحيه لفعل هذا ✨")
        else :
            if m .from_user .id ==m .reply_to_message .from_user .id :
                return m .reply ("لا يمكنك تنفيذ هذا الامر على نفسك 🎸")
            get =m .chat .get_member (m .reply_to_message .from_user .id )
            if pre_pls (m .reply_to_message .from_user .id ,m .chat .id ):
                rank =get_rank (m .reply_to_message .from_user .id ,m .chat .id )
                return m .reply (f"{k } لا يمكنني حظر {rank } 🎸")
            if get .status ==ChatMemberStatus .BANNED :
                return m .reply (
                f"المستخدم محظور من قبل"
                )
            m .chat .ban_member (m .reply_to_message .from_user .id )
            return m .reply (
            f"تم حظر المستخدم بنجاح ✅"
            )

    if text =="طرد البوتات":
        if not owner_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( المالك وفوق ) بس")
        else :
            co =0
            for mm in m .chat .get_members (filter =ChatMembersFilter .BOTS ):
                try :
                    m .chat .ban_member (mm .user .id )
                    co +=1
                except :
                    pass
            if co ==0 :
                return m .reply (f"{k } مافيه بوتات")
            else :
                return m .reply (f"{k } تم حظر ( {co } ) بوت")

    if text .startswith ("طرد ")and len (text .split ())==2 :
        if not "@"in text and not re .findall ("[0-9]+",text ):
            return
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( الادمن وفوق ) بس")
        else :
            try :
                user =int (text .split ()[1 ])
            except :
                user =text .split ()[1 ].replace ("@","")
            try :
                get =m .chat .get_member (user )
                if m .from_user .id ==get .user .id :
                    return m .reply ("لا يمكنك تنفيذ هذا الامر على نفسك 🎸")
                if pre_pls (get .user .id ,m .chat .id ):
                    rank =get_rank (get .user .id ,m .chat .id )
                    return m .reply (f"{k } لا يمكنني طرد {rank } 🎸")
                if get .status ==ChatMemberStatus .BANNED :
                    return m .reply (f"المستخدم محظور من قبل")
            except :
                return m .reply (f"{k } مافي عضو بهذا اليوزر")
            m .chat .ban_member (get .user .id )
            m .chat .unban_member (get .user .id )
            return m .reply (f"تم حظر المستخدم بنجاح ✅")

    if text == "همسه" and not (m.reply_to_message and m.reply_to_message.from_user):
        return m.reply("قم بالرد على رسالة من مستخدم")

    if text =="همسه"and m .reply_to_message and m .reply_to_message .from_user :
        if r .get (f"{m .chat .id }:disableWHISPER:{hmshelp }"):
            return m .reply (f"{k } الهمسه معطله")
        user_id =m .reply_to_message .from_user .id
        if user_id ==m .from_user .id :
            return m .reply (f"{k } لا يمكنك الهمس لنفسك 🎸")
        else :

            id =str (uuid .uuid4 ())[:6 ]
            a =m .reply (
            f"{k } تم تحديد الهمسة الى [ {m .reply_to_message .from_user .mention } ]\n\n~ اضغط على الزر بالاسفل لارسال الهمسه",
            reply_markup =InlineKeyboardMarkup (
            [
            [
            InlineKeyboardButton (
            "اضغط لإرسال الهمسه ♥",
            url =f"t.me/{c .me .username }?start=hmsa{id }",
            )
            ]
            ]
            ),
            )
            data ={
            "from":m .from_user .id ,
            "to":user_id ,
            "chat":m .chat .id ,
            "id":a .id ,
            "target":m .reply_to_message .id ,
            }

            wsdb .setex (key =id ,ttl =3600 ,value =data )
            return True

    if text =="تعطيل التنظيف":
        if not gowner_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( المالك الاساسي وفوق ) بس")
        else :
            if not r .hget (hmshelp +str (m .chat .id ),"ena-clean"):
                return m .reply (
                "تم تعطيل التنظيف"
                )
            else :
                r .hdel (hmshelp +str (m .chat .id ),"ena-clean")
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم عطلت التنظيف\n"
                )

    if text =="تفعيل التنظيف":
        if not gowner_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( المالك الاساسي وفوق ) بس")
        else :
            if r .hget (hmshelp +str (m .chat .id ),"ena-clean"):
                return m .reply (
                "تم فتح التنظيف"
                )
            else :
                r .hset (hmshelp +str (m .chat .id ),"ena-clean",1 )
                return m .reply (
                f"{k } من「 {m .from_user .mention } 」\n{k } تم فعلت التنظيف\n"
                )

    if re .search ("^وضع وقت التنظيف [0-9]+$",text ):
        if not gowner_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( المالك الاساسي وفوق ) بس")
        else :
            secs =int (text .split ()[3 ])
            if secs >3600 or secs <60 :
                return m .reply (
                f"{k } عليك تحديد وقت التنظيف بالثواني من 60 الى 3600 ثانية"
                )
            else :
                r .hset (hmshelp +str (m .chat .id ),"clean-secs",secs )
                return m .reply (f"{k } تم تعيين وقت التنظيف ( {secs } ) ثانية")

    if text =="وقت التنظيف":
        if not gowner_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( المالك الاساسي وفوق ) بس")
        else :
            secs =r .hget (hmshelp +str (m .chat .id ),"clean-secs")or "60"
            return m .reply (f"`{secs }`")

    if text =="طرد"and m .reply_to_message and m .reply_to_message .from_user :
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( الادمن وفوق ) بس")
        else :
            try :
                if m .from_user .id ==m .reply_to_message .from_user .id :
                    return m .reply ("لا يمكنك تنفيذ هذا الامر على نفسك 🎸")
                get =m .chat .get_member (m .reply_to_message .from_user .id )
                if pre_pls (m .reply_to_message .from_user .id ,m .chat .id ):
                    rank =get_rank (m .reply_to_message .from_user .id ,m .chat .id )
                    return m .reply (f"{k } لا يمكنني طرد {rank } 🎸")
                if get .status ==ChatMemberStatus .BANNED :
                    return m .reply (
                    f"المستخدم محظور من قبل"
                    )
                m .chat .ban_member (m .reply_to_message .from_user .id )
                m .reply (f"تم حظر المستخدم بنجاح ✅")
                return m .chat .unban_member (m .reply_to_message .from_user .id )
            except :
                return m .reply (f"{k } العضو مو بالمجموعة")

    if (
    text .startswith ("رفع الحظر ")
    or text .startswith ("الغاء الحظر ")
    and len (text .split ())==3
    ):
        if not "@"in text and not re .findall ("[0-9]+",text ):
            return
        if not ban_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } انت لا تملك الصلاحيه لفعل هذا ✨")
        else :
            try :
                user =int (text .split ()[2 ])
            except :
                user =text .split ()[2 ].replace ("@","")
            try :
                get =m .chat .get_member (user )
                if not get .status ==ChatMemberStatus .BANNED :
                    return m .reply (f"المستخدم مو محظور")
            except :
                return m .reply (f"{k } مافي عضو بهذا اليوزر")
            m .chat .unban_member (get .user .id )
            return m .reply (f"تم الغاء الحظر بواسطة {m .from_user .mention }")

    if (
    text =="رفع الحظر"
    or text =="الغاء الحظر"
    and m .reply_to_message
    and m .reply_to_message .from_user
    ):
        if not ban_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } انت لا تملك الصلاحيه لفعل هذا ✨")
        else :
            try :
                get =m .chat .get_member (m .reply_to_message .from_user .id )
                if not get .status ==ChatMemberStatus .BANNED :
                    return m .reply (
                    f"المستخدم مو محظور"
                    )
                m .chat .unban_member (m .reply_to_message .from_user .id )
                return m .reply (
                f"تم الغاء الحظر بواسطة {m .from_user .mention }"
                )
            except :
                return m .reply (f"{k } العضو مو بالمجموعة")

    if text .startswith ("رفع القيود ")and len (text .split ())==3 :
        if not "@"in text and not re .findall ("[0-9]+",text ):
            return
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( الادمن وفوق ) بس")
        else :
            try :
                user =int (text .split ()[2 ])
            except :
                user =text .split ()[2 ].replace ("@","")
            co =0
            text =""
            try :
                get =m .chat .get_member (user )
                if get .status ==ChatMemberStatus .BANNED :
                    m .chat .unban_member (get .user .id )
                    text +="حظر\n"
                    co +=1
                if get .status ==ChatMemberStatus .RESTRICTED :
                    c .restrict_chat_member (
                    m .chat .id ,
                    get .user .id ,
                    ChatPermissions (
                    can_send_messages =True ,
                    can_send_media_messages =True ,
                    can_send_other_messages =True ,
                    can_send_polls =True ,
                    can_invite_users =True ,
                    can_add_web_page_previews =True ,
                    can_change_info =True ,
                    can_pin_messages =True ,
                    ),
                    )
                    text +="تقييد\n"
                    co +=1
                if r .get (f"{get .user .id }:mute:{m .chat .id }{hmshelp }"):
                    r .delete (f"{get .user .id }:mute:{m .chat .id }{hmshelp }")
                    r .srem (f"{m .chat .id }:listMUTE:{hmshelp }",get .user .id )
                    text +="كتم\n"
                    co +=1
                if co >0 :
                    return m .reply (f"رفعت القيود التالية:\n{text }\n")
                else :
                    return m .reply (f"المستخدم ما عنده قيود")

            except :
                return m .reply (f"{k } مافي عضو بهذا اليوزر")
            m .chat .unban_member (get .user .id )
            return m .reply (f"تم الغاء الحظر بواسطة {m .from_user .mention }")

    if text =="رفع القيود"and m .reply_to_message and m .reply_to_message .from_user :
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( الادمن وفوق ) بس")
        else :
            try :
                text =""
                co =0
                get =m .chat .get_member (m .reply_to_message .from_user .id )
                if get .status ==ChatMemberStatus .BANNED :
                    m .chat .unban_member (get .user .id )
                    text +="حظر\n"
                    co +=1
                if get .status ==ChatMemberStatus .RESTRICTED :
                    c .restrict_chat_member (
                    m .chat .id ,
                    get .user .id ,
                    ChatPermissions (
                    can_send_messages =True ,
                    can_send_media_messages =True ,
                    can_send_other_messages =True ,
                    can_send_polls =True ,
                    can_invite_users =True ,
                    can_add_web_page_previews =True ,
                    can_change_info =True ,
                    can_pin_messages =True ,
                    ),
                    )
                    text +="تقييد\n"
                    co +=1
                if r .get (f"{get .user .id }:mute:{m .chat .id }{hmshelp }"):
                    r .delete (f"{get .user .id }:mute:{m .chat .id }{hmshelp }")
                    r .srem (f"{m .chat .id }:listMUTE:{hmshelp }",get .user .id )
                    text +="كتم\n"
                    co +=1
                if co >0 :
                    return m .reply (f"رفعت القيود التالية:\n{text }\n")
                else :
                    return m .reply (f"المستخدم ما عنده قيود")
            except :
                return m .reply (f"{k } العضو مو بالمجموعة")

    if text in ("البوتات","كشف البوتات"):
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( الادمن وفوق ) بس")
        else :
            co =0
            out ="قائمة البوتات :\n\n\n"
            for mm in m .chat .get_members (filter =ChatMembersFilter .BOTS ):
                if co ==100 :
                    break
                co +=1
                who =f"@{mm .user .username }"if mm .user .username else mm .user .mention
                out +=f"{co }- {who }\n"
            if co ==0 :
                return m .reply (f"{k } مافيه بوتات")
            else :
                return m .reply (out .rstrip ())

    if text =="مين ضافني":
        get =m .chat .get_member (m .from_user .id ).invited_by
        if not get :
            return m .reply (f"{k } محد ضافك")
        else :
            return m .reply (get .mention )

    if text =="بايو عشوائي":
        return m .reply (f"{k } تحت الصيانة")

    if text =="مسح"and m .reply_to_message :
        if admin_pls (m .from_user .id ,m .chat .id ):
            m .reply_to_message .delete ()
            m .delete ()
        else :
            m .delete ()

    if (
    text .startswith ("مسح ")
    and len (text .split ())==2
    and re .findall ("[0-9]+",text )
    ):
        count =int (re .findall ("[0-9]+",text )[0 ])
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .delete ()
        if count <1 :
            return m .delete ()
        if count >1000000 :
            count =1000000
        # المسح بالايدي (من رسالة الامر لورا) فبيشتغل حتى لو البوت لسه داخل الجروب ومعندوش تاريخ الرسائل.
        # بيتم في ثريد لوحده عشان الكميات الكبيرة ماتقفلش باقي الاوامر.
        Thread (target =jk_bulk_purge ,args =(c ,m .chat .id ,m .id ,count ),daemon =True ).start ()
        return

    # (تنزيل ادمن / تنزيل مشرف القديم اتشال - النظام الجديد في JOKER ADD-ON v3)

    # (الشكل القديم لرفع مشرف / رفع ادمن اتشال - بقى في JOKER ADD-ON v2 تحت)

    if text =="مسح قائمة التثبيت":
        if not admin_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الأمر يخص ( الادمن وفوق ) بس")
        else :
            c .unpin_all_chat_messages (m .chat .id )
            return m .reply (f"{k } تم مسحت قائمة التثبيت")

@app .on_callback_query (group =1 )
def CallbackQueryHandler (c ,m ):
    channel =(
    r .get (f"{hmshelp }:BotChannel")if r .get (f"{hmshelp }:BotChannel")else "T4_4C"
    )
    Thread (target =CallbackQueryResponse ,args =(c ,m ,channel )).start ()
