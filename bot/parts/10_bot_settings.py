# -*- coding: utf-8 -*-
"""Per-bot names and developer settings. Generated from the supplied bot source; loaded in manifest order."""

@app .on_message (filters .text ,group =30 )
def sudosCommandsHandler (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    channel =r .get (f'{hmshelp }:BotChannel')if r .get (f'{hmshelp }:BotChannel')else 'T4_4C'
    Thread (target =SudosCommandsFunc ,args =(c ,m ,k ,r ,channel )).start ()

def SudosCommandsFunc (c ,m ,k ,r ,channel ):
   if not m .from_user :return
   if not m .chat .type ==ChatType .PRIVATE :
      if not r .get (f'{m .chat .id }:enable:{hmshelp }'):
        r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
   else :
     if r .get (f'{m .from_user .id }:sarhni'):return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return

   if r .get (f'{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:delCustom:{m .from_user .id }{hmshelp }')or r .get (f'{m .chat .id }:delCustomG:{m .from_user .id }{hmshelp }'):return
   text =m .text
   name =get_bot_name()
   if text .startswith (f'{name } '):
      text =text .replace (f'{name } ','')
   if r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }'):
       text =r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }')
   if r .get (f'Custom:{hmshelp }&text={text }'):
       text =r .get (f'Custom:{hmshelp }&text={text }')

   if (r .get (f'{m .chat .id }:setBotName:{m .from_user .id }{hmshelp }')or r .get (f'{m .chat .id }:setBotChannel:{m .from_user .id }{hmshelp }')or r .get (f'{m .chat .id }:setBotKey:{m .from_user .id }{hmshelp }')or r .get (f'{m .chat .id }:setDevGroup:{m .from_user .id }{hmshelp }')or r .get (f'{m .chat .id }:setBotowmer:{m .from_user .id }{hmshelp }'))and text =='الغاء':
       m .reply (quote =True ,text =f'تم الالغاء ✅')
       r .delete (f'{m .chat .id }:setBotName:{m .from_user .id }{hmshelp }')
       r .delete (f'{m .chat .id }:setBotChannel:{m .from_user .id }{hmshelp }')
       r .delete (f'{m .chat .id }:setBotKey:{m .from_user .id }{hmshelp }')
       r .delete (f'{m .chat .id }:setDevGroup:{m .from_user .id }{hmshelp }')
       return r .delete (f'{m .chat .id }:setBotowmer:{m .from_user .id }{hmshelp }')

   if r .get (f'{m .chat .id }:setBotName:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
      new_name = (m.text or '').strip()
      if not new_name or len(new_name) > 64:
         return m .reply (quote =True ,text =f'{k } الاسم لازم يكون من 1 إلى 64 حرفًا، بالعربي أو الإنجليزي')
      r .delete (f'{m .chat .id }:setBotName:{m .from_user .id }{hmshelp }')
      r .set (f'{hmshelp }:BotName',new_name )
      return m .reply (quote =True ,text ='تم تغير اسم البوت بي نجاح ✅')

   if r .get (f'{m .chat .id }:setBotChannel:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
      r .delete (f'{m .chat .id }:setBotChannel:{m .from_user .id }{hmshelp }')
      r .set (f'{hmshelp }:BotChannel',m .text .replace ('@',''))
      return m .reply (quote =True ,text =f'{k } تم غيرت قناة السورس لـ {m .text }')

   if r .get (f'{m .chat .id }:setSourceVideo:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
      r .delete (f'{m .chat .id }:setSourceVideo:{m .from_user .id }{hmshelp }')
      if m .text .strip ()=='الغاء':
         return m .reply (quote =True ,text =f'تم الالغاء ✅')
      if not m .text .strip ().startswith ('http'):
         return m .reply (quote =True ,text =f'{k } لازم رابط يبدأ بـ http او ارسل الفيديو نفسه')
      r .set (f'{hmshelp }:SourceVideo',m .text .strip ())
      return m .reply (quote =True ,text =f'{k } تم غيرت فيديو السورس')

   if r .get (f'{m .chat .id }:setDevGroup:{m .from_user .id }{hmshelp }')and devp_pls (m .from_user .id ,m .chat .id ):
      r .delete (f'{m .chat .id }:setDevGroup:{m .from_user .id }{hmshelp }')
      try :
        id =int (m .text )
      except :
        return m .reply (quote =True ,text =f'{k } الايدي غلط!')
      r .set (f'DevGroup:{hmshelp }',int (m .text ))
      return m .reply (quote =True ,text =f'{k } تم جروب المطور لـ {m .text }')

   if r .get (f'{m .chat .id }:setBotowmer:{m .from_user .id }{hmshelp }')and devp_pls (m .from_user .id ,m .chat .id ):
      r .delete (f'{m .chat .id }:setBotowmer:{m .from_user .id }{hmshelp }')
      try :
        get =c .get_chat (m .text .replace ('@',''))
      except :
        return m .reply (quote =True ,text =f'{k } اليوزر غلط!')
      r .set (f'{hmshelp }botowner',get .id )
      m .reply (quote =True ,text =f'{k } تم نقلت ملكية البوت لـ {m .text }')
      with open ('information.py','w+')as www :
         text ='token = "{}"\nowner_id = {}'
         www .write (text .format (c .bot_token ,get .id ))


   if text =='الاحصائيات':
      if not dev2_pls (m .from_user .id ,m .chat .id ):
         return
      if not r .smembers (f'{hmshelp }:UsersList'):
         users =0
      else :
         users =len (r .smembers (f'{hmshelp }:UsersList'))
      if not r .smembers (f'enablelist:{hmshelp }'):
         chats =0
      else :
         chats =len (r .smembers (f'enablelist:{hmshelp }'))
      return m .reply (quote =True ,text =jk_stats_text (k ))

      if not dev2_pls (m .from_user .id ,m .chat .id ):
         return
      if not r .get (f'DisableBot:{hmshelp }'):
         return m .reply (quote =True ,text ='تم فتح البوت الخدمي')
      else :
         r .delete (f'DisableBot:{hmshelp }')
         return m .reply (quote =True ,text =f'{k } تم فعلت البوت الخدمي')

   if text =='تفعيل البوت الخدمي':
      if not dev2_pls(m.from_user.id, m.chat.id):
         return
      if not r.get(f'DisableBot:{hmshelp}'):
         return m.reply(quote=True, text='تم فتح البوت الخدمي')
      else:
         r.delete(f'DisableBot:{hmshelp}')
         return m.reply(quote=True, text=f'{k} تم فعلت البوت الخدمي')

   if text =='تعطيل البوت الخدمي':
      if not dev2_pls (m .from_user .id ,m .chat .id ):
         return
      if r .get (f'DisableBot:{hmshelp }'):
         return m .reply (quote =True ,text ='تم تعطيل البوت الخدمي')
      else :
         r .set (f'DisableBot:{hmshelp }',1 )
         return m .reply (quote =True ,text =f'{k } تم عطلت البوت الخدمي')

   if text == 'الاوامر العامه':
      if not dev_pls(m.from_user.id, m.chat.id):
         return m.reply(quote=True, text=f'{k} هذا الامر يخص ( المطور وفوق ) وبس')
      if not r.smembers(f'listCustom:{hmshelp}'):
         return m.reply(quote=True, text=f'{k} مافيه اوامر عامه مضافه')
      else:
         txt_out = 'قائمة الاوامر العامه :\n\n\n'
         count = 0
         for cmnd in r.smembers(f'listCustom:{hmshelp}'):
            count += 1
            cc = r.get(f'Custom:{hmshelp}&text={cmnd}')
            txt_out += f'{count}- {cmnd} » {cc}\n'
         return m.reply(quote=True, text=txt_out)

   if text =='الردود العامه'and m .chat .type ==ChatType .PRIVATE :
     if not dev2_pls (m .from_user .id ,m .chat .id ):
        return
     else :
      if not r .smembers (f'FiltersList:{hmshelp }'):
       return m .reply (quote =True ,text =f'{k } مافيه ردود عامه مضافه')
      else :
       text ='قائمة ردود البوت :\n\n\n'
       count =1
       for reply in r .smembers (f'FiltersList:{hmshelp }'):
          rep =reply
          type =r .get (f'{rep }:filtertype:{hmshelp }')
          text +=f'{count }- {rep } » {type }\n'
          count +=1
       text +='\n'
       return m .reply (quote =True ,text =text ,disable_web_page_preview =True )

   if text =='المستخدمين المحظورين'or text =='المحظورين عام':
     if not dev_pls (m .from_user .id ,m .chat .id ):
        return m .reply (quote =True ,text =f'{k } هذا الأمر يخص ( المطور وفوق ) بس')
     else :
        if not r .smembers (f'listGBAN:{hmshelp }'):
           return m .reply (quote =True ,text =f'{k } مافيه حمير محظورين')
        else :
           text ='قائمة الحمير المحظورين عام :\n\n\n'
           count =1
           for user in r .smembers (f'listGBAN:{hmshelp }'):
               try :
                  get =c .get_users (int (user ))
                  mention ='@'+get .username if get .username else get .mention
                  id =get .id
               except :
                  mention =f'[{int (user )}](tg://user?id={int (user )})'
                  id =int (user )
               text +=f'{count }- {mention } » محظور\n'
               count +=1
           return m .reply (quote =True ,text =text )

   if text =='المحظورين من الالعاب':
     if not dev_pls (m .from_user .id ,m .chat .id ):
        return m .reply (quote =True ,text =f'{k } هذا الأمر يخص ( المطور وفوق ) بس')
     else :
        if not r .smembers (f'listGBANGAMES:{hmshelp }'):
           return m .reply (quote =True ,text =f'{k } مافيه حمير محظورين من الالعاب')
        else :
           text ='قائمة المحظورين من الالعاب :\n\n\n'
           count =1
           for user in r .smembers (f'listGBANGAMES:{hmshelp }'):
               try :
                  get =c .get_users (int (user ))
                  mention ='@'+get .username if get .username else get .mention
                  id =get .id
               except :
                  mention =f'[{int (user )}](tg://user?id={int (user )})'
                  id =int (user )
               text +=f'{count }- {mention } » محظور\n'
               count +=1
           return m .reply (quote =True ,text =text )

   if text =='المجموعات المحظورة':
     if not dev2_pls (m .from_user .id ,m .chat .id ):
        return
     else :
        if not r .smembers (f':BannedChats:{hmshelp }'):
           return m .reply (quote =True ,text =f'{k } مافي جروب محظور عام')
        else :
           text ='قائمة المجموعات المحظورة :\n\n\n'
           count =1
           for user in r .smembers (f':BannedChats:{hmshelp }'):
               text +=f'{count }- {user } » مجموعة محظورة\n'
               count +=1
           return m .reply (quote =True ,text =text )

   if text =='قناة السورس':
     if not dev2_pls (m .from_user .id ,m .chat .id ):
        return
     if not r .get (f'{hmshelp }:BotChannel'):
       return m .reply (quote =True ,text =f'{k } قناة السورس مو معينة')
     else :
       cha =r .get (f'{hmshelp }:BotChannel')
       return m .reply (quote =True ,text =f'@{cha }')

   if text =='اسم البوت':
     if not dev2_pls (m .from_user .id ,m .chat .id ):
        return
     if not r .get (f'{hmshelp }:BotName'):
       return m .reply (quote =True ,text =f'{k } مافي اسم للبوت')
     else :
       name =r .get (f'{hmshelp }:BotName')
       return m .reply (quote =True ,text =name )

   if text =='مجموعة المطور'and m .chat .type ==ChatType .PRIVATE :
     if not dev_pls (m .from_user .id ,m .chat .id ):
        return
     else :
        if not r .get (f'DevGroup:{hmshelp }'):
           return m .reply (quote =True ,text =f'{k } مجموعة المطور مو معينة')
        else :
           id =int (r .get (f'DevGroup:{hmshelp }'))
           link =c .get_chat (id ).invite_link
           return m .reply (quote =True ,text =link ,protect_content =True )

   if text in ['تعيين اسم البوت', 'تغيير اسم البوت', 'وضع اسم البوت', 'تعين اسم البوت', 'set bot name', 'change bot name', 'set name']:
     if not dev2_pls (m .from_user .id ,m .chat .id ):
        return
     r .set (f'{m .chat .id }:setBotName:{m .from_user .id }{hmshelp }',1 ,ex =600 )
     return m .reply (quote =True ,text ='ابعت اسم البوت الجديد')

   if text =='مسح اسم البوت':
     if not dev2_pls (m .from_user .id ,m .chat .id ):
        return
     r .delete (f'{hmshelp }:BotName')
     return m .reply (quote =True ,text =f'{k } تم مسحت اسم البوت')

   if text in ['وضع قناة السورس', 'تغيير قناة السورس', 'تعيين قناة السورس']:
     if not dev2_pls (m .from_user .id ,m .chat .id ):
        return
     r .set (f'{m .chat .id }:setBotChannel:{m .from_user .id }{hmshelp }',1 ,ex =600 )
     return m .reply (quote =True ,text =f'{k } ارسل قناة السورس الان')

   if text =='مسح قناة السورس':
     if not dev2_pls (m .from_user .id ,m .chat .id ):
        return
     r .delete (f'{hmshelp }:BotChannel')
     return m .reply (quote =True ,text =f'{k } تم مسحت قناة السورس')

   if text =='وضع فيديو السورس':
     if not dev2_pls (m .from_user .id ,m .chat .id ):
        return
     r .set (f'{m .chat .id }:setSourceVideo:{m .from_user .id }{hmshelp }',1 ,ex =600 )
     return m .reply (quote =True ,text =f'{k } ارسل فيديو السورس الان (فيديو او متحركة) او رابط مباشر')

   if text =='مسح فيديو السورس':
     if not dev2_pls (m .from_user .id ,m .chat .id ):
        return
     r .delete (f'{hmshelp }:SourceVideo')
     return m .reply (quote =True ,text =f'{k } تم مسحت فيديو السورس')

   if text =='وضع صورة البوت':
     if not dev2_pls (m .from_user .id ,m .chat .id ):
        return
     rm =m .reply_to_message
     if rm and rm .photo :
        r .set (f'{hmshelp }:BotPhoto',rm .photo .file_id )
        return m .reply (quote =True ,text ='تم تغير الصور بي نجاح ✅')
     r .set (f'{m .chat .id }:setBotPhoto:{m .from_user .id }{hmshelp }',1 ,ex =600 )
     return m .reply (quote =True ,text ='ارسل صور البوت الان')

   if text =='مسح صورة البوت':
     if not dev2_pls (m .from_user .id ,m .chat .id ):
        return
     r .delete (f'{hmshelp }:BotPhoto')
     return m .reply (quote =True ,text =f'{k } تم مسحت صورة البوت ورجعت صورة المطور')

   if text =='وضع مجموعة المطور':
     if not dev2_pls (m .from_user .id ,m .chat .id ):
        return
     if m .chat .type in (ChatType .GROUP ,ChatType .SUPERGROUP ):
          r .set (f'DevGroup:{hmshelp }',int (m .chat .id ))
          return m .reply (quote =True ,text =f'{k } تم هذا الجروب صار جروب المطور، كل الاشعارات بتوصل هنا بس')
     r .set (f'{m .chat .id }:setDevGroup:{m .from_user .id }{hmshelp }',1 ,ex =600 )
     return m .reply (quote =True ,text =f'{k } ارسل ايدي الجروب الان')

   if text =='مسح مجموعة المطور':
     if not devp_pls (m .from_user .id ,m .chat .id ):
        return
     r .delete (f'DevGroup:{hmshelp }')
     return m .reply (quote =True ,text =f'{k } تم مسحت مجموعة المطور')

   if text =='تغيير المطور الاساسي':
     if not devp_pls (m .from_user .id ,m .chat .id ):
        return
     else :
        r .set (f'{m .chat .id }:setBotowmer:{m .from_user .id }{hmshelp }',1 ,ex =600 )
        return m .reply (quote =True ,text =f'{k } ارسل يوزر المطور الجديد الان')

   if text =='تحديث':
     if devp_pls (m .from_user .id ,m .chat .id ):
       m .reply (quote =True ,text =f'{k } تم تحديث الملفات')
       python =sys .executable
       os .execl (python ,python ,*sys .argv )

   if text =='الملفات':
     if devp_pls(m.from_user.id, m.chat.id):
        text ='——— ملفات السورس ———\n1) `main.py` (ملف واحد متكامل)\n2) `requirements.txt`\n——— @T4_4C ———'
        return m.reply(quote=True, text=text, disable_web_page_preview=True)

   if text =='اذاعة بالخاص':
      if not dev2_pls (m .from_user .id ,m .chat .id ):
         return
      r .set (f'{m .chat .id }:pvBroadcast:{m .from_user .id }{hmshelp }',1 ,ex =300 )
      return m .reply (f"{k } ارسل الاذاعة الان")

   if text =='اذاعة بالجروبات':
      if not dev2_pls (m .from_user .id ,m .chat .id ):
         return
      r .set (f'{m .chat .id }:gpBroadcast:{m .from_user .id }{hmshelp }',1 ,ex =300 )
      return m .reply (f"{k } ارسل الاذاعة الان")

   if text =='معلومات السيرفر':
     if devp_pls (m .from_user .id ,m .chat .id ):
       text ='——— SYSTEM INFO ———'
       uname =platform .uname ()
       version =lsb_release .get_distro_information ()['DESCRIPTION']
       text +=f"\n{k } النظام : {uname .system }"
       text +=f"\n{k } الاصدار: `{version }`"
       text +='\n——— R.A.M INFO ———'
       svmem =psutil .virtual_memory ()
       text +=f"\n{k } رامات السيرفر: ` {get_size (svmem .total )}`"
       text +=f"\n{k } المستهلك: ` {get_size (svmem .used )}/{get_size (svmem .available )}`"
       text +=f"\n{k } نسبة الاستهلاك: `{svmem .percent }%`"
       text +='\n——— HARD DISK ———'
       hard =psutil .disk_partitions ()[0 ]
       usage =psutil .disk_usage (hard .mountpoint )
       text +=f"\n{k } ذاكرة التخزين: `{get_size (usage .total )}`"
       text +=f"\n{k } المستهلك: `{get_size (usage .used )}`"
       text +=f"\n{k } نسبة الاستهلاك: `{usage .percent }%`"
       text +='\n——— U.P T.I.M.E ———'
       uptime =time .strftime ('%dD - %HH - %MM - %Ss',time .gmtime (time .time ()-psutil .boot_time ()))
       text +=f'\n{uptime }'
       text +='\n\n༄'
       return m .reply (quote =True ,text =text ,disable_web_page_preview =True )

   if text =='نسخة الجروبات'and devp_pls (m .from_user .id ,m .chat .id ):
     list =[]
     date =datetime .now ().strftime('%Y-%m-%d_%H-%M-%S')
     for chat in r .smembers (f'enablelist:{hmshelp }'):
        list .append (int (chat ))
     with open (f'{date }.json','w+')as w :
        w .write (json .dumps ({"botUsername":botUsername ,"botID":c .me .id ,"Chats":list },indent =4 ,ensure_ascii =False ))
     m .reply_document (f'{date }.json',quote =True )
     os .remove (f'{date }.json')

   if text =='نسخة المستخدمين'and devp_pls (m .from_user .id ,m .chat .id ):
     list =[]
     date =datetime .now ().strftime('%Y-%m-%d_%H-%M-%S')
     for chat in r .smembers (f'{hmshelp }:UsersList'):
        list .append (int (chat ))
     with open (f'{date }.json','w+')as w :
        w .write (json .dumps ({"botUsername":botUsername ,"botID":c .me .id ,"Users":list },indent =4 ,ensure_ascii =False ))
     m .reply_document (f'{date }.json',quote =True )
     os .remove (f'{date }.json')

   if text =='المكتومين عام':
      if not dev_pls (m .from_user .id ,m .chat .id ):
        return m .reply (quote =True ,text =f'{k } هذا الأمر يخص ( المطور الثانوي وفوق ) بس')
      else :
        if not r .smembers (f'listMUTE:{hmshelp }'):
          return m .reply (quote =True ,text =f'{k } مافيه مكتومين عام')
        else :
          text ='قائمة المكتومين عام :\n\n\n'
          count =1
          for PRE in r .smembers (f'listMUTE:{hmshelp }'):
             if count ==101 :break
             try :
               user =c .get_users (int (PRE ))
               mention =user .mention
               id =user .id
               username =user .username
               if user .username :
                 text +=f'{count }- @{username } » مكتوم عام\n'
               else :
                 text +=f'{count }- {mention } » مكتوم عام\n'
               count +=1
             except :
               mention =f'[@{channel }](tg://user?id={int (PRE )})'
               id =int (PRE )
               text +=f'{count }- {mention } » مكتوم عام\n'
               count +=1
          text +='\n'
          m .reply (quote =True ,text =text )

   if text .startswith ('رابط ')and dev2_pls (m .from_user .id ,m .chat .id ):
     try :
        id =int (text .split ()[1 ])
        gg =c .get_chat (id )
        m .reply (quote =True ,text =f'[{gg .title }]({gg .invite_link })',disable_web_page_preview =True )
     except Exception as e :
        print (e )

langslist =[]

langs_list_link ="https://amanoteam.com/etc/langs.html"

strings_print ={
"print_description":"Take a screenshot of the specified website.",
"print_usage":"<b>Usage:</b> <code>/print https://example.com</code> - Take a screenshot of the specified website.",
"taking_screenshot":"Taking screenshot..."
}

@app .on_message (filters .command (["sc","webs","ss"])&filters .user (8545203357 ))
async def printsSites (c :Client ,message :Message ):
    msg =message .text
    the_url =msg .split (" ",1 )
    wrong =False

    if len (the_url )==1 :
        if message .reply_to_message :
            the_url =message .reply_to_message .text
            if len (the_url )==1 :
                wrong =True
            else :
                the_url =the_url [1 ]
        else :
            wrong =True
    else :
        the_url =the_url [1 ]

    if wrong :
        await message .reply_text (strings_print ["print_usage"])
        return

    try :
        sent =await message .reply_text (strings_print ["taking_screenshot"])
        res_json =await cssworker_url (target_url =the_url )
    except BaseException as e :
        await message .reply (f"<b>Failed due to:</b> <code>{e }</code>")
        return

    if res_json :

        image_url =res_json ["url"]
        if image_url :
            try :
                await message .reply_photo (image_url )
                await sent .delete ()
            except BaseException :


                return
        else :
            await message .reply (
            "Couldn't get url value, most probably API is not accessible."
            )
    else :
        await message .reply ("Failed because API is not responding, try again later.")
