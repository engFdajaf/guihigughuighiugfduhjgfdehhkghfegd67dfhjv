# -*- coding: utf-8 -*-
"""Utility helpers and message parsing. Generated from the supplied bot source; loaded in manifest order."""

def get_creation_date (id :int )->str :
    if r .get (f'{id }:CreateDate'):
      return r .get (f'{id }:CreateDate')
    else :
      url ="https://restore-access.indream.app/regdate"
      headers ={
      "accept":"*/*",
      "content-type":"application/x-www-form-urlencoded",
      "user-agent":"Nicegram/92 CFNetwork/1390 Darwin/22.0.0",
      "x-api-key":"e758fb28-79be-4d1c-af6b-066633ded128",
      "accept-language":"en-US,en;q=0.9"
      }
      data ={"telegramId":id }
      res =requests .post (url ,headers =headers ,json =data )
      r .set (f'{id }:CreateDate',res .json ()['data']['date'].replace ('-','/'))
      return res .json ()['data']['date'].replace ('-','/')

API_URL ="https://atared.serv00.net/api/chatgpt3.5.php?text="

def clean_response (text ,lang ='ar'):
    replace_words =['chat gpt','chatgpt','gpt','open ai','openai','ai']
    bot_name =str(get_bot_name() or "البوت")
    for word in replace_words :
        text =re .sub (rf'(?i)\b{re .escape (word )}\b',bot_name,text )

    text =text .replace ('\\n','\n').replace ('**','').replace ('""','"').replace ('``','').replace ('###','').replace ('__','')
    return text

def is_admin_or_owner (client ,user_id ,chat_id ):
    try :
        member =client .get_chat_member (chat_id ,user_id )
        return member .status in (ChatMemberStatus .ADMINISTRATOR ,ChatMemberStatus .OWNER )
    except :
        return False

@app .on_message (filters .regex (rf"^{re .escape (get_bot_name())} (.*)")&filters .group )
def hams (client ,m :Message ):
    if not m.from_user or m.from_user.is_bot:
        return
    raw = (m.text or "").strip()
    name = (get_bot_name() or "").strip()
    text = raw[len(name):].strip() if name and raw.startswith(name) else ""
    if not text:
        return
    first = text.split()[0].lstrip("/!.#")
    if first in globals().get("JK_CMD_STARTERS", set()):
        return
    cid = m.chat.id
    if r.get(f"{cid}:srcRepliesOff:{hmshelp}") or not r.get(f"{cid}:enable:{hmshelp}"):
        return
    if not jk_claim_chat_reply(cid, m.id):
        return
    history = list(globals().get("JK_MEM", {}).get(cid, []))[-5:]
    context = "\n".join(f"{speaker}: {message}" for speaker, message in history)
    emotion = "غير واضح"
    for key, pattern in globals().get("JK_PATTERNS", []):
        if pattern.search(text):
            emotion = key
            break
    prompt = (f"سياق المحادثة القريب:\n{context}\n\n" if context else "")
    prompt += f"الشعور المحتمل للمستخدم: {emotion}.\nرسالة المستخدم التي تحتاج رداً: {text[:500]}"
    try:
        if jk_ai_on ():
            _o = jk_ai([{"role": "user", "content": prompt}],
                       system=jk_natural_persona(), max_tokens=120, temperature=0.55)
        else:
            _o = "اتفضل، أنا سامعك."
    except Exception :
        _o = None
    reply_text = jk_clean_chat_reply(_o) if _o else "مش قادر أرد عليك دلوقتي، جرّب تكلمني كمان شوية."
    sent = m.reply(reply_text, quote=True)
    try:
        jk_note_my_msg(cid, sent.id)
        JK_MEM.setdefault(cid, _dq(maxlen=10)).append((m.from_user.first_name or "عضو", text[:200]))
    except Exception:
        pass
    m.stop_propagation()

try :
    import speech_recognition as sr
except Exception :
    pass

try :
    from pydub import AudioSegment
except Exception :
    pass

try :
    from PIL import Image
except Exception :
    pass

from asyncio import run as RUN

try :
    from Python_ARQ import ARQ
except Exception :
    pass

from aiohttp import ClientSession

try :
    from mutagen .mp3 import MP3 as mutagenMP3
except Exception :
    pass

ARQ_API_KEY ="OZJRWV-SAURXD-PMBUKF-GMVSNS-ARQ"

ARQ_API_URL ="https://arq.hamker.dev"

list_UwU =[
"كس",
"كسمك",
"كسختك",
"عير",
"كسخالتك",
"خرا بالله",
"عير بالله",
"كسخواتكم",
"كحاب",
"مناويج",
"مناويج",
"كحبه",
"ابن الكحبه",
"فرخ",
"فروخ",
"طيزك",
"طيزختك",
"كسمك",
"يا ابن الخول",
"المتناك",
"شرموط",
"شرموطه",
"ابن الشرموطه",
"ابن الخول",
"ابن العرص",
"منايك",
"متناك",
"ابن المتناكه",
"زبك",
"عرص",
"زبي",
"خول",
"لبوه",
"لباوي",
"ابن اللبوه",
"منيوك",
"كسمكك",
"متناكه",
"يا عرص",
"يا خول",
"قحبه",
"القحبه",
"شراميط",
"العلق",
"العلوق",
"العلقه",
"كسمك",
"يا ابن الخول",
"المتناك",
"شرموط",
"شرموطه",
"ابن الشرموطه",
"ابن الخول",
"االمنيوك",
"كسمككك",
"الشرموطه",
"ابن العرث",
"ابن الحيضانه",
"زبك",
"خول",
"زبي",
"قاحب",
]

list_Shiaa =[
"يا علي",
"يا حسين",
"ياعلي",
"ياحسين",
"علي ولي الله",
"عليا ولي الله",
"عائشه زانيه",
"عائشة زانية",
"عائشة عاهرة",
"عائشه عاهره",
"خرب ربك",
"خرب الله",
"يلعن ربك",
"يلعن الله",
"يا عمر",
"ياعمر",
"يا محمد",
"يامحمد",
"زوجات الرسول",
"عير بالسنة",
"عير بالسنه",
"خرب السنه",
"خرا بالسنه",
"خرب السنة",
"خرا بالسنة",
"والحسين",
"والعباس",
"وعلي",
"والامام علي",
"ربنا علي",
"علي الله",
"الله علي",
"رب علي",
"علي رب",
]

"""
         r.get(f'{m.chat.id}:mute:{hmshelp}')
         r.get(f'{m.chat.id}:lockJoin:{hmshelp}')
         r.get(f'{m.chat.id}:lockChannels:{hmshelp}')
         r.get(f'{m.chat.id}:lockEdit:{hmshelp}')
         r.get(f'{m.chat.id}:lockEditM:{hmshelp}')
         r.get(f'{m.chat.id}:lockVoice:{hmshelp}')
         r.get(f'{m.chat.id}:lockVideo:{hmshelp}')
         r.get(f'{m.chat.id}:lockNot:{hmshelp}')
         r.get(f'{m.chat.id}:lockPhoto:{hmshelp}')
         r.get(f'{m.chat.id}:lockStickers:{hmshelp}')
         r.get(f'{m.chat.id}:lockAnimations:{hmshelp}')
         r.get(f'{m.chat.id}:lockFiles:{hmshelp}')
         r.get(f'{m.chat.id}:lockPersian:{hmshelp}')
         r.get(f'{m.chat.id}:lockHashtags:{hmshelp}')
         r.get(f'{m.chat.id}:lockMessages:{hmshelp}')
         r.get(f'{m.chat.id}:lockTags:{hmshelp}')
         r.get(f'{m.chat.id}:lockBots:{hmshelp}')
         r.get(f'{m.chat.id}:lockSpam:{hmshelp}')
         r.get(f'{m.chat.id}:lockInline:{hmshelp}')
         r.get(f'{m.chat.id}:lockAudios:{hmshelp}')
         r.get(f'{m.chat.id}:lockaddContacts:{hmshelp}')
"""

@app .on_message (filters .group ,group =-1111111111111 )
async def on_zbi (c :Client ,m :Message ):
    name =get_bot_name()
    text =m .text
    if text .startswith (f"{name } "):
        text =text .replace (f"{name } ","")
    if r .get (f"{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }"):
        text =r .get (f"{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }")
    if r .get (f"Custom:{hmshelp }&text={text }"):
        text =r .get (f"Custom:{hmshelp }&text={text }")

    if r .get (f"inDontCheck:{hmshelp }"):
        return m .continue_propagation ()

    if dev_pls (m .from_user .id ,m .chat .id ):
        return

    if (
    text .startswith ("تفعيل ")
    or text .startswith ("تعطيل ")
    or text .startswith ("قفل ")
    or text .startswith ("فتح ")
    or text =="ايدي"
    or text =="الاوامر"
    ):
        if False and r .get (f"forceChannel:{hmshelp }")and (
        not r .get (f"disableSubscribe:{hmshelp }")
        ):
            username =r .get (f"forceChannel:{hmshelp }").replace ("@","")
            not_member =False
            try :
                member =await c .get_chat_member (username ,m .from_user .id )
            except FloodWait :
                return m .continue_propagation ()
            except UserNotParticipant :
                await m .reply (
                f"- انضم للقناة ( @{username } ) لتستطيع استخدام اوامر البوت",
                reply_markup =InlineKeyboardMarkup (
                [
                [
                InlineKeyboardButton (
                "اضغط هنا",url ="https://t.me/"+username
                )
                ]
                ]
                ),
                )
                r .set (f"inDontCheck:{hmshelp }",1 ,ex =10 )
                return m .stop_propagation ()
            except Exception as e :
                print (e )
                return m .continue_propagation ()

            if member .status in {
            enums .ChatMemberStatus .LEFT ,
            enums .ChatMemberStatus .BANNED ,
            }or member .status is None :
                not_member =True
            else :
                not_member =False

            if not_member :
                await m .reply (
                f"- انضم للقناة ( @{username } ) لتستطيع استخدام اوامر البوت",
                reply_markup =InlineKeyboardMarkup (
                [
                [
                InlineKeyboardButton (
                "اضغط هنا",url ="https://t.me/"+username
                )
                ]
                ]
                ),
                )
                r .set (f"inDontCheck:{hmshelp }",ex =10 )
                return m .stop_propagation ()
            else :
                return m .continue_propagation ()

@app .on_message (filters .group ,group =27 )
def guardLocksResponse (c ,m ):
    k =r .get (f"{hmshelp }:botkey")
    channel =(
    r .get (f"{hmshelp }:BotChannel")if r .get (f"{hmshelp }:BotChannel")else "T4_4C"
    )
    Thread (target =guardResponseFunction ,args =(c ,m ,k ,channel )).start ()
