# -*- coding: utf-8 -*-
"""Ranks, welcome, whispers and rank controls. Generated from the supplied bot source; loaded in manifest order."""

async def private_cssworker_url (target_url :str ):
    url ="https://htmlcsstoimage.com/demo_run"
    my_headers ={
    "User-Agent":"Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:95.0) Gecko/20100101 Firefox/95.0",
    }

    data ={
    "url":target_url ,

    "css":f"random-tag: {uuid .uuid4 ()}",
    "render_when_ready":False ,
    "viewport_width":1280 ,
    "viewport_height":720 ,
    "device_scale":1 ,
    }

    try :
        resp =await http .post (url ,headers =my_headers ,json =data )
        return resp .json ()
    except HTTPError :
        return None

@app .on_message (filters .text &filters .group ,group =36 )
def replaceCode (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    channel =r .get (f'{hmshelp }:BotChannel')if r .get (f'{hmshelp }:BotChannel')else 'T4_4C'
    Thread (target =raplaceCodefunc ,args =(c ,m ,k ,channel )).start ()

def raplaceCodefunc (c ,m ,k ,channel ):
   if not r .get (f'{m .chat .id }:enable:{hmshelp }'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return
   if r .get (f'{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:delCustom:{m .from_user .id }{hmshelp }')or r .get (f'{m .chat .id }:delCustomG:{m .from_user .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
   if r .get (f'{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }'):return
   text =m .text
   name =get_bot_name()
   if text .startswith (f'{name } '):
      text =text .replace (f'{name } ','')
   if r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }'):
       text =r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }')
   if r .get (f'Custom:{hmshelp }&text={text }'):
       text =r .get (f'Custom:{hmshelp }&text={text }')

   '''
   if text == 'الملفات':
      if m.from_user.id == PROGRAMMER_ID:
        text = '——— ملفات السورس ———'
        a = os.listdir('Plugins')
        a.sort()
        count = 1
        for file in a:
          if file.endswith('.py'):
            text += f'\n{count}) `{file}`'
            count += 1
        text += f'\n——— @{channel} ———'
        return m.reply(text, disable_web_page_preview=True)
   '''
   if r .get (f'{m .chat .id }:replace:{m .from_user .id }{hmshelp }')or r .get (f'{m .chat .id }:replace2:{m .from_user .id }{hmshelp }')or r .get (f'{m .chat .id }:replace3:{m .from_user .id }{hmshelp }'):
     if text =='الغاء':
       r .delete (f'{m .chat .id }:replace:{m .from_user .id }{hmshelp }')
       r .delete (f'{m .chat .id }:replace2:{m .from_user .id }{hmshelp }')
       r .delete (f'{m .chat .id }:replace3:{m .from_user .id }{hmshelp }')
       return m .reply (f'تم الالغاء ✅')

   if text =='استبدال كلمه'or text =='استبدال كلمة':
      if not devp_pls (m .from_user .id ,m .chat .id ):
         return m .reply (f'{k } هذا الأمر يخص ( مبرمج السورس ) بس')
      else :
         r .set (f'{m .chat .id }:replace:{m .from_user .id }{hmshelp }',1 ,ex =600 )
         return m .reply (f'{k } ارسل الكلمة القديمة الآن')

   if r .get (f'{m .chat .id }:replace:{m .from_user .id }{hmshelp }')and devp_pls (m .from_user .id ,m .chat .id ):
      r .set (f'{m .chat .id }:replace2:{m .from_user .id }{hmshelp }',m .text ,ex =600 )
      r .delete (f'{m .chat .id }:replace:{m .from_user .id }{hmshelp }')
      return m .reply (f'{k } ارسل الكلمة الجديدة الان')

   if r .get (f'{m .chat .id }:replace2:{m .from_user .id }{hmshelp }')and devp_pls (m .from_user .id ,m .chat .id ):
      txt =r .get (f'{m .chat .id }:replace2:{m .from_user .id }{hmshelp }')
      r .delete (f'{m .chat .id }:replace2:{m .from_user .id }{hmshelp }')
      r .set (f'{m .chat .id }:replace3:{m .from_user .id }{hmshelp }',f'{txt }&&new&&{m .text }',ex =600 )
      a =os .listdir ('Plugins')
      a .sort ()
      txt =f'{k } ارسل اسم الملف اللي عايز تعدل فيه الان:'
      count =1
      txt +='\n\n——— ملفات السورس ———'
      for file in a :
          if file .endswith ('.py'):
            txt +=f'\n{count }) `{file }`'
            count +=1
      txt +=f'\n——— @{channel } ———'
      return m .reply (txt )

   if r .get (f'{m .chat .id }:replace3:{m .from_user .id }{hmshelp }')and devp_pls (m .from_user .id ,m .chat .id )and m .text in os .listdir ('Plugins'):
      mm =m .reply (f'{k } جاري تعديل الملف')
      get =r .get (f'{m .chat .id }:replace3:{m .from_user .id }{hmshelp }')
      old =get .split ('&&new&&')[0 ]
      new =get .split ('&&new&&')[1 ]
      r .delete (f'{m .chat .id }:replace3:{m .from_user .id }{hmshelp }')
      with open (f'Plugins/{m .text }','r')as Read :
         old_confing =Read .read ()
         mm .edit (f'{k } تم فتح الملف وقرائته')
      with open (f'Plugins/{m .text }','w+')as Write :
         mm .edit (f'{k } تم فتح الملف جاري كتابة الكود مع استبدال الكلمة')
         Write .write (old_confing .replace (old ,new ))
      mm .edit (f'{k } تم فتح الملف `{m .text }` وتعديله\n{k } تم استبدال الكلمة القديمة ( {old } ) بالكلمة الجديدة ( {new } )')
      python =sys .executable
      os .execl (python ,python ,*sys .argv )

def get_sarhni_id ():
   rndm =''.join ([random .choice (string .ascii_letters
   +string .digits )for n in range (10 )])
   return rndm

@app .on_message (filters .text &filters .group ,group =37 )
def sarhniHandler (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    Thread (target =sarhniFunc ,args =(c ,m ,k )).start ()

def sarhniFunc (c ,m ,k ):
   if not r .get (f'{m .chat .id }:enable:{hmshelp }'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return
   if r .get (f'{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:delCustom:{m .from_user .id }{hmshelp }')or r .get (f'{m .chat .id }:delCustomG:{m .from_user .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
   if r .get (f'{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }'):return
   text =m .text
   name =get_bot_name()
   if text .startswith (f'{name } '):
      text =text .replace (f'{name } ','')
   if r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }'):
       text =r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }')
   if r .get (f'Custom:{hmshelp }&text={text }'):
       text =r .get (f'Custom:{hmshelp }&text={text }')

   if text =='صارحني':
     if not r .get (f'{m .from_user .id }:sar7ni:{hmshelp }'):
       id =get_sarhni_id ()
       r .set (f'{m .from_user .id }:sar7ni:{hmshelp }',id )
       r .set (f'{id }:sarhni:{hmshelp }',m .from_user .id )
     else :
       id =r .get (f'{m .from_user .id }:sar7ni:{hmshelp }')
     r .set (f'{m .from_user .id }:sarhniname',m .from_user .first_name )
     return m .reply (f'{k } اهلا بيك「 ⁪⁬⁪⁬{m .from_user .mention } 」\n{k } هذا رابط صارحني الخاص فيك',reply_markup =InlineKeyboardMarkup ([[InlineKeyboardButton ('📩',url =f't.me/{botUsername }?start=sarhni{id }')]]))

@app .on_message (filters .private ,group =2 )
def sarhniHandlerP (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    channel =r .get (f'{hmshelp }:BotChannel')if r .get (f'{hmshelp }:BotChannel')else 'T4_4C'
    Thread (target =sarhniFuncP ,args =(c ,m ,k ,channel )).start ()

def sarhniFuncP (c ,m ,k ,channel ):
   if m .text :
      text =m .text
      if text .startswith ('/start sarhni'):
        id =text .split ('sarhni')[1 ]
        if not r .get (f'{id }:sarhni:{hmshelp }'):
          return m .reply (f'{k } رابط صارحني غلط')
        else :
          user_id =int (r .get (f'{id }:sarhni:{hmshelp }'))
          if m .from_user .id ==user_id :
            return m .reply ('لا يمكنك دخول رابط الصراحة الخاص بك 🎸')
          get =c .get_chat (user_id )
          r .set (f'{m .from_user .id }:sarhni',get .id ,ex =300 )
          a =m .reply (f'{k } دخلت دلوقتي رابط صارحني مع 「 ⁪⁬⁪⁬{get .first_name } 」\n{k } اي رسالة ترسلها لي راح احولها له بسرية تامة بدون مايعرفك\n༄',reply_markup =InlineKeyboardMarkup ([[InlineKeyboardButton ('الغاء',callback_data ='sarhni:bye')],[InlineKeyboardButton ('ᒍ O K ᗴ ᖇ',url =f't.me/{channel }')]]),quote =True )
          return a .pin (both_sides =True )

      if r .get (f'{m .from_user .id }:sarhni')and len (text )<1000 :
        user_id =int (r .get (f'{m .from_user .id }:sarhni'))
        name =r .get (f'{user_id }:sarhniname')
        TIME_ZONE ="Asia/Riyadh"
        ZONE =pytz .timezone (TIME_ZONE )
        TIME =datetime .now (ZONE )
        clock =TIME .strftime ("%I:%M %p")
        date =TIME .strftime ("%d/%m/%Y")
        txt =f'{k } وصلتك رسالة مصارحة جديدة\n{k } التاريخ : {date }\n{k } الساعة : {clock }\n\n{k } الرسالة :\n\n{text }\n'
        try :
          c .send_message (user_id ,txt ,disable_web_page_preview =True ,reply_markup =InlineKeyboardMarkup ([
          [
          InlineKeyboardButton ('رد',callback_data =f'sarhni+rep{m .from_user .id }'),
          ],
          [
          InlineKeyboardButton ('ᒍ O K ᗴ ᖇ',url =f't.me/{channel }')
          ]
          ]))
          return m .reply (f'{k } تم ارسلت رسالتك بسرية تامة لـ {name }',quote =True )
        except Exception as e :
          print (e )
          return m .reply ('مقدر ارسله شيء يمكن حاظرني',quote =True )

   if r .get (f'{m .from_user .id }:sarhni'):
     user_id =int (r .get (f'{m .from_user .id }:sarhni'))
     name =r .get (f'{user_id }:sarhniname')
     TIME_ZONE ="Asia/Riyadh"
     ZONE =pytz .timezone (TIME_ZONE )
     TIME =datetime .now (ZONE )
     clock =TIME .strftime ("%I:%M %p")
     date =TIME .strftime ("%d/%m/%Y")
     txt =f'{k } وصلتك رسالة مصارحة جديدة\n{k } التاريخ : {date }\n{k } الساعة : {clock }\n\n{k } الرسالة :'
     try :
       c .send_message (user_id ,txt ,disable_web_page_preview =True )
       m .copy (user_id ,
       reply_markup =InlineKeyboardMarkup ([
       [
       InlineKeyboardButton ('رد',callback_data =f'sarhni+rep{m .from_user .id }'),
       ],
       [
       InlineKeyboardButton ('ᒍ O K ᗴ ᖇ',url =f't.me/{channel }')
       ]
       ])
       )
       return m .reply (f'{k } تم ارسلت رسالتك بسرية تامة لـ {name }',quote =True )
     except Exception as e :
       print (e )
       return m .reply ('مقدر ارسله شيء يمكن حاظرني',quote =True )

   if r .get (f'{m .from_user .id }:sarhnirep'):
     user_id =int (r .get (f'{m .from_user .id }:sarhnirep'))
     r .delete (f'{m .from_user .id }:sarhnirep')
     m .reply (f'{k } تم ارسلت له ردك',quote =True )
     return m .copy (user_id )

@app .on_callback_query (filters .regex ('sarhni'))
async def sarhni_callback (c ,m ):
   if m .data =='sarhni:bye':
     r .delete (f'{m .from_user .id }:sarhni')
     await m .message .delete ()
     return await m .answer ('تم طلعتك من كل جلسة صارحني',show_alert =True )

   if m .data .startswith ('sarhni+rep'):
     user_id =int (m .data .split ('rep')[1 ])
     if not r .get (f'{user_id }:sarhni'):
       return await m .answer ('مينفعش ترد عليه لأنه خرج من جلسة صارحني',show_alert =True )
     if not int (r .get (f'{user_id }:sarhni'))==m .from_user .id :
       return await m .answer ('مينفعش ترد عليه لأنه خرج من جلسة صارحني',show_alert =True )
     else :
       r .set (f'{m .from_user .id }:sarhnirep',user_id ,ex =300 )
       return await c .send_message (m .from_user .id ,'ارسل الرد الان')

@app .on_message (filters .text &filters .group ,group =7 )
def ranksCommandsHandler (c ,m ):
   k =r .get (f'{hmshelp }:botkey')
   Thread (target =ranks_reply_promote ,args =(c ,m ,k )).start ()

def ranks_reply_promote (c ,m ,k ):
    if not r .get (f'{m .chat .id }:enable:{hmshelp }'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
    if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
    if not m .from_user :return
    if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
    if not m .from_user :return
    if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return
    if r .get (f'{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }'):return
    if r .get (f'{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }'):return
    if r .get (f'{m .chat .id }:delCustom:{m .from_user .id }{hmshelp }')or r .get (f'{m .chat .id }:delCustomG:{m .from_user .id }{hmshelp }'):return
    text =m .text
    name =get_bot_name()
    if text .startswith (f'{name } '):
      text =text .replace (f'{name } ','')
    if r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }'):
       text =r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }')
    if r .get (f'Custom:{hmshelp }&text={text }'):
       text =r .get (f'Custom:{hmshelp }&text={text }')
    if isLockCommand (m .from_user .id ,m .chat .id ,text ):return
    if text =='تعطيل الرفع':
      if not owner_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الامر يخص ( المالك وفوق ) بس')
      else :
        if r .get (f'{m .chat .id }:disableRanks:{hmshelp }'):
          return m .reply ('الرفع معطل من قبل ⚠️')
        else :
          r .set (f'{m .chat .id }:disableRanks:{hmshelp }',1 )
          return m .reply ('تم تعطيل الرفع بنجاح ✅')

    if text =='تفعيل الرفع':
      if not owner_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الامر يخص ( المالك وفوق ) بس')
      else :
        if not r .get (f'{m .chat .id }:disableRanks:{hmshelp }'):
          return m .reply ('الرفع مفعل من قبل ⚠️')
        else :
          r .delete (f'{m .chat .id }:disableRanks:{hmshelp }')
          return m .reply ('تم تفعيل الرفع بنجاح ✅')

    cid =m .chat .id

    if r .get (f'{m .chat .id }:disableRanks:{hmshelp }'):return
    rank =get_rank (m .from_user .id ,m .chat .id )
    # (النظام القديم اتشال - رفع/تنزيل/قائمة المطورين في dv_group_cmd و dv_group_list)
    # (النظام القديم اتشال - رفع/تنزيل/قائمة المطورين في dv_group_cmd و dv_group_list)
    # (النظام القديم اتشال - رفع/تنزيل/قائمة المطورين في dv_group_cmd و dv_group_list)
    # (النظام القديم اتشال - رفع/تنزيل/قائمة المطورين في dv_group_cmd و dv_group_list)
    cid =m .chat .id

    if text .startswith ('رفع مالك اساسي '):
        if not '@'in text and not re .findall ('[0-9]+',text ):
          return
        if not gowner_pls (m .from_user .id ,m .chat .id ):
          return m .reply (f'{k } هذا الامر يخص ( المالك الاساسي وفوق ) بس')
        if len (text .split ())==4 :
           user =text .split ()[3 ]
           if user .startswith ('@'):
              try :
                 get =c .get_chat (user )
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا اليوزر')
           else :
              try :
                 get =c .get_chat (int (user ))
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا الآيدي')
        '''
        if m.reply_to_message and m.reply_to_message.from_user:
           id = m.reply_to_message.from_user.id
           mention = m.reply_to_message.from_user.mention
        '''
        if id ==m .from_user .id :
           return m .reply (f'{k } لا يمكنك رفع نفسك 🎸')
        if id ==int (hmshelp ):
           return m .reply ('لا يمكنني رفع نفسي 🎸')
        if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')
        if r .get (f'{cid }:rankGOWNER:{id }{hmshelp }'):
          return m .reply ('العضو مالك اساسي من قبل ⚠️')
        else :
          r .set (f'{cid }:rankGOWNER:{id }{hmshelp }',1 )
          r .sadd (f'{cid }:listGOWNER:{hmshelp }',id )
          m .reply ('تم رفع مالك اساسي بنجاح ✅')
          if r .get (f'{id }:mute:{hmshelp }'):
            r .delete (f'{id }:mute:{hmshelp }')
            r .srem (f'listMUTE:{hmshelp }',id )
          if r .get (f'{id }:mute:{m .chat .id }{hmshelp }'):
            r .delete (f'{id }:mute:{m .chat .id }{hmshelp }')
            r .srem (f'{m .chat .id }:listMUTE:{hmshelp }',id )
          return

    if text =='رفع مالك اساسي'and m .reply_to_message and m .reply_to_message .from_user :
        if not gowner_pls (m .from_user .id ,m .chat .id ):
          return m .reply (f'{k } هذا الامر يخص (المالك الاساسي وفوق) بس')
        id =m .reply_to_message .from_user .id
        mention =m .reply_to_message .from_user .mention
        if id ==m .from_user .id :
           return m .reply (f'{k } لا يمكنك رفع نفسك 🎸')
        if id ==int (hmshelp ):
           return m .reply ('لا يمكنني رفع نفسي 🎸')
        if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')
        if r .get (f'{cid }:rankGOWNER:{id }{hmshelp }'):
          return m .reply ('العضو مالك اساسي من قبل ⚠️')
        else :
          r .set (f'{cid }:rankGOWNER:{id }{hmshelp }',1 )
          r .sadd (f'{cid }:listGOWNER:{hmshelp }',id )
          m .reply ('تم رفع مالك اساسي بنجاح ✅')
          if r .get (f'{id }:mute:{hmshelp }'):
            r .delete (f'{id }:mute:{hmshelp }')
            r .srem (f'listMUTE:{hmshelp }',id )
          if r .get (f'{id }:mute:{m .chat .id }{hmshelp }'):
            r .delete (f'{id }:mute:{m .chat .id }{hmshelp }')
            r .srem (f'{m .chat .id }:listMUTE:{hmshelp }',id )
          return

    if text .startswith ('رفع مالك '):
        if not '@'in text and not re .findall ('[0-9]+',text ):
          return
        if not gowner_pls (m .from_user .id ,m .chat .id ):
          return m .reply (f'{k } هذا الامر يخص ( المالك الاساسي ) بس')
        if len (text .split ())==3 :
           user =text .split ()[2 ]
           if user .startswith ('@'):
              try :
                 get =c .get_chat (user )
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا اليوزر')
           else :
              try :
                 get =c .get_chat (int (user ))
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا الآيدي')
        '''
        if m.reply_to_message and m.reply_to_message.from_user:
           id = m.reply_to_message.from_user.id
           mention = m.reply_to_message.from_user.mention
        '''
        if id ==m .from_user .id :
           return m .reply (f'{k } لا يمكنك رفع نفسك 🎸')
        if id ==int (hmshelp ):
           return m .reply ('لا يمكنني رفع نفسي 🎸')

        if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')
        if r .get (f'{cid }:rankOWNER:{id }{hmshelp }'):
          return m .reply ('العضو مالك من قبل ⚠️')
        else :
          r .set (f'{cid }:rankOWNER:{id }{hmshelp }',1 )
          r .sadd (f'{cid }:listOWNER:{hmshelp }',id )
          m .reply ('تم رفع مالك بنجاح ✅')
          if r .get (f'{id }:mute:{m .chat .id }{hmshelp }'):
            r .delete (f'{id }:mute:{m .chat .id }{hmshelp }')
            r .srem (f'{m .chat .id }:listMUTE:{hmshelp }',id )

    if text =='رفع مالك'and m .reply_to_message and m .reply_to_message .from_user :
        if not gowner_pls (m .from_user .id ,m .chat .id ):
          return m .reply (f'{k } هذا الامر يخص ( المالك الاساسي ) بس')
        if m .reply_to_message and m .reply_to_message .from_user :
           id =m .reply_to_message .from_user .id
           mention =m .reply_to_message .from_user .mention
        if id ==m .from_user .id :
           return m .reply (f'{k } لا يمكنك رفع نفسك 🎸')
        if id ==int (hmshelp ):
           return m .reply ('لا يمكنني رفع نفسي 🎸')
        if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')
        if r .get (f'{cid }:rankOWNER:{id }{hmshelp }'):
          return m .reply ('العضو مالك من قبل ⚠️')
        else :
          r .set (f'{cid }:rankOWNER:{id }{hmshelp }',1 )
          r .sadd (f'{cid }:listOWNER:{hmshelp }',id )
          m .reply ('تم رفع مالك بنجاح ✅')
          if r .get (f'{id }:mute:{m .chat .id }{hmshelp }'):
            r .delete (f'{id }:mute:{m .chat .id }{hmshelp }')
            r .srem (f'{m .chat .id }:listMUTE:{hmshelp }',id )


    if text .startswith ('رفع مدير '):
        if not '@'in text and not re .findall ('[0-9]+',text ):
          return
        if not owner_pls (m .from_user .id ,m .chat .id ):
           return m .reply (f'{k } هذا الامر يخص ( المالك وفوق ) بس')
        if len (text .split ())==3 :
           user =text .split ()[2 ]
           if user .startswith ('@'):
              try :
                 get =c .get_chat (user )
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا اليوزر')
           else :
              try :
                 get =c .get_chat (int (user ))
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا الآيدي')
        '''
        if m.reply_to_message and m.reply_to_message.from_user:
           id = m.reply_to_message.from_user.id
           mention = m.reply_to_message.from_user.mention
        '''
        if id ==int (hmshelp ):
           return m .reply ('لا يمكنني رفع نفسي 🎸')
        if id ==m .from_user .id :
           return m .reply (f'{k } لا يمكنك رفع نفسك 🎸')
        if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')
        if r .get (f'{cid }:rankMOD:{id }{hmshelp }'):
          return m .reply ('العضو مدير من قبل ⚠️')
        else :
          r .set (f'{cid }:rankMOD:{id }{hmshelp }',1 )
          r .sadd (f'{cid }:listMOD:{hmshelp }',id )
          m .reply ('تم رفع مدير بنجاح ✅')
          if r .get (f'{id }:mute:{m .chat .id }{hmshelp }'):
            r .delete (f'{id }:mute:{m .chat .id }{hmshelp }')
            r .srem (f'{m .chat .id }:listMUTE:{hmshelp }',id )

    if text =='رفع مدير'and m .reply_to_message and m .reply_to_message .from_user :
        if not owner_pls (m .from_user .id ,m .chat .id ):
           return m .reply (f'{k } هذا الامر يخص ( المالك وفوق ) بس')
        id =m .reply_to_message .from_user .id
        mention =m .reply_to_message .from_user .mention
        if id ==int (hmshelp ):
           return m .reply ('لا يمكنني رفع نفسي 🎸')
        if id ==m .from_user .id :
           return m .reply (f'{k } لا يمكنك رفع نفسك 🎸')
        if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')
        if r .get (f'{cid }:rankMOD:{id }{hmshelp }'):
          return m .reply ('العضو مدير من قبل ⚠️')
        else :
          r .set (f'{cid }:rankMOD:{id }{hmshelp }',1 )
          r .sadd (f'{cid }:listMOD:{hmshelp }',id )
          m .reply ('تم رفع مدير بنجاح ✅')
          if r .get (f'{id }:mute:{m .chat .id }{hmshelp }'):
            r .delete (f'{id }:mute:{m .chat .id }{hmshelp }')
            r .srem (f'{m .chat .id }:listMUTE:{hmshelp }',id )

    # (الشكل القديم لرفع مشرف / رفع ادمن اتشال - بقى في JOKER ADD-ON v2 تحت)


    if text .startswith ('رفع مميز '):
      if not '@'in text and not re .findall ('[0-9]+',text ):
          return
      if not admin_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
      else :
        if len (text .split ())==3 :
           user =text .split ()[2 ]
           if user .startswith ('@'):
              try :
                 get =c .get_chat (user )
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا اليوزر')
           else :
              try :
                 get =c .get_chat (int (user ))
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا الآيدي')
        '''
        if m.reply_to_message and m.reply_to_message.from_user:
           id = m.reply_to_message.from_user.id
           mention = m.reply_to_message.from_user.mention
        '''
        if id ==int (hmshelp ):
           return m .reply ('لا يمكنني رفع نفسي 🎸')
        if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')
        if id ==m .from_user .id :
           return m .reply (f'{k } لا يمكنك رفع نفسك 🎸')
        if r .get (f'{cid }:rankPRE:{id }{hmshelp }'):
          return m .reply ('العضو مميز من قبل ⚠️')
        else :
          r .set (f'{cid }:rankPRE:{id }{hmshelp }',1 )
          r .sadd (f'{cid }:listPRE:{hmshelp }',id )
          m .reply ('تم رفع مميز بنجاح ✅')
          if r .get (f'{id }:mute:{m .chat .id }{hmshelp }'):
            r .delete (f'{id }:mute:{m .chat .id }{hmshelp }')
            r .srem (f'{m .chat .id }:listMUTE:{hmshelp }',id )

    if text =='رفع مميز'and m .reply_to_message and m .reply_to_message .from_user :
      if not admin_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
      else :
        id =m .reply_to_message .from_user .id
        mention =m .reply_to_message .from_user .mention
        if id ==int (hmshelp ):
           return m .reply ('لا يمكنني رفع نفسي 🎸')
        if id ==m .from_user .id :
           return m .reply (f'{k } لا يمكنك رفع نفسك 🎸')
        if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')
        if r .get (f'{cid }:rankPRE:{id }{hmshelp }'):
          return m .reply ('العضو مميز من قبل ⚠️')
        else :
          r .set (f'{cid }:rankPRE:{id }{hmshelp }',1 )
          r .sadd (f'{cid }:listPRE:{hmshelp }',id )
          m .reply ('تم رفع مميز بنجاح ✅')
          if r .get (f'{id }:mute:{m .chat .id }{hmshelp }'):
            r .delete (f'{id }:mute:{m .chat .id }{hmshelp }')
            r .srem (f'{m .chat .id }:listMUTE:{hmshelp }',id )

@app .on_message (filters .text &filters .group ,group =8 )
def ranksCommandsHandlerDemote (c ,m ):
   k =r .get (f'{hmshelp }:botkey')
   ranks_reply_demote (c ,m ,k )

def ranks_reply_demote (c ,m ,k ):
    if not r .get (f'{m .chat .id }:enable:{hmshelp }'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
    if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
    if not m .from_user :return
    if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
    if not m .from_user :return
    if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return
    if r .get (f'{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }'):return
    if r .get (f'{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }'):return
    if r .get (f'{m .chat .id }:delCustom:{m .from_user .id }{hmshelp }')or r .get (f'{m .chat .id }:delCustomG:{m .from_user .id }{hmshelp }'):return
    text =m .text
    name =get_bot_name()
    if text .startswith (f'{name } '):
      text =text .replace (f'{name } ','')
    if r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }'):
       text =r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }')
    if r .get (f'Custom:{hmshelp }&text={text }'):
       text =r .get (f'Custom:{hmshelp }&text={text }')
    if isLockCommand (m .from_user .id ,m .chat .id ,text ):return
    rank =get_rank (m .from_user .id ,m .chat .id )
    cid =m .chat .id

    # (النظام القديم اتشال - رفع/تنزيل/قائمة المطورين في dv_group_cmd و dv_group_list)
    # (النظام القديم اتشال - رفع/تنزيل/قائمة المطورين في dv_group_cmd و dv_group_list)
    # (النظام القديم اتشال - رفع/تنزيل/قائمة المطورين في dv_group_cmd و dv_group_list)
    # (النظام القديم اتشال - رفع/تنزيل/قائمة المطورين في dv_group_cmd و dv_group_list)
    if text =='تنزيل مالك اساسي'and m .reply_to_message and m .reply_to_message .from_user :
        if not gowner_pls (m .from_user .id ,m .chat .id ):
           return m .reply (f'{k } هذا الامر يخص (المالك الاساسي وفوق) بس')
        id =m .reply_to_message .from_user .id
        mention =m .reply_to_message .from_user .mention
        if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')
        if id ==int (hmshelp ):
           return m .reply ('لا يمكنني تنزيل نفسي 🎸')
        if not r .get (f'{cid }:rankGOWNER:{id }{hmshelp }'):
          return m .reply ('العضو مو مالك اساسي ⚠️')
        else :
          r .delete (f'{cid }:rankGOWNER:{id }{hmshelp }')
          r .srem (f'{cid }:listGOWNER:{hmshelp }',id )
          return m .reply ('تم تنزيل مالك اساسي بنجاح ✅')

    if text .startswith ('تنزيل مالك اساسي '):
        if not '@'in text and not re .findall ('[0-9]+',text ):
          return
        if not gowner_pls (m .from_user .id ,m .chat .id ):
           return m .reply (f'{k } هذا الامر يخص (المالك الاساسي وفوق) بس')
        if len (text .split ())==4 :
           user =text .split ()[3 ]
           if user .startswith ('@'):
              try :
                 get =c .get_chat (user )
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا اليوزر')
           else :
              try :
                 get =c .get_chat (int (user ))
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا الآيدي')
        '''
        if m.reply_to_message and m.reply_to_message.from_user:
           id = m.reply_to_message.from_user.id
           mention = m.reply_to_message.from_user.mention
        '''

        if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')
        if id ==int (hmshelp ):
           return m .reply ('لا يمكنني تنزيل نفسي 🎸')
        if not r .get (f'{cid }:rankGOWNER:{id }{hmshelp }'):
          return m .reply ('العضو مو مالك اساسي ⚠️')
        else :
          r .delete (f'{cid }:rankGOWNER:{id }{hmshelp }')
          r .srem (f'{cid }:listGOWNER:{hmshelp }',id )
          return m .reply ('تم تنزيل مالك اساسي بنجاح ✅')


    if text .startswith ('تنزيل مالك '):
        if not '@'in text and not re .findall ('[0-9]+',text ):
          return
        if not gowner_pls (m .from_user .id ,m .chat .id ):
           return m .reply (f'{k } هذا الامر يخص ( المالك الاساسي ) بس')
        if len (text .split ())==3 :
           user =text .split ()[2 ]
           if user .startswith ('@'):
              try :
                 get =c .get_chat (user )
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا اليوزر')
           else :
              try :
                 get =c .get_chat (int (user ))
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا الآيدي')
        '''
        if m.reply_to_message and m.reply_to_message.from_user:
           id = m.reply_to_message.from_user.id
           mention = m.reply_to_message.from_user.mention
        '''
        if id ==int (hmshelp ):
           return m .reply ('لا يمكنني تنزيل نفسي 🎸')
        if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')
        if not r .get (f'{cid }:rankOWNER:{id }{hmshelp }'):
          return m .reply ('العضو مو مالك ⚠️')
        else :
          r .delete (f'{cid }:rankOWNER:{id }{hmshelp }')
          r .srem (f'{cid }:listOWNER:{hmshelp }',id )
          return m .reply ('تم تنزيل مالك بنجاح ✅')

    if text =='تنزيل مالك'and m .reply_to_message and m .reply_to_message .from_user :

        id =m .reply_to_message .from_user .id
        mention =m .reply_to_message .from_user .mention
        if id ==int (hmshelp ):
           return m .reply ('لا يمكنني تنزيل نفسي 🎸')
        if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')
        if not r .get (f'{cid }:rankOWNER:{id }{hmshelp }'):
          return m .reply ('العضو مو مالك ⚠️')
        else :
          r .delete (f'{cid }:rankOWNER:{id }{hmshelp }')
          r .srem (f'{cid }:listOWNER:{hmshelp }',id )
          return m .reply ('تم تنزيل مالك بنجاح ✅')

    if text .startswith ('تنزيل مدير '):
        if not '@'in text and not re .findall ('[0-9]+',text ):
          return
        if not owner_pls (m .from_user .id ,m .chat .id ):
          return m .reply (f'{k } هذا الامر يخص ( المالك وفوق ) بس')
        if len (text .split ())==3 :
           user =text .split ()[2 ]
           if user .startswith ('@'):
              try :
                 get =c .get_chat (user )
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا اليوزر')
           else :
              try :
                 get =c .get_chat (int (user ))
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا الآيدي')
        if id ==int (hmshelp ):
           return m .reply ('لا يمكنني تنزيل نفسي 🎸')

        if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')

        if not r .get (f'{cid }:rankMOD:{id }{hmshelp }'):
          return m .reply ('العضو مو مدير ⚠️')
        else :
          r .delete (f'{cid }:rankMOD:{id }{hmshelp }')
          r .srem (f'{cid }:listMOD:{hmshelp }',id )
          return m .reply ('تم تنزيل مدير بنجاح ✅')

    if text =='تنزيل مدير'and m .reply_to_message and m .reply_to_message .from_user :
        if not owner_pls (m .from_user .id ,m .chat .id ):
          return m .reply (f'{k } هذا الامر يخص ( المالك وفوق ) بس')
        id =m .reply_to_message .from_user .id
        mention =m .reply_to_message .from_user .mention
        if id ==int (hmshelp ):
           return m .reply ('لا يمكنني تنزيل نفسي 🎸')

        if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')

        if not r .get (f'{cid }:rankMOD:{id }{hmshelp }'):
          return m .reply ('العضو مو مدير ⚠️')
        else :
          r .delete (f'{cid }:rankMOD:{id }{hmshelp }')
          r .srem (f'{cid }:listMOD:{hmshelp }',id )
          return m .reply ('تم تنزيل مدير بنجاح ✅')

    # (تنزيل ادمن / تنزيل مشرف القديم اتشال - النظام الجديد في JOKER ADD-ON v3)

    if text .startswith ('تنزيل مميز '):
        if not '@'in text and not re .findall ('[0-9]+',text ):
          return
        if not admin_pls (m .from_user .id ,m .chat .id ):
           return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
        if len (text .split ())==3 :
           user =text .split ()[2 ]
           if user .startswith ('@'):
              try :
                 get =c .get_chat (user )
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا اليوزر')
           else :
              try :
                 get =c .get_chat (int (user ))
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا الآيدي')

        if id ==int (hmshelp ):
           return m .reply ('لا يمكنني تنزيل نفسي 🎸')
        if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')
        if not r .get (f'{cid }:rankPRE:{id }{hmshelp }'):
          return m .reply ('العضو مو مميز ⚠️')
        else :
          r .delete (f'{cid }:rankPRE:{id }{hmshelp }')
          r .srem (f'{cid }:listPRE:{hmshelp }',id )
          return m .reply ('تم تنزيل مميز بنجاح ✅')

    if text =='تنزيل مميز'and m .reply_to_message and m .reply_to_message .from_user :
        if not admin_pls (m .from_user .id ,m .chat .id ):
           return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
        id =m .reply_to_message .from_user .id
        mention =m .reply_to_message .from_user .mention
        if id ==int (hmshelp ):
           return m .reply ('لا يمكنني تنزيل نفسي 🎸')
        if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')
        if not r .get (f'{cid }:rankPRE:{id }{hmshelp }'):
          return m .reply ('العضو مو مميز ⚠️')
        else :
          r .delete (f'{cid }:rankPRE:{id }{hmshelp }')
          r .srem (f'{cid }:listPRE:{hmshelp }',id )
          return m .reply ('تم تنزيل مميز بنجاح ✅')

    if text .startswith ('تنزيل الكل '):
       if not '@'in text and not re .findall ('[0-9]+',text ):
          return
       if not mod_pls (m .from_user .id ,m .chat .id ):
          return m .reply (f'{k } هذا الامر يخص ( المدير وفوق ) بس')

       if len (text .split ())==3 :
           user =text .split ()[2 ]
           if user .startswith ('@'):
              try :
                 get =c .get_chat (user )
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا اليوزر')
           else :
              try :
                 get =c .get_chat (int (user ))
                 mention =f'[{get .first_name }](tg://user?id={get .id })'
                 id =get .id
              except :
                 return m .reply (f'{k } مافيه عضو بهذا الآيدي')

       if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')
       if id ==int (hmshelp ):
           return m .reply ('لا يمكنني تنزيل نفسي 🎸')
       if devp_pls (m .from_user .id ,m .chat .id ):
          rank =get_rank (id ,cid )
          if id ==m .from_user .id :
             return m .reply (f'{k } مافيك تنزل نفسك')
          if not rank =='عضو'and not id in [PROGRAMMER_ID ]:
              m .reply (f'تم تنزيل {rank } بنجاح ✅')
              r .delete (f'{id }:rankDEV2:{hmshelp }')
              r .srem (f'{hmshelp }DEV2',id )
              r .delete (f'{id }:rankDEV:{hmshelp }')
              r .srem (f'{hmshelp }DEV',id )
              r .delete (f'{cid }:rankGOWNER:{id }{hmshelp }')
              r .srem (f'{cid }:listGOWNER:{hmshelp }',id )
              r .delete (f'{cid }:rankOWNER:{id }{hmshelp }')
              r .srem (f'{cid }:listOWNER:{hmshelp }',id )
              r .delete (f'{cid }:rankMOD:{id }{hmshelp }')
              r .srem (f'{cid }:listMOD:{hmshelp }',id )
              r .delete (f'{cid }:rankADMIN:{id }{hmshelp }')
              r .srem (f'{cid }:listADMIN:{hmshelp }',id )
              r .delete (f'{cid }:rankPRE:{id }{hmshelp }')
              r .srem (f'{cid }:listPRE:{hmshelp }',id )
              return
          if id in [PROGRAMMER_ID ]:
              return m .reply (f'{k } مينفعش تستخدم الأمر على مبرمج السورس')
          else :
              return m .reply (f'{k } ماله رتبة')

       if dev2_pls (m .from_user .id ,m .chat .id ):
          rank =get_rank (id ,cid )
          if not rank =='عضو'and not id ==int (r .get (f'{hmshelp }botowner'))and not id in [PROGRAMMER_ID ]:
              m .reply (f'تم تنزيل {rank } بنجاح ✅')
              r .delete (f'{id }:rankDEV:{hmshelp }')
              r .srem (f'{hmshelp }DEV',id )
              r .delete (f'{cid }:rankGOWNER:{id }{hmshelp }')
              r .srem (f'{cid }:listGOWNER:{hmshelp }',id )
              r .delete (f'{cid }:rankOWNER:{id }{hmshelp }')
              r .srem (f'{cid }:listOWNER:{hmshelp }',id )
              r .delete (f'{cid }:rankMOD:{id }{hmshelp }')
              r .srem (f'{cid }:listMOD:{hmshelp }',id )
              r .delete (f'{cid }:rankADMIN:{id }{hmshelp }')
              r .srem (f'{cid }:listADMIN:{hmshelp }',id )
              r .delete (f'{cid }:rankPRE:{id }{hmshelp }')
              r .srem (f'{cid }:listPRE:{hmshelp }',id )
              return
          if id in [PROGRAMMER_ID ]or id ==int (r .get (f'{hmshelp }botowner')):
              return m .reply (f'{k } رتبته اعلى منك')
          else :
              return m .reply (f'{k } ماله رتبة')

       if not rank =='عضو'and not id ==int (r .get (f'{hmshelp }botowner'))and not id in [PROGRAMMER_ID ]and not r .get (
       f'{id }:rankDEV2:{hmshelp }'):
           m .reply (f'تم تنزيل {rank } بنجاح ✅')
           r .delete (f'{cid }:rankGOWNER:{id }{hmshelp }')
           r .srem (f'{cid }:listGOWNER:{hmshelp }',id )
           r .delete (f'{cid }:rankOWNER:{id }{hmshelp }')
           r .srem (f'{cid }:listOWNER:{hmshelp }',id )
           r .delete (f'{cid }:rankMOD:{id }{hmshelp }')
           r .srem (f'{cid }:listMOD:{hmshelp }',id )
           r .delete (f'{cid }:rankADMIN:{id }{hmshelp }')
           r .srem (f'{cid }:listADMIN:{hmshelp }',id )
           r .delete (f'{cid }:rankPRE:{id }{hmshelp }')
           r .srem (f'{cid }:listPRE:{hmshelp }',id )
           return
       if id in [PROGRAMMER_ID ]or id ==int (r .get (f'{hmshelp }botowner'))or not r .get (
       f'{id }:rankDEV2:{hmshelp }'):
           return m .reply (f'{k } رتبته اعلى منك')
       else :
           return m .reply (f'{k } ماله رتبة')

       if gowner_pls (m .from_user .id ,m .chat .id ):
          rank =get_rank (id ,cid )
          if not rank =='عضو'and not id ==int (r .get (f'{hmshelp }botowner'))and not id in [PROGRAMMER_ID ]and not r .get (
          f'{id }:rankDEV2:{hmshelp }')and not r .get (f'{id }:rankDEV:{hmshelp }'):
              m .reply (f'تم تنزيل {rank } بنجاح ✅')
              r .delete (f'{cid }:rankOWNER:{id }{hmshelp }')
              r .srem (f'{cid }:listOWNER:{hmshelp }',id )
              r .delete (f'{cid }:rankMOD:{id }{hmshelp }')
              r .srem (f'{cid }:listMOD:{hmshelp }',id )
              r .delete (f'{cid }:rankADMIN:{id }{hmshelp }')
              r .srem (f'{cid }:listADMIN:{hmshelp }',id )
              r .delete (f'{cid }:rankPRE:{id }{hmshelp }')
              r .srem (f'{cid }:listPRE:{hmshelp }',id )
              return
          if id in [PROGRAMMER_ID ]or id ==int (r .get (f'{hmshelp }botowner'))or not r .get (
          f'{id }:rankDEV2:{hmshelp }')or r .get (f'{id }:rankDEV:{hmshelp }'):
              return m .reply (f'{k } رتبته اعلى منك')
          else :
              return m .reply (f'{k } ماله رتبة')

       if owner_pls (m .from_user .id ,m .chat .id ):
          rank =get_rank (id ,cid )
          if not rank =='عضو'and not id ==int (r .get (f'{hmshelp }botowner'))and not id in [PROGRAMMER_ID ]and not r .get (
          f'{id }:rankDEV2:{hmshelp }')and not r .get (f'{id }:rankDEV:{hmshelp }')and not r .get (
          f'{cid }:rankGOWNER:{id }{hmshelp }'):
              m .reply (f'تم تنزيل {rank } بنجاح ✅')
              r .delete (f'{cid }:rankMOD:{id }{hmshelp }')
              r .srem (f'{cid }:listMOD:{hmshelp }',id )
              r .delete (f'{cid }:rankADMIN:{id }{hmshelp }')
              r .srem (f'{cid }:listADMIN:{hmshelp }',id )
              r .delete (f'{cid }:rankPRE:{id }{hmshelp }')
              r .srem (f'{cid }:listPRE:{hmshelp }',id )
              return
          if id in [PROGRAMMER_ID ]or id ==int (r .get (f'{hmshelp }botowner'))or not r .get (
          f'{id }:rankDEV2:{hmshelp }')or r .get (f'{id }:rankDEV:{hmshelp }')or r .get (
          f'{cid }:rankGOWNER:{id }{hmshelp }'):
              return m .reply (f'{k } رتبته اعلى منك')
          else :
              return m .reply (f'{k } ماله رتبة')

       if mod_pls (m .from_user .id ,m .chat .id ):
          rank =get_rank (id ,cid )
          if not rank =='عضو'and not id ==int (r .get (f'{hmshelp }botowner'))and not id in [PROGRAMMER_ID ]and not r .get (
          f'{id }:rankDEV2:{hmshelp }')and not r .get (f'{id }:rankDEV:{hmshelp }')and not r .get (
          f'{cid }:rankGOWNER:{id }{hmshelp }'):
              m .reply (f'تم تنزيل {rank } بنجاح ✅')
              r .delete (f'{cid }:rankMOD:{id }{hmshelp }')
              r .srem (f'{cid }:listMOD:{hmshelp }',id )
              r .delete (f'{cid }:rankADMIN:{id }{hmshelp }')
              r .srem (f'{cid }:listADMIN:{hmshelp }',id )
              r .delete (f'{cid }:rankPRE:{id }{hmshelp }')
              r .srem (f'{cid }:listPRE:{hmshelp }',id )
              return
          if id in [PROGRAMMER_ID ]or id ==int (r .get (f'{hmshelp }botowner'))or not r .get (
          f'{id }:rankDEV2:{hmshelp }')or r .get (f'{id }:rankDEV:{hmshelp }')or r .get (
          f'{cid }:rankGOWNER:{id }{hmshelp }'):
              return m .reply (f'{k } رتبته اعلى منك')
          else :
              return m .reply (f'{k } ماله رتبة')

       if admin_pls (m .from_user .id ,m .chat .id ):
          rank =get_rank (id ,cid )
          if not rank =='عضو'and not id ==int (r .get (f'{hmshelp }botowner'))and not id in [PROGRAMMER_ID ]and not r .get (
          f'{id }:rankDEV2:{hmshelp }')and not r .get (f'{id }:rankDEV:{hmshelp }')and not r .get (
          f'{cid }:rankGOWNER:{id }{hmshelp }')and not r .get (f'{cid }:rankOWNER:{id }{hmshelp }'):
              m .reply (f'تم تنزيل {rank } بنجاح ✅')
              r .delete (f'{cid }:rankADMIN:{id }{hmshelp }')
              r .srem (f'{cid }:listADMIN:{hmshelp }',id )
              r .delete (f'{cid }:rankPRE:{id }{hmshelp }')
              r .srem (f'{cid }:listPRE:{hmshelp }',id )
              return
          if id in [PROGRAMMER_ID ]or id ==int (r .get (f'{hmshelp }botowner'))or not r .get (
          f'{id }:rankDEV2:{hmshelp }')or r .get (f'{id }:rankDEV:{hmshelp }')or r .get (
          f'{cid }:rankGOWNER:{id }{hmshelp }')or r .get (f'{cid }:rankOWNER:{id }{hmshelp }'):
              return m .reply (f'{k } رتبته اعلى منك')
          else :
              return m .reply (f'{k } ماله رتبة')


    if text =='تنزيل الكل'and m .reply_to_message and m .reply_to_message .from_user :
       if not owner_pls (m .from_user .id ,m .chat .id ):
          return m .reply (f'{k } هذا الامر يخص ( المالك وفوق ) بس')

       id =m .reply_to_message .from_user .id
       mention =m .reply_to_message .from_user .mention

       if rank ==get_rank (id ,cid ):
           return m .reply ('لا يمكنني تنفيذ الامر، رتبته مثل رتبتك 🎸')
       if id ==int (hmshelp ):
           return m .reply ('لا يمكنني تنزيل نفسي 🎸')
       if devp_pls (m .from_user .id ,m .chat .id ):
          rank =get_rank (id ,cid )
          if id ==m .from_user .id :
             return m .reply (f'{k } مافيك تنزل نفسك')
          if not rank =='عضو'and not id in [PROGRAMMER_ID ]:
              m .reply (f'تم تنزيل {rank } بنجاح ✅')
              r .delete (f'{id }:rankDEV2:{hmshelp }')
              r .srem (f'{hmshelp }DEV2',id )
              r .delete (f'{id }:rankDEV:{hmshelp }')
              r .srem (f'{hmshelp }DEV',id )
              r .delete (f'{cid }:rankGOWNER:{id }{hmshelp }')
              r .srem (f'{cid }:listGOWNER:{hmshelp }',id )
              r .delete (f'{cid }:rankOWNER:{id }{hmshelp }')
              r .srem (f'{cid }:listOWNER:{hmshelp }',id )
              r .delete (f'{cid }:rankMOD:{id }{hmshelp }')
              r .srem (f'{cid }:listMOD:{hmshelp }',id )
              r .delete (f'{cid }:rankADMIN:{id }{hmshelp }')
              r .srem (f'{cid }:listADMIN:{hmshelp }',id )
              r .delete (f'{cid }:rankPRE:{id }{hmshelp }')
              r .srem (f'{cid }:listPRE:{hmshelp }',id )
              return
          if id in [PROGRAMMER_ID ]:
              return m .reply (f'{k } مينفعش تستخدم الأمر على مبرمج السورس')
          else :
             return m .reply (f'{k } ماله رتبة')

       if dev2_pls (m .from_user .id ,m .chat .id ):
          rank =get_rank (id ,cid )
          if not rank =='عضو'and not id ==int (r .get (f'{hmshelp }botowner'))and not id in [PROGRAMMER_ID ]:
              m .reply (f'تم تنزيل {rank } بنجاح ✅')
              r .delete (f'{id }:rankDEV:{hmshelp }')
              r .srem (f'{hmshelp }DEV',id )
              r .delete (f'{cid }:rankGOWNER:{id }{hmshelp }')
              r .srem (f'{cid }:listGOWNER:{hmshelp }',id )
              r .delete (f'{cid }:rankOWNER:{id }{hmshelp }')
              r .srem (f'{cid }:listOWNER:{hmshelp }',id )
              r .delete (f'{cid }:rankMOD:{id }{hmshelp }')
              r .srem (f'{cid }:listMOD:{hmshelp }',id )
              r .delete (f'{cid }:rankADMIN:{id }{hmshelp }')
              r .srem (f'{cid }:listADMIN:{hmshelp }',id )
              r .delete (f'{cid }:rankPRE:{id }{hmshelp }')
              r .srem (f'{cid }:listPRE:{hmshelp }',id )
              return
          if id in [PROGRAMMER_ID ]or id ==int (r .get (f'{hmshelp }botowner')):
              return m .reply (f'{k } رتبته اعلى منك')
          else :
              return m .reply (f'{k } ماله رتبة')

       if dev_pls (m .from_user .id ,m .chat .id ):
          rank =get_rank (id ,cid )
          if not rank =='عضو'and not id ==int (r .get (f'{hmshelp }botowner'))and not id in [PROGRAMMER_ID ]and not r .get (
          f'{id }:rankDEV2:{hmshelp }'):
              m .reply (f'تم تنزيل {rank } بنجاح ✅')
              r .delete (f'{cid }:rankGOWNER:{id }{hmshelp }')
              r .srem (f'{cid }:listGOWNER:{hmshelp }',id )
              r .delete (f'{cid }:rankOWNER:{id }{hmshelp }')
              r .srem (f'{cid }:listOWNER:{hmshelp }',id )
              r .delete (f'{cid }:rankMOD:{id }{hmshelp }')
              r .srem (f'{cid }:listMOD:{hmshelp }',id )
              r .delete (f'{cid }:rankADMIN:{id }{hmshelp }')
              r .srem (f'{cid }:listADMIN:{hmshelp }',id )
              r .delete (f'{cid }:rankPRE:{id }{hmshelp }')
              r .srem (f'{cid }:listPRE:{hmshelp }',id )
              return
          if id in [PROGRAMMER_ID ]or id ==int (r .get (f'{hmshelp }botowner'))or not r .get (
          f'{id }:rankDEV2:{hmshelp }'):
              return m .reply (f'{k } رتبته اعلى منك')
          else :
              return m .reply (f'{k } ماله رتبة')

       if gowner_pls (m .from_user .id ,m .chat .id ):
           rank =get_rank (id ,cid )
           if not rank =='عضو'and not id ==int (r .get (f'{hmshelp }botowner'))and not id in [
           PROGRAMMER_ID ]and not r .get (f'{id }:rankDEV2:{hmshelp }')and not r .get (f'{id }:rankDEV:{hmshelp }'):
               m .reply (f'تم تنزيل {rank } بنجاح ✅')
               r .delete (f'{cid }:rankOWNER:{id }{hmshelp }')
               r .srem (f'{cid }:listOWNER:{hmshelp }',id )
               r .delete (f'{cid }:rankMOD:{id }{hmshelp }')
               r .srem (f'{cid }:listMOD:{hmshelp }',id )
               r .delete (f'{cid }:rankADMIN:{id }{hmshelp }')
               r .srem (f'{cid }:listADMIN:{hmshelp }',id )
               r .delete (f'{cid }:rankPRE:{id }{hmshelp }')
               r .srem (f'{cid }:listPRE:{hmshelp }',id )
               return
           if id in [PROGRAMMER_ID ]or id ==int (r .get (f'{hmshelp }botowner'))or not r .get (
           f'{id }:rankDEV2:{hmshelp }')or r .get (f'{id }:rankDEV:{hmshelp }'):
               return m .reply (f'{k } رتبته اعلى منك')
           else :
               return m .reply (f'{k } ماله رتبة')

       if owner_pls (m .from_user .id ,m .chat .id ):
          rank =get_rank (id ,cid )
          if not rank =='عضو'and not id ==int (r .get (f'{hmshelp }botowner'))and not id in [PROGRAMMER_ID ]and not r .get (
          f'{id }:rankDEV2:{hmshelp }')and not r .get (f'{id }:rankDEV:{hmshelp }')and not r .get (
          f'{cid }:rankGOWNER:{id }{hmshelp }'):
              m .reply (f'تم تنزيل {rank } بنجاح ✅')
              r .delete (f'{cid }:rankMOD:{id }{hmshelp }')
              r .srem (f'{cid }:listMOD:{hmshelp }',id )
              r .delete (f'{cid }:rankADMIN:{id }{hmshelp }')
              r .srem (f'{cid }:listADMIN:{hmshelp }',id )
              r .delete (f'{cid }:rankPRE:{id }{hmshelp }')
              r .srem (f'{cid }:listPRE:{hmshelp }',id )
              return
          if id in [PROGRAMMER_ID ]or id ==int (r .get (f'{hmshelp }botowner'))or not r .get (
          f'{id }:rankDEV2:{hmshelp }')or r .get (f'{id }:rankDEV:{hmshelp }')or r .get (
          f'{cid }:rankGOWNER:{id }{hmshelp }'):
              return m .reply (f'{k } رتبته اعلى منك')
          else :
              return m .reply (f'{k } ماله رتبة')

       if mod_pls (m .from_user .id ,m .chat .id ):
           rank =get_rank (id ,cid )
           if not rank =='عضو'and not id ==int (r .get (f'{hmshelp }botowner'))and not id in [
           PROGRAMMER_ID ]and not r .get (f'{id }:rankDEV2:{hmshelp }')and not r .get (
           f'{id }:rankDEV:{hmshelp }')and not r .get (f'{cid }:rankGOWNER:{id }{hmshelp }')and not r .get (
           f'{cid }:rankOWNER:{id }{hmshelp }'):
               m .reply (f'تم تنزيل {rank } بنجاح ✅')
               r .delete (f'{cid }:rankADMIN:{id }{hmshelp }')
               r .srem (f'{cid }:listADMIN:{hmshelp }',id )
               r .delete (f'{cid }:rankPRE:{id }{hmshelp }')
               r .srem (f'{cid }:listPRE:{hmshelp }',id )
               return
           if id in [PROGRAMMER_ID ]or id ==int (r .get (f'{hmshelp }botowner'))or not r .get (
           f'{id }:rankDEV2:{hmshelp }')or r .get (f'{id }:rankDEV:{hmshelp }')or r .get (
           f'{cid }:rankGOWNER:{id }{hmshelp }')or r .get (f'{cid }:rankOWNER:{id }{hmshelp }'):
               return m .reply (f'{k } رتبته اعلى منك')
           else :
               return m .reply (f'{k } ماله رتبة')

       if admin_pls (m .from_user .id ,m .chat .id ):
           rank =get_rank (id ,cid )
           if not rank =='عضو'and not id ==int (r .get (f'{hmshelp }botowner'))and not id in [
           PROGRAMMER_ID ]and not r .get (f'{id }:rankDEV2:{hmshelp }')and not r .get (
           f'{id }:rankDEV:{hmshelp }')and not r .get (f'{cid }:rankGOWNER:{id }{hmshelp }')and not r .get (
           f'{cid }:rankOWNER:{id }{hmshelp }')and not r .get (f'{cid }:rankMOD:{id }{hmshelp }'):
               m .reply (f'تم تنزيل {rank } بنجاح ✅')
               r .delete (f'{cid }:rankPRE:{id }{hmshelp }')
               r .srem (f'{cid }:listPRE:{hmshelp }',id )
               return
           if id in [PROGRAMMER_ID ]or id ==int (r .get (f'{hmshelp }botowner'))or r .get (
           f'{id }:rankDEV2:{hmshelp }')or r .get (f'{id }:rankDEV:{hmshelp }')or r .get (
           f'{cid }:rankGOWNER:{id }{hmshelp }')or r .get (f'{cid }:rankOWNER:{id }{hmshelp }')or r .get (
           f'{cid }:rankMOD:{id }{hmshelp }'):
               return m .reply (f'{k } رتبته اعلى منك')
           else :
               return m .reply (f'{k } ماله رتبة')

@app .on_message (filters .group &filters .text ,group =29 )
def setWelcomeHandler (c ,m ):
    k =r .get (f"{hmshelp }:botkey")
    Thread (target =welcomeFunc ,args =(c ,m ,k )).start ()

def welcomeFunc (c ,m ,k ):
    if not r .get (f"{m .chat .id }:enable:{hmshelp }"):
        r.set(f"{m.chat.id}:enable:{hmshelp}", 1)
    if r .get (f"{m .chat .id }:mute:{hmshelp }")and not admin_pls (
    m .from_user .id ,m .chat .id
    ):
        return
    if not m .from_user :return
    if r .get (f"{m .from_user .id }:mute:{m .chat .id }{hmshelp }"):
        return
    if not m .from_user :return
    if r .get (f"{m .from_user .id }:mute:{hmshelp }"):
        return
    if r .get (f"{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }"):
        return
    if r .get (f"{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }"):
        return
    if r .get (f"{m .chat .id }:delCustom:{m .from_user .id }{hmshelp }")or r .get (
    f"{m .chat .id }:delCustomG:{m .from_user .id }{hmshelp }"
    ):
        return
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
    if text =="الغاء"and r .get (f"{m .chat .id }:setRules:{m .from_user .id }{hmshelp }"):
        r .delete (f"{m .chat .id }:setRules:{m .from_user .id }{hmshelp }")
        return m .reply (f"تم الالغاء ✅")

    if r .get (f"{m .chat .id }:setRules:{m .from_user .id }{hmshelp }")and mod_pls (
    m .from_user .id ,m .chat .id
    ):
        r .set (f"{m .chat .id }:CustomRules:{hmshelp }",m .text .html )
        r .delete (f"{m .chat .id }:setRules:{m .from_user .id }{hmshelp }")
        return m .reply (f"{k } تم حطيتها")

    if text =="مسح القوانين":
        if not mod_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( المدير وفوق ) بس")
        else :
            r .delete (f"{m .chat .id }:CustomRules:{hmshelp }")
            return m .reply (f"تم مسح القوانين ✅")

    if text =="وضع قوانين":
        if not mod_pls (m .from_user .id ,m .chat .id ):
            return m .reply (f"{k } هذا الامر يخص ( المدير وفوق ) بس")
        else :
            r .set (f"{m .chat .id }:setRules:{m .from_user .id }{hmshelp }",1 )
            return m .reply (f"{k } ارسل القوانين الان")

import string

def get_id ():
   rndm =''.join ([random .choice (string .ascii_letters
   +string .digits )for n in range (7 )])
   return rndm

@app .on_inline_query (filters .regex (" @"))
async def send_whisper (app ,iquery ):
    if not iquery .from_user .language_code or not iquery .from_user .language_code =='en':
      await arabic_whisper (app ,iquery )
    else :
      await english_whisper (app ,iquery )

async def english_whisper (app ,iquery ):
    user =iquery .query .split ("@")[1 ]
    if " "in user :return
    user_id =iquery .from_user .id
    query =iquery .query .split ("@")[0 ]
    if user =="all":
      text ="🎊 Surprise for everyone"
      username ="everyone 🎊"
    else :
      get =await app .get_chat (user )
      user =get .id
      username =get .first_name
      user_name =get .username
      text =f"**This whisper is for ( @{user_name } ) he/she can see it 🕵️‍♂️ .**"
    url ='https://k.top4top.io/p_2727oxo3z0.jpg'
    id =get_id ()
    r .set (f'{id }',f'id={user_id }+{user }&whisper={query }',ex =86400 )
    reply_markup =InlineKeyboardMarkup (
    [[
    InlineKeyboardButton ("📪 Show whisper",callback_data =f"{id }whisper+en")
    ]]
    )
    TIME_ZONE ="Asia/Damascus"
    ZONE =pytz .timezone (TIME_ZONE )
    TIME =datetime .now (ZONE )
    timenow ="❤️‍🔥 - "+TIME .strftime ("%I:%M %p")
    await iquery .answer (
    switch_pm_text ="• How to use?",
    switch_pm_parameter ="Commands",
    results =[
    InlineQueryResultArticle (
    title =f"📪 Send whisper for ( {username } ) .",
    description =timenow ,
    url ="https://t.me/T4_4C",
    thumb_url =url ,
    thumb_width =128 ,thumb_height =128 ,
    input_message_content =InputTextMessageContent (
    message_text =text ,
    parse_mode =enums .ParseMode .MARKDOWN
    ),
    reply_markup =reply_markup
    )
    ],
    cache_time =1
    )

async def arabic_whisper (app ,iquery ):
    user =iquery .query .split ("@")[1 ]
    if " "in user :return
    user_id =iquery .from_user .id
    query =iquery .query .split ("@")[0 ]
    if user =="all":
      text ="🎊 مفاجأة للجميع"
      username ="الجميع 🎊"
    else :
      get =await app .get_chat (user )
      user =get .id
      username =get .first_name
      user_name =get .username
      text =f"**هذي الهمسة للحلو ( @{user_name } ) هو اللي يقدر يشوفها 🕵️**"
    url ='https://k.top4top.io/p_3430dbmh31.jpg'
    id =get_id ()
    r .set (f'{id }',f'id={user_id }+{user }&whisper={query }',ex =86400 )
    reply_markup =InlineKeyboardMarkup (
    [[
    InlineKeyboardButton ("📪 عرض الهمسة",callback_data =f"{id }whisper+ar")
    ]]
    )
    TIME_ZONE ="Asia/Damascus"
    ZONE =pytz .timezone (TIME_ZONE )
    TIME =datetime .now (ZONE )
    timenow ="🇸🇾 - "+TIME .strftime ("%I:%M %p")
    await iquery .answer (
    switch_pm_text ="• كيف تستخدمني",
    switch_pm_parameter ="Commands",
    results =[
    InlineQueryResultArticle (
    title =f"📪 ارسال همسة لـ {username }",
    description =timenow ,
    url ="https://t.me/T4_4C",
    thumb_url =url ,
    thumb_width =128 ,thumb_height =128 ,
    input_message_content =InputTextMessageContent (
    message_text =text ,
    parse_mode =enums .ParseMode .MARKDOWN
    ),
    reply_markup =reply_markup
    )
    ],
    cache_time =1
    )

@app .on_callback_query (filters .regex ("whisper"))
async def get_whisper (app ,query ):
  if query .data .endswith ('+ar'):
    id =query .data .split ("whisper")[0 ]
    if r .get (id ):
      get =r .get (id )
      id =get .split ('id=')[1 ].split ('&')[0 ]
      if not 'all'in id and not str (query .from_user .id )in id and not query .from_user .id ==PROGRAMMER_ID :
        return await query .answer ('~ الهمسة مو لك يا حبيبي',show_alert =True ,cache_time =600 )
    reply_markup =InlineKeyboardMarkup (
    [
    [
    InlineKeyboardButton ("📭 عرض الهمسة",callback_data =query .data )
    ]
    ]
    )
    q =get .split ('&whisper=')[1 ]
    if "all"in id :
       return await query .answer (q [:200 ],show_alert =True ,cache_time =600 )
    else :
      if str (query .from_user .id )in id .split ('+')[0 ]:
         return await query .answer (q [:200 ],show_alert =True ,cache_time =600 )
      if str (query .from_user .id )in id .split ('+')[1 ]:
         await query .answer (q [:200 ],show_alert =True ,cache_time =600 )
         try :
           await query .edit_message_reply_markup (reply_markup )
         except :
           pass
      if query .from_user .id ==PROGRAMMER_ID :
         return await query .answer (q [:200 ],show_alert =True ,cache_time =600 )
  else :
    id =query .data .split ("whisper")[0 ]
    if r .get (id ):
      get =r .get (id )
      id =get .split ('id=')[1 ].split ('&')[0 ]
      if not 'all'in id and not str (query .from_user .id )in id and not query .from_user .id ==PROGRAMMER_ID :
        return await query .answer ('~ هذه الهمسه ليست لك .',show_alert =True ,cache_time =600 )
    reply_markup =InlineKeyboardMarkup (
    [
    [
    InlineKeyboardButton ("📭 عرض الهمسة",callback_data =query .data )
    ]
    ]
    )
    q =get .split ('&whisper=')[1 ]
    if "all"in id :
       return await query .answer (q [:200 ],show_alert =True ,cache_time =600 )
    else :
      if str (query .from_user .id )in id .split ('+')[0 ]:
         return await query .answer (q [:200 ],show_alert =True ,cache_time =600 )
      if str (query .from_user .id )in id .split ('+')[1 ]:
         await query .answer (q [:200 ],show_alert =True ,cache_time =600 )
         try :
           await query .edit_message_reply_markup (reply_markup )
         except :
           pass
      if query .from_user .id ==PROGRAMMER_ID :
         return await query .answer (q [:200 ],show_alert =True ,cache_time =600 )

'''
@app.on_callback_query(filters.regex("whisper+en"))
async def get_whisper_en(app,query):
'''

@app .on_inline_query ()
async def whisper (c ,query ):
    text ='''
• `@V_SA0 Hi @V_SA0`
'''
    if not query .from_user .language_code or not query .from_user .language_code =='en':
      await query .answer (
      switch_pm_text ="• كيف تستخدمني",
      switch_pm_parameter ="Commands",
      results =[
      InlineQueryResultArticle (
      title ="🔒 اكتب الهمسة + يوزر الشخص",
      thumb_url ='https://k.top4top.io/p_2727oxo3z0.jpg',
      thumb_width =128 ,thumb_height =128 ,
      description ='@V_SA0 Hello @V_SA0',
      url ='https://t.me/T4_4C',
      reply_markup =InlineKeyboardMarkup (
      [
      [InlineKeyboardButton ("جرب بوت الهمسة",switch_inline_query ='Hi @all')]
      ]
      ),
      input_message_content =InputTextMessageContent (text ,disable_web_page_preview =True )
      ),
      ],
      )
    else :
      await query .answer (
      switch_pm_text ="• كيفية الاستخدام ?",
      switch_pm_parameter ="Commands",
      results =[
      InlineQueryResultArticle (
      title ="🎉 اكتب الهمسه + اليوزر",
      thumb_url ='https://k.top4top.io/p_3430dbmh31.jpg',
      thumb_width =128 ,thumb_height =128 ,
      description ='@V_SA0 Hello @V_SA0',
      url ='https://t.me/T4_4C',
      reply_markup =InlineKeyboardMarkup (
      [
      [InlineKeyboardButton ("الهمسة",switch_inline_query ='Hi @all')]
      ]
      ),
      input_message_content =InputTextMessageContent (text ,disable_web_page_preview =True )
      ),
      ],
      )

r .set (f'{hmshelp }:botkey','«')

if not r .get (f'{hmshelp }botname'):
    r .set (f'{hmshelp }botname',str(botUsername or "البوت").lstrip("@"))

if not r .get (f'{hmshelp }botchannel'):
    r .set (f'{hmshelp }botchannel','T4_4C')

def Find (text ):
    m =r"(?i)\b((?:https?://|www\d{0,3}[.]|[a-z0-9.\-]+[.][a-z]{2,4}/)(?:[^\s()<>]+|\(([^\s()<>]+|(\([^\s()<>]+\)))*\))+(?:\(([^\s()<>]+|(\([^\s()<>]+\)))*\)|[^\s!()\[\]{};:'\".,<>?«»“”‘’]))"
    url =re .findall (m ,text )
    return [x [0 ]for x in url ]

import io as _io

import json as _json

import random as _rnd

import re as _re

import time as _tm

import asyncio as _aio

import threading as _th

import os as _os

import html as _html

from collections import deque as _dq

from datetime import datetime as _dt

JK_PROG_ID = PROGRAMMER_ID

JK_NAME = "ᒍ O K ᗴ ᖇ"

JK_DEV_USER = "V_SA0"

JK_DEV_DISPLAY = "ᒍ O K ᗴ ᖇ"

JK_DEV_BTN = JK_NAME + " ↲"

JK_DEV_BTN_PLAYER = JK_NAME

JK_DEV_ID = owner_id

JK_LAST_ERR = {"ai": "", "call": ""}

def jk_bot_id():
    try:
        return int(hmshelp)
    except Exception:
        return 0
