# -*- coding: utf-8 -*-
"""Entertainment and user interaction. Generated from the supplied bot source; loaded in manifest order."""

# اسم الرتبة (بعد توحيد الاسم) -> مفتاح وسائط المصنع. الوسائط بتتضاف من «قسم وسائط التسالي» في المصنع.
JK_FUN_MEDIA_CATEGORY = {
    "كيكه": "cake", "عسل": "honey", "نصاب": "nasab", "حمار": "donkey", "بقره": "cow",
    "كلب": "dog", "قرد": "monkey", "تيس": "goat", "ثور": "bull", "هكر": "hacker",
    "دجاجه": "chicken", "ملكه": "queen", "صياد": "hunter", "خروف": "sheep",
}

JK_SPIT_REPLIES = (
    "يععع، ده تف عليك يا معفن 😂",
    "يا ساتر على قلة الذوق! خدلك منديل واعتذر 😭",
    "تف؟ دي أقوى نكتة عندك ولا لسه؟ 😏",
    "يا جماعة حد يجيب مطهر قبل ما الموضوع يكبر 🤢😂",
    "الذوق أخد إجازة والضحك حضر بداله 😂",
    "تم تسجيل مخالفة قرف.. العقوبة منديلين واعتذار 😁",
    "خد حقك بكلمة حلوة وسيب البوت يلم الليلة 😇",
    "يا معلم دي تسلية مش إعلان حرب، اهدى شوية 😂",
    "واضح إن الكلام خلص فبدأت الحركات الغريبة 😅",
    "قلة ذوق رسمي.. بس البوت هيعدّيها المرة دي 😏",
)


def jk_fun_factory_media_items(category):
   """قراءة مرفقات المصنع المشتركة مع منع خروج أي مسار عن مجلد الوسائط."""
   import json as _json, os as _os
   cfg = globals().get("RUNTIME_CONFIG") or {}
   base = cfg.get("factory_fun_media_dir")
   if not base:
      runtime_path = globals().get("__file__") or ""
      root = _os.path.abspath(runtime_path)
      for _ in range(4):
         root = _os.path.dirname(root)
      base = _os.path.join(root, "data", "factory_assets", "fun_media")
   base = _os.path.realpath(base)
   try:
      with open(_os.path.join(base, "index.json"), encoding="utf-8") as _f:
         entries = _json.load(_f).get(category, [])
   except Exception:
      return []
   out = []
   if not isinstance(entries, list):
      return out
   for item in entries:
      if not isinstance(item, dict) or item.get("type") not in ("sticker", "video", "animation"):
         continue
      rel = item.get("path")
      if not isinstance(rel, str):
         continue
      path = _os.path.realpath(_os.path.join(base, rel))
      try:
         if _os.path.commonpath((base, path)) == base and _os.path.isfile(path):
            out.append({"path": path, "type": item["type"]})
      except (OSError, ValueError):
         continue
   return out


def jk_fun_send_sticker(c, m, path, emoji=""):
   """يبعت الملصق كملصق حقيقي (webp/tgs/webm). pyrogram 2.0.x بيبعت الـwebm كملف عادي
   لأنه مش بيحط خصائص الملصق، فبنبعته بالـraw API وبنرجع للطريقة العادية لو فشل."""
   import os as _os, inspect as _inspect
   ext = _os.path.splitext(path)[1].lower()
   try:
      from pyrogram import raw as _raw
      mime = {".webm": "video/webm", ".tgs": "application/x-tgsticker"}.get(ext, "image/webp")
      attrs = [
         _raw.types.DocumentAttributeSticker(alt=emoji or "🙂", stickerset=_raw.types.InputStickerSetEmpty()),
         _raw.types.DocumentAttributeFilename(file_name=_os.path.basename(path)),
      ]
      if ext == ".webm":
         attrs.insert(1, _raw.types.DocumentAttributeVideo(duration=3, w=512, h=512))
      f = c.save_file(path)
      media = _raw.types.InputMediaUploadedDocument(mime_type=mime, file=f, attributes=attrs)
      params = _inspect.signature(_raw.functions.messages.SendMedia.__init__).parameters
      kw = dict(peer=c.resolve_peer(m.chat.id), media=media, message="", random_id=c.rnd_id())
      if "reply_to" in params:
         kw["reply_to"] = _raw.types.InputReplyToMessage(reply_to_msg_id=m.id)
      else:
         kw["reply_to_msg_id"] = m.id
      return c.invoke(_raw.functions.messages.SendMedia(**kw))
   except Exception as _e:
      print(f"fun sticker raw: {type(_e).__name__}: {_e}", flush=True)
      return c.send_sticker(m.chat.id, path, reply_to_message_id=m.id)


def jk_fun_send_factory_media(c, m, category, text):
   """يبعت نص الأمر مع وسيط عشوائي إن وجد؛ لو الوسيط فشل يجرب غيره، وآخر حاجة النص وحده."""
   import random as _random
   items = jk_fun_factory_media_items(category)
   if not items:
      return m.reply(text, quote=True, parse_mode="html")
   _random.shuffle(items)
   for item in items[:3]:
      path, kind = item["path"], item["type"]
      try:
         if kind == "sticker":
            sent = jk_fun_send_sticker(c, m, path)
            try:
               m.reply(text, quote=True, parse_mode="html")
            except Exception as _e:
               print(f"fun media text: {type(_e).__name__}: {_e}", flush=True)
            return sent
         if kind == "animation":
            return m.reply_animation(path, caption=text, quote=True, parse_mode="html")
         return m.reply_video(path, caption=text, quote=True, parse_mode="html")
      except Exception as _e:
         print(f"fun media send [{category}/{kind}] {path}: {type(_e).__name__}: {_e}", flush=True)
   return m.reply(text, quote=True, parse_mode="html")


def jk_fun_spit(c, m):
   """أمر «تف»: يعرض اسمَي الحسابين بوضوح ثم يضع التعليق الساخر في نهاية الرد."""
   import html as _html, random as _random
   target = getattr(getattr(m, "reply_to_message", None), "from_user", None)
   if not m.from_user or not target:
      return m.reply("رد على رسالة الشخص اللي عايز تتف عليه 😁", quote=True)
   if int(target.id) == int(hmshelp):
      return m.reply("اصفخص عليك منتن ءتفووووو😹👅", quote=True)
   if int(target.id) == int(m.from_user.id):
      return m.reply("مش على نفسك يا نجم، اختار ضحية تانية 😂", quote=True)
   def display_name(user):
      return " ".join(part.strip() for part in
                      (getattr(user, "first_name", ""), getattr(user, "last_name", "")) if part and part.strip()) or "عضو"
   who = _html.escape(display_name(m.from_user))
   victim = _html.escape(display_name(target))
   reply_text = (f"👤 الشخص اللي تفّ:\n{who}\n\n"
                 f"🎯 الشخص اللي اتفّ عليه:\n{victim}\n\n"
                 f"💬 تعليق البوت:\n{_random.choice(JK_SPIT_REPLIES)}")
   return jk_fun_send_factory_media(c, m, "spit", reply_text)


def funFunc (c ,m ,k ,channel ):
   if r .get (f'{m .chat .id }:disableFun:{hmshelp }'):return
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
   if jk_fun_try (c ,m ,text ):return
   if text in ('تف', 'تفل'):
      return jk_fun_spit(c, m)

   if text =='رفع كيك'or text =='رفع كيكه'or text =='رفع كيكة':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if False and r .sismember (f'{hmshelp }:CakeList:{m .chat .id }',id ):
         return m .reply ('العضو كيكه من قبل ⚠️')
       else :
         r .sadd (f'{hmshelp }:CakeList:{m .chat .id }',id )
         r .set (f'{hmshelp }:CakeName:{id }',mention )
         return m .reply ('تم رفع كيكه بنجاح ✅')

   if text =='تنزيل كيك'or text =='تنزيل كيكه'or text =='تنزيل كيكة':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if not r .sismember (f'{hmshelp }:CakeList:{m .chat .id }',id ):
         return m .reply ('العضو مو كيكه ⚠️')
       else :
         r .srem (f'{hmshelp }:CakeList:{m .chat .id }',id )
         r .delete (f'{hmshelp }:CakeName:{id }')
         return m .reply ('تم تنزيل كيكه بنجاح ✅')

   if text =='قائمه الكيك'or text =='قائمة الكيك':
     if not r .smembers (f'{hmshelp }:CakeList:{m .chat .id }'):
       return m .reply (f'{k } قائمة الكيك فاضية')
     else :
       return jk_fun_list (c ,m ,f'{hmshelp }:CakeList:{m .chat .id }',f'{hmshelp }:CakeName:', 'الكيك', '🍰', 'كيكة')

   if text =='مسح قائمة الكيك'or text =='مسح قائمه الكيك':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
     else :
       if not r .smembers (f'{hmshelp }:CakeList:{m .chat .id }'):
         return m .reply (f'{k } قائمة الكيك فاضية')
       else :
         m .reply (f'{k } تم مسحت قائمة الكيك')
         for cake in r .smembers (f'{hmshelp }:CakeList:{m .chat .id }'):
           r .srem (f'{hmshelp }:CakeList:{m .chat .id }',int (cake ))
           r .delete (f'{hmshelp }:CakeName:{cake }')


   if text =='رفع عسل':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if False and r .sismember (f'{hmshelp }:3SLList:{m .chat .id }',id ):
         return m .reply ('العضو عسل من قبل ⚠️')
       else :
         r .sadd (f'{hmshelp }:3SLList:{m .chat .id }',id )
         r .set (f'{hmshelp }:3SLName:{id }',mention )
         return m .reply ('تم رفع عسل بنجاح ✅')

   if text =='تنزيل عسل':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if not r .sismember (f'{hmshelp }:3SLList:{m .chat .id }',id ):
         return m .reply ('العضو مو عسل ⚠️')
       else :
         r .srem (f'{hmshelp }:3SLList:{m .chat .id }',id )
         r .delete (f'{hmshelp }:3SLName:{id }')
         return m .reply ('تم تنزيل عسل بنجاح ✅')

   if text =='قائمه العسل'or text =='قائمة العسل':
     if not r .smembers (f'{hmshelp }:3SLList:{m .chat .id }'):
       return m .reply (f'{k } قائمة العسل فاضية')
     else :
       return jk_fun_list (c ,m ,f'{hmshelp }:3SLList:{m .chat .id }',f'{hmshelp }:3SLName:', 'العسل', '🍯', 'عسل')

   if text =='مسح قائمة العسل'or text =='مسح قائمه العسل':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
     else :
       if not r .smembers (f'{hmshelp }:3SLList:{m .chat .id }'):
         return m .reply (f'{k } قائمة العسل فاضية')
       else :
         m .reply (f'{k } تم مسحت قائمة العسل')
         for cake in r .smembers (f'{hmshelp }:3SLList:{m .chat .id }'):
           r .srem (f'{hmshelp }:3SLList:{m .chat .id }',int (cake ))
           r .delete (f'{hmshelp }:3SLName:{cake }')


   if text =='رفع نصاب':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if False and r .sismember (f'{hmshelp }:ZQList:{m .chat .id }',id ):
         return m .reply ('العضو نصاب من قبل ⚠️')
       else :
         r .sadd (f'{hmshelp }:ZQList:{m .chat .id }',id )
         r .set (f'{hmshelp }:ZQName:{id }',mention )
         return m .reply ('تم رفع نصاب بنجاح ✅')

   if text =='تنزيل نصاب':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if not r .sismember (f'{hmshelp }:ZQList:{m .chat .id }',id ):
         return m .reply ('العضو مو نصاب ⚠️')
       else :
         r .srem (f'{hmshelp }:ZQList:{m .chat .id }',id )
         r .delete (f'{hmshelp }:ZQName:{id }')
         return m .reply ('تم تنزيل نصاب بنجاح ✅')

   if text =='قائمه النصابين'or text =='قائمة النصابين':
     if not r .smembers (f'{hmshelp }:ZQList:{m .chat .id }'):
       return m .reply (f'{k } قائمة النصابين فاضية')
     else :
       return jk_fun_list (c ,m ,f'{hmshelp }:ZQList:{m .chat .id }',f'{hmshelp }:ZQName:', 'النصابين', '💩', 'نصاب')

   if text =='مسح قائمة النصابين'or text =='مسح قائمه النصابين':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
     else :
       if not r .smembers (f'{hmshelp }:ZQList:{m .chat .id }'):
         return m .reply (f'{k } قائمة النصابين فاضية')
       else :
         m .reply (f'{k } تم مسحت قائمة النصابين')
         for cake in r .smembers (f'{hmshelp }:ZQList:{m .chat .id }'):
           r .srem (f'{hmshelp }:ZQList:{m .chat .id }',int (cake ))
           r .delete (f'{hmshelp }:ZQName:{cake }')


   if text =='رفع حمار':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if False and r .sismember (f'{hmshelp }:7MRList:{m .chat .id }',id ):
         return m .reply ('العضو حمار من قبل ⚠️')
       else :
         r .sadd (f'{hmshelp }:7MRList:{m .chat .id }',id )
         r .set (f'{hmshelp }:7MRName:{id }',mention )
         return m .reply ('تم رفع حمار بنجاح ✅')

   if text =='تنزيل حمار':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if not r .sismember (f'{hmshelp }:7MRList:{m .chat .id }',id ):
         return m .reply ('العضو مو حمار ⚠️')
       else :
         r .srem (f'{hmshelp }:7MRList:{m .chat .id }',id )
         r .delete (f'{hmshelp }:7MRName:{id }')
         return m .reply ('تم تنزيل حمار بنجاح ✅')

   if text =='قائمه الحمير'or text =='قائمة الحمير':
     if not r .smembers (f'{hmshelp }:7MRList:{m .chat .id }'):
       return m .reply (f'{k } قائمة الحمير فاضية')
     else :
       return jk_fun_list (c ,m ,f'{hmshelp }:7MRList:{m .chat .id }',f'{hmshelp }:7MRName:', 'الحمير', '🦓', 'حمار')

   if text =='مسح قائمة الحمير'or text =='مسح قائمه الحمير':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
     else :
       if not r .smembers (f'{hmshelp }:7MRList:{m .chat .id }'):
         return m .reply (f'{k } قائمة الحمير فاضية')
       else :
         m .reply (f'{k } تم مسحت قائمة الحمير')
         for cake in r .smembers (f'{hmshelp }:7MRList:{m .chat .id }'):
           r .srem (f'{hmshelp }:7MRList:{m .chat .id }',int (cake ))
           r .delete (f'{hmshelp }:7MRName:{cake }')


   if text =='رفع بقرة'or text =='رفع بقره':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if False and r .sismember (f'{hmshelp }:COWList:{m .chat .id }',id ):
         return m .reply ('العضو بقرة من قبل ⚠️')
       else :
         r .sadd (f'{hmshelp }:COWList:{m .chat .id }',id )
         r .set (f'{hmshelp }:COWName:{id }',mention )
         return m .reply ('تم رفع بقرة بنجاح ✅')

   if text =='تنزيل بقرة'or text =='تنزيل بقره':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if not r .sismember (f'{hmshelp }:COWList:{m .chat .id }',id ):
         return m .reply ('العضو مو بقرة ⚠️')
       else :
         r .srem (f'{hmshelp }:COWList:{m .chat .id }',id )
         r .delete (f'{hmshelp }:COWName:{id }')
         return m .reply ('تم تنزيل بقرة بنجاح ✅')

   if text =='قائمه البقر'or text =='قائمة البقر':
     if not r .smembers (f'{hmshelp }:COWList:{m .chat .id }'):
       return m .reply (f'{k } قائمة البقر فاضية')
     else :
       return jk_fun_list (c ,m ,f'{hmshelp }:COWList:{m .chat .id }',f'{hmshelp }:COWName:', 'البقر', '🐄', 'بقرة')

   if text =='مسح قائمة البقر'or text =='مسح قائمه البقر':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
     else :
       if not r .smembers (f'{hmshelp }:COWList:{m .chat .id }'):
         return m .reply (f'{k } قائمة البقر فاضية')
       else :
         m .reply (f'{k } تم مسحت قائمة البقر')
         for cake in r .smembers (f'{hmshelp }:COWList:{m .chat .id }'):
           r .srem (f'{hmshelp }:COWList:{m .chat .id }',int (cake ))
           r .delete (f'{hmshelp }:COWName:{cake }')


   if text =='رفع كلب':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if False and r .sismember (f'{hmshelp }:DOGList:{m .chat .id }',id ):
         return m .reply ('العضو كلب من قبل ⚠️')
       else :
         r .sadd (f'{hmshelp }:DOGList:{m .chat .id }',id )
         r .set (f'{hmshelp }:DOGName:{id }',mention )
         return m .reply ('تم رفع كلب بنجاح ✅')

   if text =='تنزيل كلب':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if not r .sismember (f'{hmshelp }:DOGList:{m .chat .id }',id ):
         return m .reply ('العضو مو كلب ⚠️')
       else :
         r .srem (f'{hmshelp }:DOGList:{m .chat .id }',id )
         r .delete (f'{hmshelp }:DOGName:{id }')
         return m .reply ('تم تنزيل كلب بنجاح ✅')

   if text =='قائمه الكلاب'or text =='قائمة الكلاب':
     if not r .smembers (f'{hmshelp }:DOGList:{m .chat .id }'):
       return m .reply (f'{k } قائمة الكلاب فاضية')
     else :
       return jk_fun_list (c ,m ,f'{hmshelp }:DOGList:{m .chat .id }',f'{hmshelp }:DOGName:', 'الكلاب', '🐩', 'كلب')

   if text =='مسح قائمة الكلاب'or text =='مسح قائمه الكلاب':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
     else :
       if not r .smembers (f'{hmshelp }:DOGList:{m .chat .id }'):
         return m .reply (f'{k } قائمة الكلاب فاضية')
       else :
         m .reply (f'{k } تم مسحت قائمة الكلاب')
         for cake in r .smembers (f'{hmshelp }:DOGList:{m .chat .id }'):
           r .srem (f'{hmshelp }:DOGList:{m .chat .id }',int (cake ))
           r .delete (f'{hmshelp }:DOGName:{cake }')


   if text =='رفع قرد':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if False and r .sismember (f'{hmshelp }:MONList:{m .chat .id }',id ):
         return m .reply ('العضو قرد من قبل ⚠️')
       else :
         r .sadd (f'{hmshelp }:MONList:{m .chat .id }',id )
         r .set (f'{hmshelp }:MONName:{id }',mention )
         return m .reply ('تم رفع قرد بنجاح ✅')

   if text =='تنزيل قرد':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if not r .sismember (f'{hmshelp }:MONList:{m .chat .id }',id ):
         return m .reply ('العضو مو قرد ⚠️')
       else :
         r .srem (f'{hmshelp }:MONList:{m .chat .id }',id )
         r .delete (f'{hmshelp }:MONName:{id }')
         return m .reply ('تم تنزيل قرد بنجاح ✅')

   if text =='قائمه القرود'or text =='قائمة القرود':
     if not r .smembers (f'{hmshelp }:MONList:{m .chat .id }'):
       return m .reply (f'{k } قائمة القرود فاضية')
     else :
       return jk_fun_list (c ,m ,f'{hmshelp }:MONList:{m .chat .id }',f'{hmshelp }:MONName:', 'القرود', '🐒', 'قرد')

   if text =='مسح قائمة القرود'or text =='مسح قائمه القرود':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
     else :
       if not r .smembers (f'{hmshelp }:MONList:{m .chat .id }'):
         return m .reply (f'{k } قائمة القرود فاضية')
       else :
         m .reply (f'{k } تم مسحت قائمة القرود')
         for cake in r .smembers (f'{hmshelp }:MONList:{m .chat .id }'):
           r .srem (f'{hmshelp }:MONList:{m .chat .id }',int (cake ))
           r .delete (f'{hmshelp }:MONName:{cake }')


   if text =='رفع تيس':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if False and r .sismember (f'{hmshelp }:TESList:{m .chat .id }',id ):
         return m .reply ('العضو تيس من قبل ⚠️')
       else :
         r .sadd (f'{hmshelp }:TESList:{m .chat .id }',id )
         r .set (f'{hmshelp }:TESName:{id }',mention )
         return m .reply ('تم رفع تيس بنجاح ✅')

   if text =='تنزيل تيس':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if not r .sismember (f'{hmshelp }:TESList:{m .chat .id }',id ):
         return m .reply ('العضو مو تيس ⚠️')
       else :
         r .srem (f'{hmshelp }:TESList:{m .chat .id }',id )
         r .delete (f'{hmshelp }:TESName:{id }')
         return m .reply ('تم تنزيل تيس بنجاح ✅')

   if text =='قائمه التيس'or text =='قائمة التيس':
     if not r .smembers (f'{hmshelp }:TESList:{m .chat .id }'):
       return m .reply (f'{k } قائمة التيوس فاضية')
     else :
       return jk_fun_list (c ,m ,f'{hmshelp }:TESList:{m .chat .id }',f'{hmshelp }:TESName:', 'التيوس', '🐐', 'تيس')

   if text =='مسح قائمة التيس'or text =='مسح قائمه التيس':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
     else :
       if not r .smembers (f'{hmshelp }:TESList:{m .chat .id }'):
         return m .reply (f'{k } قائمة التيوس فاضية')
       else :
         m .reply (f'{k } تم مسحت قائمة التيوس')
         for cake in r .smembers (f'{hmshelp }:TESList:{m .chat .id }'):
           r .srem (f'{hmshelp }:TESList:{m .chat .id }',int (cake ))
           r .delete (f'{hmshelp }:TESName:{cake }')


   if text =='رفع ثور':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if False and r .sismember (f'{hmshelp }:TORList:{m .chat .id }',id ):
         return m .reply ('العضو ثور من قبل ⚠️')
       else :
         r .sadd (f'{hmshelp }:TORList:{m .chat .id }',id )
         r .set (f'{hmshelp }:TORName:{id }',mention )
         return m .reply ('تم رفع ثور بنجاح ✅')

   if text =='تنزيل ثور':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if not r .sismember (f'{hmshelp }:TORList:{m .chat .id }',id ):
         return m .reply ('العضو مو ثور ⚠️')
       else :
         r .srem (f'{hmshelp }:TORList:{m .chat .id }',id )
         r .delete (f'{hmshelp }:TORName:{id }')
         return m .reply ('تم تنزيل ثور بنجاح ✅')

   if text =='قائمه الثور'or text =='قائمة الثور':
     if not r .smembers (f'{hmshelp }:TORList:{m .chat .id }'):
       return m .reply (f'{k } قائمة الثور فاضية')
     else :
       return jk_fun_list (c ,m ,f'{hmshelp }:TORList:{m .chat .id }',f'{hmshelp }:TORName:', 'الثور', '🐂', 'ثور')

   if text =='مسح قائمة الثور'or text =='مسح قائمه الثور':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
     else :
       if not r .smembers (f'{hmshelp }:TORList:{m .chat .id }'):
         return m .reply (f'{k } قائمة الثور فاضية')
       else :
         m .reply (f'{k } تم مسحت قائمة الثور')
         for cake in r .smembers (f'{hmshelp }:TORList:{m .chat .id }'):
           r .srem (f'{hmshelp }:TORList:{m .chat .id }',int (cake ))
           r .delete (f'{hmshelp }:TORName:{cake }')


   if text =='رفع هكر':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if False and r .sismember (f'{hmshelp }:B3SList:{m .chat .id }',id ):
         return m .reply ('العضو هكر من قبل ⚠️')
       else :
         r .sadd (f'{hmshelp }:B3SList:{m .chat .id }',id )
         r .set (f'{hmshelp }:B3SName:{id }',mention )
         return m .reply ('تم رفع هكر بنجاح ✅')

   if text =='تنزيل هكر':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if not r .sismember (f'{hmshelp }:B3SList:{m .chat .id }',id ):
         return m .reply ('العضو مو هكر ⚠️')
       else :
         r .srem (f'{hmshelp }:B3SList:{m .chat .id }',id )
         r .delete (f'{hmshelp }:B3SName:{id }')
         return m .reply ('تم تنزيل هكر بنجاح ✅')

   if text =='قائمه الهكر'or text =='قائمة الهكر':
     if not r .smembers (f'{hmshelp }:B3SList:{m .chat .id }'):
       return m .reply (f'{k } قائمة الهكر فاضية')
     else :
       return jk_fun_list (c ,m ,f'{hmshelp }:B3SList:{m .chat .id }',f'{hmshelp }:B3SName:', 'الهكر', '🏅', 'هكر')

   if text =='مسح قائمة الهكر'or text =='مسح قائمه الهكر':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
     else :
       if not r .smembers (f'{hmshelp }:B3SList:{m .chat .id }'):
         return m .reply (f'{k } قائمة الهكر فاضية')
       else :
         m .reply (f'{k } تم مسحت قائمة الهكر')
         for cake in r .smembers (f'{hmshelp }:B3SList:{m .chat .id }'):
           r .srem (f'{hmshelp }:B3SList:{m .chat .id }',int (cake ))
           r .delete (f'{hmshelp }:B3SName:{cake }')


   if text =='رفع دجاجه'or text =='رفع دجاجة':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if False and r .sismember (f'{hmshelp }:DJJList:{m .chat .id }',id ):
         return m .reply ('العضو دجاجه من قبل ⚠️')
       else :
         r .sadd (f'{hmshelp }:DJJList:{m .chat .id }',id )
         r .set (f'{hmshelp }:DJJName:{id }',mention )
         return m .reply ('تم رفع دجاجه بنجاح ✅')

   if text =='تنزيل دجاجه'or text =='تنزيل دجاجة':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if not r .sismember (f'{hmshelp }:DJJList:{m .chat .id }',id ):
         return m .reply ('العضو مو دجاجه ⚠️')
       else :
         r .srem (f'{hmshelp }:DJJList:{m .chat .id }',id )
         r .delete (f'{hmshelp }:DJJName:{id }')
         return m .reply ('تم تنزيل دجاجه بنجاح ✅')

   if text =='قائمه الدجاج'or text =='قائمة الدجاج':
     if not r .smembers (f'{hmshelp }:DJJList:{m .chat .id }'):
       return m .reply (f'{k } قائمة الدجاج فاضية')
     else :
       return jk_fun_list (c ,m ,f'{hmshelp }:DJJList:{m .chat .id }',f'{hmshelp }:DJJName:', 'الدجاج', '🐓', 'دجاجة')

   if text =='مسح قائمة الدجاج'or text =='مسح قائمه الدجاج':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
     else :
       if not r .smembers (f'{hmshelp }:DJJList:{m .chat .id }'):
         return m .reply (f'{k } قائمة الدجاج فاضية')
       else :
         m .reply (f'{k } تم مسحت قائمة الدجاج')
         for cake in r .smembers (f'{hmshelp }:DJJList:{m .chat .id }'):
           r .srem (f'{hmshelp }:DJJList:{m .chat .id }',int (cake ))
           r .delete (f'{hmshelp }:DJJName:{cake }')


   if text =='رفع ملكه':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if False and r .sismember (f'{hmshelp }:HTFList:{m .chat .id }',id ):
         return m .reply ('العضو ملكه من قبل ⚠️')
       else :
         r .sadd (f'{hmshelp }:HTFList:{m .chat .id }',id )
         r .set (f'{hmshelp }:HTFName:{id }',mention )
         return m .reply ('تم رفع ملكه بنجاح ✅')

   if text =='تنزيل ملكه':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if not r .sismember (f'{hmshelp }:HTFList:{m .chat .id }',id ):
         return m .reply ('العضو مو ملكه ⚠️')
       else :
         r .srem (f'{hmshelp }:HTFList:{m .chat .id }',id )
         r .delete (f'{hmshelp }:HTFName:{id }')
         return m .reply ('تم تنزيل ملكه بنجاح ✅')

   if text =='قائمه الهطوف'or text =='قائمة الهطوف':
     if not r .smembers (f'{hmshelp }:HTFList:{m .chat .id }'):
       return m .reply (f'{k } قائمة الهطوف فاضية')
     else :
       return jk_fun_list (c ,m ,f'{hmshelp }:HTFList:{m .chat .id }',f'{hmshelp }:HTFName:', 'الهطوف', '🧱', 'ملكة')

   if text =='مسح قائمة الهطوف'or text =='مسح قائمه الهطوف':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
     else :
       if not r .smembers (f'{hmshelp }:HTFList:{m .chat .id }'):
         return m .reply (f'{k } قائمة الهطوف فاضية')
       else :
         m .reply (f'{k } تم مسحت قائمة الهطوف')
         for cake in r .smembers (f'{hmshelp }:HTFList:{m .chat .id }'):
           r .srem (f'{hmshelp }:HTFList:{m .chat .id }',int (cake ))
           r .delete (f'{hmshelp }:HTFName:{cake }')


   if text =='رفع صياد':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if False and r .sismember (f'{hmshelp }:SYDList:{m .chat .id }',id ):
         return m .reply ('العضو صياد من قبل ⚠️')
       else :
         r .sadd (f'{hmshelp }:SYDList:{m .chat .id }',id )
         r .set (f'{hmshelp }:SYDName:{id }',mention )
         return m .reply ('تم رفع صياد بنجاح ✅')

   if text =='تنزيل صياد':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if not r .sismember (f'{hmshelp }:SYDList:{m .chat .id }',id ):
         return m .reply ('العضو مو صياد ⚠️')
       else :
         r .srem (f'{hmshelp }:SYDList:{m .chat .id }',id )
         r .delete (f'{hmshelp }:SYDName:{id }')
         return m .reply ('تم تنزيل صياد بنجاح ✅')

   if text =='قائمه الصيادين'or text =='قائمة الصيادين':
     if not r .smembers (f'{hmshelp }:SYDList:{m .chat .id }'):
       return m .reply (f'{k } قائمة الصيادين فاضية')
     else :
       return jk_fun_list (c ,m ,f'{hmshelp }:SYDList:{m .chat .id }',f'{hmshelp }:SYDName:', 'الصيادين', '🔫', 'صياد')

   if text =='مسح قائمة الصيادين'or text =='مسح قائمه الصيادين':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
     else :
       if not r .smembers (f'{hmshelp }:SYDList:{m .chat .id }'):
         return m .reply (f'{k } قائمة الصيادين فاضية')
       else :
         m .reply (f'{k } تم مسحت قائمة الصيادين')
         for cake in r .smembers (f'{hmshelp }:SYDList:{m .chat .id }'):
           r .srem (f'{hmshelp }:SYDList:{m .chat .id }',int (cake ))
           r .delete (f'{hmshelp }:SYDName:{cake }')


   if text =='رفع خروف':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if False and r .sismember (f'{hmshelp }:5RFList:{m .chat .id }',id ):
         return m .reply ('العضو خروف من قبل ⚠️')
       else :
         r .sadd (f'{hmshelp }:5RFList:{m .chat .id }',id )
         r .set (f'{hmshelp }:5RFName:{id }',mention )
         return m .reply ('تم رفع خروف بنجاح ✅')

   if text =='تنزيل خروف':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if not r .sismember (f'{hmshelp }:5RFList:{m .chat .id }',id ):
         return m .reply ('العضو مو خروف ⚠️')
       else :
         r .srem (f'{hmshelp }:5RFList:{m .chat .id }',id )
         r .delete (f'{hmshelp }:5RFName:{id }')
         return m .reply ('تم تنزيل خروف بنجاح ✅')

   if text =='قائمه الخرفان'or text =='قائمة الخرفان':
     if not r .smembers (f'{hmshelp }:5RFList:{m .chat .id }'):
       return m .reply (f'{k } قائمة الخرفان فاضية')
     else :
       return jk_fun_list (c ,m ,f'{hmshelp }:5RFList:{m .chat .id }',f'{hmshelp }:5RFName:', 'الخرفان', '🐏', 'خروف')

   if text =='مسح قائمة الخرفان'or text =='مسح قائمه الخرفان':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
     else :
       if not r .smembers (f'{hmshelp }:5RFList:{m .chat .id }'):
         return m .reply (f'{k } قائمة الخرفان فاضية')
       else :
         m .reply (f'{k } تم مسحت قائمة الخرفان')
         for cake in r .smembers (f'{hmshelp }:5RFList:{m .chat .id }'):
           r .srem (f'{hmshelp }:5RFList:{m .chat .id }',int (cake ))
           r .delete (f'{hmshelp }:5RFName:{cake }')


   if text =='رفع هكر':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if False and r .sismember (f'{hmshelp }:TEZList:{m .chat .id }',id ):
         return m .reply ('العضو هكر من قبل ⚠️')
       else :
         r .sadd (f'{hmshelp }:TEZList:{m .chat .id }',id )
         r .set (f'{hmshelp }:TEZName:{id }',mention )
         return m .reply ('تم رفع هكر بنجاح ✅')

   if text =='تنزيل هكر':
     if m .reply_to_message and m .reply_to_message .from_user :
       mention =m .reply_to_message .from_user .mention
       id =m .reply_to_message .from_user .id
       if not r .sismember (f'{hmshelp }:TEZList:{m .chat .id }',id ):
         return m .reply ('العضو مو هكر ⚠️')
       else :
         r .srem (f'{hmshelp }:TEZList:{m .chat .id }',id )
         r .delete (f'{hmshelp }:TEZName:{id }')
         return m .reply ('تم تنزيل هكر بنجاح ✅')

   if text =='قائمه هكر'or text =='قائمة هكر':
     if not r .smembers (f'{hmshelp }:TEZList:{m .chat .id }'):
       return m .reply (f'{k } قائمة هكر فاضية')
     else :
       return jk_fun_list (c ,m ,f'{hmshelp }:TEZList:{m .chat .id }',f'{hmshelp }:TEZName:', 'هكر', '♕', 'هكر')

   if text =='مسح قائمة هكر'or text =='مسح قائمه هكر':
     if not admin_pls (m .from_user .id ,m .chat .id ):
       return m .reply (f'{k } هذا الامر يخص ( الادمن وفوق ) بس')
     else :
       if not r .smembers (f'{hmshelp }:TEZList:{m .chat .id }'):
         return m .reply (f'{k } قائمة هكر فاضية')
       else :
         m .reply (f'{k } تم مسحت قائمة هكر')
         for cake in r .smembers (f'{hmshelp }:TEZList:{m .chat .id }'):
           r .srem (f'{hmshelp }:TEZList:{m .chat .id }',int (cake ))
           r .delete (f'{hmshelp }:TEZName:{cake }')


   if text =='رفع لقلبي'and m .reply_to_message :
     return m .reply ('{} رفعته لقلبك\n{} اللهم حسد 😔'.format (k ,k ))

   if text =='تنزيل من قلبي'and m .reply_to_message :
     return m .reply ('اح اح ماتوصل')

users_demon ={}

def is_what_percent_of (num_a ,num_b ):
    return (num_a /num_b )*100

def get_top (users ):
   users =[tuple (i .items ())for i in users ]
   top =sorted (users ,key =lambda i :i [-1 ][-1 ],reverse =True )
   top =[dict (i )for i in top ]
   return top

@app .on_message (filters .group &~filters .service )
async def filter_emoji (client :Client ,m :Message ):
    if r .get (f"{m .chat .id }:disableEmoji:{m .chat .id }"):
        return

    if not m .text and not m .caption :
        return

    entities =m .entities or m .caption_entities
    if not entities :
        return

    allowed_emojis =r .smembers (f"{m .chat .id }:allowedEmojis:{m .chat .id }")
    allowed_emojis ={int (emoji )for emoji in allowed_emojis }if allowed_emojis else set ()

    for entity in entities :
        if entity .type =="custom_emoji":
            if entity .custom_emoji_id not in allowed_emojis :
                try :
                    await m .delete ()
                    warn_msg =await m .reply (
                    f"{k } من「 {m .from_user .mention } 」\n{k } ممنوع استخدام الايموجي هذا\n"
                    )
                    await asyncio .sleep (5 )
                    await warn_msg .delete ()
                except ChatAdminRequired :
                    pass
                break

@app .on_message (filters .text &filters .group ,group =33 )
def gamesHandler (c ,m ):
    k =r .get (f'{hmshelp }:botkey')
    channel =r .get (f'{hmshelp }:BotChannel')if r .get (f'{hmshelp }:BotChannel')else 'T4_4C'
    Thread (target =gamesFunc ,args =(c ,m ,k ,channel )).start ()

@app .on_message (filters .dice &filters .group ,group =45 )
def diceFunc (c ,m ):
   if r .get (f'{m .chat .id }:disableGames:{hmshelp }'):return False
   if m .dice .emoji =="🎲":
     k =r .get (f'{hmshelp }:botkey')
     if m .dice .value ==6 :
        time .sleep (3 )
        ra =100
        if r .get (f'{m .from_user .id }:Floos'):
           get =int (r .get (f'{m .from_user .id }:Floos'))
           r .set (f'{m .from_user .id }:Floos',get +ra )
           floos =int (r .get (f'{m .from_user .id }:Floos'))
        else :
           floos =ra
           r .set (f'{m .from_user .id }:Floos',ra )
        return m .reply (f'''
صح عليك فزت **[بالنرد]({m .link })** ⁪⁬⁪⁬⁮⁪⁬⁪⁬⁮✔
💸فلوسك: `{floos }` ريال

''',disable_web_page_preview =True )
     else :
        time .sleep (3 )
        return m .reply (f"{k } للأسف خسرت بالنرد")

SOURCE_VIDEO = str(RUNTIME_CONFIG.get("source_video_path") or "")

def jk_live_source_video():
    """فيديو السورس الحالي من اعدادات المصنع مباشرة (بدون ريستارت للبوت)، وبيرجع للقيمة المحفوظة لو القراءة فشلت."""
    fallback = str(globals().get("SOURCE_VIDEO") or "")
    try:
        import sqlite3 as _sq
        cfg_path = str(globals().get("__file__") or "")
        db_path = str(RUNTIME_CONFIG.get("factory_db_path") or "")
        if not db_path and cfg_path:
            data_dir = os.path.dirname(os.path.dirname(os.path.dirname(cfg_path)))
            db_path = os.path.join(data_dir, "factory.db")
        if not db_path or not os.path.isfile(db_path):
            return fallback
        con = _sq.connect("file:" + db_path + "?mode=ro", uri=True, timeout=3)
        try:
            row = con.execute("SELECT v FROM settings WHERE k=?", ("source_video_path",)).fetchone()
        finally:
            con.close()
        return str(row[0] or "") if row else ""
    except Exception as _e:
        print(f"live source video: {type(_e).__name__}: {_e}", flush=True)
        return fallback

SOURCE_GROUP_URL = str(RUNTIME_CONFIG.get("source_group_url", SOURCE_RIGHTS.SOURCE_GROUP_URL) or "")

SOURCE_CHANNEL_URL = str(RUNTIME_CONFIG.get("source_channel_url", SOURCE_RIGHTS.SOURCE_CHANNEL_URL) or "")
