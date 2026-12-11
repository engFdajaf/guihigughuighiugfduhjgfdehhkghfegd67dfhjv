# -*- coding: utf-8 -*-
"""Source menu, bot menu and navigation. Generated from the supplied bot source; loaded in manifest order."""
import re as _re
def jk_promo_menu_markup ():
    return _FpBlue (
    [[JK_PROMO_BTN_MUSIC ],[JK_PROMO_BTN_PROT ],[JK_PROMO_BTN_BOTH ],[JK_PROMO_BTN_BACK ]],
    resize_keyboard =True ,
    )

def jk_promo_bot_username (c ):
    """معرف البوت من التوكن (getMe) - بيجرب اكتر من طريقة"""
    try :
        u =getattr (c .me ,'username',None )
        if u :
            return u
    except Exception :
        pass
    try :
        if botUsername :
            return botUsername
    except Exception :
        pass
    try :
        return requests .get (f'https://api.telegram.org/bot{token }/getMe',timeout =8 ).json ()['result']['username']
    except Exception :
        return ''

def jk_promo_build_text (kind ,bot ):
    dev =f'@{JK_DEV_USER }'
    tail =(f'معرف البوت [ @{bot } ] 🎸\n\n'
           f'➤ Bot to play songs in voice chats ♩🎸\n\n'
           f'-BOT » [ @{bot } ]\n'
           f'-DEV » [ {dev } ]')
    if kind =='music':
        return ('افضل بوت ميوزك قنوات و جروبات سرعه وجوده وبدون تقطيع .❤️⚡\n\n'
                'ضيف البوت في جروبك او قناتك واستمتع بمميزات البوت ❤️⚡\n\n'+tail )
    if kind =='prot':
        return ('- البوت ده من افضل بوتات التليجرام الموجوده\n\n'
                'البوت دا يقدر يحمي مجموعتك او قناتك من كل انواع الازعاج\n\n'
                'تقدر من خلال اوامر البوت تمنع الحاجات دي\n\n'
                '- الروابط - الاباحي - التوجيه - الاسائه - الميديا\n\n'
                '- منع التوجيه تحذف الاستوري أيضاً\n\n'
                '- بالاضافه الي منع التصفيه مفعله تلقائياً\n\n'
                'تكتب الامر وتختار العقوبه المناسبه وتحدد بعد كدا العقوبه هتكون لمين\n\n'+tail )
    return ('- بوت حمايه وميوزك في بوت واحد ❤️⚡\n\n'
            'يحمي جروبك او قناتك من الروابط والاباحي والتوجيه والاسائه والميديا\n'
            'وكمان يشغل الاغاني في المكالمات بسرعه وجوده وبدون تقطيع\n\n'
            '- منع التوجيه تحذف الاستوري أيضاً\n'
            '- منع التصفيه مفعله تلقائياً\n\n'
            'ضيف البوت في جروبك او قناتك واستمتع بالحمايه والميوزك مع بعض ❤️⚡\n\n'+tail )

def jk_promo_kb (bot ):
    return InlineKeyboardMarkup ([
    [InlineKeyboardButton ('- Add Me To Your Group .',url =f'https://t.me/{bot }?startgroup=Commands&admin=ban_users+restrict_members+delete_messages+add_admins+change_info+invite_users+pin_messages+manage_call+manage_chat+manage_video_chats+promote_members')],
    ])

def _jk_promo_ids (key ):
    out =[]
    try :
        for x in r .smembers (key )or []:
            try :
                out .append (int (x ))
            except Exception :
                pass
    except Exception :
        pass
    return out

def jk_promo_api (method ,payload ,tries =3 ):
    """نداء Bot API مباشر: مش محتاج كاش بيرز بتاع بايروجرام، فبيوصل لاي مستخدم/قناة/جروب بالايدي حتى لو البوت مشافهمش من ساعة ما اشتغل"""
    url =f'https://api.telegram.org/bot{token }/{method }'
    last ='unknown'
    for _ in range (tries ):
        try :
            data =requests .post (url ,json =payload ,timeout =20 ).json ()
        except Exception as e :
            last =type (e ).__name__
            time .sleep (1 )
            continue
        if data .get ('ok'):
            return data .get ('result'),None
        last =str (data .get ('description','error'))
        wait =(data .get ('parameters')or {}).get ('retry_after')
        if data .get ('error_code')==429 and wait :
            time .sleep (min (int (wait ),60 )+1 )
            continue
        break
    return None ,last

def jk_promo_run (c ,kind ,do_pin ,status_msg ):
    if not JK_PROMO_LOCK .acquire (blocking =False ):
        try :
            status_msg .edit_text ('في ترويج شغال دلوقتي ، استنى لما يخلص .')
        except Exception :
            pass
        return
    try :
        bot =jk_promo_bot_username (c )
        text =jk_promo_build_text (kind ,bot )
        # Factory promo copy carries the owner ID. Show the Telegram username when
        # available, otherwise keep an explicit numeric ID; link either to that account.
        owner = int(owner_id)
        dev_display = f'ID: {owner}'
        dev_url = f'tg://user?id={owner}'
        try:
            profile = c.get_chat(owner)
            username = getattr(profile, 'username', None)
            if username:
                dev_display = f'@{username}'
                dev_url = f'https://t.me/{username}'
        except Exception:
            pass
        dev_placeholder = f'-DEV » [ ID: {owner} ]'
        dev_at = text.rfind(dev_placeholder)
        if owner and dev_at >= 0:
            text = text[:dev_at] + f'-DEV » [ {dev_display} ]' + text[dev_at + len(dev_placeholder):]
        bold = [{'type':'bold','offset':0,'length':len(text.encode('utf-16-le'))//2}]
        if owner and dev_at >= 0:
            label_at = dev_at + len('-DEV » [ ')
            bold.append({'type':'text_link',
                         'offset':len(text[:label_at].encode('utf-16-le'))//2,
                         'length':len(dev_display.encode('utf-16-le'))//2,
                         'url':dev_url})
        markup ={'inline_keyboard':[[{'text':'- Add Me To Your Group .',
            'url':f'https://t.me/{bot }?startgroup=Commands&admin=ban_users+restrict_members+delete_messages+add_admins+change_info+invite_users+pin_messages+manage_call+manage_chat+manage_video_chats+promote_members'}]]}
        ch_key =f'jk_channels:{hmshelp }'
        # كل الاهداف في قايمة واحدة (من غير تكرار): مستخدمين / مجموعات / قنوات
        targets ={}
        for cid in _jk_promo_ids (f'{hmshelp }:UsersList'):
            targets [cid ]='u'
        for cid in _jk_promo_ids (f'enablelist:{hmshelp }'):
            targets [cid ]='g'
        for cid in jk_channels_set ():
            targets [cid ]='c'
        order ={'g':0 ,'c':1 ,'u':2 }
        items =sorted (targets .items (),key =lambda x :order [x [1 ]])
        names ={'g':'المجموعات','c':'القنوات','u':'المستخدمين'}
        stat ={'g':[0 ,0 ,0 ],'c':[0 ,0 ,0 ],'u':[0 ,0 ,0 ]}
        errs ={'g':{},'c':{},'u':{}}
        total =len (items )
        done =0
        for cid ,label in items :
            res ,err =jk_promo_api ('sendMessage',{'chat_id':cid ,'text':text ,'entities':bold ,'reply_markup':markup ,'disable_web_page_preview':True })
            if res is None :
                stat [label ][1 ]+=1
                e =(err or 'error')[:70 ]
                errs [label ][e ]=errs [label ].get (e ,0 )+1
            else :
                ctype =(res .get ('chat')or {}).get ('type','')
                real ={'private':'u','channel':'c'}.get (ctype ,'g')
                if real =='c'and label !='c':
                    try :
                        r .sadd (ch_key ,cid )
                    except Exception :
                        pass
                stat [real ][0 ]+=1
                if do_pin and res .get ('message_id'):
                    pr ,_pe =jk_promo_api ('pinChatMessage',{'chat_id':cid ,'message_id':res ['message_id'],'disable_notification':True },tries =2 )
                    if pr is not None :
                        stat [real ][2 ]+=1
            done +=1
            time .sleep (0.05 )
            if done %100 ==0 :
                try :
                    status_msg .edit_text (f'جاري عمل الترويج انتظر .\n{done }/{total }')
                except Exception :
                    pass
        lines =['تم الترويج ✅','']
        for label in ('g','c','u'):
            sent ,failed ,pinned =stat [label ]
            line =f'- {names [label ]} : وصل {sent } | فشل {failed }'
            if do_pin :
                line +=f' | تثبيت {pinned }'
            lines .append (line )
            for reason ,n in sorted (errs [label ].items (),key =lambda x :-x [1 ])[:2 ]:
                lines .append (f'   سبب الفشل ({n }) : {reason }')
        if not any (v =='c'for v in targets .values ()):
            lines .append ('')
            lines .append ('- مفيش قنوات متسجلة : البوت بيسجل القناة لما يتضاف فيها او يشوف منشور او امر فيها .')
        try :
            status_msg .edit_text ('\n'.join (lines ))
        except Exception :
            pass
    except Exception as e :
        print (f'[promo] {type (e ).__name__}: {e }')
        try :
            status_msg .edit_text (f'حصل خطأ اثناء الترويج : {type (e ).__name__}')
        except Exception :
            pass
    finally :
        JK_PROMO_LOCK .release ()

@app .on_message (filters .text &filters .private ,group =-1700 )
def jk_promo_text_handler (c ,m ):
    try :
        if not m .from_user :
            return
        t =(m .text or '').strip ()
        if t not in JK_PROMO_ALL :
            return
        uid =m .from_user .id
        if not devp_pls (uid ,uid ):
            m .reply ('هذا القسم ليس ضمن صلاحياتك',quote =True )
            return m .stop_propagation ()
        try :
            r .delete (f'{uid }:fsstate:{hmshelp }')
        except Exception :
            pass
        if t ==JK_PROMO_BTN_MAIN :
            m .reply ('- أهلا بك عزيزي المطور .\n- هنا قسم الترويج .',quote =True ,reply_markup =jk_promo_menu_markup ())
        elif t ==JK_PROMO_BTN_BACK :
            m .reply ('- مرحباً بك عزيزي المطور\n- يمكنك التحكم ف البوت من خلال الازرار',quote =True ,
                      reply_markup =fs_panel_markup (uid ,jk_dev_base_markup ()))
        else :
            kind =JK_PROMO_KINDS [t ]
            m .reply ('هل تريد تثبيت رسالة الترويج في المجموعات والقنوات والمستخدمين؟',quote =True ,
                      reply_markup =InlineKeyboardMarkup ([
                      [InlineKeyboardButton ('نعم',callback_data =f'jkpr:{kind }:y')],
                      [InlineKeyboardButton ('لا',callback_data =f'jkpr:{kind }:n')],
                      ]))
    except Exception as e :
        print (f'[promo] text handler: {type (e ).__name__}: {e }')
        return
    m .stop_propagation ()

@app .on_callback_query (filters .regex (r'^jkpr:(music|prot|both):(y|n)$'),group =-71 )
def jk_promo_cb (c ,q ):
    try :
        uid =q .from_user .id
        if not devp_pls (uid ,uid ):
            return q .answer ('هذا القسم ليس ضمن صلاحياتك',show_alert =True )
        _ ,kind ,ans =q .data .split (':')
        q .answer ()
        try :
            q .message .edit_text ('جاري عمل الترويج انتظر .')
        except Exception :
            pass
        _jkpr_th .Thread (target =jk_promo_run ,args =(c ,kind ,ans =='y',q .message ),daemon =True ).start ()
    except Exception as e :
        print (f'[promo] callback: {type (e ).__name__}: {e }')
    q .stop_propagation ()

def jk_channels_set ():
    ids =set ()
    try :
        for x in r .smembers (f'jk_channels:{hmshelp }')or []:
            try :
                ids .add (int (x ))
            except Exception :
                pass
    except Exception :
        pass
    return ids

def jk_stats_text (k ):
    def _n (key ):
        try :
            return len (r .smembers (key )or [])
        except Exception :
            return 0
    users =_n (f'{hmshelp }:UsersList')
    chans_set =jk_channels_set ()
    try :
        # القنوات بتتسجل كمان في enablelist (للاذاعة)، فمنشيلها من عدد المجموعات عشان ما تتعدش مرتين
        chats =len ({int (x )for x in (r .smembers (f'enablelist:{hmshelp }')or [])}-chans_set )
    except Exception :
        chats =_n (f'enablelist:{hmshelp }')
    chans =len (chans_set )
    return (f'✅ احصائيات البوت\n'
            f'⚡ المجموعات {chats } مجموعة\n'
            f'⚡ المستخدمين {users } مستخدم\n'
            f'⚡ القنوات {chans } قناة')

@app .on_chat_member_updated (group =7 )
def jk_channel_bot_status (c ,upd ):
    try :
        chat =upd .chat
        if chat is None or chat .type !=ChatType .CHANNEL :
            return
        new =upd .new_chat_member
        if new is None or new .user is None or new .user .id !=c .me .id :
            return
        old =upd .old_chat_member
        key =f'jk_channels:{hmshelp }'
        k =r .get (f'{hmshelp }:botkey')or '•'
        adder =upd .from_user

        added =new .status ==ChatMemberStatus .ADMINISTRATOR
        removed =new .status in (ChatMemberStatus .LEFT ,ChatMemberStatus .BANNED ,ChatMemberStatus .RESTRICTED ,ChatMemberStatus .MEMBER )
        if not added and not removed :
            return

        was_in =bool (r .sismember (key ,chat .id ))
        if added :
            r .sadd (key ,chat .id )
            if was_in and old is not None and old .status ==ChatMemberStatus .ADMINISTRATOR :
                return
            title ='تم اضافة البوت الى قناة جديدة :'
        else :
            r .srem (key ,chat .id )
            if not was_in :
                return
            title ='تم تنزيل/طرد البوت من قناة :'

        who ='غير معروف'
        uname ='مافيه'
        uid ='-'
        if adder is not None :
            who =adder .mention
            uname ='@'+adder .username if adder .username else 'مافيه'
            uid =f'`{adder .id }`'

        text =f'{k } من「 {who } 」\n'
        text +=f'{k } يوزره : {uname }\n'
        text +=f'{k } ايديه : {uid }\n'
        text +=f'\n{k } {title }\n\n'
        text +=f'{k } اسم القناة : {chat .title }\n'
        reply_markup =None
        members =None
        link =None
        chan_user ='@'+chat .username if getattr (chat ,'username',None )else 'مافيه'
        try :
            full =c .get_chat (chat .id )
            chan_user ='@'+full .username if getattr (full ,'username',None )else chan_user
            link =f't.me/{full .username }'if getattr (full ,'username',None )else getattr (full ,'invite_link',None )
            members =getattr (full ,'members_count',None )
        except Exception :
            pass
        text +=f'{k } يوزر القناة : {chan_user }\n'
        text +=f'{k } ايدي القناة : `{chat .id }`'
        if members is not None and added :
            text +=f'\n{k } عدد المشتركين : {members }'
        text +=f'\n{k } عدد القنوات الآن : {len (jk_channels_set ())}\n'
        if link and added :
            url =link if link .startswith ('http')else 'https://'+link
            reply_markup =InlineKeyboardMarkup ([[InlineKeyboardButton (chat .title or 'القناة',url =url )]])
        jk_dev_notify (c ,text ,reply_markup =reply_markup )
    except Exception as e :
        print (f'[channel notify] {type (e ).__name__}: {e }')

@app .on_message (filters .text &filters .group ,group =6 )
async def EnableAndDisablegroup (c ,m ):
  text =m .text
  k =r .get (f'{hmshelp }:botkey')
  if not m .from_user :return
  if r .get (f'{m .from_user .id }:mute:{hmshelp }'):return
  if text =='تفعيل':
    if not (await m .chat .get_member (m .from_user .id )).status in [ChatMemberStatus .OWNER ,ChatMemberStatus .ADMINISTRATOR ]and not owner_pls (m .from_user .id ,m .chat .id ):
       return await m .reply (f'ادري حلم الاعضاء تفعيل البوتات بس اسف')
    if r .get (f'{m .chat .id }:enable:{hmshelp }'):
        return await m .reply ('- تم تفعيل البوت بنجاح .',quote =True )
    if r .get (f'DisableBot:{hmshelp }'):
       return await c .send_message (m .chat .id ,f'{k } تم تعطيل البوت الخدمي من المطور')
    get =await c .get_chat_member (m .chat .id ,c .me .id )
    priv =get .privileges
    if not priv .can_manage_chat or not priv .can_delete_messages or not priv .can_pin_messages or not priv .can_invite_users :
      return await m .reply (f'{k } عطيني كل الصلاحيات بعدين ارسل تفعيل')
    else :
        r .set (f'{m .chat .id }:enable:{hmshelp }',1 )
        r .sadd (f'enablelist:{hmshelp }',m .chat .id )
        r .set (f'{m .chat .id }:rankOWNER:{m .from_user .id }{hmshelp }',1 )
        r .sadd (f'{m .chat .id }:listOWNER:{hmshelp }',m .from_user .id )
        await m .reply ('تم تفعيل البوت بنجاح',quote =True )
        try :
            await c .send_message (m .chat .id ,'<b>صلي على النبي وتبسم ♥️✨</b>',parse_mode =enums .ParseMode .HTML )
        except Exception as _e :
            print (f'[activation prayer] {type (_e ).__name__}: {_e }')
        async for member in m .chat .get_members (filter =ChatMembersFilter .ADMINISTRATORS ):
          if not member .user .is_bot and not member .user .is_deleted :
            if member .status ==ChatMemberStatus .OWNER :
              r .set (f'{m .chat .id }:rankGOWNER:{member .user .id }{hmshelp }',1 )
              r .sadd (f'{m .chat .id }:listGOWNER:{hmshelp }',member .user .id )
              r .sadd (f'{member .user .id }:groups',m .chat .id )
            if member .status ==ChatMemberStatus .ADMINISTRATOR :
              r .set (f'{m .chat .id }:rankADMIN:{member .user .id }{hmshelp }',1 )
              r .sadd (f'{m .chat .id }:listADMIN:{hmshelp }',member .user .id )
        get =await c .get_chat (m .chat .id )
        text =f'{k } من「 {m .from_user .mention } 」\n'
        usrr ='@'+m .from_user .username if m .from_user .username else 'مافيه'
        text +=f'{k } يوزره : {usrr }\n'
        text +=f'{k } ايديه : `{m .from_user .id }`\n'
        text +=f'\n{k } تم تفعيل البوت بمجموعة جديدة :\n\n'
        text +=f'{k } اسم المجموعة : {m .chat .title }\n'
        chatusr ='@'+m .chat .username if m .chat .username else 'مافيه'
        text +=f'{k } يوزر المجموعة : {chatusr }\n'
        text +=f'{k } ايدي المجموعة : `{m .chat .id }`'
        if r .smembers (f'enablelist:{hmshelp }'):
           text +=f'\n{k } عدد المجموعات الآن : {len (r .smembers (f"enablelist:{hmshelp }"))}\n'
        text +='\n\n'
        if get .invite_link :
           reply_markup =InlineKeyboardMarkup ([[InlineKeyboardButton (m .chat .title ,url =get .invite_link )]])
        else :
           reply_markup =None
        await jk_dev_notify_async(c, text, reply_markup=reply_markup)

  # (امر «تعطيل» المجموعة اتشال: مكانش بيوقف البوت فعليا)

  name =get_bot_name()
  if text ==f'{name } اطلعي'or text ==f'{name } اطلع':
    leave_vids =[
    {'vid':'https://t.me/D7BotResources/154','caption':'غدرتو فيني'},
    {'vid':'https://t.me/D7BotResources/155','caption':':('},
    {'vid':'https://t.me/D7BotResources/156','caption':'يلا خلي البوتات الثانيه تدلعكم'},
    {'vid':'https://t.me/D7BotResources/157','caption':'اسف لي'},
    {'vid':'https://t.me/D7BotResources/158','caption':'قلي منهو لجل عينه تغيرت'},
    {'vid':'https://t.me/D7BotResources/159','caption':'واخيرا برتاح منكم يا نشبه العمر'},]
    if owner_pls (m .from_user .id ,m .chat .id ):
      r .delete (f'{m .chat .id }:enable:{hmshelp }',1 )
      r .srem (f'enablelist:{hmshelp }',m .chat .id )
      vid =random .choice (leave_vids )
      await m .reply_video (vid ['vid'],caption =vid ['caption'])
      text =f'{k } من「 {m .from_user .mention } 」\n'
      usrr ='@'+m .from_user .username if m .from_user .username else 'مافيه'
      text +=f'{k } يوزره : {usrr }\n'
      text +=f'{k } ايديه : `{m .from_user .id }`\n'
      text +=f'\n{k } طلعت من المجموعة بأمر منه :\n\n'
      text +=f'{k } اسم المجموعة : {m .chat .title }\n'
      chatusr ='@'+m .chat .username if m .chat .username else 'مافيه'
      text +=f'{k } يوزر المجموعة : {chatusr }\n'
      text +=f'{k } ايدي المجموعة : `{m .chat .id }`'
      if r .smembers (f'enablelist:{hmshelp }'):
        text +=f'\n{k } عدد المجموعات الآن : {len (r .smembers (f"enablelist:{hmshelp }"))}\n'
      text +='\n\n'
      await c .leave_chat (m .chat .id )
      await jk_dev_notify_async(c, text)

def id_get_top (users ):
   users =[tuple (i .items ())for i in users ]
   top =sorted (users ,key =lambda i :i [-1 ][-1 ],reverse =True )
   top =[dict (i )for i in top ]
   return top

custom_ids =['''
- ᴜѕᴇʀɴᴀᴍᴇ ➣ {اليوزر} .
- ᴍѕɢѕ ➣ {الرسائل} .
- ѕᴛᴀᴛѕ ➣ {الرتبه} .
- ʏᴏᴜʀ ɪᴅ ➣ {الايدي} .
- ᴇᴅɪᴛ ᴍsɢ ➣ {التعديل} .
- ᴅᴇᴛᴀɪʟs ➣ {التفاعل} .
-  ɢᴀᴍᴇ ➣ {المجوهرات} .
{البايو}
''','''
• USE 𖦹 {اليوزر}
• MSG 𖥳 {الرسائل}
• STA 𖦹 {الرتبه}
• iD 𖥳 {الايدي}
{البايو}
''','''
➞: 𝒔𝒕𝒂𓂅 {اليوزر} 𓍯
➞: 𝒖𝒔𝒆𝒓𓂅 {المعرف} 𓍯
➞: 𝒎𝒔𝒈𝒆𓂅 {الرسائل} 𓍯
➞: 𝒊𝒅 𓂅 {الايدي} 𓍯
{البايو}
''','''
♡ : 𝐼𝐷 𖠀 {الايدي} .
♡ : 𝑈𝑆𝐸𝑅 𖠀 {اليوزر} .
♡ : 𝑀𝑆𝐺𝑆 𖠀 {الرسائل} .
♡ : 𝑆𝑇𝐴𝑇𝑆 𖠀 {الرتبه} .
♡ : 𝐸𝐷𝐼𝑇  𖠀 {التعديل} .
{البايو}
''','''
- الايـدي || {الايدي}.
• الاسـم  || {الاسم}.
• المُعرف || {اليوزر}.
• الرُتبـه || {الرتبه}.
• الرسائل || {الرسائل}.
{البايو}
''','''
⌁ NaMe ⇨ {الاسم}
⌁ Use ⇨ {اليوزر}
⌁ Msg ⇨ {الرسائل}
⌁ Sta ⇨ {الرتبه}
⌁ iD ⇨ {الايدي}
{البايو}
''','''
📋¦ ɴᴀᴍᴇ ➺ {الاسم}
🗞¦ ʏᴏᴜʀ ɪᴅ ➺ {الايدي}
🔦¦ ᴜѕᴇʀɴᴀᴍᴇ ➺ {اليوزر}
🕹¦ ѕᴛᴀᴛѕ ➺ {الرتبه}
🔭¦ ᴅᴇᴛᴀɪʟs ➺ {التفاعل}
📨¦  ᴍѕɢѕ ➺ {الرسائل}
🎰¦ ɢᴀᴍᴇ ➺ {المجوهرات}
{البايو}
''','''
✾ 𝐔𝐒𝐄 ⤷ {اليوزر}
✾ 𝐌𝐒𝐆 ⤷ {الرسائل}
✾ 𝐒𝐓𝐀 ⤷ {الرتبه}
✾ 𝐈𝐃 ⤷ {الايدي}
✾ 𝐁𝐈𝐎 ⤷ {البايو}
''','''
𓆰 𝑼𝑬𝑺 : {اليوزر}
𓆰 𝑺𝑻𝑨 : {الرتبه}
𓆰 𝑰𝑫 : {الايدي}
𓆰 𝑴𝑺𝑮 : {الرسائل}
{البايو}'''
]

comments =[
'تيكفه لاتكتب ايدي',
'يع',
'جبر',
'احلى من يكتب ايدي',
'افخم ايدي',
'لحد يرسل ايدي من بعده',
'يلبييه اطلق ايدي',
'ازق ايدي',
'لعد تكتب ايدي',
'للاسف ايديك تلوث بصري ):',
'جابك الله انت وأيديك على شكل جبر خاطر لقلبّي'
]

@app .on_message (filters .group ,group =9 )
def addmsgCount (c ,m ):

   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
   if not r .get (f'{hmshelp }{m .chat .id }:TotalMsgs:{m .from_user .id }'):
      r .set (f'{hmshelp }{m .chat .id }:TotalMsgs:{m .from_user .id }',1 )
   else :
      get =int (r .get (f'{hmshelp }{m .chat .id }:TotalMsgs:{m .from_user .id }'))
      r .set (f'{hmshelp }{m .chat .id }:TotalMsgs:{m .from_user .id }',get +1 )
   r .set (f"{m .from_user .id }:bankName",m .from_user .first_name [:25 ])

@app .on_edited_message (filters .group ,group =10 )
def addeditedmsgCount (c ,m ):

   if not m .from_user :return
   if r .get (f'{m .from_user .id }:mute:{m .chat .id }{hmshelp }'):return
   if not r .get (f'{m .chat .id }:TotalEDMsgs:{m .from_user .id }{hmshelp }'):
      r .set (f'{m .chat .id }:TotalEDMsgs:{m .from_user .id }{hmshelp }',1 )
   else :
      get =int (r .get (f'{m .chat .id }:TotalEDMsgs:{m .from_user .id }{hmshelp }'))
      r .set (f'{m .chat .id }:TotalEDMsgs:{m .from_user .id }{hmshelp }',get +1 )

import html as _jk_html

JK_SRC_DEV_ID = PROGRAMMER_ID

JK_SRC_DEV_LIKES = 1000000

_JK_LINES_F = [
 "اي القمر دا يبنات",
 "متراعي ي لبن المراعي",
 "يخربيت حلاوتك ده انتي عسل",
 "اللهم صلي على النبي ايه القمر ده",
 "ده انتي قمر ١٤ يا قلبي 🌚",
 "مين الجمال ده يا جماعة 🥹",
 "حد يلحقني الجمال ده هيموتني",
 "انتي مش بنت انتي حتة سكر 🍬",
 "البوت وقع في الحب يا ناس",
 "يا ساتر ع الجمال ده 😍",
 "ايه الرقة دي كلها يا قمر",
 "ده انتي تحفة والله 🥺",
]

_JK_LINES_M = [
 "اي القمر دا يولاد",
 "اللهم صلي على النبي ايه الجدعنة دي يا باشا 😎",
 "يا فاجر انت ، ايه الشياكة دي 🔥",
 "ده انت فخم يا معلم",
 "مين الجامد ده يا شباب 😎",
 "يا عم ده انت اسطورة والله 🔥",
 "هيييه يا وحش الجروب",
 "احلى باشا في الجروب 👑",
 "ده انت ملك يا صاحبي 👑",
 "انت قمر يا برنس 🌚",
 "ايه الدماغ دي يا زعيم 😎",
 "يا جدع ده انت مزة اوي 😂",
]

_JK_LINES_U = [
 "اي القمر دا يولاد",
 "متراعي ي لبن المراعي",
 "ايه الجمال ده يا جماعة 😍",
 "يا قمر يا مفتري 🌚",
 "الله عليك يا فنان 🎨",
 "اللهم صلي على النبي ايه القمر ده",
 "حد يلحقني الجمال ده هيموتني",
 "ده انت تحفة والله 🥺",
]

_JK_FEM_NAMES = set("""فاطمه فاطمة مريم سارة ساره نور هدى هدي ايه اية آية منى منة مي ميرنا رنا دينا نهى هبة هبه هالة ياسمين ريم لينا ليلى ليلي سلمى سلمي شهد جنى حبيبة حبيبه رحمة رحمه نادين ندى بسمة بسمه امل أمل اسماء أسماء زينب خديجة عائشة عايشة رقية ملك مروة شيماء الاء آلاء ريهام سمر روان رهف تالا جود غادة رغد رزان ايمان إيمان ميار مايا هنا هنادي نورهان نورا ساره ايمي أميرة اميرة امينة ليلة لمى لما جميلة جميله وفاء ولاء سهى سها سناء سعاد سمية اية دعاء دعاء شروق شيرين شذى ضحى عبير علا عالية فرح فريدة لوليتا لولا لولو ماريا مرام ميادة ناهد نجلاء نسمة نسمه نهال هاجر هايدي هند يارا يسرا يمنى يُمنى sara sarah mary mariam maryam nour noor mona dina nada salma lola jana lina rana hana maya amira shahd yasmin rahma habiba nadine aya mai hoda heba farah hajar reem rim laila layla sama noha nermeen esraa israa asmaa alaa dalia doaa rawan rahaf joud jouri lara lana""".split())

_JK_MALE_NAMES = set("""احمد أحمد محمد محمود علي عمر يوسف مصطفى مصطفي حسن حسين خالد كريم ابراهيم إبراهيم اسماعيل إسماعيل عبدالله عبدالرحمن طارق تامر هشام وائل ياسر ايهاب إيهاب اسلام إسلام حمزة معاذ زياد سيف سعد سامي سامح شريف عادل عمرو كمال ماجد مازن مؤمن مجدي محسن مدحت نادر نبيل هاني هيثم وليد يحيى يحيي ahmed ahmad mohamed mohammed mahmoud ali omar youssef yousef mostafa hassan hussein khaled karim ibrahim tarek tamer hesham wael yasser islam hamza zeyad ziad seif saad sherif amr walid""".split())

_JK_GENDER_NET = {}

def _jk_load_gender_net ():
    if 'net' in _JK_GENDER_NET :
        return _JK_GENDER_NET ['net']
    try :
        import cv2
        try :
            base =os .path .join (os .path .dirname (os .path .abspath (__file__ )),'models')
        except Exception :
            base =os .path .join (os .getcwd (),'models')
        fp =[os .path .join (base ,x )for x in ('opencv_face_detector_uint8.pb','opencv_face_detector.pbtxt','gender_deploy.prototxt','gender_net.caffemodel')]
        if not all (os .path .exists (f )for f in fp ):
            raise FileNotFoundError ('gender models missing')
        face =cv2 .dnn .readNet (fp [0 ],fp [1 ])
        gnet =cv2 .dnn .readNet (fp [3 ],fp [2 ])
        _JK_GENDER_NET ['net']=(cv2 ,face ,gnet )
    except Exception as e :
        print (f'[gender] photo model not loaded, using name only: {type (e ).__name__}')
        _JK_GENDER_NET ['net']=None
    return _JK_GENDER_NET ['net']

def _jk_gender_from_photo (data ):
    net =_jk_load_gender_net ()
    if not net :
        return None
    try :
        import numpy as np
        cv2 ,face ,gnet =net
        img =cv2 .imdecode (np .frombuffer (data ,np .uint8 ),cv2 .IMREAD_COLOR )
        if img is None :
            return None
        h ,w =img .shape [:2 ]
        blob =cv2 .dnn .blobFromImage (img ,1.0 ,(300 ,300 ),[104 ,117 ,123 ],True ,False )
        face .setInput (blob )
        det =face .forward ()
        best =None
        for i in range (det .shape [2 ]):
            conf =float (det [0 ,0 ,i ,2 ])
            if conf >0.7 and (best is None or conf >best [0 ]):
                x1 ,y1 ,x2 ,y2 =(det [0 ,0 ,i ,3 :7 ]*[w ,h ,w ,h ]).astype (int )
                best =(conf ,x1 ,y1 ,x2 ,y2 )
        if not best :
            return None
        _ ,x1 ,y1 ,x2 ,y2 =best
        pad =20
        crop =img [max (0 ,y1 -pad ):min (h ,y2 +pad ),max (0 ,x1 -pad ):min (w ,x2 +pad )]
        if crop .size ==0 :
            return None
        blob =cv2 .dnn .blobFromImage (crop ,1.0 ,(227 ,227 ),(78.4263377603 ,87.7689143744 ,114.895847746 ),swapRB =False )
        gnet .setInput (blob )
        p =gnet .forward ()[0 ]
        if float (max (p ))<0.6 :
            return None
        return 'm'if p [0 ]>p [1 ]else 'f'
    except Exception as e :
        print (f'[gender] photo error: {e }')
        return None

def _jk_gender_from_name (name ):
    try :
        n =(name or '').strip ()
        if not n :
            return None
        first =re .sub (r'[^\w\u0600-\u06FF]','',n .split ()[0 ]).lower ()
        if first in _JK_FEM_NAMES :
            return 'f'
        if first in _JK_MALE_NAMES :
            return 'm'
        if first .startswith ('عبد')or first .startswith ('ابو')or first .startswith ('أبو'):
            return 'm'
        if first in ('ام','أم'):
            return 'f'
        if first .endswith ('ة')and first not in ('حمزة','اسامة','أسامة','معاوية','طلحة','عبيدة','قتادة','زكريا'):
            return 'f'
    except Exception :
        pass
    return None

def jk_guess_gender (c ,user ,photo =None ):
    """f / m / u  - الصورة اولا (لو موديل opencv موجود) وبعدين الاسم"""
    try :
        uid =user .id
        puid =getattr (photo ,'file_unique_id',None )or 'nophoto'
        ck =f'jk_gender:{uid }:{puid }'
        cached =r .get (ck )
        if cached :
            return cached if isinstance (cached ,str )else cached .decode ()
        g =None
        if photo is not None :
            try :
                bio =c .download_media (photo .file_id ,in_memory =True )
                g =_jk_gender_from_photo (bio .getvalue ())
            except Exception as e :
                print (f'[gender] download error: {e }')
        if not g :
            g =_jk_gender_from_name (getattr (user ,'first_name','')or '')
        g =g or 'u'
        r .set (ck ,g ,ex =604800 )
        return g
    except Exception :
        return 'u'

def _jk_pick_line (chat_id ,g ):
    pool ={'f':_JK_LINES_F ,'m':_JK_LINES_M }.get (g ,_JK_LINES_U )
    key =f'jk_idline_last:{chat_id }:{g }'
    try :
        last =int (r .get (key )or -1 )
    except Exception :
        last =-1
    idx =random .choice ([i for i in range (len (pool ))if i !=last ]or [0 ])
    try :
        r .set (key ,idx ,ex =3600 )
    except Exception :
        pass
    return pool [idx ]

def jk_id_likes (uid ):
    try :
        n =int (r .get (f'jk_idlike:{uid }')or 0 )
    except Exception :
        n =0
    if int (uid )==JK_SRC_DEV_ID :
        n +=JK_SRC_DEV_LIKES
    return n

def jk_id_markup (uid ):
    n =jk_id_likes (uid )
    return InlineKeyboardMarkup ([[InlineKeyboardButton (f'♥ {n :,}'if int (uid )==JK_SRC_DEV_ID else f'♥ {n }',callback_data =f'idlk_{uid }')]])

def _jk_render_id_tpl (c ,m ,u ,uname ,status ,line ,tpl ):
    """بيطبق شكل الايدي المخصص (تغيير/تعيين الايدي) على كارت الايدي. الارقام جوه <code> عشان تتنسخ بلمسة."""
    esc =_jk_html .escape
    cid =m .chat .id
    try :
        msgs =int (r .get (f'{hmshelp }{cid }:TotalMsgs:{u .id }')or 0 )
    except Exception :
        msgs =0
    try :
        edits =int (r .get (f'{cid }:TotalEDMsgs:{u .id }{hmshelp }')or 0 )
    except Exception :
        edits =0
    if msgs >10000 :
        tfa3l ='كنق التلي'
    elif msgs >5000 :
        tfa3l ='اسطورة التفاعل'
    elif msgs >2500 :
        tfa3l ='متفاعل'
    elif msgs >750 :
        tfa3l ='تفاعل متوسط'
    elif msgs >500 :
        tfa3l ='يجي منك'
    elif msgs >50 :
        tfa3l ='شد حيلك'
    else :
        tfa3l ='تفاعل صفر'
    text =esc (str (tpl ))
    vals ={
        '{الاسم}':esc (str (u .first_name or '')),
        '{الايدي}':f'<code>{u .id }</code>',
        '{اليوزر}':esc (uname ),
        '{المعرف}':esc (uname ),
        '{الرتبه}':esc (status ),
        '{الرسائل}':str (msgs ),
        '{التعديل}':str (edits ),
        '{التفاعل}':tfa3l ,
        '{المجوهرات}':str (msgs ),
        '{تعليق}':esc (str (line )),
    }
    for key ,val in vals .items ():
        text =text .replace (key ,val )
    if '{البايو}'in text :
        bio =''
        try :
            bio =esc (str (getattr (c .get_chat (u .id ),'bio',None )or ''))
        except Exception :
            bio =''
        text =text .replace ('{البايو}',bio )
    if '{الانشاء}'in text :
        try :
            created =esc (str (get_creation_date (u .id )))
        except Exception :
            created =''
        text =text .replace ('{الانشاء}',created )
    return text .strip ()+f'\n\n+ ı Group id : <code>{cid }</code>'

def jk_send_short_id (c ,m ,k ):
    if not r .get (f'{m .chat .id }:enableID:{hmshelp }'):
        return m .reply ('الايدي تم تعطيله ، اطلب من الادمن تفعيله 😊♥️')

    u =m .from_user
    uname =f'@{u .username }'if getattr (u ,'username',None )else 'لا يوجد'

    status ='عضو'
    try :
        rk =get_rank (u .id ,m .chat .id )
        if rk in ('مبرمج السورس','مطور البوت','المطور الاساسي','المطور الثانوي','المطور'):
            status =rk
        else :
            mem =c .get_chat_member (m .chat .id ,u .id )
            if mem .status ==enums .ChatMemberStatus .OWNER :
                status ='مالك'
            elif mem .status ==enums .ChatMemberStatus .ADMINISTRATOR :
                status ='مشرف'
            elif rk !='عضو':
                status =rk
    except Exception :
        pass

    photo =None
    try :
        for p in c .get_chat_photos (u .id ,limit =1 ):
            photo =p
            break
    except Exception :
        photo =None

    g =jk_guess_gender (c ,u ,photo )
    line =_jk_pick_line (m .chat .id ,g )

    esc =_jk_html .escape
    caption =None
    tpl =r .get (f'{m .chat .id }:customID:{hmshelp }')or r .get (f'customID:{hmshelp }')
    if tpl :
        try :
            caption =_jk_render_id_tpl (c ,m ,u ,uname ,status ,line ,tpl )
        except Exception as e :
            print (f'[id] custom template failed: {e }')
            caption =None
    if not caption :
        caption =(
        f'- هه {esc (str (line ))} ♥😂\n\n'
        f'+ ı Group : {esc (str (m .chat .title or ""))}\n\n'
        f'+ ı Group id : <code>{m .chat .id }</code>\n'
        f'+ ı id : <code>{u .id }</code>\n'
        f'+ ı User Name : {esc (uname )}\n'
        f'+ ı Status : {esc (status )}\n'
        )
    kb =jk_id_markup (u .id )
    pm =enums .ParseMode .HTML
    if photo is not None :
        try :
            return m .reply_photo (photo .file_id ,caption =caption ,reply_markup =kb ,parse_mode =pm )
        except Exception as e :
            print (f'[id] photo send failed: {e }')
    return m .reply (caption ,reply_markup =kb ,parse_mode =pm ,disable_web_page_preview =True )

def _jk_like_db (target ,voter_id ):
    """يرجع 'dup' لو صوت قبل كده، او 'ok' بعد التسجيل. القيم نصوص عشان قاعدة البيانات."""
    vkey =f'jk_idlike_v:{target }:{voter_id }'
    if r .get (vkey ):
        return 'dup'
    r .set (vkey ,'1')
    ckey =f'jk_idlike:{target }'
    try :
        r .incr (ckey )
    except Exception :
        try :
            cur =int (r .get (ckey )or 0 )
        except Exception :
            cur =0
        r .set (ckey ,str (cur +1 ))
    return 'ok'

_JK_ADMIN_LIKE_RE = _re.compile(
    r'^(?:ضيف|اضف|أضف)\s+(\d+)\s+لايك(?:ات)?$|'
    r'^(?:مسح|احذف|إحذف)\s+لايك(?:ات)?\s+(\d+)$|'
    r'^(?:مسح|احذف|إحذف)\s+(\d+)\s+لايك(?:ات)?$')

@app.on_message(filters.text & filters.group, group=-80)
def jk_source_admin_likes(c, m):
    """إضافة/مسح لايكات بطاقة الايدي بأمر مبرمج السورس فقط، بالرد على عضو."""
    text = (m.text or '').strip()
    match = _JK_ADMIN_LIKE_RE.fullmatch(text)
    if not match:
        return
    if not m.from_user or m.from_user.id != JK_SRC_DEV_ID:
        m.reply('هذا الأمر خاص بمبرمج السورس فقط 🎸', quote=True)
        m.stop_propagation()
        return
    reply = m.reply_to_message
    target_user = getattr(reply, 'from_user', None) if reply else None
    if not target_user or getattr(target_user, 'is_bot', False):
        m.reply('اكتب الأمر بالرد على رسالة المستخدم المطلوب تعديل لايكاته', quote=True)
        m.stop_propagation()
        return
    amount_text = next((x for x in match.groups() if x is not None), '0')
    try:
        amount = int(amount_text)
    except Exception:
        amount = 0
    if amount <= 0 or amount > 1_000_000:
        m.reply('اكتب عددًا بين 1 و 1000000', quote=True)
        m.stop_propagation()
        return
    key = f'jk_idlike:{target_user.id}'
    try:
        current = int(r.get(key) or 0)
    except Exception:
        current = 0
    adding = text.startswith(('ضيف', 'اضف', 'أضف'))
    updated = current + amount if adding else max(0, current - amount)
    r.set(key, str(updated))
    label = 'إضافة' if adding else 'مسح'
    shown = jk_id_likes(target_user.id)
    m.reply(f'تم {label} {amount:,} لايك ✅\nعدد اللايكات الحالي: {shown:,}', quote=True)
    m.stop_propagation()

@app .on_callback_query (filters .regex (r'^idlk_(\d+)$'),group =-70 )
async def jk_id_like_cb (c ,query ):
    import traceback as _tb
    try :
        target =int (query .data .split ('_')[1 ])
        voter =query .from_user
        is_self =voter .id ==target

        try :
            res =_jk_like_db (target ,voter .id )
        except Exception :
            print ('[idlike] db error:\n'+_tb .format_exc ())
            return await query .answer ('حصل خطأ ، جرب تاني',show_alert =True )

        if res =='dup':
            if is_self :
                return await query .answer ('خلاص يقمر انت صوت لي نفسك مرا 😂♥',show_alert =True )
            return await query .answer ('انت معجب بيه قبل كدا يقمر 😂♥',show_alert =True )

        try :
            await query .answer ('تم الاعجاب ♥')
        except Exception :
            pass

        try :
            await query .message .edit_reply_markup (reply_markup =jk_id_markup (target ))
        except Exception as e :
            print (f'[idlike] edit markup: {e }')

        if not is_self :
            try :
                await c .send_message (
                target ,
                f'<a href="tg://user?id={voter .id }">{_jk_html .escape (voter .first_name or "مستخدم")}</a> : قام هذا الشخص بالاعجاب بالايدي الخاص بك\n'
                f'الايدي الخاص به : <code>{voter .id }</code>',
                parse_mode =enums .ParseMode .HTML ,
                )
            except Exception as e :
                print (f'[idlike] dm failed: {e }')
    except Exception :
        print ('[idlike] error:\n'+_tb .format_exc ())
        try :
            await query .answer ('حصل خطأ ، جرب تاني',show_alert =True )
        except Exception :
            pass
    finally :
        query .stop_propagation ()

@app .on_message (filters .text &filters .group ,group =11 )
def rankGetHandler (c ,m ):
   k =r .get (f'{hmshelp }:botkey')
   Thread (target =get_my_rank ,args =(c ,m ,k )).start ()

def get_my_rank (c ,m ,k ):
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
   if text =='مجموعاتي':
     if not r .smembers (f'{m .from_user .id }:groups'):
       return m .reply (f'{k } ماعندك مجموعات')
     else :
       groups =len (r .smembers (f'{m .from_user .id }:groups'))
       return m .reply (f'{k } عدد مجموعاتك ↼ ( {groups } )')

   if text =='انشائي':
      create_date =get_creation_date (m .from_user .id )
      return m .reply (f'{k } الانشاء ( {create_date } )')

   if text =='الانشاء'and not m .reply_to_message :
      create_date =get_creation_date (m .from_user .id )
      return m .reply (f'{k } الانشاء ( {create_date } )')

   if (text =='الانشاء'or text =='انشائه')and m .reply_to_message :
      create_date =get_creation_date (m .reply_to_message .from_user .id )
      return m .reply (f'{k } الانشاء ( {create_date } )')

   if text =='اسمي':
     return m .reply (m .from_user .first_name ,disable_web_page_preview =True )

   if text =='معلوماتي':
      msgs =int (r .get (f'{hmshelp }{m .chat .id }:TotalMsgs:{m .from_user .id }'))
      if msgs >50 :
        tfa3l ='شد حيلك'
      if msgs >500 :
        tfa3l ='يجي منك'
      if msgs >750 :
        tfa3l ='تفاعل متوسط'
      if msgs >2500 :
        tfa3l ='متفاعل'
      if msgs >5000 :
        tfa3l ='اسطورة التفاعل'
      if msgs >10000 :
        tfa3l ='كنق التلي'
      else :
        tfa3l ='تفاعل صفر'
      if not r .get (f'{m .chat .id }:TotalEDMsgs:{m .from_user .id }{hmshelp }'):
         edits =0
      else :
         edits =int (r .get (f'{m .chat .id }:TotalEDMsgs:{m .from_user .id }{hmshelp }'))
      if not r .get (f'{m .chat .id }TotalContacts{m .from_user .id }{hmshelp }'):
         contacts =0
      else :
         contacts =int (r .get (f'{m .chat .id }TotalContacts{m .from_user .id }{hmshelp }'))
      if m .from_user .username :
         username =f'@{m .from_user .username }'
      if m .from_user .usernames :
         username =''
         for i in m .from_user .usernames :username +=f"@{i .username } "
      else :
         username ='مافي يوزر'
      rank =get_rank (m .from_user .id ,m .chat .id )
      text =f'''
⚘ المعلومات
❁ الاسم ↼ {m .from_user .mention }
❁ اليوزر ↼ {username }
❁ الايدي  ↼ {m .from_user .id }
❁ الرتبه ↼ {rank }
┄─┅═ـ═┅─┄
⚘ احصائيات الرسايل
❁ الرسايل ↼ {msgs }
❁ التعديل ↼ {edits }
❁ التفاعل ↼ {tfa3l }
'''
      return m .reply (text )

   if text =='بايو'and m .reply_to_message and m .reply_to_message .from_user :
      if r .get (f'{m .chat .id }:disableBio:{hmshelp }'):return
      get =c .get_chat (m .reply_to_message .from_user .id )
      if not get .bio :
        return m .reply (f'{k } ماعنده بايو')
      else :
        return m .reply (f'`{get .bio }`')

   if text =='بايو'and not m .reply_to_message :
      if r .get (f'{m .chat .id }:disableBio:{hmshelp }'):return
      get =c .get_chat (m .from_user .id )
      if not get .bio :
        return m .reply (f'{k } ماعندك بايو')
      else :
        return m .reply (f'`{get .bio }`')


   if text =='المجموعه'or text =='المجموعة':
      get =c .invoke (GetFullChannel (channel =c .resolve_peer (m .chat .id )))
      if get .full_chat .exported_invite :
        link =get .full_chat .exported_invite .link
      else :
        link ='مافي رابط'
      admins =get .full_chat .admins_count
      kicked =get .full_chat .kicked_count
      count =get .full_chat .participants_count
      if m .chat .photo :
        type ='photo'
        if m .chat .username :
          photo =f'https://t.me/{m .chat .username }'
        else :
          photo =c .download_media (m .chat .photo .big_file_id )
      else :
        type ='text'
      text =f'معلومات المجموعة:\n\n{k } الاسم ↢ {m .chat .title }\n{k } الايدي ↢ {m .chat .id }\n{k } عدد الاعضاء ↢ ( {count } )\n{k } عدد المشرفين ↢ ( {admins } )\n{k } عدد المحظورين ↢ ( {kicked } )\n{k } الرابط ↢ {link } '
      if type =='photo':
         m .reply_photo (photo ,caption =text )
         try :
           os .remove (photo )
         except :
           pass
         return
      else :
         return m .reply (text ,disable_web_page_preview =True )

   if text =='جهاتي':
     if not r .get (f'{m .chat .id }TotalContacts{m .from_user .id }{hmshelp }'):
       contacts =0
     else :
       contacts =int (r .get (f'{m .chat .id }TotalContacts{m .from_user .id }{hmshelp }'))
     return m .reply (f'{k } عدد جهاتك ↢ {contacts }')

   if text =='افتاري':
     if r .get (f'{m .chat .id }:disableAV:{hmshelp }'):return False
     if not m .from_user .photo :
       return m .reply (f'{k } ماقدر اجيب افتارك ارسل نقطه خاص وارجع جرب')
     else :
       if m .from_user .username :
         photo =f'http://t.me/{m .from_user .username }'
       else :
         for p in c .get_chat_photos (m .from_user .id ,limit =1 ):
           photo =p .file_id
       get_bio =c .get_chat (m .from_user .id ).bio
       if not get_bio :
         caption =None
       else :
         caption =f'`{get_bio }`'
       return m .reply_photo (photo ,caption =caption )

   if text =='افتار'and m .reply_to_message and m .reply_to_message .from_user :
     if r .get (f'{m .chat .id }:disableAV:{hmshelp }'):return False
     if not m .reply_to_message .from_user .photo :
       return m .reply (f'{k } مقدر اجيب افتاره يمكن حاظرني')
     else :
       if m .reply_to_message .from_user .username :
         photo =f'http://t.me/{m .reply_to_message .from_user .username }'
       else :
         for p in c .get_chat_photos (m .reply_to_message .from_user .id ,limit =1 ):
           photo =p .file_id
       get_bio =c .get_chat (m .reply_to_message .from_user .id ).bio
       if not get_bio :
         caption =None
       else :
         caption =f'`{get_bio }`'
       return m .reply_photo (photo ,caption =caption )

   if text .startswith ('افتار')and len (text .split ())==2 :
     if r .get (f'{m .chat .id }:disableAV:{hmshelp }'):return False
     try :
       user =int (text .split ()[1 ])
     except :
       user =text .split ()[1 ]
     try :
       get =c .get_chat (user )
       if get .photo :
         for p in c .get_chat_photos (get .id ,limit =1 ):
           photo =p .file_id
         if get .bio :
           caption =f'`{get .bio }`'
         else :
           caption =None
         return m .reply_photo (photo ,caption =caption )
     except Exception as e :
       print (e )
       return


   if text =='رتبتي':
      dev_target = int(r.get(f'{hmshelp}botowner') or owner_id)
      if m.from_user.id == PROGRAMMER_ID:
          return m.reply('رتبتك هي » مبرمج السورس')
      if m.from_user.id == dev_target:
          return m.reply('رتبتك هي » مطور البوت')
      rank =get_rank (m .from_user .id ,m .chat .id )
      return m .reply (f'رتبتك هي » {rank }')

   if text =='مسح رسائلي'or text =='مسح رسايلي':
      msgs =int (r .get (f'{hmshelp }{m .chat .id }:TotalMsgs:{m .from_user .id }'))
      r .delete (f'{hmshelp }{m .chat .id }:TotalMsgs:{m .from_user .id }')
      return m .reply (f'{k } تم مسحت ( {msgs } ) من رسائلك')

   if text =='مسح تكليجاتي':
      if not r .get (f'{m .chat .id }:TotalEDMsgs:{m .from_user .id }{hmshelp }'):
        return m .reply (f'{k } عدد تكليجاتك ↢ 0')
      msgs =int (r .get (f'{m .chat .id }:TotalEDMsgs:{m .from_user .id }{hmshelp }'))
      r .delete (f'{m .chat .id }:TotalEDMsgs:{m .from_user .id }{hmshelp }')
      return m .reply (f'{k } تم مسحت ( {msgs } ) من تكليجاتك')

   if text =='تكليجاتي'or text =='تعديلاتي':
      if not r .get (f'{m .chat .id }:TotalEDMsgs:{m .from_user .id }{hmshelp }'):
        return m .reply (f'{k } عدد تكليجاتك ↢ 0')
      msgs =int (r .get (f'{m .chat .id }:TotalEDMsgs:{m .from_user .id }{hmshelp }'))
      return m .reply (f'{k } عدد تكليجاتك ↢ {msgs }')

   if text =='رسايلي'or text =='رسائلي':
      msgs =int (r .get (f'{hmshelp }{m .chat .id }:TotalMsgs:{m .from_user .id }'))
      return m .reply (f'{k } عدد رسايلك ↢ {msgs }')

   if (text =='رسايله'or text =='رسائلة')and m .reply_to_message and m .reply_to_message .from_user :
      msgs =int (r .get (f'{hmshelp }{m .chat .id }:TotalMsgs:{m .reply_to_message .from_user .id }'))
      return m .reply (f'{k } عدد رسايله ↢ {msgs }')


   if text =='رتبته'and m .reply_to_message and m .reply_to_message .from_user :
      rank =get_rank (m .reply_to_message .from_user .id ,m .chat .id )
      status =m .chat .get_member (m .reply_to_message .from_user .id ).status
      if status ==ChatMemberStatus .OWNER :
        rank2 ='المالك'
      if status ==ChatMemberStatus .ADMINISTRATOR :
        rank2 ='مشرف'
      if status ==ChatMemberStatus .RESTRICTED :
        rank2 ='مقيد'
      if status ==ChatMemberStatus .LEFT :
        rank2 ='طالع'
      if status ==ChatMemberStatus .MEMBER :
        rank2 ='عضو'
      if status ==ChatMemberStatus .BANNED :
        rank2 ='لاقم حظر'
      m .reply (f'رتبته:\n{k } في البوت ( {rank } )\n{k } في المجموعة ( {rank2 } )\n-')

   if text =='نقل ملكية'or text =='نقل ملكيه':
     if r .get (f'{m .chat .id }:rankGOWNER:{m .from_user .id }{hmshelp }'):
       status =m .chat .get_member (m .from_user .id ).status
       if status ==ChatMemberStatus .OWNER :
          return m .reply (f'{k } انت مالك الجروب')
       else :
          for member in m .chat .get_members (filter =ChatMembersFilter .ADMINISTRATORS ):
            if member .status ==ChatMemberStatus .OWNER :
              if member .user .is_deleted :
                return m .reply (f'{k } حساب المالك محذوف')
              else :
                r .delete (f'{m .chat .id }:rankGOWNER:{m .from_user .id }{hmshelp }')
                r .srem (f'{m .chat .id }:listGOWNER:{hmshelp }',m .from_user .id )
                r .set (f'{m .chat .id }:rankGOWNER:{member .user .id }{hmshelp }')
                r .sadd (f'{m .chat .id }:listGOWNER:{hmshelp }',member .user .id )
                return m .reply (f'「 {member .user .mention } 」\n{k } نقلت له ملكية المجموعة')

   if text =="مسح المتفاعلين"or text =="تصفير المتفاعلين":
     if not owner_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } عذراً الامر يخص ↤〖 المالك 〗فقط .')
     else :
       keys =r .keys (f"{hmshelp }{m .chat .id }:TotalMsgs:*")
       for _ in keys :r .delete (_ )
       return m .reply (f"{k } تم مسحت كل المتفاعلين")

   if text =="مسح الجروبات"or text =="تصفير الجروبات":
     if not devp_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } عذراً الامر يخص ↤〖 المطور 〗فقط .')
     else :
       keys =r .keys (f"{hmshelp }:TotalGroupMsgs:*")
       for _ in keys :r .delete (_ )
       return m .reply (f"{k } تم مسحت توب الجروبات")

   if text =="ترتيبي"or text =="تفاعلي":
     users =r .keys (f"{hmshelp }{m .chat .id }:TotalMsgs:*")
     jj =[]
     for user in users :
          try :
            id =int (user .split ("TotalMsgs:")[1 ])
            msgs =r .get (user )
            jj .append ({"id":id ,"msgs":int (msgs )})
          except :
            pass
     top =get_top (jj )
     ids =[i ["id"]for i in top ]
     rank =ids .index (m .from_user .id )+1
     msgs =int (r .get (f"{hmshelp }{m .chat .id }:TotalMsgs:{m .from_user .id }"))
     return m .reply (f"{k } ترتيبك بالمتفاعلين ↢ {rank }\n{k } رسائلك بالتفاعل ↢ {msgs :,}\n-")

   if text =="المتفاعلين"or text =="توب المتفاعلين":
        users =r .keys (f"{hmshelp }{m .chat .id }:TotalMsgs:*")

        jj =[]
        for user in users :
                  try :
                    id =int (user .split ("TotalMsgs:")[1 ])

                    msgs =r .get (user )
                    name =r .get (f"{id }:bankName")or str (id )
                    jj .append ({"name":name ,"id":id ,"msgs":int (msgs )})
                  except :
                    pass
        top =get_top (jj )
        text ="- توب اكثر 20 متفاعل :\n━━━━━━━━━\n"
        count =1
        for i in top :
            if count ==21 :break
            emoji =get_emoji_bank (count )
            text +=f"{emoji }{i ['msgs']:,} l [{i ['name']}](tg://user?id={i ['id']})\n"
            count +=1
        return c .send_message (m .chat .id ,text ,disable_web_page_preview =True ,reply_to_message_id =m .id )

   if text =="الجروبات"or text =="توب الجروبات":
        groups =r .keys (f"{hmshelp }:TotalGroupMsgs:*")
        result =[]

        for group in groups :
            try :
                chat_id =int (group .split ("TotalGroupMsgs:")[1 ])
                msgs =r .get (group )
                group_title =c .get_chat (chat_id ).title
                result .append ({"group_title":group_title ,"chat_id":chat_id ,"msgs":int (msgs )})
            except :
                pass

        top_groups =get_top (result )
        response_text ="- توب اكثر 20 جروب متفاعل:\n━━━━━━━━━\n"
        count =1

        for group in top_groups :
            if count ==21 :
                break
            emoji =get_emoji_bank (count )
            response_text +=f"{emoji }{group ['msgs']:,} l {group ['group_title']}\n"
            count +=1

        return c .send_message (m .chat .id ,response_text ,disable_web_page_preview =True ,reply_to_message_id =m .id )


   if text =='كشف'and m .reply_to_message and m .reply_to_message .from_user :
       try :
           get =m .chat .get_member (m .reply_to_message .from_user .id )
           rank =get_rank (m .reply_to_message .from_user .id ,m .chat .id )
           name =m .reply_to_message .from_user .first_name
           msgs =int (r .get (f'{hmshelp }{m .chat .id }:TotalMsgs:{m .reply_to_message .from_user .id }'))
           id =m .reply_to_message .from_user .id
           if m .reply_to_message .from_user .username :
               username =f'@{m .reply_to_message .from_user .username }'
           elif m .reply_to_message .from_user .usernames :
               username =''
               for i in m .reply_to_message .from_user .usernames :username +=f"@{i .username } "
           else :
               username ='مافي يوزر'
           status =m .chat .get_member (m .reply_to_message .from_user .id ).status
           if status ==ChatMemberStatus .OWNER :
               rank2 ='المالك'
           if status ==ChatMemberStatus .ADMINISTRATOR :
               rank2 ='مشرف'
           if status ==ChatMemberStatus .RESTRICTED :
               rank2 ='مقيد'
           if status ==ChatMemberStatus .LEFT :
               rank2 ='طالع'
           if status ==ChatMemberStatus .MEMBER :
               rank2 ='عضو'
           if status ==ChatMemberStatus .BANNED :
               rank2 ='لاقم حظر'
           text =f'''
{k } الاسم ↢ {name }
{k } الايدي ↢ {id }
{k } اليوزر : ( {username } )
{k } الرتبه ↢ ( {rank } )
{k } الرسائل ↢ ( {msgs } )
{k } بالمجموعة ↢ ( {rank2 } )
{k } نوع الكشف ↢ بالرد
-
'''
           return m .reply (text ,disable_web_page_preview =True )
       except :
           return m .reply (f'{k } العضو مو بالمجموعة')

   if text .startswith ('كشف')and len (text .split ())>1 and 'tg://user?id='in m .text .html :
       print (m .text .html )
       user =user =int (re .search (r'href="([^"]+)',m .text .html ).group (1 ).split ('=')[1 ])
       ks ='بالمنشن'
       try :
           get =m .chat .get_member (user )
           name =get .user .first_name
           id =get .user .id
           msgs =int (r .get (f'{hmshelp }{m .chat .id }:TotalMsgs:{get .user .id }'))
           if get .user .username :
               username =f'@{get .user .username }'
           elif get .user .usernames :
               username =""
               for i in get .user .usernames :username +=f"@{i .username } "
           else :
               username ='ماعنده يوزر'
           status =get .status
           if status ==ChatMemberStatus .OWNER :
               rank ='المالك'
           if status ==ChatMemberStatus .ADMINISTRATOR :
               rank ='مشرف'
           if status ==ChatMemberStatus .RESTRICTED :
               rank ='مقيد'
           if status ==ChatMemberStatus .LEFT :
               rank ='طالع'
           if status ==ChatMemberStatus .MEMBER :
               rank ='عضو'
           if status ==ChatMemberStatus .BANNED :
               rank ='لاقم حظر'
       except :
           rank ='طالع'
           try :
               get =c .get_chat (user )
               name =get .first_name
               id =get .id
               msgs =int (r .get (f'{hmshelp }{m .chat .id }:TotalMsgs:{get .id }'))
               if get .user .username :
                   username =f'@{get .user .username }'
               if get .user .usernames :
                   username =""
                   for i in get .user .usernames :username +=f"@{i .username } "
               else :
                   username ='ماعنده يوزر'
           except Exception as e :
               print (e )
               return
       rank2 =get_rank (id ,m .chat .id )
       text =f'''
{k } الاسم ↢ {name }
{k } الايدي ↢{id }
{k } اليوزر : ↢ ( {username } )
{k } الرتبه ↢ ({rank2 } )
{k } الرسائل ↢ ( {msgs } )
{k } بالمجموعة ↢ ( {rank } )
{k } نوع الكشف ↢ {ks }
-
        '''
       return m .reply (text ,disable_web_page_preview =True )

   if text .startswith ('كشف')and len (text .split ())==2 :
       try :
           user =int (text .split ()[1 ])
           ks ='بالايدي'
       except :
           user =text .split ()[1 ].replace ('@','')
           ks ='باليوزر'
       try :
           get =m .chat .get_member (user )
           name =get .user .first_name
           id =get .user .id
           msgs =int (r .get (f'{hmshelp }{m .chat .id }:TotalMsgs:{get .user .id }'))
           if get .user .username :
               username =f'@{get .user .username }'
           elif get .user .usernames :
               username =""
               for i in get .user .usernames :username +=f"@{i .username } "
           else :
               username ='ماعنده يوزر'
           status =get .status
           if status ==ChatMemberStatus .OWNER :
               rank ='المالك'
           if status ==ChatMemberStatus .ADMINISTRATOR :
               rank ='مشرف'
           if status ==ChatMemberStatus .RESTRICTED :
               rank ='مقيد'
           if status ==ChatMemberStatus .LEFT :
               rank ='طالع'
           if status ==ChatMemberStatus .MEMBER :
               rank ='عضو'
           if status ==ChatMemberStatus .BANNED :
               rank ='لاقم حظر'
       except :
           rank ='طالع'
           try :
               get =c .get_chat (user )
               name =get .first_name
               id =get .id
               msgs =int (r .get (f'{hmshelp }{m .chat .id }:TotalMsgs:{get .id }'))
               if get .user .username :
                   username =f'@{get .user .username }'
               if get .user .usernames :
                   username =""
                   for i in get .user .usernames :username +=f"@{i .username } "
               else :
                   username ='ماعنده يوزر'
           except Exception as e :
               print (e )
               return
       rank2 =get_rank (id ,m .chat .id )
       text =f'''
{k } الاسم ↢ {name }
{k } الايدي ↢{id }
{k } اليوزر : ↢ ( {username } )
{k } الرتبه ↢ ({rank2 } )
{k } الرسائل ↢ ( {msgs } )
{k } بالمجموعة ↢ ( {rank } )
{k } نوع الكشف ↢ {ks }
-
        '''
       return m .reply (text ,disable_web_page_preview =True )

   if r .get (f'{m .chat .id }:addCustomID:{m .from_user .id }{hmshelp }')and text =='الغاء':
     r .delete (f'{m .chat .id }:addCustomID:{m .from_user .id }{hmshelp }')
     m .reply (f'{k } تم الغاء تعيين الايدي ')
     return

   if r .get (f'{m .chat .id }:addCustomIDG:{m .from_user .id }{hmshelp }')and text =='الغاء':
     r .delete (f'{m .chat .id }:addCustomIDG:{m .from_user .id }{hmshelp }')
     m .reply (f'{k } تم الغاء تعيين الايدي عام')
     return

   if r .get (f'{m .chat .id }:addCustomIDG:{m .from_user .id }{hmshelp }')and dev_pls (m .from_user .id ,m .chat .id ):
      r .set (f'customID:{hmshelp }',m .text )
      m .reply (f'{k } عملنا الايدي العام\n{k } تقدر تجرب شكل الايدي الجديد دلوقتي')
      r .delete (f'{m .chat .id }:addCustomIDG:{m .from_user .id }{hmshelp }')
      return

   if r .get (f'{m .chat .id }:addCustomID:{m .from_user .id }{hmshelp }')and mod_pls (m .from_user .id ,m .chat .id ):
      r .set (f'{m .chat .id }:customID:{hmshelp }',m .text )
      m .reply (f'{k } عملنا الايدي\n{k } تقدر تجرب شكل الايدي الجديد دلوقتي')
      r .delete (f'{m .chat .id }:addCustomID:{m .from_user .id }{hmshelp }')
      return

   if text =='مسح الايدي':
      if not mod_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } عذراً الامر يخص ↤〖 المدير 〗فقط .')
      if not r .get (f'{m .chat .id }:customID:{hmshelp }'):
        return m .reply (f'{k } الايدي مو معدل')
      else :
        m .reply (f'{k } تم مسحت الايدي')
        r .delete (f'{m .chat .id }:customID:{hmshelp }')
        return

   if text =='مسح الايدي العام'or text =='مسح الايدي عام':
      if not dev2_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } عذراً الامر يخص ↤〖 Dev²🎖 〗فقط .')
      if not r .get (f'customID:{hmshelp }'):
        return m .reply (f'{k } الايدي العام مو معدل')
      else :
        m .reply (f'{k } تم مسحت الايدي العام')
        r .delete (f'customID:{hmshelp }')

   if text =='الايدي':
      if not mod_pls (m .from_user .id ,m .chat .id ):
        return
      if not r .get (f'{m .chat .id }:customID:{hmshelp }'):
        return m .reply (f'{k } الايدي مو معدل')
      else :
        id =r .get (f'{m .chat .id }:customID:{hmshelp }')
        return m .reply (f'`{id }`')

   if text =='الايدي العام':
      if not dev2_pls (m .from_user .id ,m .chat .id ):
        return
      if not r .get (f'customID:{hmshelp }'):
        return m .reply (f'{k } الايدي العام مو معدل')
      else :
        id =r .get (f'customID:{hmshelp }')
        return m .reply (f'`{id }`')

   if text =='تغيير الايدي':
      if not mod_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } عذراً الامر يخص ↤〖 المدير 〗فقط .')
      else :
        id =random .choice (custom_ids )
        r .set (f'{m .chat .id }:customID:{hmshelp }',id )
        m .reply (f'{k } عملنا الايدي\n{k } تقدر تجرب شكل الايدي الجديد دلوقتي')

   if text =='تعيين الايدي':
      if not mod_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } عذراً الامر يخص ↤〖 المدير 〗فقط .')
      reply ='''
تمام، ارسل شكل الايدي الجديد الان

- الاختصارات:

{الاسم} ↼ يطلع اسم الشخص
{الايدي} ↼ يطلع ايدي الشخص
{اليوزر} ↼ يطلع يوزر الشخص
{الرتبه} ↼ يطلع رتبته الشخص
{التفاعل} ↼ يطلع تفاعل الشخص
{الرسائل} ↼ يطلع كم رسالة عند الشخص
{التعديل} ↼ يطلع كم مره عدل الشخص
{البايو} ↼ يطلع البايو اللي كاتبه
{تعليق} ↼ يطلع تعليق عشوائي
{الانشاء} ↼ يطلع انشاء الحساب

قناة اشكال الايدي https://t.me/T4_4C

'''
      m .reply (reply )
      r .set (f'{m .chat .id }:addCustomID:{m .from_user .id }{hmshelp }',1 )
      return
   if text =='تعيين الايدي عام':
      if not dev2_pls (m .from_user .id ,m .chat .id ):
        return m .reply (f'{k } عذراً الامر يخص ↤〖 Dev²🎖 〗فقط .')
      reply ='''
تمام، ارسل شكل الايدي الجديد الان

- الاختصارات:

{الاسم} ↼ يطلع اسم الشخص
{الايدي} ↼ يطلع ايدي الشخص
{اليوزر} ↼ يطلع يوزر الشخص
{الرتبه} ↼ يطلع رتبته الشخص
{التفاعل} ↼ يطلع تفاعل الشخص
{الرسائل} ↼ يطلع كم رسالة عند الشخص
{التعديل} ↼ يطلع كم مره عدل الشخص
{البايو} ↼ يطلع البايو اللي كاتبه
{تعليق} ↼ يطلع تعليق عشوائي
{الانشاء} ↼ يطلع انشاء الحساب
'''
      m .reply (reply )
      r .set (f'{m .chat .id }:addCustomIDG:{m .from_user .id }{hmshelp }',1 )
      return True


   if text =='تفعيل الايدي':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } عذراً الامر يخص ↤〖 الادمن 〗فقط .')
     else :
       if r .get (f'{m .chat .id }:enableID:{hmshelp }'):
         return m .reply ('تم تفعيل الأيدي')
       else :
         r .set (f'{m .chat .id }:enableID:{hmshelp }',1 )
         return m .reply ('تم تفعيل الأيدي')

   if text =='تعطيل الايدي':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } عذراً الامر يخص ↤〖 الادمن 〗فقط .')
     else :
       if not r .get (f'{m .chat .id }:enableID:{hmshelp }'):
         return m .reply ('تم تعطيل الأيدي')
       else :
         r .delete (f'{m .chat .id }:enableID:{hmshelp }')
         return m .reply ('تم تعطيل الأيدي')

   if text =='تفعيل افتاري':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } عذراً الامر يخص ↤〖 الادمن 〗فقط .')
     else :
       if not r .get (f'{m .chat .id }:disableAV:{hmshelp }'):
         return m .reply ('تم تفعيل الافتار')
       else :
         r .delete (f'{m .chat .id }:disableAV:{hmshelp }')
         return m .reply ('تم تفعيل الافتار')

   if text =='تعطيل افتاري':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } عذراً الامر يخص ↤〖 الادمن 〗فقط .')
     else :
       if r .get (f'{m .chat .id }:disableAV:{hmshelp }'):
         return m .reply ('تم تعطيل الافتار')
       else :
         r .set (f'{m .chat .id }:disableAV:{hmshelp }',1 )
         return m .reply ('تم تعطيل الافتار')

   if text =='تعطيل الايدي بالصوره':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } عذراً الامر يخص ↤〖 الادمن 〗فقط .')
     else :
       if r .get (f'{m .chat .id }:disableIDPHOTO:{hmshelp }'):
         return m .reply ('تم تعطيل الأيدي بالصوره')
       else :
         r .set (f'{m .chat .id }:disableIDPHOTO:{hmshelp }',1 )
         return m .reply ('تم تعطيل الأيدي بالصوره')

   if text =='تفعيل الايدي بالصوره':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } عذراً الامر يخص ↤〖 الادمن 〗فقط .')
     else :
       if not r .get (f'{m .chat .id }:disableIDPHOTO:{hmshelp }'):
         return m .reply ('تم تفعيل الأيدي بالصوره')
       else :
         r .delete (f'{m .chat .id }:disableIDPHOTO:{hmshelp }')
         return m .reply ('تم تفعيل الأيدي بالصوره')

   if text =="لقبي":
     title =m .chat .get_member (m .from_user .id ).custom_title
     if not title :
       return m .reply ("ماعندك لقب")
     else :
       return m .reply (f"لقبك هو : {title }")

   if text =='ا'or ((text =='ايدي'or text .lower ()=='id')and not m .reply_to_message ):
    return jk_send_short_id (c ,m ,k )

@app .on_message (filters .new_chat_members ,group =1 )
def addContact (c ,m ):
  for me in m .new_chat_members :
    if not m .from_user .id ==me .id :
      if not r .get (f'{m .chat .id }TotalContacts{m .from_user .id }{hmshelp }'):
        r .set (f'{m .chat .id }TotalContacts{m .from_user .id }{hmshelp }',1 )
      else :
        co =int (r .get (f'{m .chat .id }TotalContacts{m .from_user .id }{hmshelp }'))
        r .set (f'{m .chat .id }TotalContacts{m .from_user .id }{hmshelp }',co +1 )

'''

@app.on_message(filters.text & filters.group, group=17)
def setIDHandler(c,m):
    k = r.get(f'{hmshelp}:botkey')
    set_id(c,m,k)


def set_id(c,m,k):
   if not r.get(f'{m.chat.id}:enable:{hmshelp}'): r.set(f'{m.chat.id}:enable:{hmshelp}', 1)
   if r.get(f'{m.from_user.id}:mute:{m.chat.id}{hmshelp}'):  return
   if r.get(f'{m.from_user.id}:mute:{hmshelp}'):  return
   if r.get(f'{m.chat.id}:addCustom:{m.from_user.id}{hmshelp}'):  return
   if r.get(f'{m.chat.id}addCustomG:{m.from_user.id}{hmshelp}'):  return
   text = m.text
   if r.get(f'{m.chat.id}:Custom:{m.chat.id}{hmshelp}&text={text}'):
       text = r.get(f'{m.chat.id}:Custom:{m.chat.id}{hmshelp}&text={text}')
   if r.get(f'Custom:{hmshelp}&text={text}'):
       text = r.get(f'Custom:{hmshelp}&text={text}')

'''

@app .on_message (filters .text &filters .group ,group =14 )
def mutesHandler (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    Thread (target =mute_func ,args =(c ,m ,k )).start ()
