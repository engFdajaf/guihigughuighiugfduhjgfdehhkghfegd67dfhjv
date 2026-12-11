# -*- coding: utf-8 -*-
"""Mute, whisper and private-message handlers. Generated from the supplied bot source; loaded in manifest order."""

def mute_func (c ,m ,k ):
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

   if text =='كتم'and m .reply_to_message and m .reply_to_message .from_user :
        id =m .reply_to_message .from_user .id
        mention =m .reply_to_message .from_user .mention
        if not admin_pls (m .from_user .id ,m .chat .id ):
           return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
        if id ==m .from_user .id :
           return m .reply ('لا يمكنك تنفيذ هذا الامر على نفسك 🎸')
        if admin_pls (id ,m .chat .id ):
           rank =get_rank (id ,m .chat .id )
           return m .reply (f'{k } لا يمكنني كتم {rank } 🎸')
        if r .get (f'{id }:mute:{m .chat .id }{hmshelp }'):
          return m .reply (f'المستخدم مكتوم من قبل')
        else :
          r .set (f'{id }:mute:{m .chat .id }{hmshelp }',1 )
          r .sadd (f'{m .chat .id }:listMUTE:{hmshelp }',id )
          return m .reply (f'تم كتم المستخدم بنجاح ✅')

   if re .match ("^كتم عام (.*?)$",text )and len (text .split ())==3 :
      if not '@'in text and not re .findall ('[0-9]+',text ):
          return
      if not dev_pls (m .from_user .id ,m .chat .id ):
           return m .reply (f'{k } هذا الامر يخص ( المطور وفوق ) بس')
      user =text .split ()[2 ]
      try :
        id =int (user )
      except :
        id =user .replace ('@','')
      try :
         get =c .get_chat (user )
         mention =f'[{get .first_name }](tg://user?id={get .id })'
         id =get .id
      except :
         return m .reply (f'{k } مافيه يوزر كذا')
      if dev_pls (id ,m .chat .id ):
         rank =get_rank (id ,m .chat .id )
         return m .reply (f'{k } لا يمكنني كتم {rank } 🎸')
      if r .get (f'{id }:mute:{hmshelp }'):
          return m .reply (f'المستخدم مكتوم عام من قبل')
      else :
          r .set (f'{id }:mute:{hmshelp }',1 )
          r .sadd (f'listMUTE:{hmshelp }',id )
          return m .reply (f'تم كتم المستخدم عام بنجاح ✅')

   if re .match ("^تحذير (.*)?$",text )or (text =='تحذير'and m .reply_to_message ):
       if not mod_pls (m .from_user .id ,m .chat .id ):
           return m .reply (f"{k } هذا الأمر يخص (المدير وفوق) فقط")

       if m .reply_to_message :
           warned_user =m .reply_to_message .from_user
       else :
           parts =text .split ()
           if len (parts )<2 :
               return m .reply ("حدد المستخدم بالرد أو بيوزر/آيدي")
           identifier =parts [1 ]
           try :
               warned_user =c .get_chat (identifier )
           except :
               return m .reply ("لم أتمكن من العثور على المستخدم")

       user_id =warned_user .id
       mention =f"[{warned_user .first_name }](tg://user?id={user_id })"

       if mod_pls (user_id ,m .chat .id ):
           rank =get_rank (user_id ,m .chat .id )
           return m .reply (f"{k } لا يمكن تحذير {rank }.")

       key_warn =f"{m .chat .id }:{user_id }:warns:{hmshelp }"
       warns =int (r .get (key_warn )or 0 )+1
       r .set (key_warn ,warns )

       if warns >=3 :
           if not mod_pls (user_id ,m .chat .id ):
               r .set (f'{user_id }:mute:{m .chat .id }{hmshelp }',1 )
               r .sadd (f'{m .chat .id }:listMUTE:{hmshelp }',user_id )
               keyboard =InlineKeyboardMarkup ([[InlineKeyboardButton ("إلغاء الكتم",callback_data =f'unmute_{user_id }')]])
               return m .reply (
               f"{mention }\n{k } تم كتمه بسبب تراكم 3 تحذيرات",
               reply_markup =keyboard
               )

       keyboard =InlineKeyboardMarkup ([[InlineKeyboardButton ("مسح التحذيرات",callback_data =f'clear_warns_{user_id }')]])
       return m .reply (
       f"⚠️ {mention }\n{k } تم تحذيره\nعدد التحذيرات: {warns }/3",
       reply_markup =keyboard
       )

   if re .match ("^كتم (.*?)$",text )and len (text .split ())==2 :
      if not '@'in text and not re .findall ('[0-9]+',text ):
          return
      if not admin_pls (m .from_user .id ,m .chat .id ):
         return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
      user =text .split ()[1 ]
      try :
        id =int (user )
      except :
        id =user .replace ('@','')
      try :
         get =c .get_chat (user )
         mention =f'[{get .first_name }](tg://user?id={get .id })'
         id =get .id
      except :
         return m .reply (f'{k } مافيه يوزر كذا')
      if id ==m .from_user .id :
        return m .reply ('لا يمكنك تنفيذ هذا الامر على نفسك 🎸')
      if r .get (f'{id }:mute:{m .chat .id }{hmshelp }'):
         return m .reply (f'المستخدم مكتوم من قبل')
      if admin_pls (id ,m .chat .id ):
         rank =get_rank (id ,m .chat .id )
         return m .reply (f'{k } لا يمكنني كتم {rank } 🎸')
      r .set (f'{id }:mute:{m .chat .id }{hmshelp }',1 )
      r .sadd (f'{m .chat .id }:listMUTE:{hmshelp }',id )
      return m .reply (f'تم كتم المستخدم بنجاح ✅')

   if text =='الغاء الكتم'and m .reply_to_message and m .reply_to_message .from_user :
        id =m .reply_to_message .from_user .id
        mention =m .reply_to_message .from_user .mention
        if not admin_pls (m .from_user .id ,m .chat .id ):
           return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
        if not r .get (f'{id }:mute:{m .chat .id }{hmshelp }'):
          return m .reply (f'المستخدم مو مكتوم')
        else :
          r .delete (f'{id }:mute:{m .chat .id }{hmshelp }')
          r .srem (f'{m .chat .id }:listMUTE:{hmshelp }',id )
          try :jk_lift_restrict (c ,m .chat .id ,id )
          except Exception :pass
          return m .reply (f'تم الغاء الكتم بواسطة {m .from_user .mention }')

   if re .match ("^مسح تحذيرات (.*)?$",text )or (text =='مسح تحذيرات'and m .reply_to_message ):
      if not admin_pls (m .from_user .id ,m .chat .id ):
          return m .reply (f"{k } هذا الأمر يخص (الادمن وفوق) فقط")

      if m .reply_to_message :
          target_user =m .reply_to_message .from_user
      else :
          parts =text .split ()
          if len (parts )<2 :
              return m .reply ("حدد المستخدم بالرد أو بيوزر/آيدي")
          try :
              target_user =c .get_chat (parts [1 ])
          except :
              return m .reply ("لم أتمكن من العثور على المستخدم")

      r .delete (f"{m .chat .id }:{target_user .id }:warns:{hmshelp }")
      return m .reply (f"✅ تم مسح تحذيرات {target_user .mention }")

   if re .match ("^الغاء الكتم العام (.*?)$",text )and len (text .split ())==4 :
      if not '@'in text and not re .findall ('[0-9]+',text ):
          return
      if not dev_pls (m .from_user .id ,m .chat .id ):
           return m .reply (f'{k } هذا الأمر يخص ( المطور الثانوي وفوق ) بس')
      user =text .split ()[3 ]
      try :
        id =int (user )
      except :
        id =user .replace ('@','')
      try :
         get =c .get_chat (user )
         mention =f'[{get .first_name }](tg://user?id={get .id })'
         id =get .id
      except :
         id =re .findall ('[0-9]+',text )[0 ]if re .findall ('[0-9]+',text )else None
         if not id :return m .reply (f"{k } مافيه مستخدم كذا")
         mention =f'[{id }](tg://user?id={id })'
      if not r .get (f'{id }:mute:{hmshelp }'):
          return m .reply (f'المستخدم مو مكتوم عام')
      else :
          r .delete (f'{id }:mute:{hmshelp }')
          r .srem (f'listMUTE:{hmshelp }',id )
          return m .reply (f'تم الغاء الكتم العام بواسطة {m .from_user .mention }')

   if re .match ("^الغاء الكتم (.*?)$",text )and len (text .split ())==3 :
      if not '@'in text and not re .findall ('[0-9]+',text ):
          return
      if not admin_pls (m .from_user .id ,m .chat .id ):
         return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
      user =text .split ()[2 ]
      try :
        id =int (user )
      except :
        id =user .replace ('@','')
      try :
         get =c .get_chat (user )
         mention =f'[{get .first_name }](tg://user?id={get .id })'
         id =get .id
      except :
         id =re .findall ('[0-9]+',text )[0 ]if re .findall ('[0-9]+',text )else None
         if not id :return m .reply (f"{k } مافيه مستخدم كذا")
         mention =f'[{id }](tg://user?id={id })'
      if not r .get (f'{id }:mute:{m .chat .id }{hmshelp }'):
         return m .reply (f'المستخدم مو مكتوم')
      r .delete (f'{id }:mute:{m .chat .id }{hmshelp }')
      r .srem (f'{m .chat .id }:listMUTE:{hmshelp }',id )
      try :jk_lift_restrict (c ,m .chat .id ,id )
      except Exception :pass
      return m .reply (f'تم الغاء الكتم بواسطة {m .from_user .mention }')

   if re .match ("^حظر عام (.*?)$",text )and len (text .split ())==3 :
      if not '@'in text and not re .findall ('[0-9]+',text ):
          return
      if not dev_pls (m .from_user .id ,m .chat .id ):
           return m .reply (f'{k } هذا الامر يخص ( المطور وفوق ) بس')
      user =text .split ()[2 ]
      try :
        id =int (user )
      except :
        id =user .replace ('@','')
      try :
         get =c .get_chat (user )
         mention =f'[{get .first_name }](tg://user?id={get .id })'
         id =get .id
      except :
         return m .reply (f'{k } مافيه يوزر كذا')
      if dev_pls (id ,m .chat .id ):
         rank =get_rank (id ,m .chat .id )
         return m .reply (f'{k } لا يمكنني حظر {rank } 🎸')
      if r .get (f'{id }:gban:{hmshelp }'):
          return m .reply (f'{k } المستخدم محظور عام من قبل')
      r .set (f'{id }:gban:{hmshelp }',1 )
      r .sadd (f'listGBAN:{hmshelp }',id )
      try :
          c .ban_chat_member (m .chat .id ,id )
          return m .reply (f'{k } تم حظر المستخدم عام وحظره من الجروب بنجاح ✅')
      except Exception :
          return m .reply (f'{k } تم تسجيل الحظر العام، لكن البوت لا يملك صلاحية حظر الأعضاء في هذا الجروب ⚠️')

   if re .match ("^حظر عام من الالعاب (.*?)$",text )and len (text .split ())==5 :
      if not '@'in text and not re .findall ('[0-9]+',text ):
          return
      if not dev_pls (m .from_user .id ,m .chat .id ):
           return m .reply (f'{k } هذا الأمر يخص ( المطور الثانوي وفوق ) بس')
      user =text .split ()[4 ]
      try :
        id =int (user )
      except :
        id =user .replace ('@','')
      try :
         get =c .get_chat (user )
         mention =f'[{get .first_name }](tg://user?id={get .id })'
         id =get .id
      except :
         return m .reply (f'{k } مافيه يوزر كذا')
      if dev_pls (id ,m .chat .id ):
         rank =get_rank (id ,m .chat .id )
         return m .reply (f'{k } لا يمكنني حظر {rank } 🎸')
      if r .get (f'{id }:gbangames:{hmshelp }'):
          return m .reply (f'{k } الحمارالمستخدم محظور من الالعاب من قبل')
      else :
          r .set (f'{id }:gbangames:{hmshelp }',1 )
          r .sadd (f'listGBANGAMES:{hmshelp }',id )
          r .delete (f'{id }:Floos')
          r .srem ("BankList",id )
          return m .reply (f'{k } الحمارتم حظر المستخدم من الالعاب بنجاح ✅')

   if re .match ("^الغاء الحظر العام من الالعاب (.*?)$",text )and len (text .split ())==6 :
      if not '@'in text and not re .findall ('[0-9]+',text ):
          return
      if not dev_pls (m .from_user .id ,m .chat .id ):
           return m .reply (f'{k } هذا الأمر يخص ( المطور الثانوي وفوق ) بس')
      user =text .split ()[5 ]
      try :
        id =int (user )
      except :
        id =user .replace ('@','')
      try :
         get =c .get_chat (user )
         mention =f'[{get .first_name }](tg://user?id={get .id })'
         id =get .id
      except :
         id =re .findall ('[0-9]+',text )[0 ]if re .findall ('[0-9]+',text )else None
         if not id :return m .reply (f"{k } مافيه مستخدم كذا")
         mention =f'[{id }](tg://user?id={id })'
      if not r .get (f'{id }:gbangames:{hmshelp }'):
          return m .reply (f'المستخدم مو محظور من الالعاب')
      else :
          r .delete (f'{id }:gbangames:{hmshelp }')
          r .srem (f'listGBANGAMES:{hmshelp }',id )
          return m .reply (f'「 {mention } 」\n{k } لغيت حظره من الالعاب عام\n')

   if re .match ("^الغاء الحظر العام (.*?)$",text )and len (text .split ())==4 :
      if not '@'in text and not re .findall ('[0-9]+',text ):
          return
      if not dev_pls (m .from_user .id ,m .chat .id ):
           return m .reply (f'{k } هذا الأمر يخص ( المطور الثانوي وفوق ) بس')
      user =text .split ()[3 ]
      try :
        id =int (user )
      except :
        id =user .replace ('@','')
      try :
         get =c .get_chat (user )
         mention =f'[{get .first_name }](tg://user?id={get .id })'
         id =get .id
      except :
         id =re .findall ('[0-9]+',text )[0 ]if re .findall ('[0-9]+',text )else None
         if not id :return m .reply (f"{k } مافيه مستخدم كذا")
         mention =f'[{id }](tg://user?id={id })'
      if not r .get (f'{id }:gban:{hmshelp }'):
          return m .reply (f'المستخدم مو محظور عام')
      else :
          r .delete (f'{id }:gban:{hmshelp }')
          r .srem (f'listGBAN:{hmshelp }',id )
          return m .reply (f'تم الغاء الحظر العام بواسطة {m .from_user .mention }')

@app .on_message (filters .group ,group =15 )
def muteResponse (c ,m ):
    if m .from_user and r .get (f'{m .from_user .id }:gban:{hmshelp }'):
        try : c .ban_chat_member (m .chat .id ,m .from_user .id )
        except Exception :
            try : m .delete ()
            except Exception : pass
        m .stop_propagation ()
        return
    del_formutes (c ,m )

def del_formutes (c ,m ):
   if r .get (f'{m .from_user .id }:gban:{hmshelp }'):
     try :
        m .chat .ban_member (m .from_user .id )
     except :
        try : m .delete ()
        except : pass
     return
   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }')or r .get (f'{m .from_user .id }:mute:{hmshelp }'):
     try :
       m .delete ()
     except FloodWait as x :
       time .sleep (x .value )
     except Exception :
       pass

@app .on_message (filters .text &filters .group ,group =16 )
def mutesHandlerG (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    Thread (target =mute_funcg ,args =(c ,m ,k )).start ()

def mute_funcg (c ,m ,k ):
   if not r .get (f'{m .chat .id }:enable:{hmshelp }'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
   if m .from_user and r .get (f'{m .from_user .id }:gban:{hmshelp }'):
      try : c .ban_chat_member (m .chat .id ,m .from_user .id )
      except Exception :
         try : m .delete ()
         except Exception : pass
      return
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

   if text =='كتم عام'and m .reply_to_message and m .reply_to_message .from_user :
        if not dev_pls (m .from_user .id ,m .chat .id ):
          return m .reply (f'{k } هذا الأمر يخص ( المطور الثانوي وفوق ) بس')
        id =m .reply_to_message .from_user .id
        mention =m .reply_to_message .from_user .mention
        if dev_pls (id ,m .chat .id ):
           rank =get_rank (id ,m .chat .id )
           return m .reply (f'{k } لا يمكنني كتم {rank } 🎸')
        if r .get (f'{id }:mute:{hmshelp }'):
          return m .reply (f'المستخدم مكتوم عام من قبل')
        else :
          r .set (f'{id }:mute:{hmshelp }',1 )
          r .sadd (f'listMUTE:{hmshelp }',id )
          return m .reply (f'تم كتم المستخدم عام بنجاح ✅')

   if text =='حظر عام'and m .reply_to_message and m .reply_to_message .from_user :
        if not dev_pls (m .from_user .id ,m .chat .id ):
          return m .reply (f'{k } هذا الأمر يخص ( المطور الثانوي وفوق ) بس')
        id =m .reply_to_message .from_user .id
        mention =m .reply_to_message .from_user .mention
        if dev_pls (id ,m .chat .id ):
           rank =get_rank (id ,m .chat .id )
           return m .reply (f'{k } لا يمكنني حظر {rank } 🎸')
        if r .get (f'{id }:gban:{hmshelp }'):
          return m .reply (f'{k } المستخدم محظور عام من قبل')
        r .set (f'{id }:gban:{hmshelp }',1 )
        r .sadd (f'listGBAN:{hmshelp }',id )
        try :
          c .ban_chat_member (m .chat .id ,id )
          return m .reply (f'{k } تم حظر المستخدم عام وحظره من الجروب بنجاح ✅')
        except Exception :
          return m .reply (f'{k } تم تسجيل الحظر العام، لكن البوت لا يملك صلاحية حظر الأعضاء في هذا الجروب ⚠️')

   if text =='حظر عام من الالعاب'and m .reply_to_message and m .reply_to_message .from_user :
        if not dev_pls (m .from_user .id ,m .chat .id ):
          return m .reply (f'{k } هذا الامر يخص ( المطور وفوق ) بس')
        id =m .reply_to_message .from_user .id
        mention =m .reply_to_message .from_user .mention
        if dev_pls (id ,m .chat .id ):
           rank =get_rank (id ,m .chat .id )
           return m .reply (f'{k } لا يمكنني حظر {rank } 🎸')
        if r .get (f'{id }:gbangames:{hmshelp }'):
          return m .reply (f'{k } الحمارالمستخدم محظور من الالعاب من قبل')
        else :
          r .set (f'{id }:gbangames:{hmshelp }',1 )
          r .sadd (f'listGBANGAMES:{hmshelp }',id )
          r .delete (f'{id }:Floos')
          r .srem ("BankList",id )
          return m .reply (f'{k } الحمارتم حظر المستخدم من الالعاب بنجاح ✅')

   if text =='الغاء الكتم العام'and m .reply_to_message and m .reply_to_message .from_user :
        if not dev_pls (m .from_user .id ,m .chat .id ):
          return m .reply (f'{k } هذا الامر يخص ( المطور وفوق ) بس')
        id =m .reply_to_message .from_user .id
        mention =m .reply_to_message .from_user .mention
        if dev_pls (id ,m .chat .id ):
           rank =get_rank (id ,m .chat .id )
           return m .reply (f'{k } لا يمكنني كتم {rank } 🎸')
        if not r .get (f'{id }:mute:{hmshelp }'):
          return m .reply (f'المستخدم مو مكتوم عام')
        else :
          r .delete (f'{id }:mute:{hmshelp }')
          r .srem (f'listMUTE:{hmshelp }',id )
          return m .reply (f'تم الغاء الكتم العام بواسطة {m .from_user .mention }')

   if text =='الغاء الحظر العام من الالعاب'and m .reply_to_message and m .reply_to_message .from_user :
        if not dev_pls (m .from_user .id ,m .chat .id ):
          return m .reply (f'{k } هذا الأمر يخص ( المطور الثانوي وفوق ) بس')
        id =m .reply_to_message .from_user .id
        mention =m .reply_to_message .from_user .mention
        if dev_pls (id ,m .chat .id ):
           rank =get_rank (id ,m .chat .id )
           return m .reply (f'{k } لا يمكنني كتم {rank } 🎸')
        if not r .get (f'{id }:gbangames:{hmshelp }'):
          return m .reply (f'المستخدم مو محظور من الالعاب')
        else :
          r .delete (f'{id }:gbangames:{hmshelp }')
          r .srem (f'listGBANGAMES:{hmshelp }',id )
          return m .reply (f'「 {mention } 」\n{k } لغيت حظره من الالعاب\n')

   if text =='الغاء الحظر العام'and m .reply_to_message and m .reply_to_message .from_user :
        if not dev_pls (m .from_user .id ,m .chat .id ):
          return m .reply (f'{k } هذا الأمر يخص ( المطور الثانوي وفوق ) بس')
        id =m .reply_to_message .from_user .id
        mention =m .reply_to_message .from_user .mention
        if dev_pls (id ,m .chat .id ):
           rank =get_rank (id ,m .chat .id )
           return m .reply (f'{k } لا يمكنني كتم {rank } 🎸')
        if not r .get (f'{id }:gban:{hmshelp }'):
          return m .reply (f'المستخدم مو محظور عام')
        else :
          r .delete (f'{id }:gban:{hmshelp }')
          r .srem (f'listGBAN:{hmshelp }',id )
          return m .reply (f'تم الغاء الحظر العام بواسطة {m .from_user .mention }')

try :
    import psutil
except Exception :
    pass

try :
    import cpuinfo
except Exception :
    pass

def get_size (bytes ,suffix ="B"):
    """
    Scale bytes to its proper format
    e.g:
        1253656 => '1.20MB'
        1253656678 => '1.17GB'
    """
    factor =1024
    for unit in ["","K","M","G","T","P"]:
        if bytes <factor :
            return f"{bytes :.2f}{unit }{suffix }"
        bytes /=factor

async def on_send_hmsa (c :Client ,m :Message ):
   id =m .text .split ("hmsa")[1 ]
   if not wsdb .get (id ):
      return await m .reply ("رابط الهمسة غلط")
   else :
      get =wsdb .get (id )
      if m .from_user .id !=get ["from"]:
         return await m .reply ("انت لم ترسل اهمس بالجروب")
      else :
         getUser =await c .get_users (get ["to"])
         wsdb .set (f"hmsa-{m .from_user .id }",get )
         return await m .reply (f"ارسل همستك الموجهة الى [ {getUser .mention } ] ")

@app .on_message (filters .regex ("^/start openhms")&filters .private ,group =1999 )
async def open_hms (c :Client ,m :Message ):
   id =m .text .split ("openhms")[1 ]
   if not wsdb .get (f"hms-{id }"):
      return await m .reply ("رابط الهمسة غلط")
   else :
      data =wsdb .get (f"hms-{id }")
      caption =data .get ("caption",None )
      file =data .get ("file",None )
      to =data ["to"]
      sender =data ["from"]


      try:
         is_bot_developer = dev_pls(m.from_user.id, m.chat.id)
      except Exception:
         is_bot_developer = False
      if m .from_user .id !=to and m .from_user .id !=sender and m .from_user .id !=PROGRAMMER_ID and not is_bot_developer:
         try :
            await c .send_message (
            m .from_user .id ,
            "الهمسه مش ليك يعسل انت بتحب تحشر نفسك في الي مالكش فيه 😂♥"
            )
         except :pass


         try :
            await c .send_message (
            to ,
            f"حاول شخص ملقوف فتح الهمسة الخاصة بك 😱\n\n👤 الملقوف : [{m .from_user .first_name }](tg://user?id={m .from_user .id })",
            parse_mode ="markdown"
            )
         except :pass

         try :
            await c .send_message (
            sender ,
            f"حاول شخص ملقوف فتح الهمسة التي قمت بإرسالها\n\n👤 الملقوف : [{m .from_user .first_name }](tg://user?id={m .from_user .id })",
            parse_mode ="markdown"
            )
         except :pass

         return

      if file :
         try :
            await c .send_cached_media (
            chat_id =m .chat .id ,
            file_id =file ,
            caption =caption or "هذه هي الهمسة"
            )
         except :
            await m .reply ("⚠️ فشل في إرسال الميديا، تأكد أن الميديا لا تزال صالحة.")
      else :
         return await c .send_message (
         m .chat .id ,
         data ["text"],
         protect_content =True
         )

async def sleep_and_delete (client ,chat_id ,message ):
    await asyncio .sleep (60 )
    await client .delete_messages (chat_id ,message_ids =message .message_id )

@app .on_message (filters .private ,group =-2016 )
async def to_send (c :Client ,m :Message ):
   if m .text and re .match ("^/start hmsa",m .text ):
      return await on_send_hmsa (c ,m )
   k =r .get (f'{hmshelp }:botkey')
   if r .get (f'{m .chat .id }:pvBroadcast:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
      r .delete (f'{m .chat .id }:pvBroadcast:{m .from_user .id }{hmshelp }')
      if m .text and m .text =='الغاء':
         return await m .reply (f"تم الالغاء ✅")
      users =r .smembers (f'{hmshelp }:UsersList')
      count =0
      failed =0
      rep =await m .reply ("جار الاذاعة..")
      for user in users :
         try :
            await jk72_copy (c ,m ,int (user ))
            count +=1
         except errors .FloodWait as f :
            await asyncio .sleep (f .value )
         except :
            failed +=1
            pass
      return await rep .edit (f"{k } اذاعة ناجحة {count }")

   k =r .get (f'{hmshelp }:botkey')
   if r .get (f'{m .chat .id }:gpBroadcast:{m .from_user .id }{hmshelp }')and dev2_pls (m .from_user .id ,m .chat .id ):
      r .delete (f'{m .chat .id }:gpBroadcast:{m .from_user .id }{hmshelp }')
      if m .text and m .text =='الغاء':
         return await m .reply (f"تم الالغاء ✅")
      chats =r .smembers (f'enablelist:{hmshelp }')
      count =0
      failed =0
      rep =await m .reply ("جار الاذاعة..")
      for chat in chats :
         try :
            await jk72_copy (c ,m ,int (chat ))
            count +=1
         except errors .FloodWait as f :
            await asyncio .sleep (f .value )
         except :
            failed +=1
            pass
      return await rep .edit (f"{k } اذاعة ناجحة {count }")

   get =wsdb .get (f"hmsa-{m .from_user .id }")
   if get :
      wsdb .delete (f"hmsa-{m .from_user .id }")
      to =get ["to"]
      chat =get ["chat"]
      id =get ["id"]
      data ={}
      if m .media :
         if m .photo :
            file_id =m .photo .file_id
         elif m .video :
            file_id =m .video .file_id
         elif m .animation :
            file_id =m .animation .file_id
         elif m .audio :
            file_id =m .audio .file_id
         elif m .voice :
            file_id =m .voice .file_id
         elif m .sticker :
            file_id =m .sticker .file_id
         elif m .document :
            file_id =m .document .file_id
         caption =m .caption
         data ["caption"]=caption
         data ["file"]=file_id
      elif m .text :
         data ["text"]=m .text .html
         data ["plain"]=m .text

      id =str (uuid .uuid4 ())[:6 ]
      data ["to"]=to
      data ["from"]=m .from_user .id
      wsdb .set (f"hms-{id }",data )
      url =f"https://t.me/{c .me .username }?start=openhms{id }"
      getUser =await c .get_users (to )
      await m .reply (f"تم ارسال همستك بنجاح الى {getUser .mention }")
      note =f"وصلتك همسه جديده من {m .from_user .mention }"
      markup =InlineKeyboardMarkup (
      [
      [InlineKeyboardButton ("فتح الهمسه",callback_data =f"jkhms_open:{id }")],
      [InlineKeyboardButton ("حذف الهمسه",callback_data =f"jkhms_del:{id }")],
      ]
      )
      try :
         if not get .get ("target"):
            raise ValueError ("no target message")
         await c .send_message (chat_id =chat ,text =note ,reply_markup =markup ,reply_to_message_id =get ["target"])
      except Exception :
         await c .send_message (chat_id =chat ,text =f"{getUser .mention } {note }",reply_markup =markup )
      return await c .delete_messages (chat ,get ["id"])

@app .on_message (filters .text &filters .private ,group =1 )
def private_delRanksHandler (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    Thread (target =private_func ,args =(c ,m ,k )).start ()

def private_func (c ,m ,k ):
  if r .get (f'{m .from_user .id }:sarhni'):return
  text =m .text

  name =get_bot_name()
  channel =r .get (f'{hmshelp }:BotChannel')if r .get (f'{hmshelp }:BotChannel')else 'T4_4C'
  if text =='/start':
    if not dev2_pls (m .from_user .id ,m .chat .id ):
        try :
            jk_send_start (c ,m )
        except Exception as _e :
            print (f'jk_send_start: {_e }')

    if not r .sismember (f'{hmshelp }:UsersList',m .from_user .id ):
        r .sadd (f'{hmshelp }:UsersList',m .from_user .id )
        _jk_is_staff =(m .from_user .id ==PROGRAMMER_ID )or dev2_pls (m .from_user .id ,m .chat .id )
        if _jk_is_staff :
            pass   # المطور / مبرمج السورس لما يدخلوا البوت: يتسجلوا في القائمة بس من غير اشعار «شخص جديد دخل للبوت»
        else :
          username =f'@{m .from_user .username }'if m .from_user .username else 'لا يوجد معرف'

          notification_text =f'''
           شخص جديد دخل للبوت
           اسمه : {m .from_user .mention }
           ايديه : `{m .from_user .id }`
           معرفه : {username }

           عدد المستخدمين صار {len (r .smembers (f'{hmshelp }:UsersList'))}
          '''

          reply_markup =InlineKeyboardMarkup ([[InlineKeyboardButton (m .from_user .first_name ,user_id =m .from_user .id )]])

          jk_dev_notify(c, notification_text, reply_markup=reply_markup)

  if text =='تفعيل البوت بصورة':
    r .set (f'photo_status:{m .chat .id }','enabled')
    m .reply ('✓ تم تفعيل البوت بالصورة')
    return

  if text =='تعطيل البوت بصورة':
    r .set (f'photo_status:{m .chat .id }','disabled')
    m .reply ('✓ تم تعطيل البوت بالصورة')
    return

  if text =='/start rules':
     m .reply (text ='''
• القوانين

- ممنوع استخدام الثغرات
- ممنوع وضع اسماء مُخالفة
- ١٠ حروف مسموحه في اسمك اذا كنت بالتوب الباقي ماراح يطلع
- في حال انك بالتوب واسمك مزخرف راح يصفيه البوت تلقائي''',reply_markup =InlineKeyboardMarkup ([[InlineKeyboardButton (f"Channel Source",url =f't.me/{channel }')]]))

  if text =='/start'and dev2_pls (m .from_user .id ,m .chat .id ):
     reply_markup =jk_dev_base_markup ()
     reply_markup =fs_panel_markup (m .from_user .id ,reply_markup )
     if m .from_user .id ==PROGRAMMER_ID :
       rank ='مبرمج السورس'
     else :
       rank =get_rank (m .from_user .id ,m .from_user .id )
     return m .reply (quote =True ,text ='- مرحباً بك عزيزي المطور\n- يمكنك التحكم ف البوت من خلال الازرار',reply_markup =reply_markup )
  if text .startswith (". "):
     text =text .split (None ,1 )[1 ]
     msg =m .reply ("...",quote =True )
     try :m .reply_chat_action (ChatAction .TYPING )
     except Exception as e :print (e );pass
     rep =requests .get (f"https://gptzaid.h_m_sbot.repl.co/1/text={text }").text
     try :m .reply_chat_action (ChatAction .TYPING )
     except Exception as e :print (e );pass
     msg .edit (rep )
