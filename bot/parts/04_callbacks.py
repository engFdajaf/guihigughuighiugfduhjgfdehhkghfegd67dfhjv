# -*- coding: utf-8 -*-
"""Callback-query handlers and controls. Generated from the supplied bot source; loaded in manifest order."""

def CallbackQueryResponse (c ,m ,channel ):
    k =r .get (f"{hmshelp }:botkey")
    if m .data =="delAdminMSG":
        if str (m .from_user .id )in m .message .text .html :
            return m .message .delete ()

    if m .data ==f"yes:{m .from_user .id }":
        try :
            c .restrict_chat_member (
            m .message .chat .id ,
            m .from_user .id ,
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
        except :
            return False
        m .edit_message_text (
        f"""
{k } تم التحقق منك وطلعت مو زومبي
{k } دلوقتي تقدر تتكلم في الجروب

""",
        reply_markup =InlineKeyboardMarkup (
        [[InlineKeyboardButton ("Channel Source",url =f"t.me/{channel }")]]
        ),
        )

    if m .data ==f"no:{m .from_user .id }":
        return m .edit_message_text (
        f"""
{k } للأسف طلعت زومبي 🧟‍♀️
{k } مالك غير تنطر حد من المشرفين يجي يتوسطلك

""",
        reply_markup =InlineKeyboardMarkup (
        [
        [
        InlineKeyboardButton (
        "رفع التقييد والسماح",
        callback_data =f"yesVER:{m .from_user .id }",
        )
        ],
        [
        InlineKeyboardButton (
        "طرد",callback_data =f"noVER:{m .from_user .id }"
        )
        ],
        ]
        ),
        )

    if m .data .startswith ("yesVER"):
        user_id =int (m .data .split (":")[1 ])
        if not admin_pls (m .from_user .id ,m .message .chat .id ):
            return m .answer (f"{k } هذا الزر يخص ( الادمن وفوق ) بس",show_alert =True )
        else :
            m .edit_message_text (f"{k } توسطلك واحد من الادمن ورفعت عنك القيود")
            try :
                c .restrict_chat_member (
                m .message .chat .id ,
                user_id ,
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
            except :
                return False

    if m .data .startswith ("noVER"):
        user_id =int (m .data .split (":")[1 ])
        if not admin_pls (m .from_user .id ,m .message .chat .id ):
            return m .answer (f"{k } هذا الزر يخص ( الادمن وفوق ) بس",show_alert =True )
        else :
            m .edit_message_text (f"{k } انقلع برا الجروب يلا")
            try :
                m .message .chat .ban_member (user_id )
                m .message .chat .unban_member (user_id )
            except :
                pass

    if m .data =="yes:del:bank":
        if not devp_pls (m .from_user .id ,m .message .chat .id ):
            return m .answer ("تعجبني ثقتك")
        else :
            m .edit_message_text ("تم صفرت البنك")
            keys =r .keys ("*:Floos")
            for a in keys :
                r .delete (a )
            for a in r .keys ("*:BankWait"):
                r .delete (a )
            for a in r .keys ("*:BankWaitB5"):
                r .delete (a )
            for a in r .keys ("*:BankWaitZRF"):
                r .delete (a )
            for a in r .keys ("*:BankWaitEST"):
                r .delete (a )
            for a in r .keys ("*:BankWaitHZ"):
                r .delete (a )
            for a in r .keys ("*:BankWait3JL"):
                r .delete (a )
            for a in r .keys ("*:Zrf"):
                r .delete (a )
            r .delete ("BankTop")
            r .delete ("BankTopZRF")
            return True

    if m .data =="no:del:bank":
        if not devp_pls (m .from_user .id ,m .message .chat .id ):
            return m .answer ("تعجبني ثقتك")
        else :
            m .message .delete ()

    if m .data ==f"topfloos:{m .from_user .id }":
        if not r .smembers ("BankList"):
            return m .answer (f"{k } مافيه حسابات بالبنك",show_alert =True )
        else :
            rep =InlineKeyboardMarkup (
            [
            [
            InlineKeyboardButton ("‣ 💸",callback_data ="None"),
            InlineKeyboardButton (
            "توب الحرامية 💰",callback_data =f"topzrf:{m .from_user .id }"
            ),
            ],
            [InlineKeyboardButton ("Channel Source",url =f"t.me/{channel }")],
            ]
            )
            if r .get ("BankTop"):
                text =r .get ("BankTop")
                if not r .get (f"{m .from_user .id }:Floos"):
                    floos =0
                else :
                    floos =int (r .get (f"{m .from_user .id }:Floos"))
                get =r .ttl ("BankTop")
                wait =time .strftime ("%M:%S",time .gmtime (get ))
                text +="\n━━━━━━━━━"
                text +=f"\n# You ) {floos :,} 💸 l {m .from_user .first_name }"
                text +=f"\n\n[قوانين التُوب](https://t.me/{botUsername }?start=rules)"
                text +=f"\n\nالقائمة تتحدث بعد {wait } دقيقة"
                return m .edit_message_text (
                text ,disable_web_page_preview =True ,reply_markup =rep
                )
            else :
                users =[]
                ccc =0
                for user in r .smembers ("BankList"):
                    ccc +=1
                    id =int (user )
                    if r .get (f"{id }:bankName"):
                        name =r .get (f"{id }:bankName")[:10 ]
                    else :
                        try :
                            name =c .get_chat (id ).first_name
                            r .set (f"{id }:bankName",name )
                        except :
                            name ="INVALID_NAME"
                            r .set (f"{id }:bankName",name )
                    if not r .get (f"{id }:Floos"):
                        floos =0
                    else :
                        floos =int (r .get (f"{id }:Floos"))
                    users .append ({"name":name ,"money":floos })
                top =get_top (users )
                text ="توب 20 اغنى اشخاص:\n\n"
                count =0
                for user in top :
                    count +=1
                    if count ==21 :
                        break
                    emoji =get_emoji_bank (count )
                    floos =user ["money"]
                    name =user ["name"]
                    text +=f'**{emoji }{floos :,}** 💸 l {name .replace ("*","").replace ("`","").replace ("|","").replace ("#","").replace ("<","").replace (">","").replace ("_","")}\n'
                r .set ("BankTop",text ,ex =300 )
                if not r .get (f"{m .from_user .id }:Floos"):
                    floos_from_user =0
                else :
                    floos_from_user =int (r .get (f"{m .from_user .id }:Floos"))
                text +="\n━━━━━━━━━"
                text +=f"\n# You ) {floos_from_user :,} 💸 l {m .from_user .first_name }"
                text +=f"\n\n[قوانين التُوب](https://t.me/{botUsername }?start=rules)"
                get =r .ttl ("BankTop")
                wait =time .strftime ("%M:%S",time .gmtime (get ))
                text +=f"\n\nالقائمة تتحدث بعد {wait } دقيقة"
                m .edit_message_text (
                text ,disable_web_page_preview =True ,reply_markup =rep
                )

    if m .data ==f"topzrf:{m .from_user .id }":
        if not r .smembers ("BankList"):
            return m .answer (f"{k } مافيه حسابات بالبنك",show_alert =True )
        else :
            rep =InlineKeyboardMarkup (
            [
            [
            InlineKeyboardButton (
            "توب الفلوس 💸",callback_data =f"topfloos:{m .from_user .id }"
            ),
            InlineKeyboardButton ("‣ 💰",callback_data ="None"),
            ],
            [InlineKeyboardButton ("Channel Source",url =f"t.me/{channel }")],
            ]
            )
            if r .get ("BankTopZRF"):
                text =r .get ("BankTopZRF")
                if not r .get (f"{m .from_user .id }:Zrf"):
                    zrf =0
                else :
                    zrf =int (r .get (f"{m .from_user .id }:Zrf"))
                get =r .ttl ("BankTopZRF")
                wait =time .strftime ("%M:%S",time .gmtime (get ))
                text +="\n━━━━━━━━━"
                text +=f"\n# You ) {zrf :,} 💰 l {m .from_user .first_name }"
                text +=f"\n\n[قوانين التُوب](https://t.me/{botUsername }?start=rules)"
                text +=f"\n\nالقائمة تتحدث بعد {wait } دقيقة"
                return m .edit_message_text (
                text ,disable_web_page_preview =True ,reply_markup =rep
                )
            else :
                users =[]
                ccc =0
                for user in r .smembers ("BankList"):
                    ccc +=1
                    id =int (user )
                    if r .get (f"{id }:bankName"):
                        name =r .get (f"{id }:bankName")[:10 ]
                    else :
                        try :
                            name =c .get_chat (id ).first_name
                            r .set (f"{id }:bankName",name )
                        except :
                            name ="INVALID_NAME"
                            r .set (f"{id }:bankName",name )
                    if not r .get (f"{id }:Zrf"):
                        pass
                    else :
                        zrf =int (r .get (f"{id }:Zrf"))
                        users .append ({"name":name ,"money":zrf })
                top =get_top (users )
                text ="توب 20 اكثر الحراميه زرفًا:\n\n"
                count =0
                for user in top :
                    count +=1
                    if count ==21 :
                        break
                    emoji =get_emoji_bank (count )
                    floos =user ["money"]
                    name =user ["name"]
                    text +=f'**{emoji }{floos }** 💰 l {name .replace ("*","").replace ("`","").replace ("|","").replace ("#","").replace ("<","").replace (">","").replace ("_","")}\n'
                r .set ("BankTopZRF",text ,ex =300 )
                if not r .get (f"{m .from_user .id }:Zrf"):
                    floos_from_user =0
                else :
                    floos_from_user =int (r .get (f"{m .from_user .id }:Zrf"))
                text +="\n━━━━━━━━━"
                text +=f"\n# You ) {floos_from_user } 💰 l {m .from_user .first_name }"
                text +=f"\n\n[قوانين التُوب](https://t.me/{botUsername }?start=rules)"
                get =r .ttl ("BankTopZRF")
                wait =time .strftime ("%M:%S",time .gmtime (get ))
                text +=f"\n\nالقائمة تتحدث بعد {wait } دقيقة"
                m .edit_message_text (
                text ,disable_web_page_preview =True ,reply_markup =rep
                )

    """
   if m.data == f'toplast:{m.from_user.id}':
     if not r.get(f'BankTopLast') and not r.get(f'BankTopLastZrf'):
       return m.answer(f'{k} مافي توب اسبوع الي فات',show_alert=True)
     else:
       text = 'توب أوائل الأسبوع الي راح:\n'
       text += r.get(f'BankTopLast')
       text += '\n\nتوب حرامية الاسبوع اللي راح:\n'
       text += r.get(f'BankTopLastZrf')
       text += '\n༄'
       rep = InlineKeyboardMarkup (
         [[InlineKeyboardButton ('Channel Source', url=f't.me/{channel}')]]
       )
       m.edit_message_text(text, disable_web_page_preview=True,reply_markup=rep)
   """

    name =get_bot_name()
    if m .data ==f"RPS:rock++{m .from_user .id }":
        RPS =["paper","scissors","rock"]
        kk =random .choice (RPS )
        if kk =="scissors":
            _jk_rps_extra =jk_win_extra (m .from_user .id )
            rep =InlineKeyboardMarkup (
            [[InlineKeyboardButton ("Channel Source",url =f"t.me/{channel }")]]
            )
            m .edit_message_text (
            f"""
أنت: 🪨
أنا: ✂️

النتيجة: ⁪⁬⁪⁬ 🏆 {m .from_user .first_name }{_jk_rps_extra }
""",
            disable_web_page_preview =True ,
            reply_markup =rep ,
            )

        if kk =="paper":
            rep =InlineKeyboardMarkup (
            [[InlineKeyboardButton ("Channel Source",url =f"t.me/{channel }")]]
            )
            m .edit_message_text (
            f"""
أنت: 🪨
أنا: 📃

النتيجة: ⁪⁬⁪⁬ 🏆️ {name .replace ("*","").replace ("`","").replace ("|","").replace ("#","").replace ("<","").replace (">","").replace ("_","")}
""",
            disable_web_page_preview =True ,
            reply_markup =rep ,
            )
        if kk =="rock":
            rep =InlineKeyboardMarkup (
            [[InlineKeyboardButton ("Channel Source",url =f"t.me/{channel }")]]
            )
            m .edit_message_text (
            f"""
أنت: 🪨
أنا: 🪨

النتيجة: ⁪⁬⁪⁬ ⚖️ {name .replace ("*","").replace ("`","").replace ("|","").replace ("#","").replace ("<","").replace (">","").replace ("_","")}
""",
            disable_web_page_preview =True ,
            reply_markup =rep ,
            )

    if m .data ==f"gowner+{m .from_user .id }":
        if not gowner_pls (m .from_user .id ,m .message .chat .id ):
            m .asnwer ("هذا الامر للمالك الاساسي و فوق بس",show_alert =True )
            return m .message .delete ()
        else :
            command =m .message .reply_to_message .text .split (None ,2 )[2 ]
            r .hset (hmshelp +f"locks-{m .message .chat .id }",command ,0 )
            return m .edit_message_text (
            f"- تم تعيين الامر ( {command } ) للمالك الاساسي وفوق فقط"
            )

    if m .data ==f"owner+{m .from_user .id }":
        if not gowner_pls (m .from_user .id ,m .message .chat .id ):
            m .asnwer ("هذا الامر للمالك الاساسي و فوق بس",show_alert =True )
            return m .message .delete ()
        else :
            command =m .message .reply_to_message .text .split (None ,2 )[2 ]
            r .hset (hmshelp +f"locks-{m .message .chat .id }",command ,1 )
            return m .edit_message_text (
            f"- تم تعيين الامر ( {command } ) للمالك وفوق فقط"
            )

    if m .data ==f"mod+{m .from_user .id }":
        if not gowner_pls (m .from_user .id ,m .message .chat .id ):
            m .asnwer ("هذا الامر للمالك الاساسي و فوق بس",show_alert =True )
            return m .message .delete ()
        else :
            command =m .message .reply_to_message .text .split (None ,2 )[2 ]
            r .hset (hmshelp +f"locks-{m .message .chat .id }",command ,2 )
            return m .edit_message_text (
            f"- تم تعيين الامر ( {command } ) للمدير وفوق فقط"
            )

    if m .data ==f"admin+{m .from_user .id }":
        if not gowner_pls (m .from_user .id ,m .message .chat .id ):
            m .asnwer ("هذا الامر للمالك الاساسي و فوق بس",show_alert =True )
            return m .message .delete ()
        else :
            command =m .message .reply_to_message .text .split (None ,2 )[2 ]
            r .hset (hmshelp +f"locks-{m .message .chat .id }",command ,3 )
            return m .edit_message_text (
            f"- تم تعيين الامر ( {command } ) للادمن وفوق فقط"
            )

    if m .data ==f"pre+{m .from_user .id }":
        if not gowner_pls (m .from_user .id ,m .message .chat .id ):
            m .asnwer ("هذا الامر للمالك الاساسي و فوق بس",show_alert =True )
            return m .message .delete ()
        else :
            command =m .message .reply_to_message .text .split (None ,2 )[2 ]
            r .hset (hmshelp +f"locks-{m .message .chat .id }",command ,4 )
            return m .edit_message_text (
            f"- تم تعيين الامر ( {command } ) للمميز وفوق فقط"
            )

    if m .data ==f"RPS:paper++{m .from_user .id }":
        RPS =["paper","scissors","rock"]
        kk =random .choice (RPS )
        if kk =="rock":
            _jk_rps_extra =jk_win_extra (m .from_user .id )
            rep =InlineKeyboardMarkup (
            [[InlineKeyboardButton ("Channel Source",url =f"t.me/{channel }")]]
            )
            m .edit_message_text (
            f"""
أنت: 📃
أنا: 🪨

النتيجة: ⁪⁬⁪⁬ 🏆 {m .from_user .first_name }{_jk_rps_extra }
""",
            disable_web_page_preview =True ,
            reply_markup =rep ,
            )

        if kk =="scissors":
            rep =InlineKeyboardMarkup (
            [[InlineKeyboardButton ("Channel Source",url =f"t.me/{channel }")]]
            )
            m .edit_message_text (
            f"""
أنت: 📃
أنا: ✂️

النتيجة: ⁪⁬⁪⁬ 🏆️ {name .replace ("*","").replace ("`","").replace ("|","").replace ("#","").replace ("<","").replace (">","").replace ("_","")}
""",
            disable_web_page_preview =True ,
            reply_markup =rep ,
            )
        if kk =="paper":
            rep =InlineKeyboardMarkup (
            [[InlineKeyboardButton ("Channel Source",url =f"t.me/{channel }")]]
            )
            m .edit_message_text (
            f"""
أنت: 📃
أنا: 📃

النتيجة: ⁪⁬⁪⁬ ⚖️ {name .replace ("*","").replace ("`","").replace ("|","").replace ("#","").replace ("<","").replace (">","").replace ("_","")}
""",
            disable_web_page_preview =True ,
            reply_markup =rep ,
            )

    if m .data ==f"RPS:scissors++{m .from_user .id }":
        RPS =["paper","scissors","rock"]
        kk =random .choice (RPS )
        if kk =="paper":
            _jk_rps_extra =jk_win_extra (m .from_user .id )
            rep =InlineKeyboardMarkup (
            [[InlineKeyboardButton ("Channel Source",url =f"t.me/{channel }")]]
            )
            m .edit_message_text (
            f"""
أنت: ✂️
أنا: 📃

النتيجة: ⁪⁬⁪⁬ 🏆 {m .from_user .first_name }{_jk_rps_extra }
""",
            disable_web_page_preview =True ,
            reply_markup =rep ,
            )

        if kk =="rock":
            rep =InlineKeyboardMarkup (
            [[InlineKeyboardButton ("Channel Source",url =f"t.me/{channel }")]]
            )
            m .edit_message_text (
            f"""
أنت: ✂️
أنا: 🪨

النتيجة: ⁪⁬⁪⁬ 🏆️ {name .replace ("*","").replace ("`","").replace ("|","").replace ("#","").replace ("<","").replace (">","").replace ("_","")}
""",
            disable_web_page_preview =True ,
            reply_markup =rep ,
            )
        if kk =="scissors":
            rep =InlineKeyboardMarkup (
            [[InlineKeyboardButton ("Channel Source",url =f"t.me/{channel }")]]
            )
            m .edit_message_text (
            f"""
أنت: ✂️
أنا: ✂️

النتيجة: ⁪⁬⁪⁬ ⚖️ {name .replace ("*","").replace ("`","").replace ("|","").replace ("#","").replace ("<","").replace (">","").replace ("_","")}
""",
            disable_web_page_preview =True ,
            reply_markup =rep ,
            )

@app .on_chat_member_updated ()
async def monitor_admin_behavior (client ,chat_member_updated ):
    try :
        old =chat_member_updated .old_chat_member
        new =chat_member_updated .new_chat_member
        if not (old and new and new .status ==ChatMemberStatus .BANNED
        and old .status in (ChatMemberStatus .MEMBER ,ChatMemberStatus .RESTRICTED )):
            return
        admin =chat_member_updated .from_user
        chat =chat_member_updated .chat
        if chat .type ==ChatType .CHANNEL :
            return
        if not admin or admin .is_bot or admin .id ==client .me .id or admin .id ==new .user .id :
            return
        if jk_dev_safe (admin .id ,chat .id ):
            return
        event_key = f"{chat.id}:kickEventHandled:{new.user.id}:{admin.id}{hmshelp}"
        if r.get(event_key):
            r.delete(event_key)
            return
        am =await client .get_chat_member (chat .id ,admin .id )
        if am .status !=ChatMemberStatus .ADMINISTRATOR :
            return
        n =jk_kick_inc (chat .id ,admin .id )
        await client .send_message (chat .id ,jk_kick_notice (new .user ,n ))
        if n >=JK_KICK_LIMIT :
            ok =True
            try :
                try :
                    await client .ban_chat_member (chat .id ,admin .id )
                except Exception :
                    await client .promote_chat_member (chat .id ,admin .id ,privileges =jk_no_priv ())
                    await client .ban_chat_member (chat .id ,admin .id )
            except Exception as e :
                ok =False
                print (f"ban admin: {e }")
            jk_kick_reset (chat .id ,admin .id )
            if not ok :
                jk_sync_admin (chat .id ,admin .id ,ChatMemberStatus .ADMINISTRATOR )
            _th .Thread (target =jk_purge_alert ,args =(client ,chat ,admin ,ok ),daemon =True ).start ()
    except Exception as e :
        print (f"monitor_admin_behavior: {e }")

@app .on_message (filters .text &filters .group ,group =999 )
def customCummandHandler (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    Thread (target =addcommand ,args =(c ,m ,k )).start ()
