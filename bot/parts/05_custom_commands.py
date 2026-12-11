# -*- coding: utf-8 -*-
"""Custom commands, replies and role rules. Generated from the supplied bot source; loaded in manifest order."""

def addcommand (c ,m ,k ):
   if not r .get (f'{m .chat .id }:enable:{hmshelp }'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return
   if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
   text =m .text
   name =get_bot_name()
   if text .startswith (f'{name } '):
      text =text .replace (f'{name } ','')
   if r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }'):
       text =r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={text }')
   if r .get (f'Custom:{hmshelp }&text={text }'):
       text =r .get (f'Custom:{hmshelp }&text={text }')
   if isLockCommand (m .from_user .id ,m .chat .id ,text ):return
   if r .get (f'{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }')and text =='الغاء':
     r .delete (f'{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }')
     return m .reply (quote =True ,text =f'تم الالغاء ✅')

   if r .get (f'{m .chat .id }:addCustom2:{m .from_user .id }{hmshelp }')and text =='الغاء':
     r .delete (f'{m .chat .id }:addCustom2:{m .from_user .id }{hmshelp }')
     return m .reply (quote =True ,text =f'تم الالغاء ✅')

   if text =='الاوامر المضافه'or text =='الاوامر المضافة':
      if not owner_pls (m .from_user .id ,m .chat .id ):
          return m .reply (quote =True ,text =f'{k } هذا الامر يخص ( المالك وفوق ) وبس')
      else :
          if not r .smembers (f'{m .chat .id }:listCustom:{m .chat .id }{hmshelp }'):
            return m .reply (quote =True ,text =f'{k } مافيه اوامر مضافه')
          else :
              text ='قائمة الاوامر المضافة :\n\n\n'
              count =0
              for cmnd in r .smembers (f'{m .chat .id }:listCustom:{m .chat .id }{hmshelp }'):
                 count +=1
                 command =cmnd
                 cc =r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={command }')
                 old_c =cc
                 text +=f'{count }- {command } » {old_c }\n'
              text +='\n'
              return m .reply (quote =True ,text =text )

   if text =='اضف امر'or text =='تغيير امر':
     if not r .get (f'{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }'):
       if not owner_pls (m .from_user .id ,m .chat .id ):
          return m .reply (quote =True ,text =f'{k } هذا الامر يخص ( المالك وفوق ) وبس')
       else :
          r .set (f'{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }',1 )
          m .reply (quote =True ,text =f'{k } تمام، ارسل الامر القديم عشان اغيره')
          return

   if r .get (f'{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }')and admin_pls (m .from_user .id ,m .chat .id )and len (m .text )<50 :
      r .delete (f'{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }')
      r .set (f'{m .chat .id }:addCustom2:{m .from_user .id }{hmshelp }',m .text )
      m .reply (quote =True ,text =f'{k } حلو عشان تغيير امر ( {m .text } )\n{k } ارسل الامر الجديد الان\n')
      return

   if r .get (f'{m .chat .id }:addCustom2:{m .from_user .id }{hmshelp }')and admin_pls (m .from_user .id ,m .chat .id )and len (m .text )<50 :
      command_o =r .get (f'{m .chat .id }:addCustom2:{m .from_user .id }{hmshelp }')
      command_n =m .text
      r .delete (f'{m .chat .id }:addCustom2:{m .from_user .id }{hmshelp }')
      r .set (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={command_n }',command_o )
      r .sadd (f'{m .chat .id }:listCustom:{m .chat .id }{hmshelp }',command_n )
      m .reply (quote =True ,text =f'{k } غيرت الامر القديم {command_o }\n{k } الى الامر الجديد ( {command_n } )')
      return

@app .on_message (filters .text &filters .group ,group =1000 )
def delCustomCommandHandler (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    Thread (target =delcommand ,args =(c ,m ,k )).start ()

def delcommand (c ,m ,k ):
   if not r .get (f'{m .chat .id }:enable:{hmshelp }'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return
   if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
   if r .get (f'{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }'):return
   text =m .text
   if r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={m .text }'):
       text =r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={m .text }')

   if r .get (f'Custom:{hmshelp }&text={m .text }'):
       text =r .get (f'Custom:{hmshelp }&text={m .text }')

   if isLockCommand (m .from_user .id ,m .chat .id ,text ):return
   if r .get (f'{m .chat .id }:delCustom:{m .from_user .id }{hmshelp }')and text =='الغاء':
     r .delete (f'{m .chat .id }:delCustom:{m .from_user .id }{hmshelp }')
     return m .reply (quote =True ,text =f'تم الالغاء ✅')

   if text =='مسح الاوامر'or text =='مسح الاوامر المضافة':
     if not mod_pls (m .from_user .id ,m .chat .id ):
       return m .reply (quote =True ,text =f'{k } هذا الامر يخص ( المدير وفوق ) وبس')
     else :
       if not r .smembers (f'{m .chat .id }:listCustom:{m .chat .id }{hmshelp }'):
         return m .reply (quote =True ,text =f'{k } مافيه اوامر مضافه')
       else :
         count =0
         for cmnd in r .smembers (f'{m .chat .id }:listCustom:{m .chat .id }{hmshelp }'):
           command =cmnd
           r .delete (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={command }')
           r .srem (f'{m .chat .id }:listCustom:{m .chat .id }{hmshelp }',command )
           count +=1
         text =f'من「 {m .from_user .mention } 」\n{k } تم مسحت {count } أمر\n'
         return m .reply (quote =True ,text =text )


   if text =='مسح امر':
     if not r .get (f'{m .chat .id }:delCustom:{m .from_user .id }{hmshelp }'):
       if not mod_pls (m .from_user .id ,m .chat .id ):
          return m .reply (quote =True ,text =f'{k } هذا الامر يخص ( المدير وفوق ) وبس')
       else :
          r .set (f'{m .chat .id }:delCustom:{m .from_user .id }{hmshelp }',1 )
          m .reply (quote =True ,text =f'{k } ارسل الامر الان')
          return


   if r .get (f'{m .chat .id }:delCustom:{m .from_user .id }{hmshelp }')and admin_pls (m .from_user .id ,m .chat .id )and len (m .text )<50 :
      r .delete (f'{m .chat .id }:delCustom:{m .from_user .id }{hmshelp }')
      if not r .get (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={m .text }'):
         return m .reply (quote =True ,text =f'{k } هذا الأمر مو مضاف')
      r .srem (f'{m .chat .id }:listCustom:{m .chat .id }{hmshelp }',m .text )
      r .delete (f'{m .chat .id }:Custom:{m .chat .id }{hmshelp }&text={m .text }')
      m .reply (quote =True ,text =f'{k } من「 {m .from_user .mention } 」\n{k } تم مسحت الأمر\n')
      return

@app .on_message (filters .text ,group =1001 )
def customCummandGlobalHandler (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    Thread (target =addcommandg ,args =(c ,m ,k )).start ()

def addcommandg (c ,m ,k ):
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return
   if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
   text =m .text
   if r .get (f'Custom:{hmshelp }&text={m .text }'):
       text =r .get (f'Custom:{hmshelp }&text={m .text }')

   if r .get (f'{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }')and text =='الغاء':
     r .delete (f'{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }')
     return m .reply (quote =True ,text =f'تم الالغاء ✅')

   if r .get (f'{m .chat .id }:addCustom2G:{m .from_user .id }{hmshelp }')and text =='الغاء':
     r .delete (f'{m .chat .id }:addCustom2G:{m .from_user .id }{hmshelp }')
     return m .reply (quote =True ,text =f'تم الالغاء ✅')

   if text =='الاوامر العامه'or text =='الاوامر المضافه العامه'and not m .chat .type ==ChatType .PRIVATE :
      if not dev_pls (m .from_user .id ,m .chat .id ):
          return m .reply (quote =True ,text =f'{k } هذا الامر يخص ( المطور وفوق ) وبس')
      else :
          if not r .smembers (f'listCustom:{hmshelp }'):
            return m .reply (quote =True ,text =f'{k } مافيه اوامر عامه مضافه')
          else :
              text ='قائمة الاوامر العامه :\n\n\n'
              count =0
              for cmnd in r .smembers (f'listCustom:{hmshelp }'):
                 count +=1
                 command =cmnd
                 cc =r .get (f'Custom:{hmshelp }&text={command }')
                 old_c =cc
                 text +=f'{count }- {command } » {old_c }\n'
              text +='\n'
              return m .reply (quote =True ,text =text )

   if text =='اضف امر عام'or text =='تغيير امر عام':
     if not r .get (f'{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }'):
       if not dev_pls (m .from_user .id ,m .chat .id ):
          return m .reply (quote =True ,text =f'{k } هذا الامر يخص ( المطور وفوق ) وبس')
       else :
          r .set (f'{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }',1 )
          m .reply (quote =True ,text =f'{k } تمام، ارسل الامر القديم عشان اغيره')
          return

   if r .get (f'{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }')and dev_pls (m .from_user .id ,m .chat .id )and len (m .text )<50 :
      r .delete (f'{m .chat .id }addCustomG:{m .from_user .id }{hmshelp }')
      r .set (f'{m .chat .id }:addCustom2G:{m .from_user .id }{hmshelp }',m .text )
      m .reply (quote =True ,text =f'{k } حلو عشان تغيير امر ( {m .text } )\n{k } ارسل الامر الجديد الان\n')
      return

   if r .get (f'{m .chat .id }:addCustom2G:{m .from_user .id }{hmshelp }')and dev_pls (m .from_user .id ,m .chat .id )and len (m .text )<50 :
      command_o =r .get (f'{m .chat .id }:addCustom2G:{m .from_user .id }{hmshelp }')
      command_n =m .text
      r .delete (f'{m .chat .id }:addCustom2G:{m .from_user .id }{hmshelp }')
      r .set (f'Custom:{hmshelp }&text={command_n }',command_o )
      r .sadd (f'listCustom:{hmshelp }',command_n )
      m .reply (quote =True ,text =f'{k } غيرت الامر القديم {command_o }\n{k } الى الامر الجديد ( {command_n } )')
      return

@app .on_message (filters .text ,group =1002 )
def delCustomCommandGHandler (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    Thread (target =delcommandg ,args =(c ,m ,k )).start ()

def delcommandg (c ,m ,k ):
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return
   text =m .text
   if r .get (f'Custom:{hmshelp }&text={m .text }'):
       text =r .get (f'Custom:{hmshelp }&text={m .text }')

   if r .get (f'{m .chat .id }:delCustomG:{m .from_user .id }{hmshelp }')and text =='الغاء':
     r .delete (f'{m .chat .id }:delCustomG:{m .from_user .id }{hmshelp }')
     return m .reply (quote =True ,text =f'تم الالغاء ✅')

   if text =='مسح الاوامر العامه':
     if not dev_pls (m .from_user .id ,m .chat .id ):
       return m .reply (quote =True ,text =f'{k } هذا الامر يخص ( المطور وفوق ) وبس')
     else :
       if not r .smembers (f'listCustom:{hmshelp }'):
         return m .reply (quote =True ,text =f'{k } مافيه اوامر عامه مضافه')
       else :
         count =0
         for cmnd in r .smembers (f'listCustom:{hmshelp }'):
           command =cmnd
           r .delete (f'Custom:{hmshelp }&text={command }')
           r .srem (f'listCustom:{hmshelp }',command )
           count +=1
         text =f'من「 {m .from_user .mention } 」\n{k } تم مسحت {count } أمر عام\n'
         return m .reply (quote =True ,text =text )


   if text =='مسح امر عام':
     if not r .get (f'{m .chat .id }:delCustomG:{m .from_user .id }{hmshelp }'):
       if not dev_pls (m .from_user .id ,m .chat .id ):
          return m .reply (quote =True ,text =f'{k } هذا الامر يخص ( المطور وفوق ) وبس')
       else :
          r .set (f'{m .chat .id }:delCustomG:{m .from_user .id }{hmshelp }',1 )
          m .reply (quote =True ,text =f'{k } ارسل الامر الان')
          return

   if re .match ("^فتح امر ",text ):
     if not gowner_pls (m .from_user .id ,m .chat .id ):
       return m .reply (quote =True ,text =f'{k } هذا الامر يخص ( المالك الاساسي وفوق ) وبس')
     else :
       txt =text .split (None ,2 )[2 ]
       if not r .hget (hmshelp +f"locks-{m .chat .id }",txt ):
         return m .reply ("تم قفل الامر مو")
       r .hdel (hmshelp +f"locks-{m .chat .id }",txt )
       return m .reply ("تم فتح الامر بنجاح")

   if text =="الاوامر المقفوله":
      if not gowner_pls (m .from_user .id ,m .chat .id ):
       return m .reply (quote =True ,text =f'{k } هذا الامر يخص ( المالك الاساسي وفوق ) وبس')
      else :
        if not r .hgetall (hmshelp +f"locks-{m .chat .id }"):
          return m .reply (f"{k } مافيه اوامر مقفولة")
        else :
          commands =r .hgetall (hmshelp +f"locks-{m .chat .id }")
          txt ="الاوامر المقفوله:\n\n"
          count =1
          for command in commands :
            cc =int (commands [command ])
            if cc ==0 :
              rank ="مالك اساسي"
            elif cc ==1 :
              rank ="مالك وفوق"
            elif cc ==2 :
              rank ="مدير و فوق"
            elif cc ==3 :
              rank ="ادمن وفوق"
            elif cc ==4 :
              rank ="مميز و فوق"
            txt +=f"{count } ) {command } - ( {rank } )\n"
            count +=1
          return m .reply (txt ,disable_web_page_preview =True )

   if text =="مسح الاوامر المقفوله":
      if not gowner_pls (m .from_user .id ,m .chat .id ):
       return m .reply (quote =True ,text =f'{k } هذا الامر يخص ( المالك الاساسي وفوق ) وبس')
      else :
        if not r .hgetall (hmshelp +f"locks-{m .chat .id }"):
          return m .reply (f"{k } مافيه اوامر مقفولة")
        else :
          count =len (list (r .hgetall (hmshelp +f"locks-{m .chat .id }").keys ()))
          r .delete (hmshelp +f"locks-{m .chat .id }")
          return m .reply (f"{k } تم مسحت ( {count } )")

   if re .match ("^قفل امر ",text ):
     if not gowner_pls (m .from_user .id ,m .chat .id ):
       return m .reply (quote =True ,text =f'{k } هذا الامر يخص ( المالك الاساسي وفوق ) وبس')
     else :
       txt =text .split (None ,2 )[2 ]
       return m .reply (
       f"{k } حسناً عزيزي اختار نوع الرتبه :\n{k } سيتم وضع امر ↤︎( {txt } ) له فقط",
       reply_markup =InlineKeyboardMarkup (
       [
       [
       InlineKeyboardButton (
       "مالك اساسي",
       callback_data =f"gowner+{m .from_user .id }"
       )
       ],
       [
       InlineKeyboardButton (
       "مالك",
       callback_data =f"owner+{m .from_user .id }"
       )
       ],
       [
       InlineKeyboardButton (
       "مدير",
       callback_data =f"mod+{m .from_user .id }"
       )
       ],
       [
       InlineKeyboardButton (
       "ادمن",
       callback_data =f"admin+{m .from_user .id }"
       )
       ],
       [
       InlineKeyboardButton (
       "مميز",
       callback_data =f"pre+{m .from_user .id }"
       )
       ]
       ]
       )
       )

   if r .get (f'{m .chat .id }:delCustomG:{m .from_user .id }{hmshelp }')and dev_pls (m .from_user .id ,m .chat .id )and len (m .text )<50 :
      r .delete (f'{m .chat .id }:delCustomG:{m .from_user .id }{hmshelp }')
      if not r .get (f'Custom:{hmshelp }&text={m .text }'):
         return m .reply (quote =True ,text =f'{k } هذا الأمر مو مضاف')
      r .srem (f'listCustom:{hmshelp }',m .text )
      r .delete (f'Custom:{hmshelp }&text={m .text }')
      m .reply (quote =True ,text =f'{k } من「 {m .from_user .mention } 」\n{k } تم مسحت الأمر العام\n')
      return

@app .on_message (filters .group ,group =21 )
def addCustomReplyDone (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    Thread (target =addreply2 ,args =(c ,m ,k )).start ()

def addreply2 (c ,m ,k ):
   if not r .get (f'{m .chat .id }:enable:{hmshelp }'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
   if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return

   TIME_ZONE ="Asia/Riyadh"
   ZONE =pytz .timezone (TIME_ZONE )
   TIME =datetime .now (ZONE )
   date =TIME .strftime ("%d/%m/%Y %I:%M:%S %p")

   if m .text :
     if m .text =='الغاء'and r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }'):
       r .delete (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }')
       m .reply (f'تم الالغاء ✅')

     if r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }'):
       text =r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }')
       r .set (f'{text }:filter:{hmshelp }{m .chat .id }',f'type=text&text={getattr(m.text, "html", str(m.text))}')
       r .set (f'{text }:filtertype:{m .chat .id }{hmshelp }','نص')
       r .set (f'{text }:filterInfo:{m .chat .id }{hmshelp }',f'by={m .from_user .id }&date={date }')
       r .sadd (f'{m .chat .id }:FiltersList:{hmshelp }',f'{text }')
       r .delete (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }')
       return m .reply ('تم اضافه الرد بنجاح',quote =True )

   if m .photo and r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }'):
      type ='photo'
      photo =m .photo .file_id
      if m .caption :
        caption =m .caption .html
      else :
        caption ='None'
      text =r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }')
      r .set (f'{text }:filter:{hmshelp }{m .chat .id }',f'type={type }&photo={photo }&caption={caption }')
      r .set (f'{text }:filtertype:{m .chat .id }{hmshelp }','صوره')
      r .set (f'{text }:filterInfo:{m .chat .id }{hmshelp }',f'by={m .from_user .id }&date={date }')
      r .sadd (f'{m .chat .id }:FiltersList:{hmshelp }',f'{text }')
      r .delete (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }')
      return m .reply ('تم اضافه الرد بنجاح',quote =True )

   if m .video and r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }'):
      type ='video'
      video =m .video .file_id
      if m .caption :
        caption =m .caption .html
      else :
        caption ='None'
      text =r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }')
      r .set (f'{text }:filter:{hmshelp }{m .chat .id }',f'type={type }&video={video }&caption={caption }')
      r .set (f'{text }:filtertype:{m .chat .id }{hmshelp }','فيديو')
      r .set (f'{text }:filterInfo:{m .chat .id }{hmshelp }',f'by={m .from_user .id }&date={date }')
      r .sadd (f'{m .chat .id }:FiltersList:{hmshelp }',f'{text }')
      r .delete (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }')
      return m .reply ('تم اضافه الرد بنجاح',quote =True )

   if m .animation and r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }'):
      type ='animation'
      anim =m .animation .file_id
      if m .caption :
        caption =m .caption .html
      else :
        caption ='None'
      text =r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }')
      r .set (f'{text }:filter:{hmshelp }{m .chat .id }',f'type={type }&animation={anim }&caption={caption }')
      r .set (f'{text }:filtertype:{m .chat .id }{hmshelp }','متحركه')
      r .set (f'{text }:filterInfo:{m .chat .id }{hmshelp }',f'by={m .from_user .id }&date={date }')
      r .sadd (f'{m .chat .id }:FiltersList:{hmshelp }',f'{text }')
      r .delete (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }')
      return m .reply ('تم اضافه الرد بنجاح',quote =True )

   if m .audio and r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }'):
      type ='audio'
      aud =m .audio .file_id
      if m .caption :
        caption =m .caption .html
      else :
        caption ='None'
      text =r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }')
      r .set (f'{text }:filter:{hmshelp }{m .chat .id }',f'type={type }&audio={aud }&caption={caption }')
      r .set (f'{text }:filtertype:{m .chat .id }{hmshelp }','صوت')
      r .set (f'{text }:filterInfo:{m .chat .id }{hmshelp }',f'by={m .from_user .id }&date={date }')
      r .sadd (f'{m .chat .id }:FiltersList:{hmshelp }',f'{text }')
      r .delete (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }')
      return m .reply ('تم اضافه الرد بنجاح',quote =True )

   if m .voice and r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }'):
      type ='voice'
      voice =m .voice .file_id
      if m .caption :
        caption =m .caption .html
      else :
        caption ='None'
      text =r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }')
      r .set (f'{text }:filter:{hmshelp }{m .chat .id }',f'type={type }&voice={voice }&caption={caption }')
      r .set (f'{text }:filtertype:{m .chat .id }{hmshelp }','بصمه')
      r .set (f'{text }:filterInfo:{m .chat .id }{hmshelp }',f'by={m .from_user .id }&date={date }')
      r .sadd (f'{m .chat .id }:FiltersList:{hmshelp }',f'{text }')
      r .delete (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }')
      return m .reply ('تم اضافه الرد بنجاح',quote =True )

   if m .document and r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }'):
      type ='doc'
      doc =m .document .file_id
      if m .caption :
        caption =m .caption .html
      else :
        caption ='None'
      text =r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }')
      r .set (f'{text }:filter:{hmshelp }{m .chat .id }',f'type={type }&doc={doc }&caption={caption }')
      r .set (f'{text }:filtertype:{m .chat .id }{hmshelp }','ملف')
      r .set (f'{text }:filterInfo:{m .chat .id }{hmshelp }',f'by={m .from_user .id }&date={date }')
      r .sadd (f'{m .chat .id }:FiltersList:{hmshelp }',f'{text }')
      r .delete (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }')
      return m .reply ('تم اضافه الرد بنجاح',quote =True )

   if m .sticker and r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }'):
      type ='sticker'
      stic =m .sticker .file_id
      text =r .get (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }')
      r .set (f'{text }:filter:{hmshelp }{m .chat .id }',f'type={type }&sticker={stic }')
      r .set (f'{text }:filtertype:{m .chat .id }{hmshelp }','ستيكر')
      r .set (f'{text }:filterInfo:{m .chat .id }{hmshelp }',f'by={m .from_user .id }&date={date }')
      r .sadd (f'{m .chat .id }:FiltersList:{hmshelp }',f'{text }')
      r .delete (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }')
      return m .reply ('تم اضافه الرد بنجاح',quote =True )

@app .on_message (filters .text &filters .group ,group =22 )
def addCustomReply (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    Thread (target =addreply ,args =(c ,m ,k )).start ()

def addreply (c ,m ,k ):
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
   if r .get (f'{m .chat .id }:addFilter:{m .from_user .id }{hmshelp }')and text =='الغاء':
     r .delete (f'{m .chat .id }:addFilter:{m .from_user .id }{hmshelp }')
     m .reply (f'تم الالغاء ✅')
     return

   if r .get (f'{m .chat .id }:delFilter:{m .from_user .id }{hmshelp }')and text =='الغاء':
     r .delete (f'{m .chat .id }:delFilter:{m .from_user .id }{hmshelp }')
     m .reply (f'تم الالغاء ✅')
     return

   if r .get (f'{m .chat .id }:delFilter:{m .from_user .id }{hmshelp }')and mod_pls (m .from_user .id ,m .chat .id ):
      if not r .get (f'{m .text }:filterInfo:{m .chat .id }{hmshelp }'):
        r .delete (f'{m .chat .id }:delFilter:{m .from_user .id }{hmshelp }')
        return m .reply (f'{k } هذا الرد مو مضاف في قائمة الردود')
      else :
           r .delete (f'{m .text }:filter:{hmshelp }{m .chat .id }')
           r .delete (f'{m .text }:filtertype:{m .chat .id }{hmshelp }')
           r .delete (f'{m .text }:filterInfo:{m .chat .id }{hmshelp }')
           r .srem (f'{m .chat .id }:FiltersList:{hmshelp }',m .text )
           r .delete (f'{m .chat .id }:delFilter:{m .from_user .id }{hmshelp }')
           return m .reply (f'( {m .text } )\n{k } وحذفنا الرد ياحلو')

   if r .get (f'{m .chat .id }:addFilter:{m .from_user .id }{hmshelp }'):
      keyword =m .text .strip ()
      if r .get (f'{keyword }:filterInfo:{m .chat .id }{hmshelp }'):
        r .delete (f'{m .chat .id }:addFilter:{m .from_user .id }{hmshelp }')
        return m .reply (f'{k } الكلمة عليها رد مسبقًا؛ اطلب من المدير حذف الرد القديم أولًا')
      r .set (f'{m .chat .id }:addFilter2:{m .from_user .id }{hmshelp }',keyword )
      r .delete (f'{m .chat .id }:addFilter:{m .from_user .id }{hmshelp }')
      m .reply ('ارسل الرد الان',quote =True )
      return

   if text .startswith ('الرد ')and len (m .text .split ())>1 and mod_pls (m .from_user .id ,m .chat .id ):
      reply =m .text .split (None ,1 )[1 ]
      if not r .get (f'{reply }:filterInfo:{m .chat .id }{hmshelp }'):
        return m .reply (f'{k } الرد مو مضاف')
      else :
        get =r .get (f'{reply }:filterInfo:{m .chat .id }{hmshelp }')
        split =get .split ('by=')[1 ]
        by =split .split ('&date=')[0 ]
        date =split .split ('&date=')[1 ]
        type =r .get (f'{reply }:filtertype:{m .chat .id }{hmshelp }')
        text =f'{k } الرد ↢ [{reply }](tg://user?id={by })\n{k } تاريخ الاضافة ↢\n( {date } )\n{k } نوع الرد {type }\n'
        m .reply (text )
        return

   if text =='تعطيل الردود':
     if not admin_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الأمر يخص ( الادمن وفوق ) بس')
     if r .get (f'{m .chat .id }:lock_filter:{hmshelp }'):
        return m .reply ('تم تعطيل الردود',parse_mode =ParseMode .HTML )
     else :
        r .set (f'{m .chat .id }:lock_filter:{hmshelp }',1 )
        return m .reply (f'{k } من「 {m .from_user .mention } 」\n{k } تم عطلت الردود\n',parse_mode =ParseMode .HTML )

   if text =='تفعيل الردود':
     if not admin_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الأمر يخص ( الادمن وفوق ) بس')
     if not r .get (f'{m .chat .id }:lock_filter:{hmshelp }'):
        return m .reply ('تم فتح الردود',parse_mode =ParseMode .HTML )
     else :
        r .delete (f'{m .chat .id }:lock_filter:{hmshelp }')
        return m .reply (f'{k } من「 {m .from_user .mention } 」\n{k } تم فعلت الردود\n',parse_mode =ParseMode .HTML )

   if text =='تعطيل ردود الاعضاء':
     if not admin_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الأمر يخص ( الادمن وفوق ) بس')
     if r .get (f'{m .chat .id }:lock_filterMEM:{hmshelp }'):
        return m .reply ('تم تعطيل ردود الاعضاء',parse_mode =ParseMode .HTML )
     else :
        r .set (f'{m .chat .id }:lock_filterMEM:{hmshelp }',1 )
        return m .reply (f'{k } من「 {m .from_user .mention } 」\n{k } تم عطلت ردود الاعضاء\n',parse_mode =ParseMode .HTML )

   if text =='تفعيل ردود الاعضاء':
     if not admin_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الأمر يخص ( الادمن وفوق ) بس')
     if not r .get (f'{m .chat .id }:lock_filterMEM:{hmshelp }'):
        return m .reply ('تم فتح ردود الاعضاء',parse_mode =ParseMode .HTML )
     else :
        r .delete (f'{m .chat .id }:lock_filterMEM:{hmshelp }')
        return m .reply (f'{k } من「 {m .from_user .mention } 」\n{k } تم فعلت ردود الاعضاء\n',parse_mode =ParseMode .HTML )

   if text =='ردود الاعضاء':
     if not admin_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الأمر يخص ( الادمن وفوق ) بس')
     else :
      if not r .smembers (f'{m .chat .id }:FiltersListMEM:{hmshelp }'):
       return m .reply (f'{k } مافيه ردود اعضاء مضافه')
      else :
       text ='قائمة ردود الاعضاء :\n\n\n'
       count =1
       for reply in r .smembers (f'{m .chat .id }:FiltersListMEM:{hmshelp }'):
          rep =reply .split ("&&&&")[0 ]
          type =reply .split ("&&&&")[1 ]
          try :
            mention =c .get_users (int (type )).mention
          except :
            mention =f'<a href="tg://user?id={type }">{type }</a>'
          text +=f'{count }- {rep } » {mention }\n'
          count +=1
       text +='\n'
       return m .reply (text ,disable_web_page_preview =True ,parse_mode =ParseMode .HTML )

   if text =='مسح ردود الاعضاء':
     if not admin_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الأمر يخص ( الادمن وفوق ) بس')
     else :
      if not r .smembers (f'{m .chat .id }:FiltersListMEM:{hmshelp }'):
        return m .reply (f'{k } مافيه ردود اعضاء مضافه')
      else :
        total =0
        for reply in r .smembers (f'{m .chat .id }:FiltersListMEM:{hmshelp }'):
           rep =reply
           r .delete (f'{rep }:filterMEM:{hmshelp }{m .chat .id }')
           r .srem (f'{m .chat .id }:FiltersListMEM:{hmshelp }',rep )
           r .delete (f"{rep .split ('&&&&')[1 ]}:FILT:{m .chat .id }{hmshelp }")
           total +=1
        return m .reply (f'{k } تم مسحت ( {total } ) من ردود الاعضاء')

   if text =='الردود':
     if not admin_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الأمر يخص ( الادمن وفوق ) بس')
     else :
      if not r .smembers (f'{m .chat .id }:FiltersList:{hmshelp }'):
       return m .reply (f'{k } مافيه ردود مضافه')
      else :
       text ='قائمة ردود المجموعه :\n\n\n'
       count =1
       for reply in r .smembers (f'{m .chat .id }:FiltersList:{hmshelp }'):
          rep =reply
          type =r .get (f'{rep }:filtertype:{m .chat .id }{hmshelp }')
          text +=f'{count }- {rep } » {type }\n'
          count +=1
       text +='\n'
       return m .reply (text ,disable_web_page_preview =True ,parse_mode =ParseMode .HTML )

   if text =='مسح الردود':
     if not admin_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الأمر يخص ( الادمن وفوق ) بس')
     else :
      if not r .smembers (f'{m .chat .id }:FiltersList:{hmshelp }'):
        return m .reply (f'{k } مافيه ردود مضافه')
      else :
        total =0
        for reply in r .smembers (f'{m .chat .id }:FiltersList:{hmshelp }'):
           rep =reply
           r .delete (f'{rep }:filter:{hmshelp }{m .chat .id }')
           r .delete (f'{rep }:filtertype:{m .chat .id }{hmshelp }')
           r .delete (f'{rep }:filterInfo:{m .chat .id }{hmshelp }')
           r .srem (f'{m .chat .id }:FiltersList:{hmshelp }',rep )
           total +=1
        return m .reply (f'{k } تم مسحت ( {total } ) من الردود')

   if text =='اضف ردي':
      if r .get (f'{m .chat .id }:lock_filterMEM:{hmshelp }'):
        return m .reply (f'{k } تم تعطيل ردود الأعضاء')
      if r .get (f"{m .from_user .id }:FILT:{m .chat .id }{hmshelp }"):
        name =r .get (f"{m .from_user .id }:FILT:{m .chat .id }{hmshelp }")
        return m .reply (f"{k } عندك رد مضاف من قبل و هو ( {name } )")
      else :
        m .reply (f'{k } تمام، ارسل اسمك الان')
        r .set (f'{m .chat .id }:addFilterMM:{m .from_user .id }{hmshelp }',1 ,ex =600 )
        return

   if r .get (f'{m .chat .id }:addFilterMM:{m .from_user .id }{hmshelp }')and text =="الغاء":
     r .delete (f'{m .chat .id }:addFilterMM:{m .from_user .id }{hmshelp }')
     return m .reply (f"تم الالغاء ✅")


   if r .get (f'{m .chat .id }:addFilterMM:{m .from_user .id }{hmshelp }')and len (m .text )<=50 :
     name =m .text
     if r .sismember (f'{m .chat .id }:FiltersListMEM:{hmshelp }',name ):
       return m .reply (f"{k } هذا الإسم محجوز")
     else :
       r .sadd (f'{m .chat .id }:FiltersListMEM:{hmshelp }',f"{name }&&&&{m .from_user .id }")
       r .sadd (f'{m .chat .id }:FiltersListMEMM:{hmshelp }',m .from_user .id )
       r .set (f'{name }:filterMEM:{hmshelp }{m .chat .id }',m .from_user .id )
       r .set (f"{m .from_user .id }:FILT:{m .chat .id }{hmshelp }",name )
       r .delete (f'{m .chat .id }:addFilterMM:{m .from_user .id }{hmshelp }')
       return m .reply (f"{k } تم ضفت ردك ( {name } )")

   if text =='مسح ردي':
     if r .get (f"{m .from_user .id }:FILT:{m .chat .id }{hmshelp }"):
       rep =r .get (f"{m .from_user .id }:FILT:{m .chat .id }{hmshelp }")
       r .delete (f'{rep }:filterMEM:{hmshelp }{m .chat .id }')
       r .srem (f'{m .chat .id }:FiltersListMEM:{hmshelp }',f"{rep }&&&&{m .from_user .id }")
       r .delete (f"{m .from_user .id }:FILT:{m .chat .id }{hmshelp }")
       return m .reply (f"{k } تم مسحت ردك ( {rep } )")
     else :
       return m .reply (f"{k } ماعندك رد")

   if text =='اضف رد':
     if not r .get (f'{m .chat .id }:addFilter:{m .from_user .id }{hmshelp }'):
        m .reply ('ارسل الكلمه الان',quote =True )
        r .set (f'{m .chat .id }:addFilter:{m .from_user .id }{hmshelp }',1 )
        return

   if text =='مسح رد':
     if not r .get (f'{m .chat .id }:delFilter:{m .from_user .id }{hmshelp }'):
      if not admin_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الأمر يخص ( الادمن وفوق ) بس')
      else :
        r .set (f'{m .chat .id }:delFilter:{m .from_user .id }{hmshelp }',1 )
        m .reply (f'{k } تمام\n{k } ارسل الرد الان عشان امسحه\n',parse_mode =ParseMode .HTML )
        return

@app .on_message (filters .group &filters .text ,group =23 )
def addCustomReplyRandom (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    Thread (target =addreplyrandom ,args =(c ,m ,k )).start ()

def addreplyrandom (c ,m ,k ):
   if not r .get (f'{m .chat .id }:enable:{hmshelp }'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
   if r .get (f'{m .chat .id }:mute:{hmshelp }')and not admin_pls (m .from_user .id ,m .chat .id ):return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return
   if r .get (f'{m .chat .id }:addCustom:{m .from_user .id }{hmshelp }'):return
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

   if r .get (f'{m .chat .id }:addFilterR:{m .from_user .id }{hmshelp }')and text =='الغاء':
     r .delete (f'{m .chat .id }:addFilterR:{m .from_user .id }{hmshelp }')
     m .reply (f'تم الالغاء ✅')
     return

   if r .get (f'{m .chat .id }:addFilterR2:{m .from_user .id }{hmshelp }')and text =='الغاء':
     rep =r .get (f'{m .chat .id }:addFilterR2:{m .from_user .id }{hmshelp }')
     r .delete (f'{m .chat .id }:addFilterR2:{m .from_user .id }{hmshelp }')
     r .delete (f'{rep }:randomfilter:{m .chat .id }{hmshelp }')
     m .reply (f'تم الالغاء ✅')
     return

   if r .get (f'{m .chat .id }:delFilterR:{m .from_user .id }{hmshelp }')and text =='الغاء':
     r .delete (f'{m .chat .id }:delFilterR:{m .from_user .id }{hmshelp }')
     return m .reply (f'تم الالغاء ✅')

   if r .get (f'{m .chat .id }:addFilterR2:{m .from_user .id }{hmshelp }')and text =='تم':
     text =r .get (f'{m .chat .id }:addFilterR2:{m .from_user .id }{hmshelp }')
     count =len (r .smembers ((f'{text }:randomfilter:{m .chat .id }{hmshelp }')))
     r .set (f'{text }:randomFilter:{m .chat .id }{hmshelp }',1 )
     r .sadd (f'{m .chat .id }:RFiltersList:{hmshelp }',text )
     r .delete (f'{m .chat .id }:addFilterR2:{m .from_user .id }{hmshelp }')
     return m .reply (f'تم اضافه الرد بنجاح\nعدد الاجوبة ( {count } )',quote =True )

   if r .get (f'{m .chat .id }:delFilterR:{m .from_user .id }{hmshelp }')and mod_pls (m .from_user .id ,m .chat .id ):
     if not r .get (f'{m .text }:randomFilter:{m .chat .id }{hmshelp }'):
       r .delete (f'{m .chat .id }:delFilterR:{m .from_user .id }{hmshelp }')
       return m .reply (f'{k } هذا الرد مو مضاف في قائمة الردود')
     else :
       r .delete (f'{m .text }:randomFilter:{m .chat .id }{hmshelp }')
       r .delete (f'{m .text }:randomfilter:{m .chat .id }{hmshelp }')
       r .delete (f'{m .chat .id }:delFilterR:{m .from_user .id }{hmshelp }')
       r .srem (f'{m .chat .id }:RFiltersList:{hmshelp }',m .text )
       return m .reply (f'{k } تم مسحت الرد العشوائي ')


   if r .get (f'{m .chat .id }:addFilterR:{m .from_user .id }{hmshelp }')and devp_pls (m .from_user .id ,m .chat .id ):
     r .delete (f'{m .chat .id }:addFilterR:{m .from_user .id }{hmshelp }')
     r .set (f'{m .chat .id }:addFilterR2:{m .from_user .id }{hmshelp }',m .text )
     return m .reply ('ارسل الرد الان\nوبعد ما تخلص ارسل تم',quote =True )

   if r .get (f'{m .chat .id }:addFilterR2:{m .from_user .id }{hmshelp }')and devp_pls (m .from_user .id ,m .chat .id ):
     text =r .get (f'{m .chat .id }:addFilterR2:{m .from_user .id }{hmshelp }')
     r .sadd (f'{text }:randomfilter:{m .chat .id }{hmshelp }',m .text .html )
     return m .reply ('تم اضافه الرد بنجاح\nارسل رد اخر او ارسل تم',quote =True )

   if text =='الردود المميزه':
     if not admin_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } هذا الأمر يخص ( الادمن وفوق ) بس')
     else :
      if not r .smembers (f'{m .chat .id }:RFiltersList:{hmshelp }'):
       return m .reply (f'{k } مافيه ردود عشوائيه مضافه')
      else :
       text ='قائمة الردود المميزه :\n\n\n'
       count =1
       for reply in r .smembers (f'{m .chat .id }:RFiltersList:{hmshelp }'):
          rep =reply
          ttt =len (r .smembers (f'{rep }:randomfilter:{m .chat .id }{hmshelp }'))
          text +=f'{count }- {rep } » {ttt } رد\n'
          count +=1
       text +='\n'
       return m .reply (text ,disable_web_page_preview =True ,parse_mode =ParseMode .HTML )

   if text =='مسح الردود المميزه':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الأمر يخص ( الادمن وفوق ) بس')
     else :
       if not r .smembers (f'{m .chat .id }:RFiltersList:{hmshelp }'):
         return m .reply (f'{k } مافيه ردود مميزه مضافه')
       else :
         count =0
         for reply in r .smembers (f'{m .chat .id }:RFiltersList:{hmshelp }'):
            rep =reply
            r .delete (f'{rep }:randomfilter:{m .chat .id }{hmshelp }')
            r .srem (f'{m .chat .id }:RFiltersList:{hmshelp }',rep )
            r .delete (f'{rep }:randomFilter:{m .chat .id }{hmshelp }')
            count +=1
         return m .reply (f'{k } تم مسحت ( {count } ) رد مميز ')

   if text in ('اضف رد مميز','اضف رد متعدد')and not r .get (f'{m .chat .id }:addFilterR:{m .from_user .id }{hmshelp }')and not r .get (f'{m .chat .id }:addFilterR2:{m .from_user .id }{hmshelp }'):
     if not devp_pls (m .from_user .id ,m .chat .id ):
       return m .reply ('- هذا الامر لمالك البوت فقط 🖱️',quote =True )
     else :
       r .set (f'{m .chat .id }:addFilterR:{m .from_user .id }{hmshelp }',1 )
       return m .reply ('ارسل الكلمه الان',quote =True )

   if text =='مسح رد مميز'and not r .get (f'{m .chat .id }:delFilterR:{m .from_user .id }{hmshelp }'):
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الأمر يخص ( الادمن وفوق ) بس')
     else :
       r .set (f'{m .chat .id }:delFilterR:{m .from_user .id }{hmshelp }',1 )
       return m .reply (f'{k } تمام\n{k } ارسل الرد الان عشان امسحه\n',parse_mode =ParseMode .HTML )

@app .on_message (filters .text &filters .group ,group =35 )
def customrankHandler (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    channel =r .get (f'{hmshelp }:BotChannel')if r .get (f'{hmshelp }:BotChannel')else 'T4_4C'
    Thread (target =customRankFunc ,args =(c ,m ,k ,channel )).start ()

def customRankFunc (c ,m ,k ,channel ):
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
   if text =='الغاء':
     if r .get (f'{m .from_user .id }:addRank2:{m .chat .id }{hmshelp }')or r .get (f'{m .from_user .id }:addRank:{m .chat .id }{hmshelp }')or r .get (f'{m .from_user .id }:delRank:{m .chat .id }{hmshelp }'):
        m .reply (f'تم الالغاء ✅')
        r .delete (f'{m .from_user .id }:addRank:{m .chat .id }{hmshelp }')
        r .delete (f'{m .from_user .id }:delRank:{m .chat .id }{hmshelp }')
        r .delete (f'{m .from_user .id }:addRank2:{m .chat .id }{hmshelp }')

   if r .get (f'{m .from_user .id }:addRank2:{m .chat .id }{hmshelp }')and mod_pls (m .from_user .id ,m .chat .id )and len (m .text )<=20 :
     rank =r .get (f'{m .from_user .id }:addRank2:{m .chat .id }{hmshelp }')
     r .delete (f'{m .from_user .id }:addRank2:{m .chat .id }{hmshelp }')
     if rank =='مالك اساسي':
       if r .get (f'{m .chat .id }:RankGowner:{hmshelp }'):
         rrr =r .get (f'{m .chat .id }:RankGowner:{hmshelp }')
         r .srem (f'{m .chat .id }:ranklist:{hmshelp }',f'{rank }&&newr={rrr }')
         r .delete (f'{m .chat .id }:RankGowner:{hmshelp }')
       r .set (f'{m .chat .id }:RankGowner:{hmshelp }',m .text )
     if rank =='مالك':
       if r .get (f'{m .chat .id }:RankOwner:{hmshelp }'):
         rrr =r .get (f'{m .chat .id }:RankOwner:{hmshelp }')
         r .srem (f'{m .chat .id }:ranklist:{hmshelp }',f'{rank }&&newr={rrr }')
         r .delete (f'{m .chat .id }:RankOwner:{hmshelp }')
       r .set (f'{m .chat .id }:RankOwner:{hmshelp }',m .text )
     if rank =='مدير':
       if r .get (f'{m .chat .id }:RankMod:{hmshelp }'):
         rrr =r .get (f'{m .chat .id }:RankMod:{hmshelp }')
         r .srem (f'{m .chat .id }:ranklist:{hmshelp }',f'{rank }&&newr={rrr }')
         r .delete (f'{m .chat .id }:RankMod:{hmshelp }')
       r .set (f'{m .chat .id }:RankMod:{hmshelp }',m .text )
     if rank =='ادمن':
       if r .get (f'{m .chat .id }:RankAdm:{hmshelp }'):
         rrr =r .get (f'{m .chat .id }:RankAdm:{hmshelp }')
         r .srem (f'{m .chat .id }:ranklist:{hmshelp }',f'{rank }&&newr={rrr }')
         r .delete (f'{m .chat .id }:RankAdm:{hmshelp }')
       r .set (f'{m .chat .id }:RankAdm:{hmshelp }',m .text )
     if rank =='مميز':
       if r .get (f'{m .chat .id }:RankPre:{hmshelp }'):
         rrr =r .get (f'{m .chat .id }:RankPre:{hmshelp }')
         r .srem (f'{m .chat .id }:ranklist:{hmshelp }',f'{rank }&&newr={rrr }')
         r .delete (f'{m .chat .id }:RankPre:{hmshelp }')
       r .set (f'{m .chat .id }:RankPre:{hmshelp }',m .text )
     if rank =='عضو':
       if r .get (f'{m .chat .id }:RankMem:{hmshelp }'):
         rrr =r .get (f'{m .chat .id }:RankMem:{hmshelp }')
         r .srem (f'{m .chat .id }:ranklist:{hmshelp }',f'{rank }&&newr={rrr }')
         r .delete (f'{m .chat .id }:RankMem:{hmshelp }')
       r .set (f'{m .chat .id }:RankMem:{hmshelp }',m .text )
     r .sadd (f'{m .chat .id }:ranklist:{hmshelp }',f'{rank }&&newr={m .text }')
     return m .reply (f'{k } تم غيرت الرتبه الى ( {m .text } )')


   if r .get (f'{m .from_user .id }:addRank:{m .chat .id }{hmshelp }')and mod_pls (m .from_user .id ,m .chat .id ):
     r .delete (f'{m .from_user .id }:addRank:{m .chat .id }{hmshelp }')
     if not m .text in ['مالك اساسي','مالك','مدير','ادمن','مميز','عضو']:
       return m .reply (f'{k } ركز! الرتبه اللي كتبتها مو موجوده')
     else :
       r .set (f'{m .from_user .id }:addRank2:{m .chat .id }{hmshelp }',m .text ,ex =600 )
       return m .reply (f'{k } تمام، ارسل الرتبه الجديدة الان')

   if r .get (f'{m .from_user .id }:delRank:{m .chat .id }{hmshelp }')and mod_pls (m .from_user .id ,m .chat .id ):
     r .delete (f'{m .from_user .id }:delRank:{m .chat .id }{hmshelp }')
     if not m .text in ['مالك اساسي','مالك','مدير','ادمن','مميز','عضو']:
       return m .reply (f'{k } مافي رتبه زي كذا لازم تكتب الرتبه الاساسيه مثال مالك اساسي مو {m .text [:20 ]}')
     else :
       rank =m .text
       if rank =='مالك اساسي':
         rank2 =r .get (f'{m .chat .id }:RankGowner:{hmshelp }')
         r .delete (f'{m .chat .id }:RankGowner:{hmshelp }')
       if rank =='مالك':
         rank2 =r .get (f'{m .chat .id }:RankOwner:{hmshelp }')
         r .delete (f'{m .chat .id }:RankOwner:{hmshelp }')
       if rank =='مدير':
         rank2 =r .get (f'{m .chat .id }:RankMod:{hmshelp }')
         r .delete (f'{m .chat .id }:RankMod:{hmshelp }')
       if rank =='ادمن':
         rank2 =r .get (f'{m .chat .id }:RankAdm:{hmshelp }')
         r .delete (f'{m .chat .id }:RankAdm:{hmshelp }')
       if rank =='مميز':
         rank2 =r .get (f'{m .chat .id }:RankPre:{hmshelp }')
         r .delete (f'{m .chat .id }:RankPre:{hmshelp }')
       if rank =='عضو':
         rank2 =r .get (f'{m .chat .id }:RankMem:{hmshelp }')
         r .delete (f'{m .chat .id }:RankMem:{hmshelp }')
       r .srem (f'{m .chat .id }:ranklist:{hmshelp }',f'{rank }&&newr={rank2 }')
       return m .reply (f'{k } مسحت رتبه ( {rank2 } )')

   if text =='مسح الرتب':
     if not mod_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الأمر يخص ( المدير وفوق ) بس')
     else :
       if not r .smembers (f'{m .chat .id }:ranklist:{hmshelp }'):
         return m .reply (f'{k } مافيه رتب مضافة')
       else :
         m .reply (f'{k } مسحت كل الرتب المضافة')
         r .delete (f'{m .chat .id }:RankGowner:{hmshelp }')
         r .delete (f'{m .chat .id }:RankOwner:{hmshelp }')
         r .delete (f'{m .chat .id }:RankMod:{hmshelp }')
         r .delete (f'{m .chat .id }:RankAdm:{hmshelp }')
         r .delete (f'{m .chat .id }:RankPre:{hmshelp }')
         r .delete (f'{m .chat .id }:RankMem:{hmshelp }')
         return r .delete (f'{m .chat .id }:ranklist:{hmshelp }')

   if text =='قائمه الرتب'or text =='قائمة الرتب':
     if not mod_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الأمر يخص ( المدير وفوق ) بس')
     else :
       if not r .smembers (f'{m .chat .id }:ranklist:{hmshelp }'):
         return m .reply (f'{k } مافيه رتب مضافة')
       else :
         txt ='قائمة الرتب:\n'
         count =1
         for rrr in r .smembers (f'{m .chat .id }:ranklist:{hmshelp }'):
            rank =rrr .split ('&&newr=')
            txt +=f'{count }) {rank [0 ]} ~ ( {rank [1 ]} )\n'
            count +=1
         txt +='\n'
         return m .reply (txt ,disable_web_page_preview =True )

   if text =='مسح رتبه'or text =='مسح رتبة':
     if not mod_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الأمر يخص ( المدير وفوق ) بس')
     else :
       r .set (f'{m .from_user .id }:delRank:{m .chat .id }{hmshelp }',1 ,ex =600 )
       return m .reply (f'{k } ارسل اسم الرتبه اللي تبي تمسحها الان')

   if text =='تغيير رتبه'or text =='تغيير رتبة':
     if not mod_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الأمر يخص ( المدير وفوق ) بس')
     else :
       r .set (f'{m .from_user .id }:addRank:{m .chat .id }{hmshelp }',1 ,ex =600 )
       return m .reply (f'''
{k } ارسل الرتبه اللي تبي تغييرها

{k } مالك اساسي
{k } مالك
{k } مدير
{k } ادمن
{k } مميز
{k } عضو
''')

@app .on_message (filters .text &filters .group ,group =31 )
def addPluginHandler (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    Thread (target =plugin_func ,args =(c ,m ,k )).start ()

def plugin_func (c ,m ,k ):
   if not r .get (f'{m .chat .id }:enable:{hmshelp }'):
        r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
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

   if r .get (f'{m .from_user .id }:setAddP4:{m .chat .id }{hmshelp }')or r .get (f'{m .from_user .id }:setAddP:{m .chat .id }{hmshelp }')or r .get (f'{m .from_user .id }:setAddP2:{m .chat .id }{hmshelp }')or r .get (f'{m .from_user .id }:setAddP3:{m .chat .id }{hmshelp }')or r .get (f'{m .from_user .id }:setAddP4:{m .chat .id }{hmshelp }')or r .get (f'{m .from_user .id }:setDelp:{m .chat .id }{hmshelp }'):
     if text =='الغاء':
       m .reply (f'تم الالغاء ✅')
       r .delete (f'{m .from_user .id }:setAddP:{m .chat .id }{hmshelp }')
       r .delete (f'{m .from_user .id }:setAddP2:{m .chat .id }{hmshelp }')
       r .delete (f'{m .from_user .id }:setAddP3:{m .chat .id }{hmshelp }')
       r .delete (f'{m .from_user .id }:setAddP4:{m .chat .id }{hmshelp }')
       r .delete (f'{m .from_user .id }:setDelp:{m .chat .id }{hmshelp }')
       return

   if text =='اضف ميزة'or text =='اضف ميزه':
     if devp_pls (m .from_user .id ,m .chat .id ):
        r .set (f'{m .from_user .id }:setAddP:{m .chat .id }{hmshelp }',1 )
        return m .reply (f'{k } ارسل اسم الميزة الان')

   if r .get (f'{m .from_user .id }:setAddP:{m .chat .id }{hmshelp }')and devp_pls (m .from_user .id ,m .chat .id )and len (m .text .split ())==1 :
      r .delete (f'{m .from_user .id }:setAddP:{m .chat .id }{hmshelp }')
      r .set (f'{m .from_user .id }:setAddP2:{m .chat .id }{hmshelp }',m .text )
      return m .reply (f'{k } تمام، ارسل نوع الميزة الان ( صوره,فيديو,متحركه,بصمه,صوت)\n')

   if text in ['صوره','فيديو','متحركه','بصمه','صوت']and r .get (f'{m .from_user .id }:setAddP2:{m .chat .id }{hmshelp }')and devp_pls (m .from_user .id ,m .chat .id ):
      miza =r .get (f'{m .from_user .id }:setAddP2:{m .chat .id }{hmshelp }')
      r .delete (f'{m .from_user .id }:setAddP2:{m .chat .id }{hmshelp }')
      r .set (f'{m .from_user .id }:setAddP3:{m .chat .id }{hmshelp }',f'miza={miza }&&type={m .text }')
      return m .reply (f'{k } ارسل يوزر القناة الان')

   if r .get (f'{m .from_user .id }:setAddP3:{m .chat .id }{hmshelp }')and devp_pls (m .from_user .id ,m .chat .id ):
      miza =r .get (f'{m .from_user .id }:setAddP3:{m .chat .id }{hmshelp }')
      miza +=f'&&channel={m .text .replace ("@","")}'
      r .delete (f'{m .from_user .id }:setAddP3:{m .chat .id }{hmshelp }')
      r .set (f'{m .from_user .id }:setAddP4:{m .chat .id }{hmshelp }',miza )
      return m .reply (f'{k } ارسل الان ايديات الرسايل العشوائية\n{k } مثال 1 - 100')

   if r .get (f'{m .from_user .id }:setAddP4:{m .chat .id }{hmshelp }')and devp_pls (m .from_user .id ,m .chat .id ):
      miza =r .get (f'{m .from_user .id }:setAddP4:{m .chat .id }{hmshelp }')
      id1 =int (m .text .split ('-')[0 ])
      id2 =int (m .text .split ('-')[1 ])
      r .delete (f'{m .from_user .id }:setAddP4:{m .chat .id }{hmshelp }')
      miza_name =miza .split ('miza=')[1 ].split ('&&')[0 ]
      miza_type =miza .split ('&&type=')[1 ].split ('&&')[0 ]
      miza_channel =miza .split ('&&channel=')[1 ].split ('&&')[0 ]
      r .set (f'{miza_name }:customPlugin:{hmshelp }',f'type={miza_type }&&channel={miza_channel }&&random={id1 }_{id2 }')
      r .sadd (f'customPlugins:{hmshelp }',miza_name )
      return m .reply (f'{k } تم ضفت الميزة ( {miza_name } )\n{k } نوع الميزة {miza_type }\n{k } قناة الميزة ( @{miza_channel } )')

   if text =='مسح ميزة'or text =='مسح ميزه':
     if devp_pls (m .from_user .id ,m .chat .id ):
        r .set (f'{m .from_user .id }:setDelp:{m .chat .id }{hmshelp }',1 )
        return m .reply (f'{k } ارسل اسم الميزة الان')

   if r .get (f'{m .from_user .id }:setDelp:{m .chat .id }{hmshelp }')and devp_pls (m .from_user .id ,m .chat .id ):
     if not r .get (f'{m .text }:customPlugin:{hmshelp }'):
       r .delete (f'{m .from_user .id }:setDelp:{m .chat .id }{hmshelp }')
       return m .reply (f'{k } مافي ميزة بهالأسم')
     else :
       r .srem (f'customPlugins:{hmshelp }',m .text )
       r .delete (f'{m .text }:customPlugin:{hmshelp }')
       r .delete (f'{m .from_user .id }:setDelp:{m .chat .id }{hmshelp }')
       r .delete (f'{m .text }:customPluginD:{hmshelp }{m .chat .id }')
       return m .reply (f'{k } الميزة ( {m .text } ) مسحتها .')

   if text =='المميزات المضافه':
     if devp_pls (m .from_user .id ,m .chat .id ):
       if not r .smembers (f'customPlugins:{hmshelp }'):
         return m .reply (f'{k } مافي ولا ميزة مضافة')
       else :
         text ='قائمة المميزات المضافه :\n\n\n'
         count =1
         for miza in r .smembers (f'customPlugins:{hmshelp }'):
            text +=f'{count }- {miza } » ميزة\n'
            count +=1
         text +='\n'
         return m .reply (text )

   if r .get (f'{m .text }:customPlugin:{hmshelp }'):
      if r .get (f'{m .text }:customPluginD:{hmshelp }{m .chat .id }'):
         return
      else :
         miza =r .get (f'{m .text }:customPlugin:{hmshelp }')
         type =miza .split ('type=')[1 ].split ('&&')[0 ]
         channel =miza .split ('&&channel=')[1 ].split ('&&')[0 ]
         random1 =int (miza .split ('&&random=')[1 ].split ('_')[0 ])
         random2 =int (miza .split ('&&random=')[1 ].split ('_')[1 ])
         rand =random .randint (random1 ,random2 )
         if type =='صوره':
            m .reply_photo (f'https://t.me/{channel }/{rand }', caption=jk_photo_caption())

         if type =='فيديو':
            m .reply_video (f'https://t.me/{channel }/{rand }')

         if type =='متحركه':
            m .reply_animation (f'https://t.me/{channel }/{rand }')

         if type =='بصمه':
            m .reply_voice (f'https://t.me/{channel }/{rand }')

         if type =='صوت':
            m .reply_audio (f'https://t.me/{channel }/{rand }')

   if text .startswith ('تعطيل ')and len (text .split ())==2 :
      miza =text .split ()[1 ]
      if r .get (f'{miza }:customPlugin:{hmshelp }'):
        if not owner_pls (m .from_user .id ,m .chat .id ):
          return m .reply (f'{k } هذا الامر يخص ( المالك وفوق ) بس')
        else :
          if r .get (f'{miza }:customPluginD:{hmshelp }{m .chat .id }'):
            return m .reply (f'تم تعطيل ميزة {miza }')
          else :
            r .set (f'{miza }:customPluginD:{hmshelp }{m .chat .id }',1 )
            return m .reply (f'من「 {m .from_user .mention } 」\n{k } تم عطلت ميزة {miza }\n')

   if text .startswith ('تفعيل ')and len (text .split ())==2 :
      miza =text .split ()[1 ]
      if r .get (f'{miza }:customPlugin:{hmshelp }'):
        if not owner_pls (m .from_user .id ,m .chat .id ):
          return m .reply (f'{k } هذا الامر يخص ( المالك وفوق ) بس')
        else :
          if not r .get (f'{miza }:customPluginD:{hmshelp }{m .chat .id }'):
            return m .reply (f'تم فتح ميزة {miza }')
          else :
            r .delete (f'{miza }:customPluginD:{hmshelp }{m .chat .id }')
            return m .reply (f'من「 {m .from_user .mention } 」\n{k } تم فعلت ميزة {miza }\n')

@app .on_message (filters .text &filters .group ,group =13 )
def delRanksHandler (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    Thread (target =del_ranks_func ,args =(c ,m ,k )).start ()

def del_ranks_func (c ,m ,k ):
   if not r .get (f'{m .chat .id }:enable:{hmshelp }'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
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
   if isLockCommand (m .from_user .id ,m .chat .id ,text ):return
   id =m .from_user .id
   cid =m .chat .id
   demoted ='''{} تم {}
{} مسحت ( {} ) من {}

'''
   if text =='مسح قائمه المطورين':
      if not devp_pls (id ,cid ):
        return m .reply (f'{k } هذا الامر يخص ( المطورين ) بس')
      else :
        if not r .smembers (f'{hmshelp }DEV2'):
          return m .reply (f'{k } مافيه قائمة المطورين الثانويين')
        else :
          count =0
          for dev2 in r .smembers (f'{hmshelp }DEV2'):
             r .srem (f'{hmshelp }DEV2',int (dev2 ))
             r .delete (f'{int (dev2 )}:rankDEV2:{hmshelp }')
             count +=1
          m .reply (demoted .format (k ,get_rank (id ,cid ),k ,count ,'قائمة Dev'))

   if text =='مسح قائمه المطورين الثانويين':
      if not dev2_pls (id ,cid ):
        return m .reply (f'{k } هذا الأمر يخص ( المطورين الثانويين وفوق ) بس')
      else :
        if not r .smembers (f'{hmshelp }DEV'):
          return m .reply (f'{k } مافيه قائمة مطورين ثانويين')
        else :
          count =0
          for dev in r .smembers (f'{hmshelp }DEV'):
             r .srem (f'{hmshelp }DEV',int (dev ))
             r .delete (f'{int (dev )}:rankDEV:{hmshelp }')
             count +=1
          m .reply (demoted .format (k ,get_rank (id ,cid ),k ,count ,'قائمة MY'))

   if text =='مسح المالكين الاساسيين':
      if not dev_pls (id ,cid ):
        return m .reply (f'{k } هذا الامر يخص ( مالك الجروب وفوق) بس')
      else :
        if not r .smembers (f'{cid }:listGOWNER:{hmshelp }'):
          return m .reply (f'{k } مافيه مالكين اساسيين')
        else :
          count =0
          for gowner in r .smembers (f'{cid }:listGOWNER:{hmshelp }'):
             r .srem (f'{cid }:listGOWNER:{hmshelp }',int (gowner ))
             r .delete (f'{cid }:rankGOWNER:{int (gowner )}{hmshelp }')
             count +=1
          m .reply (demoted .format (k ,get_rank (id ,cid ),k ,count ,'المالكين الاساسيين'))

   if text =='مسح المالكين':
      if not gowner_pls (id ,cid ):
        return m .reply (f'{k } هذا الأمر يخص ( المالك الاساسي وفوق ) بس')
      else :
        if not r .smembers (f'{cid }:listOWNER:{hmshelp }'):
          return m .reply (f'{k } مافيه مالكين ')
        else :
          count =0
          for owner in r .smembers (f'{cid }:listOWNER:{hmshelp }'):
             r .srem (f'{cid }:listOWNER:{hmshelp }',int (owner ))
             r .delete (f'{cid }:rankOWNER:{int (owner )}{hmshelp }')
             count +=1
          m .reply (demoted .format (k ,get_rank (id ,cid ),k ,count ,'المالكين'))

   if text =='مسح المدراء':
      if not owner_pls (id ,cid ):
        return m .reply (f'{k } هذا الأمر يخص ( المالك وفوق ) بس')
      else :
        if not r .smembers (f'{cid }:listMOD:{hmshelp }'):
          return m .reply (f'{k } مافيه مدراء')
        else :
          count =0
          for MOD in r .smembers (f'{cid }:listMOD:{hmshelp }'):
             r .srem (f'{cid }:listMOD:{hmshelp }',int (MOD ))
             r .delete (f'{cid }:rankMOD:{int (MOD )}{hmshelp }')
             count +=1
          m .reply (demoted .format (k ,get_rank (id ,cid ),k ,count ,'المدراء'))

   if text =='مسح الادمنيه'or text =='مسح الادمن':
      if not mod_pls (id ,cid ):
        return m .reply (f'{k } هذا الأمر يخص ( المدير وفوق ) بس')
      else :
        if not r .smembers (f'{cid }:listADMIN:{hmshelp }'):
          return m .reply (f'{k } مافيه ادمن')
        else :
          count =0
          for ADM in r .smembers (f'{cid }:listADMIN:{hmshelp }'):
             r .srem (f'{cid }:listADMIN:{hmshelp }',int (ADM ))
             r .delete (f'{cid }:rankADMIN:{int (ADM )}{hmshelp }')
             count +=1
          m .reply (demoted .format (k ,get_rank (id ,cid ),k ,count ,'الادمن'))

   if text =='مسح المميزين':
      if not mod_pls (id ,cid ):
        return m .reply (f'{k } هذا الأمر يخص ( المدير وفوق ) بس')
      else :
        if not r .smembers (f'{cid }:listPRE:{hmshelp }'):
          return m .reply (f'{k } مافيه مميزين')
        else :
          count =0
          for MOD in r .smembers (f'{cid }:listPRE:{hmshelp }'):
             r .srem (f'{cid }:listPRE:{hmshelp }',int (MOD ))
             r .delete (f'{cid }:rankPRE:{int (MOD )}{hmshelp }')
             count +=1
          m .reply (demoted .format (k ,get_rank (id ,cid ),k ,count ,'المميزين'))

   if text =='مسح المكتومين':
      if not mod_pls (id ,cid ):
        return m .reply (f'{k } هذا الأمر يخص ( المدير وفوق ) بس')
      else :
        if not r .smembers (f'{cid }:listMUTE:{hmshelp }'):
          return m .reply (f'{k } مافيه مكتومين')
        else :
          count =0
          for MOD in r .smembers (f'{cid }:listMUTE:{hmshelp }'):
             try :
               mod =int (MOD )
             except :
               mod =MOD
             r .srem (f'{cid }:listMUTE:{hmshelp }',mod )
             r .delete (f'{mod }:mute:{cid }{hmshelp }')
             try :jk_lift_restrict (c ,cid ,mod )
             except Exception :pass
             count +=1
          m .reply ('تم مسح قائمة المكتومين')

   if text =='مسح المكتومين عام':
      if not dev_pls (id ,cid ):
        return m .reply (f'{k } هذا الامر يخص ( المالكين وفوق ) بس')
      else :
        if not r .smembers (f'listMUTE:{hmshelp }'):
          return m .reply (f'{k } مافيه مكتومين عام')
        else :
          count =0
          for MOD in r .smembers (f'listMUTE:{hmshelp }'):
             r .srem (f'listMUTE:{hmshelp }',int (MOD ))
             r .delete (f'{int (MOD )}:mute:{hmshelp }')
             count +=1
          m .reply (demoted .format (k ,get_rank (id ,cid ),k ,count ,'المكتومين عام'))

   if text =='مسح المحظورين عام':
      if not dev_pls (id ,cid ):
        return m .reply (f'{k } هذا الامر يخص ( المالكين وفوق ) بس')
      else :
        if not r .smembers (f'listGBAN:{hmshelp }'):
          return m .reply (f'{k } مافيه حمير محظورين')
        else :
          count =0
          for MOD in r .smembers (f'listGBAN:{hmshelp }'):
             r .srem (f'listGBAN:{hmshelp }',int (MOD ))
             r .delete (f'{int (MOD )}:gban:{hmshelp }')
             count +=1
          m .reply (demoted .format (k ,get_rank (id ,cid ),k ,count ,'الحمير المحظورين عام'))

@app .on_message (filters .text &filters .group ,group =34 )
def funHandler (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    channel =r .get (f'{hmshelp }:BotChannel')if r .get (f'{hmshelp }:BotChannel')else 'T4_4C'
    text = (m.text or '').strip()
    try:
        bot_name = (get_bot_name() or '').strip()
        for prefix in (bot_name, '@' + bot_name.lstrip('@')) if bot_name else ():
            if text.startswith(prefix + ' '):
                text = text[len(prefix):].strip()
                break
    except Exception:
        pass
    if text in ('تف', 'تفل'):
        direct_spit = globals().get('jk26_spit_direct_handler')
        if callable(direct_spit) and direct_spit(c, m):
            return
        funFunc(c, m, k, channel)
        m.stop_propagation()
        return
    Thread (target =funFunc ,args =(c ,m ,k ,channel )).start ()
