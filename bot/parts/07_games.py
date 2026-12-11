# -*- coding: utf-8 -*-
"""Games, quizzes and bank systems. Generated from the supplied bot source; loaded in manifest order."""

SOURCE_DEV_URL = SOURCE_RIGHTS.SOURCE_DEV_URL

SOURCE_DEV_NAME = SOURCE_RIGHTS.SOURCE_DEV_NAME

SOURCE_CAPTION = SOURCE_RIGHTS.SOURCE_CAPTION

def send_source_menu(c, m):
    """نفس قائمة السورس، وزر جوكر (المطور) ازرق"""
    msg = _send_source_menu_orig(c, m)
    try:
        add_url = f'https://t.me/{botUsername}?startgroup=Commands&admin=ban_users+restrict_members+delete_messages+add_admins+change_info+invite_users+pin_messages+manage_call+manage_chat+manage_video_chats+promote_members'
        top = [("𓏺 𝗚𝗥𝗢𝗨𝗣 .", "url", SOURCE_GROUP_URL)] if SOURCE_GROUP_URL else []
        if SOURCE_CHANNEL_URL:
            top.append(("𓏺 𝗖𝗛𝗔𝗡𝗡𝗘𝗟 .", "url", SOURCE_CHANNEL_URL))
        rows = ([top] if top else []) + [[(SOURCE_DEV_NAME, "url", SOURCE_DEV_URL, "primary")],
                [("❤️ اضف البوت الي مجموعتك", "url", add_url)]]
        if msg is not None:
            jk_api("editMessageReplyMarkup", {"chat_id": msg.chat.id, "message_id": msg.id,
                                              "reply_markup": _json.dumps(jk_kb(rows))})
    except Exception as e:
        print(f"source menu style: {e}")
    return msg

def gamesFunc (c ,m ,k ,channel ):
   text =m .text or ""
   if not r .get (f'{m .chat .id }:enable:{hmshelp }'):
       r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
   if r .get (f'{m .from_user .id }:gbangames:{hmshelp }'):return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:delCustom:{m .from_user .id }{hmshelp }')or r .get (f'{m .chat .id }:delCustomG:{m .from_user .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return
   text =m .text
   name =get_bot_name()
   if text .startswith (f'{name } '):
      text =text .replace (f'{name } ','')
   if r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }'):
     text =r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }')
   if r .get (f'Custom:{hmshelp }&text={text }'):
     text =r .get (f'Custom:{hmshelp }&text={text }')
   if r .get (f'{m .chat .id }:disableGames:{hmshelp }'):return

   if r .get (f'{m .from_user .id }:toTrans:{m .chat .id }{hmshelp }'):
      if not re .findall ('[0-9]+',text ):
        r .delete (f'{m .from_user .id }:toTrans:{m .chat .id }{hmshelp }')
        return m .reply (f'{k } لازم يكون ارقام')
      acc_id =int (re .findall ('[0-9]+',text )[0 ])
      acc_id_from =int (r .get (f'{m .from_user .id }:bankID'))
      if acc_id ==acc_id_from :
        r .delete (f'{m .from_user .id }:toTrans:{m .chat .id }{hmshelp }')
        return m .reply (f'{k } مافيك تحول لنفسك')
      floos_to_trans =int (r .get (f'{m .from_user .id }:toTrans:{m .chat .id }{hmshelp }'))
      r .delete (f'{m .from_user .id }:toTrans:{m .chat .id }{hmshelp }')
      if not r .sismember ('BankList',m .from_user .id ):
        return m .reply (f'{k } ماعندك حساب بنكي ارسل ↢ ( `انشاء حساب بنكي` )')
      if not r .get (f'{m .from_user .id }:Floos'):
        floos =0
      else :
        floos =int (r .get (f'{m .from_user .id }:Floos'))
      if floos_to_trans >floos :
        return m .reply (f'{k } فلوسك ماتكفي')
      else :
        if not r .get (f'{acc_id }:getAccBank'):
          return m .reply (f'{k } مافي حساب بنكي كذا')
        else :
          id_to =int (r .get (f'{acc_id }:getAccBank'))
          if not r .sismember ('BankList',id_to ):
            return m .reply (f'{k } ماعنده حساب بأي بنك')
          if r .get (f'{id_to }:bankName'):
            name_to =r .get (f'{id_to }:bankName')[:10 ]
          else :
            gett =c .get_users (int (r .get (f'{acc_id }:getAccBank')))
            name_to =gett .first_name [:10 ]
            r .set (f'{id_to }:bankName',name_to )
          if floos_to_trans ==floos :
            r .delete (f'{m .from_user .id }:Floos')
          else :
            r .set (f'{m .from_user .id }:Floos',floos -floos_to_trans )
          bank_to =r .get (f'{id_to }:bankType')
          bank_from =r .get (f'{m .from_user .id }:bankType')
          name_from =r .get (f'{m .from_user .id }:bankName')[:10 ]or m .from_user .first_name [:10 ]
          mention_from =f'[{name_from }](tg://user?id={m .from_user .id })'
          mention_to =f'[{name_to }](tg://user?id={id_to })'
          if not r .get (f'{id_to }:Floos'):
            floos_to =0
          else :
            floos_to =int (r .get (f'{id_to }:Floos'))
          txt ='حوالة صادرة\n\nمن: {}\nحساب رقم: {}\nبنك: {}\nالى: {}\nحساب رقم: {}\nبنك: {}'.format (mention_from ,acc_id_from ,bank_from ,mention_to ,acc_id ,bank_to )
          if bank_from !=bank_to :
             floos_to_tran =int (floos_to_trans -floos_to_trans /10 )
             txt +='\nخصمت 10% ضريبة بنك الى بنك'
             txt +=f'\nالمبلغ: {floos_to_tran } ريال 💸'
          else :
             floos_to_tran =floos_to_trans
             txt +=f'\nالمبلغ: {floos_to_tran } ريال 💸'
          r .set (f'{id_to }:Floos',floos_to +floos_to_tran )
          return m .reply (txt ,disable_web_page_preview =True )

   if r .get (f'{m .from_user .id }:createBank:{m .chat .id }'):
     r .delete (f'{m .from_user .id }:createBank:{m .chat .id }')
     if r .get (f'{m .from_user .id }:bankID'):
       id =int (r .get (f'{m .from_user .id }:bankID'))
       floos_to_add =0
     else :
       id ='4'
       floos_to_add =2000
       for a in range (15 ):
         id +=str (random .randint (1 ,9 ))
     if not r .get (f'{m .from_user .id }:Floos'):
       floos =0
     else :
       floos =int (r .get (f'{m .from_user .id }:Floos'))
     '''
     if not text in ['الاهلي','راجحي', 'الانماء','عبد الفتاح السيسي']:
       return m.reply(f'{k} مافيه بنك بهالاسم')
     '''

   if text =="تفعيل الايموجي":
     if not mod_pls (m .from_user .id ,m .chat .id ):
         return m .reply (f"{k } هذا الامر يخص ( المدير وفوق ) بس")
     else :
         if r .get (f"{m .chat .id }:disableEmoji:{m .chat .id }"):
             r .delete (f"{m .chat .id }:disableEmoji:{m .chat .id }")
             return m .reply (
             f"{k } من「 {m .from_user .mention } 」\n{k } تم فعلت الايموجي\n"
             )
         else :
             return m .reply (
             f"{k } من「 {m .from_user .mention } 」\n{k } الايموجي مفعل من قبل\n"
             )

   if text =="تعطيل الايموجي":
     if not mod_pls (m .from_user .id ,m .chat .id ):
         return m .reply (f"{k } هذا الامر يخص ( المدير وفوق ) بس")
     else :
         if not r .get (f"{m .chat .id }:disableEmoji:{m .chat .id }"):
             r .set (f"{m .chat .id }:disableEmoji:{m .chat .id }",1 )
             return m .reply (
             f"{k } من「 {m .from_user .mention } 」\n{k } تم عطلت الايموجي\n"
             )
         else :
             return m .reply (
             f"{k } من「 {m .from_user .mention } 」\n{k } الايموجي معطل من قبل\n"
             )

   if text =="اضف ايموجي":
     if not mod_pls (m .from_user .id ,m .chat .id ):
         return m .reply (f"{k } هذا الامر يخص ( المدير وفوق ) بس")
     else :
         if not m .reply_to_message or not m .reply_to_message .entities :
             return m .reply (f"{k } يرجى الرد على رسالة تحتوي على الايموجي")

         emoji_id =None
         for entity in m .reply_to_message .entities :
             if entity .type =="custom_emoji":
                 emoji_id =entity .custom_emoji_id
                 break

         if emoji_id :
             r .sadd (f"{m .chat .id }:allowedEmojis:{m .chat .id }",emoji_id )
             return m .reply (
             f"{k } من「 {m .from_user .mention } 」\n{k } تم اضفت الايموجي للقائمة\n"
             )
         else :
             return m .reply (f"{k } ما لقيت ايموجي في الرسالة")

   if text =="حذف ايموجي":
     if not mod_pls (m .from_user .id ,m .chat .id ):
         return m .reply (f"{k } هذا الامر يخص ( المدير وفوق ) بس")
     else :
         if not m .reply_to_message or not m .reply_to_message .entities :
             return m .reply (f"{k } يرجى الرد على رسالة تحتوي على الايموجي")

         emoji_id =None
         for entity in m .reply_to_message .entities :
             if entity .type =="custom_emoji":
                 emoji_id =entity .custom_emoji_id
                 break

         if emoji_id :
             r .srem (f"{m .chat .id }:allowedEmojis:{m .chat .id }",emoji_id )
             return m .reply (
             f"{k } من「 {m .from_user .mention } 」\n{k } تم حذفت الايموجي من القائمة\n"
             )
         else :
             return m .reply (f"{k } ما لقيت ايموجي في الرسالة")

   if text =='توب'or text =='التوب':
     m .reply (f'{k } اهلين فيك في قوائم التوب\n\n• اختر التوب المراد الاطلاع عليه',
     reply_markup =InlineKeyboardMarkup (
     [
     [
     InlineKeyboardButton ('الفلوس 💸',callback_data =f'topfloos:{m .from_user .id }'),
     InlineKeyboardButton ('الحرامية 💰',callback_data =f'topzrf:{m .from_user .id }'),
     ],
     [
     InlineKeyboardButton ('ᒍ O K ᗴ ᖇ',url =f't.me/{channel }')
     ]
     ]
     ))

   if text =='توب الفلوس':
     if not r .smembers ('BankList'):
       return m .reply (f'{k } مافيه حسابات بالبنك')
     else :
       rep =InlineKeyboardMarkup (
       [[InlineKeyboardButton ('ᒍ O K ᗴ ᖇ',url =f't.me/{channel }')]]
       )
       if r .get ('BankTop'):
          text =r .get ('BankTop')
          if not r .get (f'{m .from_user .id }:Floos'):
            floos =0
          else :
            floos =int (r .get (f'{m .from_user .id }:Floos'))
          get =r .ttl ('BankTop')
          wait =time .strftime ('%M:%S',time .gmtime (get ))
          text +='\n━━━━━━━━━'
          text +=f'\n# You ) {floos :,} 💸 l {m .from_user .first_name }'
          text +=f'\n\n[قوانين التُوب](https://t.me/{botUsername }?start=rules)'
          text +=f'\n\nالقائمة تتحدث بعد {wait } دقيقة'
          return m .reply (text ,disable_web_page_preview =True ,reply_markup =rep )
       else :
          users =[]
          ccc =0
          for user in r .smembers ('BankList'):
            ccc +=1
            id =int (user )
            if r .get (f'{id }:bankName'):
              name =r .get (f'{id }:bankName')[:10 ]
            else :
              try :
                name =c .get_chat (id ).first_name
                r .set (f'{id }:bankName',name )
              except :
                name ='INVALID_NAME'
                r .set (f'{id }:bankName',name )
            if not r .get (f'{id }:Floos'):
              floos =0
            else :
              floos =int (r .get (f'{id }:Floos'))
            users .append ({'name':name ,'money':floos })
          top =get_top (users )
          text ='توب 20 اغنى اشخاص:\n\n'
          count =0
          for user in top :
            count +=1
            if count ==21 :
              break
            emoji =get_emoji_bank (count )
            floos =user ['money']
            name =user ['name']
            text +=f'**{emoji }{floos :,}** 💸 l {name .replace ("*","").replace ("`","").replace ("|","").replace ("#","").replace ("<","").replace (">","").replace ("_","")}\n'
          r .set ('BankTop',text ,ex =300 )
          if not r .get (f'{m .from_user .id }:Floos'):
            floos_from_user =0
          else :
            floos_from_user =int (r .get (f'{m .from_user .id }:Floos'))
          text +='\n━━━━━━━━━'
          text +=f'\n# You ) {floos_from_user :,} 💸 l {m .from_user .first_name }'
          text +=f'\n\n[قوانين التُوب](https://t.me/{botUsername }?start=rules)'
          get =r .ttl ('BankTop')
          wait =time .strftime ('%M:%S',time .gmtime (get ))
          text +=f'\n\nالقائمة تتحدث بعد {wait } دقيقة'
          return m .reply (text ,disable_web_page_preview =True ,reply_markup =rep )


   if text =='توب الحراميه'or text =='توب الحرامية'or text =='توب الزرف':
     if not r .smembers ('BankList'):
       return m .reply (f'{k } مافيه حسابات بالبنك')
     else :
       rep =InlineKeyboardMarkup (
       [[InlineKeyboardButton ('ᒍ O K ᗴ ᖇ',url =f't.me/{channel }')]]
       )
       if r .get ('BankTopZRF'):
          text =r .get ('BankTopZRF')
          if not r .get (f'{m .from_user .id }:Zrf'):
            zrf =0
          else :
            zrf =int (r .get (f'{m .from_user .id }:Zrf'))
          get =r .ttl ('BankTopZRF')
          wait =time .strftime ('%M:%S',time .gmtime (get ))
          text +='\n━━━━━━━━━'
          text +=f'\n# You ) {zrf :,} 💰 l {m .from_user .first_name }'
          text +=f'\n\n[قوانين التُوب](https://t.me/{botUsername }?start=rules)'
          text +=f'\n\nالقائمة تتحدث بعد {wait } دقيقة'
          return m .reply (text ,disable_web_page_preview =True ,reply_markup =rep )
       else :
          users =[]
          ccc =0
          for user in r .smembers ('BankList'):
            ccc +=1
            id =int (user )
            if r .get (f'{id }:bankName'):
              name =r .get (f'{id }:bankName')[:10 ]
            else :
              try :
                name =c .get_chat (id ).first_name
                r .set (f'{id }:bankName',name )
              except :
                name ='INVALID_NAME'
                r .set (f'{id }:bankName',name )
            if not r .get (f'{id }:Zrf'):
              zrf =0
            else :
              zrf =int (r .get (f'{id }:Zrf'))
            users .append ({'name':name ,'money':zrf })
          top =get_top (users )
          text ='توب 20 اكثر الحراميه زرفًا:\n\n'
          count =0
          for user in top :
            count +=1
            if count ==21 :
              break
            emoji =get_emoji_bank (count )
            floos =user ['money']
            name =user ['name']
            text +=f'**{emoji }{floos :,}** 💰 l⁪⁬⁪⁬⁮⁪⁬⁪⁬⁮{name .replace ("*","").replace ("`","").replace ("|","").replace ("#","").replace ("<","").replace (">","").replace ("_","")}\n'
          r .set ('BankTopZRF',text ,ex =300 )
          if not r .get (f'{m .from_user .id }:Zrf'):
            floos_from_user =0
          else :
            floos_from_user =int (r .get (f'{m .from_user .id }:Zrf'))
          text +='\n━━━━━━━━━'
          text +=f'\n# You ) {floos_from_user :,} 💰 l {m .from_user .first_name }'
          text +=f'\n\n[قوانين التُوب](https://t.me/{botUsername }?start=rules)'
          get =r .ttl ('BankTopZRF')
          wait =time .strftime ('%M:%S',time .gmtime (get ))
          text +=f'\n\nالقائمة تتحدث بعد {wait } دقيقة'
          m .reply (text ,disable_web_page_preview =True ,reply_markup =rep )

   if text =='تصفير التوب':
     if devp_pls (m .from_user .id ,m .chat .id ):
       if not r .get ('BankTop'):
         return m .reply ('اكتب توب الفلوس وارجع حاول')
       if not r .get ('BankTopZRF'):
         return m .reply ('اكتب توب الحراميه وارجع حاول')
       else :
         m .reply (f'{k } تم صفرت التوب')
         users =[]
         ccc =0
         for user in r .smembers ('BankList'):
            ccc +=1
            id =int (user )
            if r .get (f'{id }:bankName'):
              name =r .get (f'{id }:bankName')[:10 ]
            else :
              try :
                name =c .get_chat (id ).first_name
                r .set (f'{id }:bankName',name )
              except :
                name ='INVALID_NAME'
                r .set (f'{id }:bankName',name )
            if not r .get (f'{id }:Zrf'):
              zrf =0
            else :
              zrf =int (r .get (f'{id }:Zrf'))
            users .append ({'name':name ,'money':zrf })
         top =get_top (users )
         text =''
         count =0
         for user in top :
            count +=1
            if count ==3 :
              break
            emoji =get_emoji_bank (count )
            floos =user ['money']
            name =user ['name']
            text +=f'{emoji }{floos } 💰 l {name }\n'
         r .set (f'BankTopLastZrf',text )
         users =[]
         ccc =0
         for user in r .smembers ('BankList'):
            ccc +=1
            id =int (user )
            if r .get (f'{id }:bankName'):
              name =r .get (f'{id }:bankName')[:10 ]
            else :
              try :
                name =c .get_chat (id ).first_name
                r .set (f'{id }:bankName',name )
              except :
                name ='INVALID_NAME'
                r .set (f'{id }:bankName',name )
            if not r .get (f'{id }:Floos'):
              floos =0
            else :
              floos =int (r .get (f'{id }:Floos'))
         users .append ({'name':name ,'money':floos })
         top =get_top (users )
         text =''
         count =0
         for user in top :
            count +=1
            if count ==3 :
              break
            emoji =get_emoji_bank (count )
            floos =user ['money']
            name =user ['name']
            text +=f'**{emoji }{floos }** 💸 l {name }\n'
         r .set (f'BankTopLast',text )
         keys =r .keys ('*:Floos')
         for a in keys :
           r .delete (a )

   if text =='حسابي':
     if not r .sismember ('BankList',m .from_user .id ):
       return m .reply (f'{k } ماعندك حساب بنكي ارسل ↢ ( `انشاء حساب بنكي` )')
     else :
       card =r .get (f'{m .from_user .id }:bankCard')
       id =int (r .get (f'{m .from_user .id }:bankID'))
       bank =r .get (f'{m .from_user .id }:bankType')
       if not r .get (f'{m .from_user .id }:Floos'):
         floos =0
       else :
         floos =int (r .get (f'{m .from_user .id }:Floos'))
       if r .get (f'{m .from_user .id }:bankName'):
         name =r .get (f'{m .from_user .id }:bankName')
       else :
         name =m .from_user .first_name
       m .reply (f'''{k } الاسم ↢ ⁪⁬⁪⁬⁮⁪⁬⁪⁬⁮{name .replace ("*","").replace ("`","").replace ("|","").replace ("#","").replace ("<","").replace (">","").replace ("_","")}
{k } الحساب ↢ `{id }`
{k } بنك ↢ ( {bank } )
{k } نوع ↢ ( {card } )
{k } الرصيد ↢ ( {floos } ريال 💸 )
''')

   if text =='انشاء حساب بنكي':
      if r .sismember ('BankList',m .from_user .id ):
         bank =r .get (f'{m .from_user .id }:bankType')
         acc_id =int (r .get (f'{m .from_user .id }:bankID'))
         return m .reply (f'{k } عندك حساب في بنك {bank }\n\n{k } لتفاصيل اكثر اكتب\n{k } `حساب {acc_id }`')
      else :

         keyboard =InlineKeyboardMarkup ([
         [
         InlineKeyboardButton ("الاهلي",callback_data ="create_bank_الاهلي"),
         InlineKeyboardButton ("راجحي",callback_data ="create_bank_راجحي")
         ],
         [
         InlineKeyboardButton ("الانماء",callback_data ="create_bank_الانماء")
         ]
         ])
         return m .reply (
         f'– عشان تسوي حساب لازم تختار بنك\n\n{k } اختر البنك من الأزرار أدناه:',
         reply_markup =keyboard
         )

   if text =='مسح حسابي':
     if not r .sismember ('BankList',m .from_user .id ):
       return m .reply (f'{k } ماعندك حساب بنكي')
     else :
       r .srem ('BankList',m .from_user .id )
       m .reply (f'{k } تم حذف حسابك البنكي')

   if text =="الاعدادات":
     if not mod_pls (m .from_user .id ,m .chat .id ):
         return m .reply (f"{k } هذا الامر يخص ( المدير وفوق ) بس")

     settings ={
     "lockAudios":"الصوتيات",
     "lockVideo":"الفيديو",
     "lockVoice":"الصوت",
     "lockPhoto":"الصور",
     "mute":"الدردشة",
     "lockInline":"الانلاين",
     "lockHashtags":"الهشتاق",
     "lockEdit":"التعديل",
     "lockStickers":"الملصقات",
     "lockFiles":"الملفات",
     "lockAnimations":"المتحركات",
     "lockBots":"البوتات",
     "lockTags":"اليوزرات",
     "lockNot":"الاشعارات",
     "lockaddContacts":"الاضافة",
     "lockMessages":"الكلام الكثير",
     "lockSpam":"التكرار",
     "lockChannels":"القنوات",
     "lockEditM":"تعديل الميديا",
     "lockJoin":"الدخول",
     "lockPersian":"الفارسية",
     "lockJoinPersian":"دخول الإيراني",
     }

     buttons =[]
     temp_row =[]

     for i ,(key ,name )in enumerate (settings .items (),1 ):
         status ="🔴"if r .get (f"{m .chat .id }:{key }:{hmshelp }")else "🟢"
         temp_row .append (InlineKeyboardButton (
         f"{name } {status }",
         callback_data =f"settings_toggle_{key }"
         ))

         if i %2 ==0 or i ==len (settings ):
             buttons .append (temp_row )
             temp_row =[]

     buttons .append ([InlineKeyboardButton ("إغلاق القائمة",callback_data ="settings_close")])

     m .reply (
     "⚙️ **إعدادات المجموعة**\n"
     "▬▬▬▬▬▬▬▬▬▬▬▬▬\n"
     "🟢 = مفعل | 🔴 = معطل\n\n"
     "اضغط على الزر لتغيير حالته",
     reply_markup =InlineKeyboardMarkup (buttons )
     )

   if text .startswith ('حساب ')and len (text .split ())==2 and re .findall ('[0-9]+',text ):
      acc_id =int (re .findall ('[0-9]+',text )[0 ])
      if r .get (f'{acc_id }:getAccBank'):
         id =int (r .get (f'{acc_id }:getAccBank'))
         if r .get (f'{id }:bankName'):
           name =r .get (f'{id }:bankName')[:10 ]
         else :
           gett =c .get_users (int (r .get (f'{acc_id }:getAccBank')))
           name =gett .first_name
           r .set (f'{id }:bankName',name )
         bank =r .get (f'{id }:bankType')
         card =r .get (f'{id }:bankCard')
         if not r .get (f'{id }:Floos'):
           floos =0
         else :
           floos =int (r .get (f'{id }:Floos'))
         m .reply (f'''
{k } الاسم ↢ ⁪⁬⁪⁬⁮⁪⁬⁪⁬⁮{name .replace ("*","").replace ("`","").replace ("|","").replace ("#","").replace ("<","").replace (">","").replace ("_","")}
{k } الحساب ↢ `{acc_id }`
{k } بنك ↢ ( {bank } )
{k } نوع ↢ ( {card } )
{k } الرصيد ↢ ( `{floos }` ريال 💸 )

''')

   if text .startswith ('تحويل ')and len (text .split ())==2 and re .findall ('[0-9]+',text ):
      floos_to_trans =int (re .findall ('[0-9]+',text )[0 ])
      if not r .get (f'{m .from_user .id }:Floos'):
        floos =0
      else :
        floos =int (r .get (f'{m .from_user .id }:Floos'))
      if floos_to_trans <200 :
        return m .reply (f'{k } الحد الادنى المسموح هو 200 ريال')
      else :
        if floos_to_trans >floos :
          return m .reply (f'{k } فلوسك ماتكفي')
        if not r .sismember ('BankList',m .from_user .id ):
          return m .reply (f'{k } ماعندك حساب بنكي ارسل ↢ ( `انشاء حساب بنكي` )')
        else :
          r .set (f'{m .from_user .id }:toTrans:{m .chat .id }{hmshelp }',floos_to_trans ,ex =600 )
          return m .reply (f'{k } ارسل الحين رقم حساب البنكي الي تبي تحول له')

   if text .startswith ('حظ ')and len (text .split ())==2 and re .findall ('[0-9]+',text ):
     if not r .sismember ('BankList',m .from_user .id ):
       return m .reply (f'{k } ماعندك حساب بنكي ارسل ↢ ( `انشاء حساب بنكي` )')
     if r .get (f'{m .from_user .id }:BankWaitHZ'):
       get =r .ttl (f'{m .from_user .id }:BankWaitHZ')
       wait =time .strftime ('%M:%S',time .gmtime (get ))
       return m .reply (f'{k } مايمديك تلعب لعبة الحظ الحين ! \n{k } تعال بعد {wait } دقيقة')
     else :
       if not r .get (f'{m .from_user .id }:Floos'):
         floos =0
       else :
         floos =int (r .get (f'{m .from_user .id }:Floos'))
       floos_to_hz =int (re .findall ('[0-9]+',text )[0 ])
       if floos_to_hz ==0 :
         return m .reply (f'{k } مايمدي تلعب بالصفر')
       if floos_to_hz >floos :
         return m .reply (f'{k } فلوسك ماتكفي')
       else :
         r .set (f'{m .from_user .id }:BankWaitHZ',1 ,ex =600 )
         hzz =random .choice (['yes','no'])
         if hzz =='yes':
           fls =floos_to_hz
           floos_com =floos +fls
           r .set (f'{m .from_user .id }:Floos',floos +fls )
           return m .reply (f'{k } مبروك فزت بالحظ !\n{k } فلوسك قبل ↢ ( **{floos }** ريال 💸 )\n{k } فلوسك الحين ↢ ( **{floos_com }** ريال 💸 )')
         else :
           fls =floos -floos_to_hz
           if fls ==0 :
              r .delete (f'{m .from_user .id }:Floos')
           else :
              r .set (f'{m .from_user .id }:Floos',fls )
           return m .reply (f'{k } للأسف خسرت بالحظ !\n{k } فلوسك قبل ↢ ( **{floos }** ريال 💸 )\n{k } فلوسك الحين ↢ ( **{fls }** ريال 💸 )')


   if text =="حظ فلوسي":
     if not r .sismember ('BankList',m .from_user .id ):
       return m .reply (f'{k } ماعندك حساب بنكي ارسل ↢ ( `انشاء حساب بنكي` )')
     if r .get (f'{m .from_user .id }:BankWaitHZ'):
       get =r .ttl (f'{m .from_user .id }:BankWaitHZ')
       wait =time .strftime ('%M:%S',time .gmtime (get ))
       return m .reply (f'{k } مايمديك تلعب لعبة الحظ الحين ! \n{k } تعال بعد {wait } دقيقة')
     else :
       if not r .get (f'{m .from_user .id }:Floos'):
         floos =0
       else :
         floos =int (r .get (f'{m .from_user .id }:Floos'))
       floos_to_hz =floos
       if floos_to_hz ==0 :
         return m .reply (f'{k } مايمدي تلعب بالصفر')
       else :
         r .set (f'{m .from_user .id }:BankWaitHZ',1 ,ex =600 )
         hzz =random .choice (['yes','no'])
         if hzz =='yes':
           fls =floos_to_hz
           floos_com =floos +fls
           r .set (f'{m .from_user .id }:Floos',floos +fls )
           return m .reply (f'{k } مبروك فزت بالحظ !\n{k } فلوسك قبل ↢ ( **{floos }** ريال 💸 )\n{k } فلوسك الحين ↢ ( **{floos_com }** ريال 💸 )')
         else :
           fls =floos -floos_to_hz
           if fls ==0 :
              r .delete (f'{m .from_user .id }:Floos')
           else :
              r .set (f'{m .from_user .id }:Floos',fls )
           return m .reply (f'{k } للأسف خسرت بالحظ !\n{k } فلوسك قبل ↢ ( "**{floos }** ريال 💸 )\n{k } فلوسك الحين ↢ ( **{fls }** ريال 💸 )')

   if text =='عجله'or text =='عجلة':
     if not r .sismember ('BankList',m .from_user .id ):
       return m .reply (f'{k } ماعندك حساب بنكي ارسل ↢ ( `انشاء حساب بنكي` )')
     else :
       if r .get (f'{m .from_user .id }:BankWait3JL'):
         get =r .ttl (f'{m .from_user .id }:BankWait3JL')
         wait =time .strftime ('%M:%S',time .gmtime (get ))
         return m .reply (f'{k } مايمديك تلعب عجلة الحين ! \n{k } تعال بعد {wait } دقيقة')
       else :
         r .set (f'{m .from_user .id }:BankWait3JL',1 ,ex =300 )
         rep =m .reply (f'{k } حلف العجلة بعد ٣ ثواني',reply_markup =InlineKeyboardMarkup ([[InlineKeyboardButton ('³',callback_data ='None')]]))
         time .sleep (1 )
         rep .edit_text (f'{k } حلف العجلة بعد ثانيتين',reply_markup =InlineKeyboardMarkup ([[InlineKeyboardButton ('²',callback_data ='None')]]))
         time .sleep (1 )
         rep .edit_text (f'{k } حلف العجلة بعد ثانية',reply_markup =InlineKeyboardMarkup ([[InlineKeyboardButton ('¹',callback_data ='None')]]))
         time .sleep (1 )
         emojis_3jl =[
         '💸','💸','💸','💸','💸','💸','💸',
         '💸','💸','💸','💸','💸','💸','💸',
         '⚡','⚡','⚡','⚡','⚡','⚡','⚡',
         '⚡','⚡','⚡','⚡','⚡','⚡','⚡',
         '💣','💣','💣','💣','💣','💣','💣',
         '💣','💣','💣','💣','💣','💣','💣',
         '🍒','🍒','🍒','🍒','🍒','🍒','🍒',
         '🍒','🍒','🍒','🍒','🍒','🍒','🍒',
         '💎','💎','💎','💎','💎','💎','💎',
         '💎','💎','💎','💎','💎','💎','💎'
         ]
         emoji1 =random .choice (emojis_3jl )
         emoji2 =random .choice (emojis_3jl )
         emoji3 =random .choice (emojis_3jl )
         reply_ma =InlineKeyboardMarkup (
         [
         [
         InlineKeyboardButton (emoji1 ,callback_data ='None'),
         InlineKeyboardButton (emoji2 ,callback_data ='None'),
         InlineKeyboardButton (emoji3 ,callback_data ='None'),
         ],
         [
         InlineKeyboardButton ('🫦',url =f't.me/{channel }')
         ]
         ]
         )
         if emoji1 ==emoji2 and emoji2 ==emoji3 :
            chance =random .choice ([100000 ,200000 ,300000 ])
            if not r .get (f'{m .from_user .id }:Floos'):
              floos =0
            else :
              floos =int (r .get (f'{m .from_user .id }:Floos'))
            rep .edit_text (f'{k } فزت بعجلة الحظ!\n\n{k } مبلغ الربح ( {chance } ريال 💸 )\n{k } فلوسك قبل ( `{floos }` ريال 💸 )\n{k } فلوسك الحين ( `{floos +chance }` ريال 💸 )',reply_markup =reply_ma )
            r .set (f'{m .from_user .id }:Floos',floos +chance )
         else :
            chance =random .randint (100 ,1000 )
            if not r .get (f'{m .from_user .id }:Floos'):
              floos =0
            else :
              floos =int (r .get (f'{m .from_user .id }:Floos'))
            rep .edit_text (f'{k } للأسف خسرت بعجلة الحظ!\n\n{k } خذ {chance } ريال عشان ماتصيح\n{k } فلوسك قبل ( `{floos }` ريال 💸 )\n{k } فلوسك الحين ( `{floos +chance }` ريال 💸 )',reply_markup =reply_ma )
            r .set (f'{m .from_user .id }:Floos',floos +chance )

   if text .startswith ('استثمار ')and len (text .split ())==2 and re .findall ('[0-9]+',text ):
     if not r .sismember ('BankList',m .from_user .id ):
       return m .reply (f'{k } ماعندك حساب بنكي ارسل ↢ ( `انشاء حساب بنكي` )')
     if r .get (f'{m .from_user .id }:BankWaitEST'):
       get =r .ttl (f'{m .from_user .id }:BankWaitEST')
       wait =time .strftime ('%M:%S',time .gmtime (get ))
       return m .reply (f'{k } مايمديك تستثمر الحين ! \n{k } تعال بعد {wait } دقيقة')
     else :
       if not r .get (f'{m .from_user .id }:Floos'):
         floos =0
       else :
         floos =int (r .get (f'{m .from_user .id }:Floos'))
       floos_to_est =int (re .findall ('[0-9]+',text )[0 ])
       if floos_to_est ==0 :
         return m .reply (f'{k } مايمدي تلعب بالصفر')
       if floos_to_est >floos :
         return m .reply (f'{k } فلوسك ماتكفي')
       if floos_to_est <200 :
         return m .reply ('💸 ↜ الحد الادنى المسموح هو 200 ريال')
       else :
         r .set (f'{m .from_user .id }:BankWaitEST',1 ,ex =300 )
         one =int (floos_to_est /random .randint (1 ,9 ))
         rb7 =int (is_what_percent_of (one ,floos_to_est ))
         r .set (f'{m .from_user .id }:Floos',floos +one )
         m .reply (f'''
{k }  استثمار ناجح!
{k } نسبة الربح ↢ {rb7 }%
{k } مبلغ الربح ↢ ( `{one }` ريال )
{k } فلوسك صارت ↢ ( `{floos +one }` ريال 💸 )
''')

   if text =="استثمار فلوسي":
     if not r .sismember ('BankList',m .from_user .id ):
       return m .reply (f'{k } ماعندك حساب بنكي ارسل ↢ ( `انشاء حساب بنكي` )')
     if r .get (f'{m .from_user .id }:BankWaitEST'):
       get =r .ttl (f'{m .from_user .id }:BankWaitEST')
       wait =time .strftime ('%M:%S',time .gmtime (get ))
       return m .reply (f'{k } مايمديك تستثمر الحين ! \n{k } تعال بعد {wait } دقيقة')
     else :
       if not r .get (f'{m .from_user .id }:Floos'):
         floos =0
       else :
         floos =int (r .get (f'{m .from_user .id }:Floos'))
       floos_to_est =floos
       if floos_to_est ==0 :
         return m .reply (f'{k } مايمدي تستثمر بالصفر')
       if floos_to_est <200 :
         return m .reply ('💸 ↜ الحد الادنى المسموح هو 200 ريال')
       else :
         r .set (f'{m .from_user .id }:BankWaitEST',1 ,ex =300 )
         one =int (floos_to_est /random .randint (1 ,9 ))
         rb7 =int (is_what_percent_of (one ,floos_to_est ))
         r .set (f'{m .from_user .id }:Floos',floos +one )
         m .reply (f'''
{k }  استثمار ناجح!
{k } نسبة الربح ↢ {rb7 }%
{k } مبلغ الربح ↢ ( `{one }` ريال )
{k } فلوسك صارت ↢ ( `{floos +one }` ريال 💸 )
''')

   if text =='كنز':
     if not r .sismember ('BankList',m .from_user .id ):
       return m .reply (f'{k } ماعندك حساب بنكي ارسل ↢ ( `انشاء حساب بنكي` )')
     if r .get (f'{m .from_user .id }:BankWaitKNZ'):
       get =r .ttl (f'{m .from_user .id }:BankWaitKNZ')
       wait =time .strftime ('%M:%S',time .gmtime (get ))
       return m .reply (f'{k } كنزك بينزل بعد {wait } دقيقة')
     else :
       if not r .get (f'{m .from_user .id }:Floos'):
          floos =0
       else :
          floos =int (r .get (f'{m .from_user .id }:Floos'))
       knz =random .choice (knzs )
       money =knz ['credit']
       name =knz ['name']
       r .set (f'{m .from_user .id }:BankWaitKNZ',1 ,ex =600 )
       r .set (f'{m .from_user .id }:Floos',floos +money )
       fls =floos +money
       return m .reply (f'اشعار ايداع {m .from_user .mention (m .from_user .first_name [:10 ])}⁪⁬⁪⁬⁮⁪⁬⁪\nالمبلغ: **{money }** ريال\nالكنز: {name }\nنوع العملية: ربح كنز\nرصيدك الحين: **{fls }** ريال 💸')

   if text =='بخشيش':
     if not r .sismember ('BankList',m .from_user .id ):
       return m .reply (f'{k } ماعندك حساب بنكي ارسل ↢ ( `انشاء حساب بنكي` )')
     if r .get (f'{m .from_user .id }:BankWaitB5'):
       get =r .ttl (f'{m .from_user .id }:BankWaitB5')
       wait =time .strftime ('%M:%S',time .gmtime (get ))
       return m .reply (f'{k } مايمدي اعطيك بخشيش الحين\n{k } تعال بعد {wait } دقيقة')
     else :
       b5 =random .randint (5 ,1000 )
       r .set (f'{m .from_user .id }:BankWaitB5',1 ,ex =300 )
       if not r .get (f'{m .from_user .id }:Floos'):
          floos =0
       else :
          floos =int (r .get (f'{m .from_user .id }:Floos'))
       r .set (f'{m .from_user .id }:Floos',floos +b5 )
       m .reply (f'{k } دلعتك وعطيتك {b5 } ريال 💸')

   if text =='راتب':
     if not r .sismember ('BankList',m .from_user .id ):
       return m .reply (f'{k } ماعندك حساب بنكي ارسل ↢ ( `انشاء حساب بنكي` )')
     if r .get (f'{m .from_user .id }:BankWait'):
       get =r .ttl (f'{m .from_user .id }:BankWait')
       wait =time .strftime ('%M:%S',time .gmtime (get ))
       return m .reply (f'{k } راتبك بينزل بعد {wait } دقيقة')
     else :
       job =random .choice (jobs )
       money =job ['credit']
       name =job ['name']
       r .set (f'{m .from_user .id }:BankWait',1 ,ex =300 )
       if not r .get (f'{m .from_user .id }:Floos'):
          floos =0
       else :
          floos =int (r .get (f'{m .from_user .id }:Floos'))
       r .set (f'{m .from_user .id }:Floos',floos +money )
       fls =floos +money
       m .reply (f'اشعار ايداع⁪⁬⁪⁬⁮⁪⁬⁪ {m .from_user .mention (m .from_user .first_name [:10 ])}\nالمبلغ: **{money }** ريال\nوظيفتك: {name }\nنوع العملية: اضافة راتب\nرصيدك الحين: **{fls }** ريال 💸')

   if text =='زرف'and m .reply_to_message and m .reply_to_message .from_user :
     if m .reply_to_message .from_user .id ==int (hmshelp ):
       return m .reply ('?')
     if not r .sismember ('BankList',m .from_user .id ):
       return m .reply (f'{k } ماعندك حساب بنكي ارسل ↢ ( `انشاء حساب بنكي` )')
     if not r .sismember ('BankList',m .reply_to_message .from_user .id ):
       return m .reply (f'{k } ماعنده حساب بنكي')
     if m .reply_to_message .from_user .id ==m .from_user .id :
       return m .reply ('تبي تزرف نفسك؟')
     if r .get (f'{m .from_user .id }:BankWaitZRF'):
       get =r .ttl (f'{m .from_user .id }:BankWaitZRF')
       wait =time .strftime ('%M:%S',time .gmtime (get ))
       return m .reply (f'{k } يولد انحش الشرطة للحين تدور عنك\n{k } يمديك تزرف مره ثانيه بعد {wait }')
     if r .get (f'{m .reply_to_message .from_user .id }:BankWaitMZROF'):
       get =r .ttl (f'{m .reply_to_message .from_user .id }:BankWaitMZROF')
       wait =time .strftime ('%M:%S',time .gmtime (get ))
       return m .reply (f'{k } ذا المسكين مزروف قبل شوي\n{k } يمديك تزرفه بعد {wait }')
     if not r .get (f'{m .reply_to_message .from_user .id }:Floos'):
       return m .reply (f'{k } مطفر مامعه ولا ريال')
     if int (r .get (f'{m .reply_to_message .from_user .id }:Floos'))<2000 :
       return m .reply (f'{k } مايمديك تزرفه لان فلوسه اقل من 2000 ريال')
     else :
       zrf =random .randint (50 ,1000 )
       r .set (f'{m .from_user .id }:BankWaitZRF',1 ,ex =300 )
       r .set (f'{m .reply_to_message .from_user .id }:BankWaitMZROF',1 ,ex =300 )
       floos =int (r .get (f'{m .reply_to_message .from_user .id }:Floos'))
       r .set (f'{m .reply_to_message .from_user .id }:Floos',floos -zrf )
       m .reply (f'{k } خذ يالحرامي زرفته {zrf } ريال 💸')
       if not r .get (f'{m .from_user .id }:Floos'):
         floos_from_user =0
       else :
         floos_from_user =int (r .get (f'{m .from_user .id }:Floos'))
       r .set (f'{m .from_user .id }:Floos',floos_from_user +zrf )
       r .sadd ('BankZrf',m .from_user .id )
       if r .get (f'{m .from_user .id }:Zrf'):
          zrff =int (r .get (f'{m .from_user .id }:Zrf'))
       else :
          zrff =0
       r .set (f'{m .from_user .id }:Zrf',zrff +zrf )
       try :
         c .send_message (
         m .reply_to_message .from_user .id ,
         f'الحق الحق حلالك!!\nذا الحرامي {m .from_user .mention }\nسرق منك ( {zrf } ريال 💸 )\n༄',
         reply_markup =InlineKeyboardMarkup (
         [[
         InlineKeyboardButton (m .chat .title ,url =m .link )
         ]]
         )
         )
       except :
         pass


   if text =='تصفير البنك':
     if devp_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } متأكد تبي تصفر البنك ؟',reply_markup =InlineKeyboardMarkup ([[InlineKeyboardButton ('اي',callback_data ='yes:del:bank')],[InlineKeyboardButton ('لا',callback_data ='no:del:bank')]]))

   if text =='فلوسي':
     if not r .get (f'{m .from_user .id }:Floos'):
        m .reply (f'{k } ماعندك فلوس ارسل الالعاب وابدا جمع الفلوس')
     else :
        floos =int (r .get (f'{m .from_user .id }:Floos'))
        return m .reply (f'{k } فلوسك `{floos }` ريال 💸')

   if text =='فلوس':
     if not m .reply_to_message :
       if not r .get (f'{m .from_user .id }:Floos'):
         return m .reply (f'{k } ماعندك فلوس ارسل الالعاب وابدا جمع الفلوس')
       else :
         floos =int (r .get (f'{m .from_user .id }:Floos'))
       return m .reply (f'{k } فلوسك `{floos }` ريال 💸')
     else :
       if not r .get (f'{m .reply_to_message .from_user .id }:Floos'):
         floos =0
       else :
         floos =int (r .get (f'{m .reply_to_message .from_user .id }:Floos'))
       return m .reply (f'{k } فلوسه ↢ ( {floos } ريال 💸 )')

   if text .startswith ('بيع فلوسي ')and len (text .split ())==3 and re .findall ('[0-9]+',text ):
     if not r .get (f'{m .from_user .id }:Floos'):
        m .reply (f'{k } للاسف انت مطفر عندك 0 ريال')
     else :
        floos_to_sale =int (re .findall ('[0-9]+',text )[0 ])
        floos =int (r .get (f'{m .from_user .id }:Floos'))
        if floos_to_sale ==0 :
         return m .reply (f'{k } مايمدي تبيع صفر')
        if floos_to_sale >floos :
          return m .reply (f'{k } للاسف انت مطفر عندك {floos } ريال')
        if floos_to_sale ==floos :
           r .delete (f'{m .from_user .id }:Floos')
        else :
           r .set (f'{m .from_user .id }:Floos',floos -floos_to_sale )
        get =int (r .get (f'{m .chat .id }:TotalMsgs:{m .from_user .id }{hmshelp }'))
        rsayl =floos_to_sale *20
        r .set (f'{m .chat .id }:TotalMsgs:{m .from_user .id }{hmshelp }',get +rsayl )
        m .reply (f'{k } بعت ( {floos_to_sale } ريال 💸 ) من فلوسك\n{k } مجموع رسايلك الحين ( {get +rsayl } )\n')

   if text .startswith ('اضف فلوس ')and len (text .split ())==3 and re .findall ('[0-9]+',text ):
     if dev2_pls (m .from_user .id ,m .chat .id ):
       if m .reply_to_message and m .reply_to_message .from_user :
          floos_to_add =int (re .findall ('[0-9]+',text )[0 ])
          if not r .get (f'{m .reply_to_message .from_user .id }:Floos'):
             r .set (f'{m .reply_to_message .from_user .id }:Floos',floos_to_add )
          else :
             floos =int (r .get (f'{m .reply_to_message .from_user .id }:Floos'))
             r .set (f'{m .reply_to_message .from_user .id }:Floos',floos_to_add +floos )
          m .reply (f'「 {m .reply_to_message .from_user .mention } 」\n{k } ضفت له ( {floos_to_add } ) ريال 💸')


   if text =='انشاء اكواد':
      if devp_pls (m .from_user .id ,m .chat .id ):
         if r .get (f'{hmshelp }:codeWait'):
           t =r .ttl (f'{hmshelp }:codeWait')
           wait =time .strftime ('%H:%M:%S',time .gmtime (t ))
           return m .reply (f'{k } انشئت اكواد الكشط من شوي تعال بعد {wait }')
         else :
           txt ='اكواد الكشط:\n'
           ccc =1
           for none in range (10 ):
             code =''.join ([random .choice (string .ascii_letters +string .digits )for n in range (10 )])
             r .set (f'{code }:CodeBank:{hmshelp }',1 ,ex =7200 )
             txt +=f'{ccc } ) `{code }`\n'
             ccc +=1
           r .set (f'{hmshelp }:codeWait',1 ,ex =7200 )
           txt +='\n~ الأكواد صالحة لساعتين فقط .'
           txt +='\n༄'
           return m .reply (txt )

   if text .startswith ('كشط ')and len (text .split ())==2 :
     code =text .split ()[1 ]
     if not r .get (f'{code }:CodeBank:{hmshelp }'):
       return m .reply (f'{k } الكود منتهي الصلاحيه او تابع لبوت ثاني')
     if r .get (f'{m .from_user .id }:BankWaitKSHT:{hmshelp }'):
       t =r .ttl (f'{m .from_user .id }:BankWaitKSHT:{hmshelp }')
       wait =time .strftime ('%H:%M:%S',time .gmtime (t ))
       return m .reply (f'{k } كشطت كود من شوي تعال بعد {wait }')
     else :
       r .delete (f'{code }:CodeBank:{hmshelp }')
     if not r .get (f'{m .from_user .id }:Floos'):
       floos_from_user =0
     else :
       floos_from_user =int (r .get (f'{m .from_user .id }:Floos'))
     chance =random .choice ([1000000000 ,2000000000 ,3000000000 ])
     r .set (f'{m .from_user .id }:Floos',floos_from_user +chance )
     m .reply (f'{k } مبرووووك 🏆\n{k } كشطت الكود واخذت ( {chance } ريال 💸 )\n{k } فلوسك قبل ( `{floos_from_user }` ريال 💸 )\n{k } فلوسك الحين ( `{floos_from_user +chance }` ريال 💸 )')
     r .set (f'{m .from_user .id }:BankWaitKSHT:{hmshelp }',1 ,ex =7200 )
     if r .get (f'DevGroup:{hmshelp }'):
       alert =f'𖡋 𝐍𝐀𝐌𝐄 ⌯ {m .from_user .mention }\n𖡋 𝐈𝐃 ⌯ `{m .from_user .id }`\n\nكشط الكود `{code }` وأخذ {chance } ريال 💸'
       jk_dev_notify(c, alert)

   if text in ("سورس","السورس","مبرمج السورس"):
    return send_source_menu (c ,m )

   cur_bot_name = get_bot_name()
   if jk_is_name_call (text ,cur_bot_name ):
    try :
        reply_text =jk_name_reply (cur_bot_name )
        # النص بيطلع ازرق (رابط) ولما تدوس عليه يفتح اضافة البوت للمجموعات
        link_text =f'<a href="{jk_add_url ()}">{_html .escape (reply_text )}</a>'
        return m .reply (text =link_text ,parse_mode =_enums .ParseMode .HTML ,disable_web_page_preview =True )
    except Exception as main_error :
        print (f"Main error in bot response: {main_error }")
        return m .reply ("حدث خطأ في معالجة طلبك، يرجى المحاولة لاحقاً")

   if text =='كت'or text =='تويت'or text =='كت تويت':
      return m .reply (random .choice (cut ))

   text ={'لاعبين':'لاعب','ايموجى':'ايموجي','إيموجي':'ايموجي','إيموجى':'ايموجي'}.get (text ,text )

   if text =='جمل':
     gmla =random .choice (gomal )
     r .set (f'{m .chat .id }:game:{hmshelp }',gmla .replace (" '",""),ex =600 );jk_t0 (m .chat .id ,'game',m )
     m .reply (f'اكتب الجملة بدون فواصل ↢ ( {gmla } )')

   if r .get (f'{m .chat .id }:gameEmoji:{hmshelp }'):
     _jk_ans =r .get (f'{m .chat .id }:gameEmoji:{hmshelp }')
     if text ==_jk_ans and jk_owner_ok (m ,'emoji'):
        t =r .ttl (f'{m .chat .id }:gameEmoji:{hmshelp }')
        timeo =jk_game_secs (m .chat .id ,'emoji',20 ,t )
        r .delete (f'{m .chat .id }:gameEmoji:{hmshelp }')
        return m .reply (jk_win_msg (m .from_user .id ,timeo ),quote =True )
     elif jk_attempt_owner (m ,text ,_jk_ans ,'emoji'):
        r .delete (f'{m .chat .id }:gameEmoji:{hmshelp }')
        jk_game_secs (m .chat .id ,'emoji',20 ,0 )
        return m .reply (f"اجابه خاطئة\nالاجابه هي : {_jk_ans }",quote =True )

   if r .get (f'{m .chat .id }:game5tm:{m .from_user .id }{hmshelp }'):
    try :
     _jk_ans =r .get (f'{m .chat .id }:game5tm:{m .from_user .id }{hmshelp }')
     if int (text )==_jk_ans :
        t =r .ttl (f'{m .chat .id }:game5tm:{m .from_user .id }{hmshelp }')
        timeo =jk_game_secs (m .chat .id ,f'g5{m .from_user .id }',600 ,t )
        r .delete (f'{m .chat .id }:game5tm:{m .from_user .id }{hmshelp }')
        return m .reply (jk_win_msg (m .from_user .id ,timeo ),quote =True )
     else :
        r .delete (f'{m .chat .id }:game5tm:{m .from_user .id }{hmshelp }')
        jk_game_secs (m .chat .id ,f'g5{m .from_user .id }',600 ,0 )
        return m .reply (f"اجابه خاطئة\nالاجابه هي : {_jk_ans }",quote =True )
    except :
     pass

   if r .get (f'{m .chat .id }:game:{hmshelp }'):
     _jk_ans =r .get (f'{m .chat .id }:game:{hmshelp }')
     if text ==_jk_ans and jk_owner_ok (m ,'game'):
        t =r .ttl (f'{m .chat .id }:game:{hmshelp }')
        timeo =jk_game_secs (m .chat .id ,'game',600 ,t )
        r .delete (f'{m .chat .id }:game:{hmshelp }')
        m .reply (jk_win_msg (m .from_user .id ,timeo ),quote =True )
        return True
     elif jk_attempt_owner (m ,text ,_jk_ans ,'game'):
        r .delete (f'{m .chat .id }:game:{hmshelp }')
        jk_game_secs (m .chat .id ,'game',600 ,0 )
        m .reply (f"اجابه خاطئة\nالاجابه هي : {_jk_ans }",quote =True )
        return True


   if text =='ترتيب':
     name =random .choice (trteep )
     name1 =name
     name =re .sub ('سحور','س ر و ح',name )
     name =re .sub ('سياره','ه ر س ي ا',name )
     name =re .sub ('استقبال','ل ب ا ت ق س ا',name )
     name =re .sub ('قنافه','ه ق ا ن ف',name )
     name =re .sub ('ايفون','و ن ف ا',name )
     name =re .sub ('بطاطس','ب ط ا ط س',name )
     name =re .sub ('مطبخ','خ ب ط م',name )
     name =re .sub ('كرستيانو','س ت ا ن و ك ر ي',name )
     name =re .sub ('دجاجه','ج ج ا د ه',name )
     name =re .sub ('مدرسه','ه م د ر س',name )
     name =re .sub ('الوان','ن ا و ا ل',name )
     name =re .sub ('غرفه','غ ه ر ف',name )
     name =re .sub ('ثلاجه','ج ه ت ل ا',name )
     name =re .sub ('قهوه','ه ق ه و',name )
     name =re .sub ('سفينه','ه ن ف ي س',name )
     name =re .sub ('مصر','ر م ص',name )
     name =re .sub ('محطه','ه ط م ح',name )
     name =re .sub ('طياره','ر ا ط ي ه',name )
     name =re .sub ('رادار','ر ا ر ا د',name )
     name =re .sub ('منزل','ن ز م ل',name )
     name =re .sub ('مستشفى','ى ش س ف ت م',name )
     name =re .sub ('كهرباء','ر ب ك ه ا ء',name )
     name =re .sub ('تفاحه','ح ه ا ت ف',name )
     name =re .sub ('اخطبوط','ط ب و ا خ ط',name )
     name =re .sub ('سنترال','ن ر ت ل ا س',name )
     name =re .sub ('فرنسا','ن ف ر س ا',name )
     name =re .sub ('برتقاله','ر ت ق ب ا ه ل',name )
     name =re .sub ('تفاح','ح ف ا ت',name )
     name =re .sub ('مطرقه','ه ط م ر ق',name )
     name =re .sub ('هريسه','س ه ر ي ه',name )
     name =re .sub ('لبانه','ب ن ل ه ا',name )
     name =re .sub ('شباك','ب ش ا ك',name )
     name =re .sub ('باص','ص ا ب',name )
     name =re .sub ('سمكه','ك س م ه',name )
     name =re .sub ('ذباب','ب ا ب ذ',name )
     name =re .sub ('تلفاز','ت ف ل ز ا',name )
     name =re .sub ('حاسوب','س ا ح و ب',name )
     name =re .sub ('انترنت','ا ت ن ر ن ت',name )
     name =re .sub ('ساحه','ح ا ه س',name )
     name =re .sub ('جسر','ر ج س',name )
     r .set (f'{m .chat .id }:game:{hmshelp }',name1 ,ex =600 );jk_t0 (m .chat .id ,'game',m )
     m .reply (f'رتب الحروف ↢ ( {name } )')
     return True

   if text =='ايموجي':
      if r .get (f'{m .chat .id }:gameEmoji:{hmshelp }'):
        return m .reply ('في لعبة ايموجي شغالة، استنى 20 ثانية او اكتب ( سكب )')
      ran =random .choice (emojis_pics )
      emoji =ran ['emoji']
      photo =ran ['photo']
      a =m .reply_photo (photo ,caption ='اكتب الايموجي بسرعة')
      r .delete (f'{m .chat .id }:game:{hmshelp }')
      time .sleep (3 )
      r .set (f'{m .chat .id }:gameEmoji:{hmshelp }',emoji ,ex =20 );jk_t0 (m .chat .id ,'emoji',m )
      a .edit_media (media =InputMediaPhoto (media ='https://telegra.ph/file/b53b14951a50d7f75c39e.jpg',caption ='اكتب الايموجي الان'))
      return True

   if text =='سكب':
      if r .get (f'{m .chat .id }:gameEmoji:{hmshelp }'):
         r .delete (f'{m .chat .id }:gameEmoji:{hmshelp }')
         m .reply (f'{k } سكبت لعبه الايموجي')
         return True

   if text =='انقليزي':
     name =random .choice (english )
     name1 =name
     name =re .sub ("ذئب","wolf",name )
     name =re .sub ("معلومات","information",name )
     name =re .sub ("قنوات","channels",name )
     name =re .sub ("مجموعات","groups",name )
     name =re .sub ("كتاب","book",name )
     name =re .sub ("تفاحه","apple",name )
     name =re .sub ("مصر","egypt",name )
     name =re .sub ("فلوس","money",name )
     name =re .sub ("اعلم","i know",name )
     name =re .sub ("تمساح","crocodile",name )
     name =re .sub ("مختلف","different",name )
     name =re .sub ("ذكي","intelligent",name )
     name =re .sub ("كلب","dog",name )
     name =re .sub ("صقر","falcon",name )
     name =re .sub ("مشكله","error",name )
     name =re .sub ("كمبيوتر","computer",name )
     name =re .sub ("اصدقاء","friends",name )
     name =re .sub ("منضده","table",name )
     r .set (f'{m .chat .id }:game:{hmshelp }',name1 ,ex =600 );jk_t0 (m .chat .id ,'game',m )
     m .reply (f'اكتب معنى الكلمة بالعربي ↢ ( {name } )')
     return True

   if text =='معاني':
     name =random .choice (m3any )
     name1 =name
     name =re .sub ("قرد","🐒",name )
     name =re .sub ("دجاجه","🐔",name )
     name =re .sub ("بطريق","🐧",name )
     name =re .sub ("ضفدع","🐸",name )
     name =re .sub ("بومه","🦉",name )
     name =re .sub ("نحله","🐝",name )
     name =re .sub ("ديك","🐓",name )
     name =re .sub ("جمل","🐫",name )
     name =re .sub ("بقره","🐄",name )
     name =re .sub ("دولفين","🐳",name )
     name =re .sub ("تمساح","🐊",name )
     name =re .sub ("قرش","🦈",name )
     name =re .sub ("نمر","🐅",name )
     name =re .sub ("اخطبوط","🐙",name )
     name =re .sub ("سمكه","🐟",name )
     name =re .sub ("خفاش","🦇",name )
     name =re .sub ("اسد","🦁",name )
     name =re .sub ("فأر","🐭",name )
     name =re .sub ("ذئب","🐺",name )
     name =re .sub ("فراشه","🦋",name )
     name =re .sub ("عقرب","🦂",name )
     name =re .sub ("زرافه","🦒",name )
     name =re .sub ("قنفذ","🦔",name )
     name =re .sub ("تفاحه","🍎",name )
     name =re .sub ("باذنجان","🍆",name )
     name =re .sub ("قوس قزح","🌈",name )
     name =re .sub ("بزازه","🍼",name )
     name =re .sub ("بطيخ","🍉",name )
     name =re .sub ("وزه","🦆",name )
     name =re .sub ("كتكوت","🐣",name )
     r .set (f'{m .chat .id }:game:{hmshelp }',name1 ,ex =600 );jk_t0 (m .chat .id ,'game',m )
     m .reply (f'اكتب اسم الايموجي ↢ ( {name } )')
     return True

   if text =='احسب':
     name =random .choice (Maths )
     name1 =name
     name =re .sub ("200","250 - 50 = ?",name )
     name =re .sub ("605","655 - 50 = ?",name )
     name =re .sub ("210","247 - 37 = ?",name )
     name =re .sub ("128","168 - 40 = ?",name )
     name =re .sub ("126","202 - 76 = ?",name )
     name =re .sub ("263","31297 ÷ 119 = ?",name )
     name =re .sub ("150","246 - 96 = ?",name )
     name =re .sub ("2000","200 × 10 = ?",name )
     name =re .sub ("40","95 - 55 = ?",name )
     name =re .sub ("242","276 - 34 = ?",name )
     name =re .sub ("14","29 - 15 = ?",name )
     name =re .sub ("13","16 - 3 = ?",name )
     name =re .sub ("1000","956 + 44 = ?",name )
     name =re .sub ("810","767 + 43 = ?",name )
     name =re .sub ("110","77 + 33 = ?",name )
     name =re .sub ("830","745 + 85 = ?",name )
     name =re .sub ("111","66 + 45 = ?",name )
     name =re .sub ("92","61 + 31 = ?",name )
     name =re .sub ("1110","988 + 122 = ?",name )
     name =re .sub ("6800","85 × 80 = ?",name )
     name =re .sub ("1554","777 × 2 = ?",name )
     name =re .sub ("920","92 × 10 = ?",name )
     name =re .sub ("1740","87 × 20 = ?",name )
     name =re .sub ("1140","76 × 15 = ?",name )
     name =re .sub ("1056","88 × 12 = ?",name )
     name =re .sub ("331","243 + 88 = ?",name )
     name =re .sub ("162","250 - 88 = ?",name )
     name =re .sub ("245","290 - 45 = ?",name )
     name =re .sub ("900","975 - 75 = ?",name )
     name =re .sub ("791","878 - 87= ?",name )
     name =re .sub ("0","99 - 99 = ?",name )
     name =re .sub ("57","77 - 20 = ?",name )
     name =re .sub ("220","250 - 30 = ?",name )
     r .set (f'{m .chat .id }:game:{hmshelp }',name1 ,ex =600 );jk_t0 (m .chat .id ,'game',m )
     m .reply (f'احسب ↢ {name }')
     return True

   if text =='عربي':
     name =random .choice (Arab )
     name1 =name
     name =re .sub ("اناث","انثى",name )
     name =re .sub ("ثيران","ثور",name )
     name =re .sub ("دروس","درس",name )
     name =re .sub ("فحص","فحوص",name )
     name =re .sub ("رجال","رجل",name )
     name =re .sub ("كتب","كتاب",name )
     name =re .sub ("ضغوط","ضغط",name )
     name =re .sub ("صف","صفوف",name )
     name =re .sub ("عصفور","عصافير",name )
     name =re .sub ("لصوص","لص",name )
     name =re .sub ("تماسيح","تمساح",name )
     name =re .sub ("ملك","ملوك",name )
     name =re .sub ("فصل","فصول",name )
     name =re .sub ("كلاب","كلب",name )
     name =re .sub ("صقور","صقر",name )
     name =re .sub ("عقد","عقود",name )
     name =re .sub ("بحور","بحر",name )
     name =re .sub ("هاتف","هواتف",name )
     name =re .sub ("حدائق","حديقه",name )
     name =re .sub ("مسرح","مسارح",name )
     name =re .sub ("جرائم","جريمة",name )
     name =re .sub ("مدارس","مدرسة",name )
     name =re .sub ("منزل","منازل",name )
     name =re .sub ("كرسي","كراسي",name )
     name =re .sub ("مناطق","منطقة",name )
     name =re .sub ("بيوت","بيت",name )
     name =re .sub ("بنك","بنوك",name )
     name =re .sub ("علم","علوم",name )
     name =re .sub ("وظائف","وظيفة",name )
     name =re .sub ("طلاب","طالب",name )
     name =re .sub ("مراحل","مرحلة",name )
     name =re .sub ("فنانين","فنان",name )
     name =re .sub ("صواريخ","صاروخ",name )
     r .set (f'{m .chat .id }:game:{hmshelp }',name1 ,ex =600 );jk_t0 (m .chat .id ,'game',m )
     m .reply (f'اكتب الجمع او المفرد ↢ ( {name } )')
     return True

   if text =='كلمات':
     name =random .choice (words )
     '''
     name1 = name
     name = re.sub("ذئب", "ذئب", name)
     name = re.sub("معلومات", "معلومات", name)
     name = re.sub("قنوات", "قنوات", name)
     name = re.sub("مجموعات", "مجموعات", name)
     name = re.sub("كتاب", "كتاب", name)
     name = re.sub("تفاحه", "تفاحه", name)
     name = re.sub("مصر", "مصر", name)
     name = re.sub("فلوس", "فلوس", name)
     name = re.sub("اعلم", "اعلم", name)
     name = re.sub("تمساح", "تمساح", name)
     name = re.sub("مختلف", "مختلف", name)
     name = re.sub("ذكي", "ذكي", name)
     name = re.sub("كلب", "كلب", name)
     name = re.sub("صقر", "صقر", name)
     name = re.sub("مشكله", "مشكله", name)
     name = re.sub("كمبيوتر", "كمبيوتر", name)
     name = re.sub("اصدقاء", "اصدقاء", name)
     name = re.sub("منضده", "منضده", name)
     name = re.sub("سائق", "سائق", name)
     name = re.sub("جبل", "جبل", name)
     name = re.sub("مفتاح", "مفتاح", name)
     name = re.sub("يساوي", "يساوي", name)
     name = re.sub("انتبه", "انتبه", name)
     name = re.sub("موقد", "موقد", name)
     name = re.sub("مكتئب", "مكتئب", name)
     name = re.sub("انسان", "انسان", name)
     name = re.sub("ضفدع", "ضفدع", name)
     name = re.sub("عشق", "عشق", name)
     name = re.sub("منزل", "منزل", name)
     name = re.sub("طلاب", "طلاب", name)
     name = re.sub("فنان", "فنان", name)
     name = re.sub("صاروخ", "صاروخ", name)
     '''
     r .set (f'{m .chat .id }:game:{hmshelp }',name ,ex =600 );jk_t0 (m .chat .id ,'game',m )
     m .reply (f'اكتب الكلمة بسرعة ↢ ( {name } )')
     return True


   if text =='عواصم':
     country =random .choice (countries )
     name =country ['name']
     capital =country ['capital']
     r .set (f'{m .chat .id }:game:{hmshelp }',capital ,ex =600 );jk_t0 (m .chat .id ,'game',m )
     m .reply (f'ما عاصمة {name } ؟')
     return True

   if text =='اكمل':
     name =random .choice (mthal )
     name1 =name
     name =re .sub ("اخوات","لو قلبك مات متجيش على اتنين ... ",name )
     name =re .sub ("زيهم","اى ياعمهم اشتكيلك منهم تعمل ... ",name )
     name =re .sub ("شمعتك","دارى على ... تقيد",name )
     name =re .sub ("داره","من خرج من ... قل مقداره",name )
     name =re .sub ("الوالدين","رضا ... احسن من ابوك وامك",name )
     name =re .sub ("الرءوس","اذا تطاول الايدي تساوت ... ",name )
     name =re .sub ("مرايه","فى الوش ... وفى القفه سلايه",name )
     name =re .sub ("حدو","الشئ اللى يزيد عن ...  ينقلب لضدو",name )
     name =re .sub ("رجالها","مايجبها الا  ... ",name )
     name =re .sub ("عدوك","امشى عدل يحتار ... فيك",name )
     name =re .sub ("الزبيب","ضرب الحبيب زى اكل  ... ",name )
     name =re .sub ("الغراب","ياما جاب ...  لامه",name )
     name =re .sub ("ماتو","اللى اغتشو ... ",name )
     name =re .sub ("اتمكن","اتمسكن لحد ما ... ",name )
     name =re .sub ("زجاج","اللى بيتو من ... مايحدفش الناس بالطوب",name )
     name =re .sub ("فار","لو غاب القط العب يا ... ",name )
     name =re .sub ("شهر","امشي ... ولا تعدى نهر",name )
     name =re .sub ("القتيل","يقتل ... ويمشى فى جنازته",name )
     name =re .sub ("الغطاس","المايه تكدب ... ",name )
     name =re .sub ("يكحلها","جه ... عماها",name )
     name =re .sub ("امه","القرد فى عين ... غزال",name )
     r .set (f'{m .chat .id }:game:{hmshelp }',name1 ,ex =600 );jk_t0 (m .chat .id ,'game',m )
     m .reply (f'اكمل المثل ↢ ( {name } )')
     return True

   if text =='احكام':
     if r .get (f'{m .chat .id }:AHKAMGAME:{hmshelp }'):
       return m .reply ('في لعبة احكام شغالة، استنى دقيقة')
     m .reply (f'''
بدأت لعبة احكام ✅
اللي عايز يلعب يكتب ( انا )
صاحب اللعبة يكتب ( تم ) لما العدد يكتمل

''')
     r .delete (f'{m .chat .id }:ListAhkam:{hmshelp }')
     r .set (f'{m .chat .id }:AHKAMGAME:{hmshelp }',m .from_user .id ,ex =120 )
     r .sadd (f'{m .chat .id }:ListAhkam:{hmshelp }',m .from_user .id )
     return True

   if text =='انا'and r .get (f'{m .chat .id }:AHKAMGAME:{hmshelp }'):
     if r .sismember (f'{m .chat .id }:ListAhkam:{hmshelp }',m .from_user .id ):
       return m .reply (f"{k } اسمك موجود بالقائمة")
     else :
       m .reply (f"{k } ضفت اسمك للقائمة")
       r .sadd (f'{m .chat .id }:ListAhkam:{hmshelp }',m .from_user .id )
       return True

   if text =='تم'and r .get (f'{m .chat .id }:AHKAMGAME:{hmshelp }')and m .from_user .id ==int (r .get (f'{m .chat .id }:AHKAMGAME:{hmshelp }')):
     if len (r .smembers (f'{m .chat .id }:ListAhkam:{hmshelp }'))==1 :
       return m .reply (f"{k } مافيه لاعبين")
     else :
       ids =[elem for elem in r .smembers (f'{m .chat .id }:ListAhkam:{hmshelp }')]
       id =random .choice (ids )
       getUser =c .get_users (int (id ))
       m .reply (f"{k } تم اختيار ( ⁪⁬⁪⁬{getUser .mention } ) للحكم عليه")
       r .delete (f'{m .chat .id }:ListAhkam:{hmshelp }')
       r .delete (f'{m .chat .id }:AHKAMGAME:{hmshelp }')
       return True


   if text =='روليت':
     if r .get (f'{m .chat .id }:ROLETGAME:{hmshelp }'):
       return m .reply ('في لعبة روليت شغالة، استنى دقيقة')
     m .reply (f'''
بدأت لعبة الروليت ✅
اللي عايز يلعب يكتب ( انا )
صاحب اللعبة يكتب ( تم ) لما العدد يكتمل

''')
     r .delete (f'{m .chat .id }:ListRolet:{hmshelp }')
     r .set (f'{m .chat .id }:ROLETGAME:{hmshelp }',m .from_user .id ,ex =120 )
     r .sadd (f'{m .chat .id }:ListRolet:{hmshelp }',m .from_user .id )
     return True

   if text =='انا'and r .get (f'{m .chat .id }:ROLETGAME:{hmshelp }'):
     if r .sismember (f'{m .chat .id }:ListRolet:{hmshelp }',m .from_user .id ):
       return m .reply (f"{k } اسمك موجود بالقائمة")
     else :
       m .reply (f"{k } ضفت اسمك للقائمة")
       r .sadd (f'{m .chat .id }:ListRolet:{hmshelp }',m .from_user .id )
       return True

   if text =='تم'and r .get (f'{m .chat .id }:ROLETGAME:{hmshelp }')and m .from_user .id ==int (r .get (f'{m .chat .id }:ROLETGAME:{hmshelp }')):
     if len (r .smembers (f'{m .chat .id }:ListRolet:{hmshelp }'))==1 :
       return m .reply (f"{k } مافيه لاعبين")
     else :
       ids =[elem for elem in r .smembers (f'{m .chat .id }:ListRolet:{hmshelp }')]
       id =random .choice (ids )
       getUser =c .get_users (int (id ))
       m .reply (f"مبروك ( {getUser .mention } ) فاز في الروليت وكسب 10 ريال 💸")
       if not r .get (f'{getUser .id }:Floos'):
         floos =0
       else :
         floos =int (r .get (f'{getUser .id }:Floos'))
       r .set (f"{getUser .id }:Floos",floos +10 )
       r .delete (f'{m .chat .id }:ListRolet:{hmshelp }')
       r .delete (f'{m .chat .id }:ROLETGAME:{hmshelp }')
       return True


   if text =='خواتم':
     name =random .randint (1 ,6 )
     r .set (f'{m .chat .id }:game5tm:{m .from_user .id }{hmshelp }',name ,ex =600 );jk_t0 (m .chat .id ,f'g5{m .from_user .id }')
     r .delete (f'{m .chat .id }:game:{hmshelp }')
     return m .reply ('''
１    ２      ３     ４    ５     ６
  ↓     ↓      ↓     ↓     ↓     ↓
  ✋🏼 ‹› ✋🏼 ‹› ✋🏼 ‹› ✋🏼 ‹› ✋🏼 ‹› ✋🏼


⚘ اكتب رقم اليد اللي فيها الخاتم ( من 1 لـ 6 )
     ''')

   if text =='اعلام':
     if m .chat .type !=_enums .ChatType .PRIVATE :return True   # في الجروبات اللعبة بتتعامل من jk_group_games (رسالة واحدة بس)
     country =random .choice (countries_ )
     name =country ['name']
     flag =country ['flag']
     r .set (f'{m .chat .id }:game:{hmshelp }',name ,ex =600 );jk_t0 (m .chat .id ,'game',m )
     m .reply_photo (flag ,caption ='ما اسم الدولة ؟')
     return True

   if text =='دين':
     dee =random .choice (deen )
     question =dee ['question']
     answer =dee ['answer']
     r .set (f'{m .chat .id }:game:{hmshelp }',answer ,ex =600 );jk_t0 (m .chat .id ,'game',m )
     m .reply (question )
     return True

   if text =='سيارات':
     car =random .choice (cars )
     brand =car ["brand"]
     r .set (f'{m .chat .id }:game:{hmshelp }',brand ,ex =600 );jk_t0 (m .chat .id ,'game',m )
     m .reply_photo (car ['photo'],caption ='ما اسم السيارة ؟')
     return True

   if text =='ارقام':
     num =''
     for a in range (random .randint (5 ,15 )):
       num +=str (random .randint (1 ,9 ))
     r .set (f'{m .chat .id }:game:{hmshelp }',num ,ex =600 );jk_t0 (m .chat .id ,'game',m )
     m .reply (f'اكتب الرقم ده ↢ ( {num } )',protect_content =True )
     return True

   if text =='انمي':
     anim =random .choice (anime )
     r .set (f'{m .chat .id }:game:{hmshelp }',anim ['anime'],ex =600 );jk_t0 (m .chat .id ,'game',m )
     m .reply_photo (anim ['photo'],caption ='ما اسم الشخصية ؟')
     return True

   if text =='لاعب':
     ph =random .choice (football )
     r .set (f'{m .chat .id }:game:{hmshelp }',ph ['answer'],ex =600 );jk_t0 (m .chat .id ,'game',m )
     if not ph ['caption']:
       caption ='ما اسم اللاعب ؟'
     else :
       caption =ph ['caption']
     m .reply_photo (ph ['photo'],caption =caption )
     return True

   if text =='تشفير':
     ph =random .choice (tashfeer )
     r .set (f'{m .chat .id }:game:{hmshelp }',ph ['answer'],ex =600 );jk_t0 (m .chat .id ,'game',m )
     if not ph ['caption']:
       caption ='فك التشفير'
     else :
       caption =ph ['caption']
     m .reply_photo (ph ['photo'],caption =caption )
     return True

   if text =='تركيب':
     name =random .choice (tarkeeb )
     name1 =name
     name =re .sub ("اناث","ا ن ا ث",name )
     name =re .sub ("ثيران","ث ي ر ا ن",name )
     name =re .sub ("دروس","د ر و س",name )
     name =re .sub ("فحص","ف ح ص",name )
     name =re .sub ("رجال","ر ج ا ل",name )
     name =re .sub ("انستا","ا ن س ت ا",name )
     name =re .sub ("ضغوط","ض غ و ط",name )
     name =re .sub ("صف","ص ف",name )
     name =re .sub ("رجب","ر ج ب",name )
     name =re .sub ("اسد","ا س د",name )
     name =re .sub ("وقع","و ق ع",name )
     name =re .sub ("ملك","م ل ك",name )
     name =re .sub ("فصل","ف ص ل",name )
     name =re .sub ("كلاب","ك ل ا ب",name )
     name =re .sub ("صقور","ص ق و ر",name )
     name =re .sub ("عقد","ع ق د",name )
     name =re .sub ("بحور","ب ح و ر",name )
     name =re .sub ("هاتف","ه ا ت ف",name )
     name =re .sub ("حدائق","ح د ا ئ ق",name )
     name =re .sub ("مسرح","م س ر ح",name )
     name =re .sub ("جرائم","ج ر ا ئ م",name )
     name =re .sub ("مدارس","م د ا ر س",name )
     name =re .sub ("منزل","م ن ز ل",name )
     name =re .sub ("كرسي","ك ر س ي",name )
     name =re .sub ("مناطق","م ن ا ط ق",name )
     name =re .sub ("بيوت","ب ي و ت",name )
     name =re .sub ("بنك","ب ن ك",name )
     name =re .sub ("علم","ع ل م",name )
     name =re .sub ("وظائف","و ظ ا ئ ف",name )
     name =re .sub ("طلاب","ط ل ا ب",name )
     name =re .sub ("مراحل","م ر ا ح ل",name )
     name =re .sub ("فنانين","ف ن ا ن ي ن",name )
     name =re .sub ("صواريخ","ص و ا ر ي خ",name )
     r .set (f'{m .chat .id }:game:{hmshelp }',name1 ,ex =600 );jk_t0 (m .chat .id ,'game',m )
     m .reply (f'ركّب الكلمة ↢ ( {name } )')

   if text =="سكب ديمون":
    if jk_demon_active (m .from_user .id ):
        del users_demon [m .from_user .id ]
        return m .reply ("تم الالغاء ✅")
    else :
        return m .reply ("« مافيه لعبة ديمون شغالة")

    if text =="تفعيل الذكاء الاصطناعي":
     if dev_pls (m .from_user .id ,m .chat .id ):
         r .set (f'{hmshelp }:ai_enabled',True )
         AI_ENABLED =True
         return m .reply ("« تم تفعيل الذكاء الاصطناعي")
     else :
         return m .reply ("« هذا الأمر يخص المطور فقط")

    if text =="تعطيل الذكاء الاصطناعي":
     if dev_pls (m .from_user .id ,m .chat .id ):
         r .set (f'{hmshelp }:ai_enabled',False )
         AI_ENABLED =False
         return m .reply ("« تم تعطيل الذكاء الاصطناعي")
     else :
         return m .reply ("« هذا الأمر يخص المطور فقط")

   if text =='حجره'or text =='حجرة':
     return m .reply ('- اختار حجره / ورقة / مقص',reply_markup =InlineKeyboardMarkup (
     [
     [
     InlineKeyboardButton ('🪨',callback_data =f'RPS:rock++{m .from_user .id }'),
     InlineKeyboardButton ('📃',callback_data =f'RPS:paper++{m .from_user .id }'),
     InlineKeyboardButton ('✂️',callback_data =f'RPS:scissors++{m .from_user .id }'),
     ]
     ]
     ))

   if text =='نرد':
     dice =c .send_dice (m .chat .id ,"🎲",reply_to_message_id =m .id ,
     reply_markup =InlineKeyboardMarkup (
     [[
     InlineKeyboardButton ("ᒍ O K ᗴ ᖇ",url =f"t.me/{channel }")
     ]]
     ))
     if dice .dice .value ==6 :
        ra =10
        if r .get (f'{m .from_user .id }:Floos'):
           get =int (r .get (f'{m .from_user .id }:Floos'))
           r .set (f'{m .from_user .id }:Floos',get +ra )
           floos =int (r .get (f'{m .from_user .id }:Floos'))
        else :
           floos =ra
           r .set (f'{m .from_user .id }:Floos',ra )
        return m .reply (f'''
صح عليك فزت **[بالنرد]({dice .link })** ⁪⁬⁪⁬⁮⁪⁬⁪⁬⁮✔
💸فلوسك: `{floos }` ريال

''',disable_web_page_preview =True )
     else :
        return m .reply (f"{k } للأسف خسرت بالنرد")


   if text =='ديمون':
     if jk_demon_active (m .from_user .id ):
        return m .reply ("« في لعبة ديمون شغالة استخدم امر <code>سكب ديمون</code>")
     else :
        return m .reply (f'''بوو 👻
انا ديمون 🧛🏻‍♀️ اقدر اعرف مين الشخصية الي فبالك !

- فكر بشخص واضغط بدء وجاوب على اسئلتي''',
        reply_markup =InlineKeyboardMarkup (
        [
        [
        InlineKeyboardButton ('بدء 🧛🏻‍♀️',callback_data =f'start_aki:{m .from_user .id }')
        ]
        ]
        ))

JK_DEMON_Q ={
"R":"هل شخصيتك شخص حقيقي ؟ (مش خيالية)",
"M":"هل شخصيتك ذكر ؟",
"A":"هل هو على قيد الحياة ؟",
"AR":"هل هو عربي ؟",
"EG":"هل هو مصري ؟",
"GU":"هل هو من دول الخليج ؟",
"LV":"هل هو من الشام او العراق ؟",
"MG":"هل هو من المغرب العربي ؟",
"W":"هل هو غربي ( اوروبي او امريكي ) ؟",
"AS":"هل هو اسيوي ( ياباني او صيني او هندي ) ؟",
"LA":"هل هو من امريكا اللاتينية ؟",
"FB":"هل هو لاعب كرة قدم ؟",
"SP":"هل هو رياضي في لعبة غير كرة القدم ؟",
"SG":"هل هو مغني او فنان موسيقي ؟",
"AC":"هل هو ممثل ؟",
"CM":"هل هو كوميدي بيضحك الناس ؟",
"PL":"هل هو زعيم او قائد او حاكم ؟",
"HS":"هل عاش قبل مئات السنين ؟",
"SC":"هل هو عالم او مخترع او رجل اعمال ؟",
"YT":"هل هو يوتيوبر او صانع محتوى ؟",
"CT":"هل هو شخصية كرتونية او انمي ؟",
"AN":"هل هو من الانمي الياباني ؟",
"GM":"هل هو شخصية من لعبة فيديو ؟",
"SH":"هل هو بطل خارق او شرير من افلام ابطال القصص المصورة ؟",
"FM":"هل هو شخصية من فيلم او مسلسل او رواية ؟",
"BA":"هل لعب لنادي برشلونة ؟",
"RM":"هل لعب لنادي ريال مدريد ؟",
"EPL":"هل لعب في الدوري الانجليزي ؟",
"LI":"هل لعب لنادي ليفربول ؟",
"SPL":"هل لعب في الدوري السعودي ؟",
"WC":"هل فاز بكاس العالم ؟",
"AG":"هل هو ارجنتيني ؟",
"BRZ":"هل هو برازيلي ؟",
"FR":"هل هو فرنسي ؟",
"BX":"هل هو ملاكم او مصارع او من فنون القتال ؟",
"RP":"هل بيغني راب ؟",
"MH":"هل بيغني مهرجانات ؟",
"IQ":"هل هو عراقي ؟",
"LB":"هل هو لبناني ؟",
"SAU":"هل هو سعودي ؟",
"UAE":"هل هو اماراتي ؟",
"OS":"هل فاز بجائزة اوسكار ؟",
"ACT":"هل اشتهر بافلام الاكشن ؟",
"PR":"هل هو قرصان ( بحار ) ؟",
"NJ":"هل هو نينجا ؟",
"TT":"هل هو من انمي هجوم العمالقة ؟",
"DT":"هل هو محقق او مشهور بالذكاء والتحقيق ؟",
"KD":"هل هو طفل صغير ؟",
"AM":"هل هو حيوان او مخلوق مش بشري ؟",
"PW":"هل عنده قوى خارقة او سحر ؟",
"SW":"هل بيقاتل بالسيف ؟",
}

JK_DEMON_RAW ="""
ميسي|R M A FB LA
كريستيانو رونالدو|R M A FB W
نيمار|R M A FB LA
محمد صلاح|R M A AR EG FB
مبابي|R M A FB W
رياض محرز|R M A AR MG FB
زين الدين زيدان|R M A FB W
مارادونا|R M FB LA
بيليه|R M FB LA
رونالدينيو|R M A FB LA
ابو تريكة|R M A AR EG FB
هالاند|R M A FB W
محمد علي كلاي|R M SP W
مايك تايسون|R M A SP W
خبيب نورمحمدوف|R M A SP
اوسين بولت|R M A SP
جون سينا|R M A SP AC W
دواين جونسون ( ذا روك )|R M A SP AC W
عمرو دياب|R M A AR EG SG
محمد منير|R M A AR EG SG
ام كلثوم|R AR EG SG
فيروز|R A AR LV SG
عبد الحليم حافظ|R M AR EG SG
شيرين عبد الوهاب|R A AR EG SG
تامر حسني|R M A AR EG SG AC
محمد رمضان|R M A AR EG AC SG
نانسي عجرم|R A AR LV SG
اليسا|R A AR LV SG
كاظم الساهر|R M A AR LV SG
راشد الماجد|R M A AR GU SG
محمد عبده|R M A AR GU SG
ماجد المهندس|R M A AR LV SG
حسين الجسمي|R M A AR GU SG
ويجز|R M A AR EG SG
مروان بابلو|R M A AR EG SG
شاكيرا|R A SG LA
مايكل جاكسون|R M SG W
تايلور سويفت|R A SG W
بيونسيه|R A SG W
ايمينيم|R M A SG W
ذا ويكند|R M A SG W
جاستن بيبر|R M A SG W
اريانا غراندي|R A SG W
عادل امام|R M A AR EG AC CM
احمد حلمي|R M A AR EG AC CM
محمد هنيدي|R M A AR EG AC CM
احمد السقا|R M A AR EG AC
ياسمين عبد العزيز|R A AR EG AC
احمد مكي|R M A AR EG AC SG CM
احمد زكي|R M AR EG AC
ناصر القصبي|R M A AR GU AC CM
ويل سميث|R M A AC SG W
ليوناردو دي كابريو|R M A AC W
جوني ديب|R M A AC W
توم كروز|R M A AC W
روبرت داوني جونيور|R M A AC W
انجلينا جولي|R A AC W
مستر بين|R M A AC CM W
تشارلي شابلن|R M AC CM W
بروس لي|R M AC SP AS
جاكي شان|R M A AC SP AS
صلاح الدين الايوبي|R M AR PL HS
جمال عبد الناصر|R M AR EG PL
انور السادات|R M AR EG PL
عمر المختار|R M AR MG PL
نابليون بونابرت|R M PL HS W
كليوباترا|R EG PL HS
الاسكندر الاكبر|R M PL HS W
يوليوس قيصر|R M PL HS W
توت عنخ امون|R M EG PL HS
غاندي|R M PL AS
نيلسون مانديلا|R M PL
اينشتاين|R M SC W
ايلون ماسك|R M A SC W
ستيف جوبز|R M SC W
بيل جيتس|R M A SC W
مارك زوكربيرج|R M A SC W
اسحاق نيوتن|R M SC HS W
نيكولا تسلا|R M SC W
احمد زويل|R M AR EG SC
مجدي يعقوب|R M A AR EG SC
ستيفن هوكينج|R M SC W
مستر بيست|R M A YT W
بيوديباي|R M A YT W CM
ابو فلة|R M A AR GU YT
ايشو سبيد|R M A YT SP W
ناروتو|M CT AN
ساسكي|M CT AN
غوكو|M CT AN
لوفي|M CT AN
ليفاي|M CT AN
ايرين ييغر|M CT AN
ميكاسا|CT AN
كونان|M CT AN
دوريمون|M CT AN
نوبيتا|M CT AN
شين تشان|M CT AN
ساتورو غوجو|M CT AN
تانجيرو|M CT AN
لايت ياغامي|M CT AN
بيكاتشو|M CT AN GM
سونيك|M CT GM
ماريو|M CT GM
ميكي ماوس|M CT W
سبونج بوب|M CT
باتريك ستار|M CT
توم ( توم وجيري )|M CT
جيري|M CT
باغز باني|M CT
سيمبا|M CT
الزا|CT
شريك|M CT
ماشا|CT
الدب ( ماشا والدب )|M CT
سندريلا|CT
هومر سمبسون|M CT
سوبرمان|M SH
باتمان|M SH
سبايدرمان|M SH
ايرون مان|M SH
كابتن امريكا|M SH
ثور|M SH
هالك|M SH
ثانوس|M SH
الجوكر|M SH
وندر ومان|SH
ديدبول|M SH
هاري بوتر|M FM W
فولدمورت|M FM W
جاك سبارو|M FM W
دارث فيدر|M FM W
يودا|M FM
جيمس بوند|M FM W
شيرلوك هولمز|M FM W
جون سنو|M FM W
البروفيسور ( لا كاسا دي بابل )|M FM W
اللمبي|M FM EG AR CM
عبده موتة|M FM EG AR
رأفت الهجان|M FM EG AR
ستيف ( ماين كرافت )|M GM CT
لارا كروفت|GM CT
"""

JK_DEMON_DB ={}

for _ln in JK_DEMON_RAW .strip ().splitlines ():
    if "|"in _ln :
        _nm ,_tr =_ln .split ("|",1 )
        JK_DEMON_DB [_nm .strip ()]=set (_tr .split ())

JK_DEMON_EXTRA ={
"ميسي":"BA WC AG","كريستيانو رونالدو":"RM EPL SPL","نيمار":"BA SPL BRZ","مبابي":"RM WC FR","رياض محرز":"EPL",
"زين الدين زيدان":"RM WC FR","مارادونا":"BA WC AG","بيليه":"WC BRZ","رونالدينيو":"BA WC BRZ","محمد صلاح":"EPL LI","هالاند":"EPL",
"محمد علي كلاي":"BX","مايك تايسون":"BX","خبيب نورمحمدوف":"BX","جون سينا":"BX ACT","دواين جونسون ( ذا روك )":"BX ACT",
"ويجز":"RP MH","مروان بابلو":"RP","ايمينيم":"RP","كاظم الساهر":"IQ","ماجد المهندس":"IQ","فيروز":"LB","نانسي عجرم":"LB","اليسا":"LB",
"راشد الماجد":"SAU","محمد عبده":"SAU","حسين الجسمي":"UAE","ناصر القصبي":"SAU","ابو فلة":"SAU",
"ليوناردو دي كابريو":"OS","ويل سميث":"OS ACT","روبرت داوني جونيور":"OS ACT","انجلينا جولي":"OS ACT","توم كروز":"ACT","جوني ديب":"PR",
"بروس لي":"ACT BX","جاكي شان":"ACT BX","احمد السقا":"ACT","محمد رمضان":"ACT","جاك سبارو":"PR SW",
"ناروتو":"NJ PW","ساسكي":"NJ PW SW","غوكو":"PW","لوفي":"PR PW","ليفاي":"TT SW","ايرين ييغر":"TT PW","ميكاسا":"TT SW",
"كونان":"DT KD","دوريمون":"AM","نوبيتا":"KD","شين تشان":"KD","ساتورو غوجو":"PW","تانجيرو":"SW PW","لايت ياغامي":"DT",
"بيكاتشو":"AM PW","سونيك":"AM","ميكي ماوس":"AM","سبونج بوب":"AM","باتريك ستار":"AM","توم ( توم وجيري )":"AM","جيري":"AM",
"باغز باني":"AM","سيمبا":"AM","الزا":"PW","شريك":"AM","ماشا":"KD","الدب ( ماشا والدب )":"AM",
"سوبرمان":"PW","سبايدرمان":"PW","ثور":"PW","هالك":"PW","ثانوس":"PW","ديدبول":"PW","وندر ومان":"PW","كابتن امريكا":"PW",
"هاري بوتر":"PW","فولدمورت":"PW","دارث فيدر":"PW SW","يودا":"PW AM","شيرلوك هولمز":"DT","جون سنو":"SW",
}

for _nm ,_ex in JK_DEMON_EXTRA .items ():
    if _nm in JK_DEMON_DB :
        JK_DEMON_DB [_nm ]|=set (_ex .split ())

class JKDemon :
    """محرك التخمين: كل شخصية ليها وزن، كل اجابة بتقلل وزن الشخصيات اللي مش متوافقة (مش بتحذفها عشان لو المستخدم غلط)"""
    def __init__ (self ):
        self .w ={n :1.0 for n in JK_DEMON_DB }
        self .asked =[]
        self .rejected =set ()
        self .guesses =0
        self .cur =None
        self .guess_name =None
        self .t0 =time .time ()

    def next_q (self ):
        tot =sum (self .w .values ())or 1.0
        best ,bs =None ,0.0
        for key in JK_DEMON_Q :
            if key in self .asked :
                continue
            py =sum (w for n ,w in self .w .items ()if key in JK_DEMON_DB [n ])/tot
            sc =py *(1 -py )+random .random ()*0.005
            if sc >bs :
                best ,bs =key ,sc
        if bs <0.02 :
            return None
        self .cur =best
        return best

    def answer (self ,a ):
        key =self .cur
        if key is None :
            return
        self .asked .append (key )
        if a =="p":
            return
        for n in self .w :
            has =key in JK_DEMON_DB [n ]
            if (a =="y"and not has )or (a =="n"and has ):
                self .w [n ]*=0.1

    def top (self ):
        tot =sum (self .w .values ())or 1.0
        n ,w =max (self .w .items (),key =lambda kv :kv [1 ])
        return n ,w /tot

    def should_guess (self ):
        n ,share =self .top ()
        q =len (self .asked )
        return (q >=4 and share >=0.8 )or (q >=6 and share >=0.55 )or q >=20

    def reject (self ,name ):
        self .rejected .add (name )
        self .w [name ]=0.0
        self .guesses +=1

    def alive (self ):
        return any (w >0 for w in self .w .values ())

def jk_demon_active (uid ):
    g =users_demon .get (uid )
    if g is None :
        return False
    if isinstance (g ,JKDemon )and time .time ()-g .t0 >900 :        # لعبة متروكة اكتر من 15 دقيقة = منتهية
        users_demon .pop (uid ,None )
        return False
    return True

def jk_demon_q_markup (uid ):
    return InlineKeyboardMarkup ([
    [InlineKeyboardButton ('لا',callback_data =f'aki_c:n++{uid }'),InlineKeyboardButton ('اي',callback_data =f'aki_c:y++{uid }')],
    [InlineKeyboardButton ('ممكن',callback_data =f'aki_c:p++{uid }')],
    ])

def jk_demon_next (m ,g ,uid ):
    """يعرض السؤال الجاي او التخمين"""
    if g .guesses >=3 or not g .alive ():
        return jk_demon_lose (m ,uid )
    if g .should_guess ():
        return jk_demon_guess (m ,g ,uid )
    q =g .next_q ()
    if q is None :
        return jk_demon_guess (m ,g ,uid )
    n =len (g .asked )+1
    return m .edit_message_text (f"السؤال {n } 🧛🏻‍♀️\n\n{JK_DEMON_Q [q ]}",reply_markup =jk_demon_q_markup (uid ))

def jk_demon_guess (m ,g ,uid ):
    name ,_s =g .top ()
    if g .w .get (name ,0 )<=0 :
        return jk_demon_lose (m ,uid )
    g .guess_name =name
    return m .edit_message_text (f"اظن شخصيتك هي 🧛🏻‍♀️\n\n« {name } »\n\nصح ولا غلط ؟",
    reply_markup =InlineKeyboardMarkup ([[InlineKeyboardButton ('غلط ❌',callback_data =f'aki_g:n++{uid }'),
    InlineKeyboardButton ('صح ✅',callback_data =f'aki_g:y++{uid }')]]))

def jk_demon_lose (m ,uid ):
    users_demon .pop (uid ,None )
    return m .edit_message_text ("غلبتني المرة دي 😔\nشخصيتك صعبة، اكتب ديمون وجرب تاني",
    reply_markup =InlineKeyboardMarkup ([[InlineKeyboardButton ('العب تاني 🧛🏻‍♀️',callback_data =f'start_aki:{uid }')]]))

@app .on_callback_query (filters .regex (r'^(start_aki|aki_c|aki_g):'))
def akinatorHandler (c ,m ):
    try :
        channel =r .get (f'{hmshelp }:BotChannel')if r .get (f'{hmshelp }:BotChannel')else 'T4_4C'
        kind ,rest =m .data .split (':',1 )
        act ,_ ,owner =rest .rpartition ('++')if '++'in rest else ('',' ',rest )
        uid =m .from_user .id
        if int (owner )!=uid :
            return m .answer ("اللعبة دي مش بتاعتك، اكتب ديمون وابدأ لعبتك 🧛🏻‍♀️",show_alert =True )

        if kind =='start_aki':
            g =JKDemon ()
            users_demon [uid ]=g
            m .answer ()
            q =g .next_q ()
            return m .edit_message_text (f"السؤال 1 🧛🏻‍♀️\n\n{JK_DEMON_Q [q ]}",reply_markup =jk_demon_q_markup (uid ))

        g =users_demon .get (uid )
        if not isinstance (g ,JKDemon )or not jk_demon_active (uid ):
            return m .answer ("اللعبة انتهت، اكتب ديمون من جديد",show_alert =True )
        m .answer ()

        if kind =='aki_c':
            g .answer (act )
            return jk_demon_next (m ,g ,uid )

        if kind =='aki_g':
            if act =='y':
                users_demon .pop (uid ,None )
                return m .edit_message_text (f"شفتك 😎🧛🏻‍♀️\nشخصيتك هي: {g .guess_name }\n\nاكتب ديمون لو تبي نلعب تاني",
                reply_markup =InlineKeyboardMarkup ([[InlineKeyboardButton ('ᒍ O K ᗴ ᖇ',url =f't.me/{channel }')]]))
            g .reject (g .guess_name )
            g .cur =None
            return jk_demon_next (m ,g ,uid )
    except Exception as _e :
        if type (_e ).__name__ in ("MessageNotModified","StopPropagation"):
            return
        print (f"demon error: {type (_e ).__name__}: {_e }")
        try :
            users_demon .pop (m .from_user .id ,None )
            m .answer ("حصل خطأ في اللعبة، اكتب ديمون من جديد",show_alert =True )
        except Exception :
            pass

@app .on_callback_query (filters .regex ('^create_bank_'))
async def handle_bank_selection (c ,query ):
    bank_type =query .data .split ('_')[2 ]
    m =query .message
    user_id =query .from_user .id

    if r .sismember ('BankList',user_id ):
        bank =r .get (f'{user_id }:bankType')
        acc_id =int (r .get (f'{user_id }:bankID'))
        await query .answer (f'لديك حساب بالفعل في بنك {bank }',show_alert =True )
        return

    id =random .randint (1111111 ,9999999 )
    card =random .choice (['الاهلي كارد','الراجحي كارد','الإنماء كارد','مدى كارد'])
    floos =1000
    floos_to_add =random .randint (500 ,5000 )

    r .set (f'{user_id }:bankType',bank_type )
    r .set (f'{user_id }:bankID',int (id ))
    r .set (f'{user_id }:bankCard',card )
    r .sadd ('BankList',user_id )
    r .set (f'{id }:getAccBank',user_id )
    fff =floos +floos_to_add
    r .set (f'{user_id }:Floos',fff )
    r .set (f'{user_id }:bankName',query .from_user .first_name )

    await query .message .edit_text (
    f'• وسوينا لك حساب في بنك {bank_type }\n\n'
    f'⌯ رقم حسابك ↢ ( `{id }` )\n'
    f'⌯ نوع البطاقة ↢ ( {card } )\n'
    f'⌯ فلوسك ↢ ( {fff } ريال 💸 )'
    )

    await jk_dev_notify_async(
        c,
        f' ⟨ {query .from_user .mention ()} ⟩\n'
        f'{k } سوى حساب بالبنك\n'
        f'{k } رقم حسابه ( `{id }` )'
    )

    await query .answer (f'تم إنشاء حساب في بنك {bank_type }')

@app .on_callback_query (filters .regex (r'^settings_toggle_(.*)$'))
async def handle_settings_toggle (c ,query ):
    try :
        setting_key =query .data .split ('_')[2 ]
        chat_id =query .message .chat .id
        user_id =query .from_user .id

        if not mod_pls (user_id ,chat_id ):
            await query .answer ("❌ ليس لديك صلاحية!",show_alert =True )
            return

        current =r .get (f"{chat_id }:{setting_key }:{hmshelp }")
        new_status =not current

        if new_status :
            r .set (f"{chat_id }:{setting_key }:{hmshelp }","on")
        else :
            r .delete (f"{chat_id }:{setting_key }:{hmshelp }")


        for row in query .message .reply_markup .inline_keyboard :
            for btn in row :
                if btn .callback_data ==query .data :
                    btn .text =btn .text .replace ("🔴","🟢")if current else btn .text .replace ("🟢","🔴")
                    break

        await query .message .edit_reply_markup (
        reply_markup =query .message .reply_markup
        )
        await query .answer (f"تم {'قفل'if new_status else 'فتح'} الإعداد")

    except Exception as e :
        print (f"Error in toggle: {e }")
        await query .answer ("❌ حدث خطأ!",show_alert =True )

@app .on_callback_query (filters .regex ('^settings_close$'))
async def handle_settings_close (c ,query ):
    try :
        await query .message .delete ()
    except :
        await query .answer ("❌ لا يمكن حذف الرسالة!",show_alert =True )

def get_emoji_bank (count ):
  if count ==1 :
     return '🥇 ) '
  if count ==2 :
     return '🥈 ) '
  if count ==3 :
     return '🥉 ) '
  else :
     return f' {count }  ) '

@app .on_message (filters .text &filters .group ,group =12 )
def getRanksHandler (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    channel =r .get (f'{hmshelp }:BotChannel')if r .get (f'{hmshelp }:BotChannel')else 'T4_4C'
    Thread (target =get_ranks_func ,args =(c ,m ,k ,channel )).start ()

def get_ranks_func (c ,m ,k ,channel ):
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
   if isLockCommand (m .from_user .id ,m .chat .id ,text ):return
   # (قائمة المطورين القديمة اتشالت - dv_group_list)
   if text =='قائمه الخرافة':
      if not dev2_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الامر يخص ( المطورين الثانويين وفوق ) بس')
      else :
        if not r .smembers (f'{hmshelp }DEV'):
          return m .reply (f'{k }  مافيه مميزين ')
        else :
          text ='قائمة الخرافة :\n\n\n'
          count =1
          for dev in r .smembers (f'{hmshelp }DEV'):
             if count ==101 :break
             try :
               user =c .get_users (int (dev ))
               mention =user .mention
               id =user .id
               username =user .username
               if user .username :
                 text +=f'{count }- @{username } » خرافة\n'
               else :
                 text +=f'{count }- {mention } » خرافة\n'
               count +=1
             except :
               mention =f'[@{channel }](tg://user?id={int (dev )})'
               id =int (dev )
               text +=f'{count }- {mention } » خرافة\n'
               count +=1
          text +='\n'
          m .reply (text )

   cid =m .chat .id
   if text =='المالكين الاساسيين':
      if not dev_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الامر يخص ( المطور وفوق ) بس')
      else :
        if not r .smembers (f'{cid }:listGOWNER:{hmshelp }'):
          return m .reply (f'{k } مافيه مالكين اساسيين ')
        else :
          jk_rank_list (c ,m ,f'{cid }:listGOWNER:{hmshelp }',f'{cid }:RankGowner:{hmshelp }','مالك اساسي','المالكين الاساسيين')

   if text =='المالكين':
      if not gowner_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الامر يخص ( المالك الاساسي ) بس')
      else :
        if not r .smembers (f'{cid }:listOWNER:{hmshelp }'):
          return m .reply (f'{k } مافيه مالكيين ')
        else :
          jk_rank_list (c ,m ,f'{cid }:listOWNER:{hmshelp }',f'{cid }:RankOwner:{hmshelp }','مالك','المالكين')

   if text =='المدراء':
      if not owner_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الامر يخص ( المالك وفوق ) بس')
      else :
        if not r .smembers (f'{cid }:listMOD:{hmshelp }'):
          return m .reply (f'{k } مافيه مدراء ')
        else :
          jk_rank_list (c ,m ,f'{cid }:listMOD:{hmshelp }',f'{cid }:RankMod:{hmshelp }','مدير','المدراء')

   if text =='الادمنيه':
      if not mod_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الامر يخص ( المدير وفوق ) بس')
      else :
        if not r .smembers (f'{cid }:listADMIN:{hmshelp }'):
          return m .reply (f'{k } مافيه ادمن ')
        else :
          jk_rank_list (c ,m ,f'{cid }:listADMIN:{hmshelp }',f'{cid }:RankAdm:{hmshelp }','ادمن','الادمنية')

   if text =='المشرفين':
      if not owner_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الامر يخص ( المالك وفوق ) بس')
      else :
          _prog ,_adms ,_own =[],[],[]
          for mm in m .chat .get_members (filter =ChatMembersFilter .ADMINISTRATORS ):
            if mm .user .is_deleted or mm .user .is_bot :
               continue
            if mm .user .id ==JK_PROG_ID :
               _prog .append ((mm .user ,'مبرمج السورس'))
            elif mm .status ==ChatMemberStatus .OWNER :
               _own .append ((mm .user ,'مالك'))
            else :
               _adms .append ((mm .user ,'مشرف'))
          text ='قائمة المشرفين :\n\n\n'
          count =0
          for _u ,_t in (_prog +_adms +_own )[:100 ]:
            count +=1
            text +=f'{count }- {_u .mention } » {_t }\n'
          m .reply (text .rstrip ())

   if text =='المميزين':
      if not admin_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
      else :
        if not r .smembers (f'{cid }:listPRE:{hmshelp }'):
          return m .reply (f'{k } مافيه مميزين ')
        else :
          jk_rank_list (c ,m ,f'{cid }:listPRE:{hmshelp }',f'{cid }:RankPre:{hmshelp }','مميز','المميزين')

   if text =='المكتومين':
      if not mod_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الامر يخص ( المدير وفوق ) بس')
      else :
        if not r .smembers (f'{cid }:listMUTE:{hmshelp }'):
          return m .reply (f'{k } مافيه مكتومين ')
        else :
          text ='قائمة المكتومين\n'
          count =1
          for PRE in r .smembers (f'{cid }:listMUTE:{hmshelp }'):
             if count ==101 :break
             try :
               user =c .get_users (int (PRE ))
               text +=f'{count }- {user .mention }\n'
             except :
               text +=f'{count }- {PRE if not isinstance (PRE ,bytes )else PRE .decode ()}\n'
             count +=1
          m .reply (text )

@app .on_message (filters .group ,group =24 )
def addCustomReplyG (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    Thread (target =addreplyg ,args =(c ,m ,k )).start ()

def addreplyg (c ,m ,k ):
  if not r .get (f'{m .chat .id }:enable:{hmshelp }'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
  if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
  if not m .from_user :return
  if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
  if not m .from_user :return
  if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return
  if r .get (f'{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }'):return
  if r .get (f'{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }'):return
  if r .get (f'{m .chat .id }:delCustom:{m .from_user .id }{hmshelp }')or r .get (f'{m .chat .id }:delCustomG:{m .from_user .id }{hmshelp }'):return
  if m .text :
   text =m .text
   name =get_bot_name()
   if text .startswith (f'{name } '):
      text =text .replace (f'{name } ','')
   if r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }'):
       text =r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }')
   if r .get (f'Custom:{hmshelp }&text={text }'):
       text =r .get (f'Custom:{hmshelp }&text={text }')

   if r .get (f'{m .chat .id }:addFilterG:{m .from_user .id }{hmshelp }')and text =='الغاء':
     r .delete (f'{m .chat .id }:addFilterG:{m .from_user .id }{hmshelp }')
     m .reply (f'تم الالغاء ✅')
     return

   if r .get (f'{m .chat .id }:delFilterG:{m .from_user .id }{hmshelp }')and text =='الغاء':
     r .delete (f'{m .chat .id }:delFilterG:{m .from_user .id }{hmshelp }')
     m .reply (f'تم الالغاء ✅')
     return

   if m .text =='الغاء'and r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }'):
       r .delete (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')
       m .reply (f'تم الالغاء ✅')

   if r .get (f'{m .chat .id }:delFilterG:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
      if not r .get (f'{m .text }:filterInfo:{hmshelp }'):
        r .delete (f'{m .chat .id }:delFilterG:{m .from_user .id }{hmshelp }')
        return m .reply (f'{k } هذا الرد مو مضاف في قائمة الردود العامه')
      else :
           r .delete (f'{m .text }:filter:{hmshelp }')
           r .delete (f'{m .text }:filtertype:{hmshelp }')
           r .delete (f'{m .text }:filterInfo:{hmshelp }')
           r .srem (f'FiltersList:{hmshelp }',m .text )
           r .delete (f'{m .chat .id }:delFilterG:{m .from_user .id }{hmshelp }')
           return m .reply (f'( {m .text } )\n{k } وحذفنا الرد ياحلو')


   if text =='تعطيل ردود المطور':
     if not owner_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الأمر يخص ( المالك وفوق ) بس')
     if r .get (f'{m .chat .id }:lock_global:{hmshelp }'):
        return m .reply (f'{k } من「 {m .from_user .mention } 」\n{k } ردود المطور معطله من قبل\n',parse_mode =ParseMode .HTML )
     else :
        r .set (f'{m .chat .id }:lock_global:{hmshelp }',1 )
        return m .reply (f'{k } من「 {m .from_user .mention } 」\n{k } تم عطلت ردود المطور\n',parse_mode =ParseMode .HTML )

   if text =='تفعيل ردود المطور':
     if not owner_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الأمر يخص ( المالك وفوق ) بس')
     if not r .get (f'{m .chat .id }:lock_global:{hmshelp }'):
        return m .reply (f'{k } من「 {m .from_user .mention } 」\n{k } ردود المطور مفعله من قبل\n',parse_mode =ParseMode .HTML )
     else :
        r .delete (f'{m .chat .id }:lock_global:{hmshelp }')
        return m .reply (f'{k } من「 {m .from_user .mention } 」\n{k } تم فعلت ردود المطور\n',parse_mode =ParseMode .HTML )

   if text =='الردود العامه':
     if not dev2_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الأمر يخص ( المطور الثانوي وفوق ) بس')
     else :
      if not r .smembers (f'FiltersList:{hmshelp }'):
       return m .reply (f'{k } مافيه ردود عامه مضافه')
      else :
       text ='قائمة ردود البوت :\n\n\n'
       count =1
       for reply in r .smembers (f'FiltersList:{hmshelp }'):
          rep =reply
          type =r .get (f'{rep }:filtertype:{hmshelp }')
          text +=f'{count }- {rep } » {type }\n'
          count +=1
       text +='\n'
       return m .reply (text ,disable_web_page_preview =True ,parse_mode =ParseMode .HTML )

   if text =='مسح الردود العامه':
     if not dev2_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الأمر يخص ( المطور الثانوي وفوق ) بس')
     else :
      if not r .smembers (f'FiltersList:{hmshelp }'):
        return m .reply (f'{k } مافيه ردود عامه مضافه')
      else :
        total =0
        for reply in r .smembers (f'FiltersList:{hmshelp }'):
           rep =reply
           r .delete (f'{rep }:filter:{hmshelp }')
           r .delete (f'{rep }:filtertype:{hmshelp }')
           r .delete (f'{rep }:filterInfo:{hmshelp }')
           r .srem (f'FiltersList:{hmshelp }',rep )
           total +=1
        return m .reply (f'{k } تم مسحت ( {total } ) من الردود العامه')

   if text =='مسح رد عام':
     if not r .get (f'{m .chat .id }:delFilterG:{m .from_user .id }{hmshelp }'):
      if not dev2_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الأمر يخص ( المطورين الثانويين وفوق ) بس')
      else :
        r .set (f'{m .chat .id }:delFilterG:{m .from_user .id }{hmshelp }',1 )
        m .reply (f'{k } تمام\n{k } ارسل الرد الان عشان امسحه\n',parse_mode =ParseMode .HTML )
        return

   if text =='اضف رد عام':
       if not r .get (f'{m .chat .id }:addFilterG:{m .from_user .id }{hmshelp }'):
         if not dev2_pls (m .from_user .id ,m .chat .id ):
           return m .reply ('✨ انت لا تملك الصلاحيه لفعل هذا',quote =True )
         else :
           m .reply ('ارسل الكلمه الان',quote =True )
           r .set (f'{m .chat .id }:addFilterG:{m .from_user .id }{hmshelp }',1 )
           return

   if r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
       text =r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')
       r .set (f'{text }:filter:{hmshelp }',f'type=text&text={m .text .html }')
       r .set (f'{text }:filtertype:{hmshelp }','نص')
       r .set (f'{text }:filterInfo:{hmshelp }',f'by={m .from_user .id }')
       r .sadd (f'FiltersList:{hmshelp }',f'{text }')
       r .delete (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')
       return m .reply ('تم اضافه الرد بنجاح',quote =True )

   if r .get (f'{m .chat .id }:addFilterG:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
      r .set (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }',m .text )
      r .delete (f'{m .chat .id }:addFilterG:{m .from_user .id }{hmshelp }')
      m .reply ('ارسل الرد الان',quote =True )
      return

  addreply_media (c ,m ,k )

def addreply_media (c ,m ,k ):
   if m .photo and r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
      type ='photo'
      photo =m .photo .file_id
      if m .caption :
        caption =m .caption .html
      else :
        caption ='None'
      text =r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')
      r .set (f'{text }:filter:{hmshelp }',f'type={type }&photo={photo }&caption={caption }')
      r .set (f'{text }:filtertype:{hmshelp }','صوره')
      r .set (f'{text }:filterInfo:{hmshelp }',f'by={m .from_user .id }')
      r .sadd (f'FiltersList:{hmshelp }',f'{text }')
      r .delete (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')
      return m .reply ('تم اضافه الرد بنجاح',quote =True )

   if m .video and r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
      type ='video'
      video =m .video .file_id
      if m .caption :
        caption =m .caption .html
      else :
        caption ='None'
      text =r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')
      r .set (f'{text }:filter:{hmshelp }',f'type={type }&video={video }&caption={caption }')
      r .set (f'{text }:filtertype:{hmshelp }','فيديو')
      r .set (f'{text }:filterInfo:{hmshelp }',f'by={m .from_user .id }')
      r .sadd (f'FiltersList:{hmshelp }',f'{text }')
      r .delete (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')
      return m .reply ('تم اضافه الرد بنجاح',quote =True )

   if m .animation and r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
      type ='animation'
      anim =m .animation .file_id
      if m .caption :
        caption =m .caption .html
      else :
        caption ='None'
      text =r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')
      r .set (f'{text }:filter:{hmshelp }',f'type={type }&animation={anim }&caption={caption }')
      r .set (f'{text }:filtertype:{hmshelp }','متحركه')
      r .set (f'{text }:filterInfo:{hmshelp }',f'by={m .from_user .id }')
      r .sadd (f'FiltersList:{hmshelp }',f'{text }')
      r .delete (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')
      return m .reply ('تم اضافه الرد بنجاح',quote =True )

   if m .audio and r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
      type ='audio'
      aud =m .audio .file_id
      if m .caption :
        caption =m .caption .html
      else :
        caption ='None'
      text =r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')
      r .set (f'{text }:filter:{hmshelp }',f'type={type }&audio={aud }&caption={caption }')
      r .set (f'{text }:filtertype:{hmshelp }','صوت')
      r .set (f'{text }:filterInfo:{hmshelp }',f'by={m .from_user .id }')
      r .sadd (f'FiltersList:{hmshelp }',f'{text }')
      r .delete (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')
      return m .reply ('تم اضافه الرد بنجاح',quote =True )

   if m .voice and r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
      type ='voice'
      voice =m .voice .file_id
      if m .caption :
        caption =m .caption .html
      else :
        caption ='None'
      text =r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')
      r .set (f'{text }:filter:{hmshelp }',f'type={type }&voice={voice }&caption={caption }')
      r .set (f'{text }:filtertype:{hmshelp }','بصمه')
      r .set (f'{text }:filterInfo:{hmshelp }',f'by={m .from_user .id }')
      r .sadd (f'FiltersList:{hmshelp }',f'{text }')
      r .delete (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')
      return m .reply ('تم اضافه الرد بنجاح',quote =True )

   if m .document and r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
      type ='doc'
      doc =m .document .file_id
      if m .caption :
        caption =m .caption .html
      else :
        caption ='None'
      text =r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')
      r .set (f'{text }:filter:{hmshelp }',f'type={type }&doc={doc }&caption={caption }')
      r .set (f'{text }:filtertype:{hmshelp }','ملف')
      r .set (f'{text }:filterInfo:{hmshelp }',f'by={m .from_user .id }')
      r .sadd (f'FiltersList:{hmshelp }',f'{text }')
      r .delete (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')
      return m .reply ('تم اضافه الرد بنجاح',quote =True )

   if m .sticker and r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
      type ='sticker'
      stic =m .sticker .file_id
      text =r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')
      r .set (f'{text }:filter:{hmshelp }',f'type={type }&sticker={stic }')
      r .set (f'{text }:filtertype:{hmshelp }','ملصق')
      r .set (f'{text }:filterInfo:{hmshelp }',f'by={m .from_user .id }')
      r .sadd (f'FiltersList:{hmshelp }',f'{text }')
      r .delete (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }')
      return m .reply ('تم اضافه الرد بنجاح',quote =True )

'''
@app.on_message(filters.group, group=25)
def addCustomReplyDoneG(c,m):
    k = r.get(f'{hmshelp}:botkey')
    addreply2g(c,m,k)

def addreply2g(c,m,k):
   if not r.get(f'{m.chat.id}:enable:{hmshelp}'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
   if r.get(f'{m.from_user.id}:mute:{m.chat.id}{hmshelp}'):  return
   if r.get(f'{m.from_user.id}:mute:{hmshelp}'):  return
   if r.get(f'{m.chat.id}:mute:{hmshelp}') and not admin_pls(m.from_user.id,m.chat.id):  return


   if m.text:

'''

@app .on_message (filters .group &filters .text ,group =26 )
def addCustomReplyRandomG (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    Thread (target =addreplyrandomg ,args =(c ,m ,k )).start ()

def addreplyrandomg (c ,m ,k ):
   if not r .get (f'{m .chat .id }:enable:{hmshelp }'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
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

   if r .get (f'{m .chat .id }:addFilterRG:{m .from_user .id }{hmshelp }')and text =='الغاء':
     r .delete (f'{m .chat .id }:addFilterRG:{m .from_user .id }{hmshelp }')
     m .reply (f'تم الالغاء ✅')
     return

   if r .get (f'{m .chat .id }:addFilterRG2:{m .from_user .id }{hmshelp }')and text =='الغاء':
     rep =r .get (f'{m .chat .id }:addFilterRG2:{m .from_user .id }{hmshelp }')
     r .delete (f'{m .chat .id }:addFilterRG2:{m .from_user .id }{hmshelp }')
     r .delete (f'{rep .decode ("utf-8")}:randomfilter:{hmshelp }')
     m .reply (f'تم الالغاء ✅')
     return

   if r .get (f'{m .chat .id }:delFilterRG:{m .from_user .id }{hmshelp }')and text =='الغاء':
     r .delete (f'{m .chat .id }:delFilterRG:{m .from_user .id }{hmshelp }')
     return m .reply (f'تم الالغاء ✅')

   if r .get (f'{m .chat .id }:addFilterRG2:{m .from_user .id }{hmshelp }')and text =='تم':
     text =r .get (f'{m .chat .id }:addFilterRG2:{m .from_user .id }{hmshelp }')
     count =len (r .smembers ((f'{text }:randomfilter:{hmshelp }')))
     r .set (f'{text }:randomFilter:{hmshelp }',1 )
     r .sadd (f'RFiltersList:{hmshelp }',text )
     r .delete (f'{m .chat .id }:addFilterRG2:{m .from_user .id }{hmshelp }')
     return m .reply (f'تم اضافه الرد بنجاح\nعدد الاجوبة ( {count } )',quote =True )

   if r .get (f'{m .chat .id }:delFilterRG:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
     if not r .get (f'{m .text }:randomFilter:{hmshelp }'):
       r .delete (f'{m .chat .id }:delFilterRG:{m .from_user .id }{hmshelp }')
       return m .reply (f'{k } هذا الرد مو مضاف في قائمة الردود')
     else :
       r .delete (f'{m .text }:randomFilter:{hmshelp }')
       r .delete (f'{m .text }:randomfilter:{hmshelp }')
       r .delete (f'{m .chat .id }:delFilterRG:{m .from_user .id }{hmshelp }')
       r .srem (f'RFiltersList:{hmshelp }',m .text )
       return m .reply (f'{k } تم مسحت الرد المتعدد ')


   if r .get (f'{m .chat .id }:addFilterRG:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
     r .delete (f'{m .chat .id }:addFilterRG:{m .from_user .id }{hmshelp }')
     r .set (f'{m .chat .id }:addFilterRG2:{m .from_user .id }{hmshelp }',m .text )
     return m .reply ('ارسل الرد الان\nوبعد ما تخلص ارسل تم',quote =True )

   if r .get (f'{m .chat .id }:addFilterRG2:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
     text =r .get (f'{m .chat .id }:addFilterRG2:{m .from_user .id }{hmshelp }')
     r .sadd (f'{text }:randomfilter:{hmshelp }',m .text .html )
     return m .reply ('تم اضافه الرد بنجاح\nارسل رد اخر او ارسل تم',quote =True )

   if text =='الردود المتعدده العامه':
     if not dev2_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الأمر يخص ( المطورين الثانويين وفوق ) بس')
     else :
      if not r .smembers (f'RFiltersList:{hmshelp }'):
       return m .reply (f'{k } مافيه ردود عشوائيه عامة')
      else :
       text ='قائمة الردود المتعدده :\n\n\n'
       count =1
       for reply in r .smembers (f'RFiltersList:{hmshelp }'):
          rep =reply
          ttt =len (r .smembers (f'{rep }:randomfilter:{hmshelp }'))
          text +=f'{count }- {rep } » {ttt } رد\n'
          count +=1
       text +='\n'
       return m .reply (text ,disable_web_page_preview =True ,parse_mode =ParseMode .HTML )

   if text =='مسح الردود المتعدده العامه':
     if not dev2_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الأمر يخص ( المطورين الثانويين وفوق ) بس')
     else :
       if not r .smembers (f'RFiltersList:{hmshelp }'):
         return m .reply (f'{k } مافيه ردود عشوائيه عامة')
       else :
         count =0
         for reply in r .smembers (f'RFiltersList:{hmshelp }'):
            rep =reply
            r .delete (f'{rep }:randomfilter:{hmshelp }')
            r .srem (f'RFiltersList:{hmshelp }',rep )
            r .delete (f'{rep }:randomFilter:{hmshelp }')
            count +=1
         return m .reply (f'{k } تم مسحت ( {count } ) رد متعدد ')


   if text =='اضف رد متعدد عام'and not r .get (f'{m .chat .id }:addFilterRG:{m .from_user .id }{hmshelp }')and not r .get (f'{m .chat .id }:addFilterRG2:{m .from_user .id }{hmshelp }'):
     if not dev2_pls (m .from_user .id ,m .chat .id ):
       return m .reply ('✨ انت لا تملك الصلاحيه لفعل هذا',quote =True )
     else :
       r .set (f'{m .chat .id }:addFilterRG:{m .from_user .id }{hmshelp }',1 )
       return m .reply ('ارسل الكلمه الان',quote =True )

   if text =='مسح رد متعدد عام'and not r .get (f'{m .chat .id }:addFilterRG:{m .from_user .id }{hmshelp }'):
     if not dev2_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الأمر يخص ( المطورين الثانويين وفوق ) بس')
     else :
       r .set (f'{m .chat .id }:delFilterRG:{m .from_user .id }{hmshelp }',1 )
       return m .reply (f'{k } تمام\n{k } ارسل الرد الان عشان امسحه\n',parse_mode =ParseMode .HTML )

@app .on_raw_update (group =0 )
def kick_from_group (app :Client ,m :Update ,_ ,__ ):
   try :
      name =re .search (r"first_name='([^']+)'",str (_ )).group (1 )
      title =re .search (r"title='([^']+)'",str (__ )).group (1 )
      get =app .get_me ()
      if 'types.ChannelParticipantBanned'in str (m )and '"is_self": true'in str (m ):
        r .delete (f'{m .chat .id }:enable:{hmshelp }',int (f'-100{m .channel_id }'))
        r .srem (f'enablelist:{hmshelp }',int (f'-100{m .channel_id }'))
      else :
        return False
      text ='{k} تم طرد البوت من مجموعة:\n\n'
      text +=f'{k } اسم الي طردني : [{name }](tg://user?id={m .new_participant .kicked_by })\n'
      text +=f'{k } ايدي الي طردني : {m .new_participant .kicked_by }\n'
      text +=f'\n{k } معلومات المجموعة: \n'
      text +=f'\n{k } ايدي المجموعة: `-100{m .channel_id }`'
      text +=f'\n{k } اسم المجموعه: {title }'
      text +='\n{k} تم مسح جميع بيانات المجموعة'
      text +='\n\n༄'
      jk_dev_notify(app, text)
   except Exception as e :
     print (e )

@app .on_message (filters .text &filters .group ,group =1 )
def globalHandler (c ,m ):
   Thread (target =global_filter ,args =(c ,m )).start ()

def global_filter (c ,m ):
   if not r .get (f'{m .chat .id }:enable:{hmshelp }'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
   if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return
   if r .get (f'{m .chat .id }:lock_global:{hmshelp }'):return
   if r .get (f'{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:addFilterG:{m .from_user .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:delFilterG:{m .from_user .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:addFilter2GG:{m .from_user .id }{hmshelp }'):return
   text =m .text
   name =get_bot_name()
   if text .startswith (f'{name } '):
      text =text .replace (f'{name } ','')
   if r .get (f'{text }:filter:{hmshelp }'):
     get =r .get (f'{text }:filter:{hmshelp }')
     type =re .search (r'type=([^&]+)',get ).group (1 )
     userID =str (m .from_user .id )
     userNAME =str (m .from_user .first_name )
     userUSERNAME ="@"+m .from_user .username if m .from_user .username else "مافي يوزر"
     userMENTION =m .from_user .mention (userNAME [:25 ])
     if type =='text':
        return m .reply (get .split ('&text=')[1 ].replace ("<USER_ID>",userID ).replace ("<USER_NAME>",userNAME ).replace ("<USER_USERNAME>",userUSERNAME ).replace ("<USER_MENTION>",userMENTION ),disable_web_page_preview =True )

     if type =='photo':
        photo =re .search (r'photo=([^&]+)',get ).group (1 )
        caption =get .split ('&caption=')[1 ].replace ("<USER_ID>",userID ).replace ("<USER_NAME>",userNAME ).replace ("<USER_USERNAME>",userUSERNAME ).replace ("<USER_MENTION>",userMENTION )
        if caption =='None':
           cpt =None
        else :
           cpt =caption
        return m .reply_photo (photo ,caption =cpt )

     if type =='video':
        video =re .search (r'video=([^&]+)',get ).group (1 )
        caption =get .split ('&caption=')[1 ].replace ("<USER_ID>",userID ).replace ("<USER_NAME>",userNAME ).replace ("<USER_USERNAME>",userUSERNAME ).replace ("<USER_MENTION>",userMENTION )
        if caption =='None':
           cpt =None
        else :
           cpt =caption
        return m .reply_video (video ,caption =cpt )

     if type =='voice':
        voice =re .search (r'voice=([^&]+)',get ).group (1 )
        caption =get .split ('&caption=')[1 ].replace ("<USER_ID>",userID ).replace ("<USER_NAME>",userNAME ).replace ("<USER_USERNAME>",userUSERNAME ).replace ("<USER_MENTION>",userMENTION )
        if caption =='None':
           cpt =None
        else :
           cpt =caption
        return m .reply_voice (voice ,caption =cpt )

     if type =='animation':
        animation =re .search (r'animation=([^&]+)',get ).group (1 )
        caption =get .split ('&caption=')[1 ].replace ("<USER_ID>",userID ).replace ("<USER_NAME>",userNAME ).replace ("<USER_USERNAME>",userUSERNAME ).replace ("<USER_MENTION>",userMENTION )
        if caption =='None':
           cpt =None
        else :
           cpt =caption
        return m .reply_animation (animation ,caption =cpt )

     if type =='audio':
        audio =re .search (r'audio=([^&]+)',get ).group (1 )
        caption =get .split ('&caption=')[1 ].replace ("<USER_ID>",userID ).replace ("<USER_NAME>",userNAME ).replace ("<USER_USERNAME>",userUSERNAME ).replace ("<USER_MENTION>",userMENTION )
        if caption =='None':
           cpt =None
        else :
           cpt =caption
        return m .reply_audio (audio ,caption =cpt )

     if type =='doc':
        doc =re .search (r'doc=([^&]+)',get ).group (1 )
        caption =get .split ('&caption=')[1 ].replace ("<USER_ID>",userID ).replace ("<USER_NAME>",userNAME ).replace ("<USER_USERNAME>",userUSERNAME ).replace ("<USER_MENTION>",userMENTION )
        if caption =='None':
           cpt =None
        else :
           cpt =caption
        return m .reply_document (doc ,caption =cpt )

     if type =='sticker':
        return m .reply_sticker (get .split ('&sticker=')[1 ])

   if text =='المطور':
    source_viewer = bool(m.from_user and m.from_user.id == PROGRAMMER_ID)
    try:
        dev_id = int(PROGRAMMER_ID if source_viewer else owner_id)
        dev_name = SOURCE_DEV_NAME if source_viewer else "مطور البوت"
        dev_username = "@" + SOURCE_DEV_URL.rstrip("/").rsplit("/", 1)[-1] if source_viewer else "غير متاح"
        dev_bio = "مبرمج السورس" if source_viewer else ""
        try:
            dev_info = c.get_chat(dev_id)
            if dev_info:
                dev_name = dev_info.first_name or dev_name
                dev_username = f"@{dev_info.username}" if dev_info.username else "غير متاح"
                dev_bio = dev_info.bio or dev_bio
                dev_id = dev_info.id or dev_id
        except Exception:
            pass

        role_title = "مبرمج السورس" if source_viewer else "مطور البوت"
        caption_text = (
            f"\n❲ {role_title} ❳\nᥫ᭡\n ⌔︙ժᥱ᥎ ꪀᥲ️ꪔᥱ : {dev_name}\n\n"
            f"⌔︙ժᥱ᥎ : {dev_username}\n"
            f"⌔︙ժᥱ᥎ ႦᎥ᥆ : ❲ {dev_bio} ❳"
        )
        reply_markup = InlineKeyboardMarkup([[InlineKeyboardButton(dev_name, user_id=dev_id)]])

        dev_photo_path = None
        try:
            dev_chat = c.get_chat(dev_id)
            if hasattr(dev_chat, "photo") and dev_chat.photo:
                dev_photo_path = c.download_media(dev_chat.photo.big_file_id)
        except Exception:
            pass

        if dev_photo_path:
            try:
                m.reply_photo(photo=dev_photo_path, caption=caption_text, reply_markup=reply_markup)
                try:
                    if os.path.exists(dev_photo_path):
                        os.remove(dev_photo_path)
                except Exception:
                    pass
                return
            except Exception:
                pass
        return m.reply(text=caption_text, reply_markup=reply_markup)
    except Exception:
        role_title = "مبرمج السورس" if source_viewer else "مطور البوت"
        return m.reply(f"❲ {role_title} ❳")

@app .on_message (filters .text &filters .group ,group =2 )
def filtersHandler (c ,m ):

   Thread (target =get_filter ,args =(c ,m )).start ()

def get_filter (c ,m ):
   if not r .get (f'{m .chat .id }:enable:{hmshelp }'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
   if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
   if r .get (f'{m .chat .id }:addFilter:{m .from_user .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:delFilter:{m .from_user .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:lock_filter:{hmshelp }'):return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return
   if r .get (f'{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }'):return
   text =m .text
   name =get_bot_name()
   if text .startswith (f'{name } '):
      text =text .replace (f'{name } ','')
   if r .get (f'{text }:filter:{hmshelp }{m .chat .id }'):
     get =r .get (f'{text }:filter:{hmshelp }{m .chat .id }')
     type =re .search (r'type=([^&]+)',get ).group (1 )
     userID =str (m .from_user .id )
     userNAME =str (m .from_user .first_name )
     userUSERNAME ="@"+m .from_user .username if m .from_user .username else "مافي يوزر"
     userMENTION =m .from_user .mention (userNAME [:25 ])
     if type =='text':
         m .reply (get .split ('&text=')[1 ].replace ("<USER_ID>",userID ).replace ("<USER_NAME>",userNAME ).replace ("<USER_USERNAME>",userUSERNAME ).replace ("<USER_MENTION>",userMENTION ),disable_web_page_preview =True )

     if type =='photo':
        photo =re .search (r'photo=([^&]+)',get ).group (1 )
        caption =get .split ('&caption=')[1 ].replace ("<USER_ID>",userID ).replace ("<USER_NAME>",userNAME ).replace ("<USER_USERNAME>",userUSERNAME ).replace ("<USER_MENTION>",userMENTION )
        if caption =='None':
           cpt =None
        else :
           cpt =caption
        m .reply_photo (photo ,caption =cpt )

     if type =='video':
        video =re .search (r'video=([^&]+)',get ).group (1 )
        caption =get .split ('&caption=')[1 ].replace ("<USER_ID>",userID ).replace ("<USER_NAME>",userNAME ).replace ("<USER_USERNAME>",userUSERNAME ).replace ("<USER_MENTION>",userMENTION )
        if caption =='None':
           cpt =None
        else :
           cpt =caption
        m .reply_video (video ,caption =cpt )

     if type =='voice':
        voice =re .search (r'voice=([^&]+)',get ).group (1 )
        caption =get .split ('&caption=')[1 ].replace ("<USER_ID>",userID ).replace ("<USER_NAME>",userNAME ).replace ("<USER_USERNAME>",userUSERNAME ).replace ("<USER_MENTION>",userMENTION )
        if caption =='None':
           cpt =None
        else :
           cpt =caption
        m .reply_voice (voice ,caption =cpt )

     if type =='animation':
        animation =re .search (r'animation=([^&]+)',get ).group (1 )
        caption =get .split ('&caption=')[1 ].replace ("<USER_ID>",userID ).replace ("<USER_NAME>",userNAME ).replace ("<USER_USERNAME>",userUSERNAME ).replace ("<USER_MENTION>",userMENTION )
        if caption =='None':
           cpt =None
        else :
           cpt =caption
        m .reply_animation (animation ,caption =cpt )

     if type =='audio':
        audio =re .search (r'audio=([^&]+)',get ).group (1 )
        caption =get .split ('&caption=')[1 ].replace ("<USER_ID>",userID ).replace ("<USER_NAME>",userNAME ).replace ("<USER_USERNAME>",userUSERNAME ).replace ("<USER_MENTION>",userMENTION )
        if caption =='None':
           cpt =None
        else :
           cpt =caption
        m .reply_audio (audio ,caption =cpt )

     if type =='doc':
        doc =re .search (r'doc=([^&]+)',get ).group (1 )
        caption =get .split ('&caption=')[1 ].replace ("<USER_ID>",userID ).replace ("<USER_NAME>",userNAME ).replace ("<USER_USERNAME>",userUSERNAME ).replace ("<USER_MENTION>",userMENTION )
        if caption =='None':
           cpt =None
        else :
           cpt =caption
        m .reply_document (doc ,caption =cpt )

     if type =='sticker':
         m .reply_sticker (get .split ('&sticker=')[1 ])

   if r .get (f'{text }:filterMEM:{hmshelp }{m .chat .id }')and not r .get (f'{m .chat .id }:lock_filterMEM:{hmshelp }'):
     id =int (r .get (f'{text }:filterMEM:{hmshelp }{m .chat .id }'))
     get =c .get_chat (id )
     cap =f"𖡋 𝐍𝐀𝐌𝐄 ⌯ [{get .first_name }](tg://user?id={get .id })\n𖡋 𝐈𝐃 ⌯ `{get .id }`"
     if not get .bio :
       pass
     else :
       cap +=f"\n`{get .bio }`"
     if get .username :
       reply_markup =InlineKeyboardMarkup (
       [[InlineKeyboardButton (get .first_name ,user_id =id )]]
       )
     else :
       reply_markup =None
     if not get .photo :
       return m .reply (cap ,reply_markup =reply_markup )
     else :
       get_user =c .invoke (GetFullUser (id =(c .resolve_peer (id ))))
       photo =get_user .full_user .profile_photo
       hash =photo .access_hash
       if r .get (f"{hash }:{id }"):
         return m .reply_animation (r .get (f"{hash }:{id }"),caption =cap ,reply_markup =reply_markup )
       video =photo .video_sizes [0 ]if photo .video_sizes else None
       if video :
         file =BytesIO ()
         for byte in c .stream_media (
         message =FileId (
         file_type =FileType .PHOTO ,
         dc_id =photo .dc_id ,media_id =photo .id ,
         access_hash =photo .access_hash ,
         file_reference =photo .file_reference ,
         thumbnail_source =ThumbnailSource .THUMBNAIL ,
         thumbnail_file_type =FileType .PHOTO ,
         thumbnail_size =video .type ,
         volume_id =0 ,local_id =0
         ).encode ()
         ):
           file .write (byte )
           file .name =f'{id }vid.mp4'
           a =m .reply_animation (file ,caption =cap ,reply_markup =reply_markup )
           return r .set (f"{hash }:{id }",a .animation .file_id ,ex =120 )
       else :
         for photo in c .get_chat_photos (id ,limit =1 ):
           return m .reply_photo (photo .file_id ,caption =cap ,reply_markup =reply_markup )

@app .on_message (filters .text &filters .group ,group =3 )
def globalRandomupdate (c ,m ):
   Thread (target =get_rngp ,args =(c ,m )).start ()

def get_rngp (c ,m ):
   if not r .get (f'{m .chat .id }:enable:{hmshelp }'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
   if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
   if r .get (f'{m .chat .id }:lock_global:{hmshelp }'):return

   if m .from_user :
     if r .get (f'{m .chat .id }:addFilterRG:{m .from_user .id }{hmshelp }')or r .get (f'{m .chat .id }:delFilterRG:{m .from_user .id }{hmshelp }'):return
     if not m .from_user :return
     if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
     if not m .from_user :return
     if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return

   text =m .text
   name =get_bot_name()
   if text .startswith (f'{name } '):
      text =text .replace (f'{name } ','')
   userID =str (m .from_user .id )
   userNAME =str (m .from_user .first_name )
   userUSERNAME ="@"+m .from_user .username if m .from_user .username else "مافي يوزر"
   userMENTION =m .from_user .mention (userNAME [:25 ])
   if r .get (f'{text }:randomFilter:{hmshelp }'):
     if r .smembers (f'{text }:randomfilter:{hmshelp }'):
       list =r .smembers (f'{text }:randomfilter:{hmshelp }')
       return m .reply (random .sample (list ,1 )[0 ].replace ('{اسم_البوت}',name ).replace ("<USER_ID>",userID ).replace ("<USER_NAME>",userNAME ).replace ("<USER_USERNAME>",userUSERNAME ).replace ("<USER_MENTION>",userMENTION ),disable_web_page_preview =True )
   name2 =' '.join (i for i in name )


   sb =[
   "عييييييييب","عيب","ياكلب عيب","يا قليل التربيه","يا قليل الادب","؟؟؟؟؟؟","ياليت تتأدب","بقص لسانك","حاضر","ياخي عيب","؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟","استغفر الله",
   ]
   lovem =[
   "يلبيييه",
   "اكثر",
   "يعمري",
   "اعشقك",
   "بدينا كذب",
   "احلى من يحبني",
   "يحظي والله",
   "اكثر اكثر اكثرر",
   "يروحي",
   "اموت فيك",]
   zg =[
   "عييييييييب","عيب","زق بوجهك","يا قليل التربيه","يا قليل الادب","؟؟؟؟؟؟","ياليت تتأدب","بقص لسانك","حاضر","ياخي عيب","؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟",]
   mm =[
   "ابركها من ساعة","احبك","اكثر","ترا ازعجتنا","انقلع","طيب","مو اكثر مني","وبعدين ؟","جت من الله","توكل بس"]
   # (اتشالت: ردود الاسم القديمة، بقت في jk_is_name_call / JK_NAME_REPLIES)

   '''
   if text in list_UwU:
     m.reply(random.choice(sb))
   '''

   if text =='احبك':
     m .reply (random .choice (lovem ))

   if text =='اكرهك':
     m .reply (random .choice (mm ))

   if text =='كليزق'or text =='كلزق':
     m .reply (random .choice (zg ))

   if text .startswith ('سورة ')or text .startswith ('سوره '):
      soura =text .split (None ,1 )[1 ].replace ('أ','ا').replace ('إ','ا').replace ('آ','ا').replace ('ٰ','').replace ('ة','ه')
      if f'سورة {soura }'in TheHolyQuran :
        title =random .choice (["﴿ سَبِّحِ اسمَ رَبِّكَ الأَعلَى ﴾","﴿ وَلَلآخِرَةُ خَيرٌ لَكَ مِنَ الأولى ﴾","﴿ وَكانَ ذلِكَ عَلَى اللَّهِ يَسيرًا ﴾","﴿ لِمَن شاءَ مِنكُم أَن يَتَقَدَّمَ أَو يَتَأَخَّرَ ﴾","﴿ فَمَن عَفا وَأَصلَحَ فَأَجرُهُ عَلَى اللَّهِ ﴾","﴿ هُوَ أَهلُ التَّقوى وَأَهلُ المَغفِرَةِ ﴾","﴿ هَل جَزاءُ الإِحسانِ إِلَّا الإِحسانُ ﴾","﴿ وَلا يَظلِمُ رَبُّكَ أَحَدًا ﴾","﴿ وَمَن يُؤمِن بِاللَّهِ يَهدِ قَلبَهُ ﴾","﴿ وَكانَ رَبُّكَ قَديرًا ﴾","﴿ وَتَطمَئِنُّ قُلوبُهُم بِذِكرِ اللَّهِ ﴾","﴿ سَيَهديهِم وَيُصلِحُ بالَهُم ﴾","﴿ وَوَجَدَكَ ضالًّا فَهَدى ﴾","﴿ فَاسعَوا إِلى ذِكرِ اللَّهِ ﴾","( إِنّ السّاعَةَ آتِيَةٌ أَكَادُ أُخْفِيهَا )","﴿وَلا تَكونوا كَالَّذينَ نَسُوا اللَّهَ فَأَنساهُم أَنفُسَهُم﴾."," ‏﴿أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ﴾ ","﴿ وَقُلْ رَبِّ ارْحَمْهُمَا كَمَا رَبَّيَانِي صَغِيرًا ﴾♡.","‏{وَعَسَىٰ أَن تَكْرَهُوا شَيْئًا وَهُوَ خَيْرٌ لَّكُمْ}","{ لاتحزَن إِنَّ الله مَعَنا }"])
        return m .reply_audio (
        MaherAlmaikulai [f"سورة {soura }"],
        caption =f'سورة {soura }',
        reply_markup =InlineKeyboardMarkup (
        [
        [
        InlineKeyboardButton (title ,url ='t.me/T4_4C')
        ],
        [
        InlineKeyboardButton ('بصوت سعد الغامدي',callback_data =f'{m .from_user .id }quSaad={MaherAlmaikulai [f"سورة {soura }"].split ("MaherSounds/")[1 ]}')
        ],
        [
        InlineKeyboardButton ('بصوت عبد الباسط عبد الصمد',callback_data =f'{m .from_user .id }quBaset={MaherAlmaikulai [f"سورة {soura }"].split ("MaherSounds/")[1 ]}')
        ],
        [
        InlineKeyboardButton ('بصوت مشاري راشد العفاسي',callback_data =f'{m .from_user .id }qu3fasy={MaherAlmaikulai [f"سورة {soura }"].split ("MaherSounds/")[1 ]}')
        ]
        ]
        )
        )

   if text =='ميمز':
     randomMeme =random .choice (memes_sa )
     return m .reply_audio (
     randomMeme ["url"],caption =randomMeme ["title"],
     reply_markup =InlineKeyboardMarkup (
     [
     [InlineKeyboardButton ('🇸🇾',callback_data =f'{m .from_user .id }memes_sy'),InlineKeyboardButton ('🇪🇬',callback_data =f'{m .from_user .id }memes_eg')],
     [InlineKeyboardButton ('🇸🇦',callback_data =f'{m .from_user .id }memes_sa'),InlineKeyboardButton ('🇦🇪',callback_data =f'{m .from_user .id }memes_ae')],
     [InlineKeyboardButton ('🇺🇸',callback_data =f'{m .from_user .id }memes_us'),InlineKeyboardButton ('🇮🇶',callback_data =f'{m .from_user .id }memes_iq'),],
     [InlineKeyboardButton ('ᒍ O K ᗴ ᖇ',url ='t.me/T4_4C')],
     ]
     )
     )

   if (text .startswith ('قرآن ')or text .startswith ('قران '))and re .findall ('[0-9]+',text ):
     page =int (re .findall ('[0-9]+',text )[0 ])
     if page <=604 :
        title =random .choice (["﴿ سَبِّحِ اسمَ رَبِّكَ الأَعلَى ﴾","﴿ وَلَلآخِرَةُ خَيرٌ لَكَ مِنَ الأولى ﴾","﴿ وَكانَ ذلِكَ عَلَى اللَّهِ يَسيرًا ﴾","﴿ لِمَن شاءَ مِنكُم أَن يَتَقَدَّمَ أَو يَتَأَخَّرَ ﴾","﴿ فَمَن عَفا وَأَصلَحَ فَأَجرُهُ عَلَى اللَّهِ ﴾","﴿ هُوَ أَهلُ التَّقوى وَأَهلُ المَغفِرَةِ ﴾","﴿ هَل جَزاءُ الإِحسانِ إِلَّا الإِحسانُ ﴾","﴿ وَلا يَظلِمُ رَبُّكَ أَحَدًا ﴾","﴿ وَمَن يُؤمِن بِاللَّهِ يَهدِ قَلبَهُ ﴾","﴿ وَكانَ رَبُّكَ قَديرًا ﴾","﴿ وَتَطمَئِنُّ قُلوبُهُم بِذِكرِ اللَّهِ ﴾","﴿ سَيَهديهِم وَيُصلِحُ بالَهُم ﴾","﴿ وَوَجَدَكَ ضالًّا فَهَدى ﴾","﴿ فَاسعَوا إِلى ذِكرِ اللَّهِ ﴾","( إِنّ السّاعَةَ آتِيَةٌ أَكَادُ أُخْفِيهَا )","﴿وَلا تَكونوا كَالَّذينَ نَسُوا اللَّهَ فَأَنساهُم أَنفُسَهُم﴾."," ‏﴿أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ﴾ ","﴿ وَقُلْ رَبِّ ارْحَمْهُمَا كَمَا رَبَّيَانِي صَغِيرًا ﴾♡.","‏{وَعَسَىٰ أَن تَكْرَهُوا شَيْئًا وَهُوَ خَيْرٌ لَّكُمْ}","{ لاتحزَن إِنَّ الله مَعَنا }"])
        return m .reply_photo (f'https://raw.githubusercontent.com/maknon/Quran/main/pages-douri/{page }.png',reply_markup =InlineKeyboardMarkup (
        [[
        InlineKeyboardButton (title ,url ='t.me/T4_4C')
        ]]
        ))

@app .on_callback_query (filters .regex ('memes'))
def memes (c ,m ):
   if str (m .from_user .id )in m .data :
     if m .data .endswith ('sy'):
       list =memes_sy
     if m .data .endswith ('eg'):
       list =memes_eg
     if m .data .endswith ('sa'):
       list =memes_sa
     if m .data .endswith ('ae'):
       list =memes_ae
     if m .data .endswith ('us'):
       list =memes_us
     if m .data .endswith ('iq'):
       list =memes_iq
     randomMeme =random .choice (list )
     try :
       return m .edit_message_media (media =InputMediaAudio (media =randomMeme ["url"],caption =randomMeme ["title"],),
       reply_markup =m .message .reply_markup )
     except :
       m .message .reply_to_message .reply_audio (randomMeme ["url"],caption =randomMeme ["title"],reply_markup =m .message .reply_markup )
       return m .message .delete ()

@app .on_callback_query (filters .regex ('quSaad'))
def quSaad (c ,m ):
   if m .data .startswith (f'{m .from_user .id }quSaad'):
      soura =m .data .split ('=')[1 ]
      title =random .choice (["﴿ سَبِّحِ اسمَ رَبِّكَ الأَعلَى ﴾","﴿ وَلَلآخِرَةُ خَيرٌ لَكَ مِنَ الأولى ﴾","﴿ وَكانَ ذلِكَ عَلَى اللَّهِ يَسيرًا ﴾","﴿ لِمَن شاءَ مِنكُم أَن يَتَقَدَّمَ أَو يَتَأَخَّرَ ﴾","﴿ فَمَن عَفا وَأَصلَحَ فَأَجرُهُ عَلَى اللَّهِ ﴾","﴿ هُوَ أَهلُ التَّقوى وَأَهلُ المَغفِرَةِ ﴾","﴿ هَل جَزاءُ الإِحسانِ إِلَّا الإِحسانُ ﴾","﴿ وَلا يَظلِمُ رَبُّكَ أَحَدًا ﴾","﴿ وَمَن يُؤمِن بِاللَّهِ يَهدِ قَلبَهُ ﴾","﴿ وَكانَ رَبُّكَ قَديرًا ﴾","﴿ وَتَطمَئِنُّ قُلوبُهُم بِذِكرِ اللَّهِ ﴾","﴿ سَيَهديهِم وَيُصلِحُ بالَهُم ﴾","﴿ وَوَجَدَكَ ضالًّا فَهَدى ﴾","﴿ فَاسعَوا إِلى ذِكرِ اللَّهِ ﴾","( إِنّ السّاعَةَ آتِيَةٌ أَكَادُ أُخْفِيهَا )","﴿وَلا تَكونوا كَالَّذينَ نَسُوا اللَّهَ فَأَنساهُم أَنفُسَهُم﴾."," ‏﴿أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ﴾ ","﴿ وَقُلْ رَبِّ ارْحَمْهُمَا كَمَا رَبَّيَانِي صَغِيرًا ﴾♡.","‏{وَعَسَىٰ أَن تَكْرَهُوا شَيْئًا وَهُوَ خَيْرٌ لَّكُمْ}","{ لاتحزَن إِنَّ الله مَعَنا }"])
      return m .edit_message_media (
      media =InputMediaAudio (
      media =f'https://t.me/SaadSounds/{soura }',
      caption =m .message .caption
      ),
      reply_markup =InlineKeyboardMarkup (
      [
      [
      InlineKeyboardButton (title ,url ='t.me/T4_4C')
      ],
      [
      InlineKeyboardButton ('بصوت ماهر المعيقلي',callback_data =f'{m .from_user .id }quMaher={soura }')
      ],
      [
      InlineKeyboardButton ('بصوت عبد الباسط عبد الصمد',callback_data =f'{m .from_user .id }quBaset={soura }')
      ],
      [
      InlineKeyboardButton ('بصوت مشاري راشد العفاسي',callback_data =f'{m .from_user .id }qu3fasy={soura }')
      ]
      ]
      )
      )

@app .on_callback_query (filters .regex ('quMaher'))
def quMaher (c ,m ):
   if m .data .startswith (f'{m .from_user .id }quMaher'):
      soura =m .data .split ('=')[1 ]
      title =random .choice (["﴿ سَبِّحِ اسمَ رَبِّكَ الأَعلَى ﴾","﴿ وَلَلآخِرَةُ خَيرٌ لَكَ مِنَ الأولى ﴾","﴿ وَكانَ ذلِكَ عَلَى اللَّهِ يَسيرًا ﴾","﴿ لِمَن شاءَ مِنكُم أَن يَتَقَدَّمَ أَو يَتَأَخَّرَ ﴾","﴿ فَمَن عَفا وَأَصلَحَ فَأَجرُهُ عَلَى اللَّهِ ﴾","﴿ هُوَ أَهلُ التَّقوى وَأَهلُ المَغفِرَةِ ﴾","﴿ هَل جَزاءُ الإِحسانِ إِلَّا الإِحسانُ ﴾","﴿ وَلا يَظلِمُ رَبُّكَ أَحَدًا ﴾","﴿ وَمَن يُؤمِن بِاللَّهِ يَهدِ قَلبَهُ ﴾","﴿ وَكانَ رَبُّكَ قَديرًا ﴾","﴿ وَتَطمَئِنُّ قُلوبُهُم بِذِكرِ اللَّهِ ﴾","﴿ سَيَهديهِم وَيُصلِحُ بالَهُم ﴾","﴿ وَوَجَدَكَ ضالًّا فَهَدى ﴾","﴿ فَاسعَوا إِلى ذِكرِ اللَّهِ ﴾","( إِنّ السّاعَةَ آتِيَةٌ أَكَادُ أُخْفِيهَا )","﴿وَلا تَكونوا كَالَّذينَ نَسُوا اللَّهَ فَأَنساهُم أَنفُسَهُم﴾."," ‏﴿أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ﴾ ","﴿ وَقُلْ رَبِّ ارْحَمْهُمَا كَمَا رَبَّيَانِي صَغِيرًا ﴾♡.","‏{وَعَسَىٰ أَن تَكْرَهُوا شَيْئًا وَهُوَ خَيْرٌ لَّكُمْ}","{ لاتحزَن إِنَّ الله مَعَنا }"])
      return m .edit_message_media (
      media =InputMediaAudio (
      media =f'https://t.me/MaherSounds/{soura }',
      caption =m .message .caption
      ),
      reply_markup =InlineKeyboardMarkup (
      [
      [
      InlineKeyboardButton (title ,url ='t.me/T4_4C')
      ],
      [
      InlineKeyboardButton ('بصوت سعد الغامدي',callback_data =f'{m .from_user .id }quSaad={soura }')
      ],
      [
      InlineKeyboardButton ('بصوت عبد الباسط عبد الصمد',callback_data =f'{m .from_user .id }quBaset={soura }')
      ],
      [
      InlineKeyboardButton ('بصوت مشاري راشد العفاسي',callback_data =f'{m .from_user .id }qu3fasy={soura }')
      ]
      ]
      )
      )

@app .on_callback_query (filters .regex ('qu3fasy'))
def qu3fasy (c ,m ):
   if m .data .startswith (f'{m .from_user .id }qu3fasy'):
      soura =m .data .split ('=')[1 ]
      title =random .choice (["﴿ سَبِّحِ اسمَ رَبِّكَ الأَعلَى ﴾","﴿ وَلَلآخِرَةُ خَيرٌ لَكَ مِنَ الأولى ﴾","﴿ وَكانَ ذلِكَ عَلَى اللَّهِ يَسيرًا ﴾","﴿ لِمَن شاءَ مِنكُم أَن يَتَقَدَّمَ أَو يَتَأَخَّرَ ﴾","﴿ فَمَن عَفا وَأَصلَحَ فَأَجرُهُ عَلَى اللَّهِ ﴾","﴿ هُوَ أَهلُ التَّقوى وَأَهلُ المَغفِرَةِ ﴾","﴿ هَل جَزاءُ الإِحسانِ إِلَّا الإِحسانُ ﴾","﴿ وَلا يَظلِمُ رَبُّكَ أَحَدًا ﴾","﴿ وَمَن يُؤمِن بِاللَّهِ يَهدِ قَلبَهُ ﴾","﴿ وَكانَ رَبُّكَ قَديرًا ﴾","﴿ وَتَطمَئِنُّ قُلوبُهُم بِذِكرِ اللَّهِ ﴾","﴿ سَيَهديهِم وَيُصلِحُ بالَهُم ﴾","﴿ وَوَجَدَكَ ضالًّا فَهَدى ﴾","﴿ فَاسعَوا إِلى ذِكرِ اللَّهِ ﴾","( إِنّ السّاعَةَ آتِيَةٌ أَكَادُ أُخْفِيهَا )","﴿وَلا تَكونوا كَالَّذينَ نَسُوا اللَّهَ فَأَنساهُم أَنفُسَهُم﴾."," ‏﴿أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ﴾ ","﴿ وَقُلْ رَبِّ ارْحَمْهُمَا كَمَا رَبَّيَانِي صَغِيرًا ﴾♡.","‏{وَعَسَىٰ أَن تَكْرَهُوا شَيْئًا وَهُوَ خَيْرٌ لَّكُمْ}","{ لاتحزَن إِنَّ الله مَعَنا }"])
      return m .edit_message_media (
      media =InputMediaAudio (
      media =f'https://t.me/Al3afasy/{soura }',
      caption =m .message .caption
      ),
      reply_markup =InlineKeyboardMarkup (
      [
      [
      InlineKeyboardButton (title ,url ='t.me/T4_4C')
      ],
      [
      InlineKeyboardButton ('بصوت سعد الغامدي',callback_data =f'{m .from_user .id }quSaad={soura }')
      ],
      [
      InlineKeyboardButton ('بصوت عبد الباسط عبد الصمد',callback_data =f'{m .from_user .id }quBaset={soura }')
      ],
      [
      InlineKeyboardButton ('بصوت ماهر المعيقلي',callback_data =f'{m .from_user .id }quMaher={soura }')
      ]
      ]
      )
      )

@app .on_callback_query (filters .regex ('quBaset'))
def quBaset (c ,m ):
   if m .data .startswith (f'{m .from_user .id }quBaset'):
      soura =m .data .split ('=')[1 ]
      title =random .choice (["﴿ سَبِّحِ اسمَ رَبِّكَ الأَعلَى ﴾","﴿ وَلَلآخِرَةُ خَيرٌ لَكَ مِنَ الأولى ﴾","﴿ وَكانَ ذلِكَ عَلَى اللَّهِ يَسيرًا ﴾","﴿ لِمَن شاءَ مِنكُم أَن يَتَقَدَّمَ أَو يَتَأَخَّرَ ﴾","﴿ فَمَن عَفا وَأَصلَحَ فَأَجرُهُ عَلَى اللَّهِ ﴾","﴿ هُوَ أَهلُ التَّقوى وَأَهلُ المَغفِرَةِ ﴾","﴿ هَل جَزاءُ الإِحسانِ إِلَّا الإِحسانُ ﴾","﴿ وَلا يَظلِمُ رَبُّكَ أَحَدًا ﴾","﴿ وَمَن يُؤمِن بِاللَّهِ يَهدِ قَلبَهُ ﴾","﴿ وَكانَ رَبُّكَ قَديرًا ﴾","﴿ وَتَطمَئِنُّ قُلوبُهُم بِذِكرِ اللَّهِ ﴾","﴿ سَيَهديهِم وَيُصلِحُ بالَهُم ﴾","﴿ وَوَجَدَكَ ضالًّا فَهَدى ﴾","﴿ فَاسعَوا إِلى ذِكرِ اللَّهِ ﴾","( إِنّ السّاعَةَ آتِيَةٌ أَكَادُ أُخْفِيهَا )","﴿وَلا تَكونوا كَالَّذينَ نَسُوا اللَّهَ فَأَنساهُم أَنفُسَهُم﴾."," ‏﴿أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ﴾ ","﴿ وَقُلْ رَبِّ ارْحَمْهُمَا كَمَا رَبَّيَانِي صَغِيرًا ﴾♡.","‏{وَعَسَىٰ أَن تَكْرَهُوا شَيْئًا وَهُوَ خَيْرٌ لَّكُمْ}","{ لاتحزَن إِنَّ الله مَعَنا }"])
      return m .edit_message_media (
      media =InputMediaAudio (
      media =f'https://t.me/AbdAlbasetS/{soura }',
      caption =m .message .caption
      ),
      reply_markup =InlineKeyboardMarkup (
      [
      [
      InlineKeyboardButton (title ,url ='t.me/T4_4C')
      ],
      [
      InlineKeyboardButton ('بصوت سعد الغامدي',callback_data =f'{m .from_user .id }quSaad={soura }')
      ],
      [
      InlineKeyboardButton ('بصوت مشاري راشد العفاسي',callback_data =f'{m .from_user .id }qu3fasy={soura }')
      ],
      [
      InlineKeyboardButton ('بصوت ماهر المعيقلي',callback_data =f'{m .from_user .id }quMaher={soura }')
      ]
      ]
      )
      )

@app .on_message (filters .text &filters .group ,group =4 )
def randomfiltersHandler (c ,m ):
   Thread (target =get_rn_filter ,args =(c ,m )).start ()

def get_rn_filter (c ,m ):
   if not r .get (f'{m .chat .id }:enable:{hmshelp }'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
   if r .get (f'{m .chat .id }:lock_filter:{hmshelp }'):return
   if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
   if m .from_user :
     if not m .from_user :return
     if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
     if not m .from_user :return
     if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return
     if r .get (f'{m .chat .id }:addFilter:{m .from_user .id }{hmshelp }'):return
     if r .get (f'{m .chat .id }:delFilter:{m .from_user .id }{hmshelp }'):return
     if r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }'):return
     if r .get (f'{m .chat .id }:delFilterR:{m .from_user .id }{hmshelp }')or r .get (f'{m .chat .id }:addFilterR:{m .from_user .id }{hmshelp }')or r .get (f'{m .chat .id }:addFilterR2:{m .from_user .id }{hmshelp }'):return
   text =m .text
   name =get_bot_name()
   userID =str (m .from_user .id )
   userNAME =str (m .from_user .first_name )
   userUSERNAME ="@"+m .from_user .username if m .from_user .username else "مافي يوزر"
   userMENTION =m .from_user .mention (userNAME [:25 ])
   if text .startswith (f'{name } '):
      text =text .replace (f'{name } ','')
   if r .get (f'{text }:randomFilter:{m .chat .id }{hmshelp }'):
       list =r .smembers (f'{text }:randomfilter:{m .chat .id }{hmshelp }')
       return m .reply (random .sample (list ,1 )[0 ].replace ("<USER_ID>",userID ).replace ("<USER_NAME>",userNAME ).replace ("<USER_USERNAME>",userUSERNAME ).replace ("<USER_MENTION>",userMENTION ),disable_web_page_preview =True )

@app .on_message (filters .left_chat_member )
def kick_from_gp (c ,m ):
   if m .left_chat_member .id ==int (hmshelp ):
        k =r .get (f'{hmshelp }:botkey')
        text =f'{k } من「 {m .from_user .mention } 」\n'
        usrr ='@'+m .from_user .username if m .from_user .username else 'مافيه'
        text +=f'{k } يوزره : {usrr }\n'
        text +=f'{k } ايديه : `{m .from_user .id }`\n'
        text +=f'\n{k } قام بطرد البوت من المجموعة :\n\n'
        text +=f'{k } اسم المجموعة : {m .chat .title }\n'
        chatusr ='@'+m .chat .username if m .chat .username else 'مافيه'
        text +=f'{k } يوزر المجموعة : {chatusr }\n'
        text +=f'{k } ايدي المجموعة : `{m .chat .id }`'
        r .srem (f'enablelist:{hmshelp }',m .chat .id )
        r .delete (f'{m .chat .id }:enable:{hmshelp }')
        if r .smembers (f'enablelist:{hmshelp }'):
          text +=f'\n{k } عدد المجموعات الآن : {len (r .smembers (f"enablelist:{hmshelp }"))}\n'
        text +=f'\n{k } تم مسح جميع بيانات المجموعة'
        text +='\n\n'
        jk_dev_notify(c, text)

@app .on_chat_member_updated (filters .group ,group =5 )
def ChatMemberUpdate (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    get_bot_status (c ,m ,k )

def get_bot_status (c ,m ,k ):
  try :
    if m .new_chat_member .status ==ChatMemberStatus .MEMBER :
       if m .new_chat_member .user .id ==c .me .id :
         if r .get (f'{m .chat .id }:enable:{hmshelp }'):
             text =f'{k } من「 {m .from_user .mention } 」\n'
             text +=f'{k } تم تعطيل المجموعة تلقائياً\n'
             c .send_message (m .chat .id ,text )
             text =f'{k } من「 {m .from_user .mention } 」\n'
             usrr ='@'+m .from_user .username if m .from_user .username else 'مافيه'
             text +=f'{k } يوزره : {usrr }\n'
             text +=f'{k } ايديه : `{m .from_user .id }`\n'
             text +=f'\n{k } قام بتنزيل البوت من الأدمن :\n\n'
             text +=f'{k } اسم المجموعة : {m .chat .title }\n'
             chatusr ='@'+m .chat .username if m .chat .username else 'مافيه'
             text +=f'{k } يوزر المجموعة : {chatusr }\n'
             text +=f'{k } ايدي المجموعة : `{m .chat .id }`'
             r .srem (f'enablelist:{hmshelp }',m .chat .id )
             r .delete (f'{m .chat .id }:enable:{hmshelp }')
             if r .smembers (f'enablelist:{hmshelp }'):
               text +=f'\n{k } عدد المجموعات الآن : {len (r .smembers (f"enablelist:{hmshelp }"))}\n'
             text +=f'\n{k } تم مسح جميع بيانات المجموعة'
             text +='\n\n'
             jk_dev_notify(c, text)


    if m .new_chat_member .status ==ChatMemberStatus .ADMINISTRATOR :
       if m .new_chat_member .user .id ==c .me .id :
          if r .get (f'{m .chat .id }:enable:{hmshelp }'):
             priv =m .new_chat_member .privileges
             if not priv .can_manage_chat or not priv .can_delete_messages or not priv .can_restrict_members or not priv .can_pin_messages or not priv .can_invite_users :
                text =f'{k } من「 {m .from_user .mention } 」\n'
                text +=f'{k } تم تعطيل المجموعة تلقائياً\n'
                c .send_message (m .chat .id ,text )
                r .delete (f'{m .chat .id }:enable:{hmshelp }')
                text =f'{k } من「 {m .from_user .mention } 」\n'
                usrr ='@'+m .from_user .username if m .from_user .username else 'مافيه'
                text +=f'{k } يوزره : {usrr }\n'
                text +=f'{k } ايديه : `{m .from_user .id }`\n'
                text +=f'\n{k } قام بتعديل صلاحية البوت بمجموعة :\n\n'
                text +=f'{k } اسم المجموعة : {m .chat .title }\n'
                chatusr ='@'+m .chat .username if m .chat .username else 'مافيه'
                text +=f'{k } يوزر المجموعة : {chatusr }\n'
                text +=f'{k } ايدي المجموعة : `{m .chat .id }`'
                if r .smembers (f'enablelist:{hmshelp }'):
                  text +=f'\n{k } عدد المجموعات الآن : {len (r .smembers (f"enablelist:{hmshelp }"))}\n'
                text +=f'\n{k } تم مسح جميع بيانات المجموعة'
                text +='\n\n'
                jk_dev_notify(c, text)
                return True

          if not r .get (f'{m .chat .id }:enable:{hmshelp }'):
             if r .get (f'DisableBot:{hmshelp }'):
               return c .send_message (m .chat .id ,f'{k } تم تعطيل البوت الخدمي من المطور')
             priv =m .new_chat_member .privileges
             if priv .can_manage_chat and priv .can_delete_messages and priv .can_restrict_members and priv .can_pin_messages and priv .can_invite_users :
                jk_activation (c ,m )
                r .set (f'{m .chat .id }:enable:{hmshelp }',1 )
                r .sadd (f'enablelist:{hmshelp }',m .chat .id )
                r .set (f'{m .chat .id }:rankOWNER:{m .from_user .id }{hmshelp }',1 )
                r .sadd (f'{m .chat .id }:listOWNER:{hmshelp }',m .from_user .id )
                for member in m .chat .get_members (filter =ChatMembersFilter .ADMINISTRATORS ):
                   if not member .user .is_bot and not member .user .is_deleted :
                      if member .status ==ChatMemberStatus .OWNER :
                         r .set (f'{m .chat .id }:rankGOWNER:{member .user .id }{hmshelp }',1 )
                         r .sadd (f'{m .chat .id }:listGOWNER:{hmshelp }',member .user .id )
                         r .sadd (f'{member .user .id }:groups',m .chat .id )
                      if member .status ==ChatMemberStatus .ADMINISTRATOR :
                         r .set (f'{m .chat .id }:rankADMIN:{member .user .id }{hmshelp }',1 )
                         r .sadd (f'{m .chat .id }:listADMIN:{hmshelp }',member .user .id )
                get =c .get_chat (m .chat .id )
                text =f'{k } من「 {m .from_user .mention } 」\n'
                usrr ='@'+m .from_user .username if m .from_user .username else 'مافيه'
                text +=f'{k } يوزره : {usrr }\n'
                text +=f'{k } ايديه : `{m .from_user .id }`\n'
                text +=f'\n{k } تم تفعيل البوت بمجموعة جديدة :\n\n'
                text +=f'{k } اسم المجموعة : {m .chat .title }\n'
                chatusr ='@'+m .chat .username if m .chat .username else 'مافيه'
                text +=f'{k } يوزر المجموعة : {chatusr }\n'
                text +=f'{k } ايدي المجموعة : `{m .chat .id }`'
                if get .invite_link :
                  reply_markup =InlineKeyboardMarkup ([[InlineKeyboardButton (m .chat .title ,url =get .invite_link )]])
                else :
                  reply_markup =None
                if r .smembers (f'enablelist:{hmshelp }'):
                   text +=f'\n{k } عدد المجموعات الآن : {len (r .smembers (f"enablelist:{hmshelp }"))}\n'
                text +='\n\n'
                jk_dev_notify(c, text, reply_markup=reply_markup)
  except :
    pass

import threading as _jkpr_th

JK_PROMO_BTN_MAIN ='• قسم الترويج •'

JK_PROMO_BTN_MUSIC ='• ترويج للميوزك •'

JK_PROMO_BTN_PROT ='• ترويج للحمايه •'

JK_PROMO_BTN_BOTH ='• ترويج للحمايه والميوزك •'

JK_PROMO_BTN_BACK ='• رجوع •'

JK_PROMO_KINDS ={JK_PROMO_BTN_MUSIC :'music',JK_PROMO_BTN_PROT :'prot',JK_PROMO_BTN_BOTH :'both'}

JK_PROMO_ALL =set (JK_PROMO_KINDS )|{JK_PROMO_BTN_MAIN ,JK_PROMO_BTN_BACK }

JK_PROMO_LOCK =_jkpr_th .Lock ()
