# -*- coding: utf-8 -*-
"""Interactive menus, rankings and game cards. Generated from the supplied bot source; loaded in manifest order."""

import re as _np_re

JK_CH_NAME = "𝖲𝗈𝖴𝗋𝖢𝖾 𝖭𝖺𝖵𝖺"

def jk_np_footer(key=None):
    if key == "dv":
        return (f'\n\nCh : <a href="{_html.escape(SOURCE_CHANNEL_URL or "https://t.me/T4_4C", quote=True)}">'
                f'{_html.escape(JK_CH_NAME)}</a>')
    if key == "pr":
        # اسم القناة ازرق وبيفتح قناة السورس مباشرة (بدل معرف القناة @...)
        return (f'\n\nCh : <a href="{_html.escape(jk_chan_url(), quote=True)}">'
                f'{_html.escape(JK_CH_NAME)}</a>')
    # اسم المطور ازرق وبيفتح شات المطور مباشرة
    return (f'\n\nDeveloper by « <a href="{_html.escape(jk_dev_url(), quote=True)}">'
            f'{_html.escape(JK_NAME)}</a> »')

def jk_np_fmt(t):
    """تحويل شكل الصفحات القديمة للشكل الجديد ( » امر - وصف )"""
    t = _np_re.sub(r"❨ (.*?) ❩", r"\1 :", t)
    t = t.replace("⌯ ", "» ").replace(" ↣ ↢ ", " - ").replace(" ↢ ", " - ").replace("↢", "-")
    return t.strip()

def jk_np_part(page, start, end=None):
    """جزء من صفحة قديمة بين عنوانين"""
    i = page.find(start)
    if i < 0:
        return ""
    j = page.find(end, i + 1) if end else -1
    return page[i:j if j > 0 else len(page)].strip()

def jk_main_text(user):
    try:
        nm = jk_umention(user)
    except Exception:
        nm = "عزيزي"
    return f"Hello {nm}\n» اتبع الازرار بالاسفل لمعرفة طريقة التشغيل" + jk_np_footer()

def jk_fun_list (c ,m ,set_key ,name_prefix ,title ,emoji ,role ):
    """قوائم التسليه بنفس شكل المشرفين:  N- الاسم » اللقب"""
    out =f'قائمة {title } {emoji } :\n\n\n'
    count =0
    for uid in r .smembers (set_key ):
        if count ==100 :
            break
        who =None
        try :
            who =c .get_users (int (uid )).mention
        except Exception :
            pass
        if not who :
            who =r .get (f'{name_prefix }{uid }')
        if not who :
            who =f'[مستخدم](tg://user?id={int (uid )})'
        count +=1
        out +=f'{count }- {who } » {role }\n'
    return m .reply (out .rstrip (),disable_web_page_preview =True )

def jk_rank_list (c ,m ,set_key ,name_key ,role ,title ):
    """قائمة رتبة بشكل موحد:  N- الاسم » الرتبة"""
    try :
        role =r .get (name_key )or role
    except Exception :
        pass
    out =f'قائمة {title } :\n\n\n'
    count =0
    for uid in r .smembers (set_key ):
        if count ==100 :
            break
        try :
            u =c .get_users (int (uid ))
            who =u .mention
        except Exception :
            who =f'[مستخدم](tg://user?id={int (uid )})'
        count +=1
        out +=f'{count }- {who } » {role }\n'
    return m .reply (out .rstrip ())

def jk_dev_visible(uid):
    """مطور (عادي/ثانوي/اساسي) او مبرمج السورس فقط"""
    try:
        return uid == JK_PROG_ID or bool(dev_pls(uid, uid))
    except Exception:
        return uid in (owner_id, JK_PROG_ID)

def jk_main_markup(uid):
    def b(label, act):
        return InlineKeyboardButton(label, callback_data=f"jkm:{act}:{uid}")
    rows = [[b("اوامر التشغيل", "pl"), b("اوامر الادمن", "ad")]]
    rows.append([b("اوامر المطورين", "dv")])   # الزر ظاهر للجميع، والضغط عليه للمطورين فقط (التحقق في jk_menu_cb)
    rows += [[b("اوامر الحمايه", "pr")], [b("اوامر اضافيه", "ex")], [b("عودة", "home")]]
    return InlineKeyboardMarkup(rows)

def jk_np_build():
    A, B, C, D, E, F, G = (JK_PAGES[x] for x in "ABCDEFG")
    games = jk_np_part(D, "❨ اوامر الالعاب ❩")
    fun = D[:D.find("❨ اوامر الالعاب ❩")].strip() if "❨ اوامر الالعاب ❩" in D else D
    bank = jk_np_part(G, "❨ اوامر البنك ❩", "❨ اوامر الزواج ❩")
    marry = jk_np_part(G, "❨ اوامر الزواج ❩")
    pages = {
        "pl": ("اوامر التشغيل :\n\n"
               "» شغل + اسم الاغنية او الرابط - لتشغيل صوت\n"
               "» فيد + اسم الفيلم او الرابط - لتشغيل فيديو\n"
               "» شغل او فيد بالرد على ملف صوتي او فيديو\n"
               "» بحث + الاسم - نتائج اليوتيوب\n"
               "» تحميل + الاسم - لتحميل فيديو\n"
               "» نزل + الاسم - لتحميل صوت\n"
               "» القائمة - قائمة التشغيل\n"
               "» مواقيت الصلاة - مواقيت اليوم بتوقيت القاهرة\n"
               "» بنج - سرعة الاستجابة"),
        "ad": ("اوامر التحكم الخاصة بالادمنية :\n\n"
               "» ايقاف مؤقت - استكمال\n"
               "» تخطي - لتخطي التشغيل الحالي\n"
               "» ايقاف - لايقاف التشغيل الحالي\n"
               "» القائمة - قائمة التشغيل\n"
               "» تفعيل - تعطيل الموسيقى ( الادمن وفوق )\n"
               "» تفعيل الاذان - تعطيل الاذان ( تنبيه + ملصق + صوت في الكول )\n"
               "» تفعيل الاذان في الكول - تعطيل الاذان في الكول\n"
               "» تجربة الاذان - تجربة فورية للاذان\n\n"
               "- نفس التحكم بالازرار تحت رسالة التشغيل\n"
               "- الازرار للادمنية فقط"),
        "dv": ("اوامر المطورين:\n\n"
               "- تعين اسم البوت ؛ لتغير اسم البوت\n"
               "- المكالمات النشطه ؛ جلب المكالمات النشطه\n"
               "- تشغيل مخصص ؛ للتشغيل من خاص البوت\n"
               "- اذاعه صوتيه ؛ اذاعه صوتيه لكل المحادثات\n"
               "- تعين قناة البوت - وتعين مجموعة البوت\n"
               "- المستخدمين ؛ لجلب قائمه مستخدمين البوت\n"
               "- المجموعات ؛ لجلب قائمه مجموعات البوت\n"
               "- الاحصائيات ؛ عدد المستخدمين والمجموعات\n"
               "- قسم الاذاعه ؛ هذا قسم لعمل اذاعه بكل الطرق\n"
               "- قسم التحكم المساعد ؛ لتغير بيانات المساعد\n"
               "- تفعيل او تعطيل سجل التشغيل\n"
               "- تفعيل وتعطيل التواصل داخل البوت\n"
               "- قسم الترويج ؛ إعلان عن مميزات البوت"),
        "pr": ("اوامر الحمايه ⚡ :\n\n"
               "» كتم - الغاء الكتم - مسح المكتومين\n"
               "» تقيد - الغاء التقييد\n"
               "» حظر - طرد - الغاء الحظر - مسح المحظورين\n"
               "» رفع القيود - لحذف الكتم والحظر والتقييد\n"
               "» مسح + العدد - مسح بالرد\n\n"
               "» المشرفين - جلب قايمة المشرفين\n"
               "» كشف البوتات - طرد البوتات\n\n"
               "» وضع ترحيب - مسح الترحيب\n"
               "» تفعيل - تعطيل الترحيب\n\n"
                "» تعيين اسم - لتعيين اسم المجموعه\n"
                "» تعيين صوره - لتعيين صورة المجموعه\n\n"
               "» رفع ادمن - تنزيل ادمن\n"
               "» منع التصفيه مفعله تلقائيا\n» <a href=\"https://t.me/T4_4C\">شرح مهم لمنع التصفيه</a>\n\n"
               "» القفل والفتح - التفعيل والتعطيل بالازرار تحت"),
        "bn": ("اوامر المنع ⚡ :\n"
               "» منع الروابط - فتح الروابط\n"
               "» منع الاسائه - فتح الاسائه\n"
               "» منع الاباحي - فتح الاباحي\n"
               "» منع التوجيه - فتح التوجيه\n\n"
               "» منع الكلمة - الغاء منع الكلمة\n"
               "» مسح قائمة المنع\n\n"
               "- الاوامر متاحه في المجموعات والقنوات\n"
               "- بعد كتابه الامر يتم اختيار العقوبه المناسبه\n"
               "- ويتم تحديد العقوبه هتكون لمين"),
        "rd": ("اوامر الردود ⚡ :\n\n"
               "» الردود - عرض ردود هذه المجموعة\n"
               "» اضف رد - أي عضو يضيف ردًا جديدًا لهذه المجموعة\n"
               "» مسح رد / الردود - الادمن وفوق\n"
               "» اضف رد متعدد / مسح رد متعدد - ردود عشوائية للمجموعة\n"
               "» الرد العادي يقبل النص والصور والملصقات والوسائط داخل المجموعة\n"
               "» مسح الردود / مسح الردود المتعدده\n"
               "» مسح ردي - حذف ردك الشخصي\n"
               "» الرد + كلمة الرد - معرفة تفاصيل الرد\n"
               "» تفعيل / تعطيل الردود وردود الاعضاء\n\n"
               "❨ الردود العامة في الخاص ومجموعات البوت ❩\n"
               "» اضف رد عام / مسح رد عام\n"
               "» الردود العامه / مسح الردود العامه\n"
               "» اضف رد متعدد عام / مسح رد متعدد عام\n"
               "» الردود المتعدده العامه / مسح الردود المتعدده العامه\n"
               "» الرد العام يدعم النصوص والصور والملصقات والوسائط، ويمكن ضبطه من الخاص أو المجموعة\n"
               "» إضافة وحذف الردود العامة: صاحب البوت أو المطور الثانوي ومبرمج السورس فقط\n"
               "» مالك المجموعة برتبة (مالك/مالك أساسي داخل رتب البوت) يفعّل أو يعطّل الردود العامة في مجموعته فقط\n"
               "» كون البوت مشرفًا لا يمنح كل مشرف التحكم؛ كل أمر يخضع لرتبته وصلاحيات البوت المطلوبة"),
        "rk": ("اوامر الرتب ⚡ :\n\n"
               "» رفع - تنزيل مشرف\n"
               "» رفع - تنزيل مالك اساسي\n"
               "» رفع - تنزيل مالك\n"
               "» رفع - تنزيل مدير\n"
               "» رفع - تنزيل ادمن\n"
               "» رفع - تنزيل مميز\n"
               "» تنزيل الكل - بالرد - لتنزيل الشخص من جميع رتبه\n"
               "» مسح الكل - لتنزيل كل رتب المجموعة\n\n"
               "» مسح المالكيين - مسح المدراء\n"
               "» مسح الادمنيه - مسح المميزين\n\n"
               "» رتبتي - كشف"),
        "ex": ("الاوامر الإضافية ⚡:\n"
               ".... .... .... .... .... .... .... ....\n\n"
               "• صراحه » اسئلة صراحه\n"
               "• تويت » اسئله ترفيهيه\n"
               "• اعلام » معرفة الاعلام من الصور\n"
               "• لغز » الغاز مشهوره\n"
               "• لو خيروك » اختار حاجه من اتنين\n"
               "• تحدي » تحديات مسليه\n"
               "• مختلف » معرفه الرمز المختلف\n"
               "• امثله » امثله معروفه\n"
               "• تفكيك » تركب الكلمه المفككه\n"
               "• فزوره » فزوره مشوره وتحلها\n"
               "• اسئله » اسئله متنوعه\n"
               ".... .... .... .... .... .... .... ....\n\n"
               "- اختار القسم من الازرار بالاسفل"),
        "ex1": jk_np_fmt(fun),
        "ex2": jk_np_fmt(games),
        "ex4": jk_np_fmt(bank),
        "ex5": jk_np_fmt(marry),
        "ex6": jk_np_fmt(B),
    }
    return pages

JK_NP_PAGES = {}

try:
    JK_NP_PAGES = jk_np_build()
except Exception as _e:
    print(f"jk_np_build: {_e}")

def jk_np_text(key):
    return JK_NP_PAGES.get(key, "") + jk_np_footer(key)

def jk_home_rows(uid):
    t = JK_I18N[jk_lang(uid)]
    return [[(t["cmds_btn"], "cb", f"jkm:main:{uid}")],
            [(t["chan_btn"], "url", jk_chan_url())],
            [(t["dev_btn"], "url", jk_owner_url(), "primary")],
            [(t["lang_btn"], "cb", f"jkm:lang:{uid}")],
            [(t["add_btn"], "url", jk_add_url())]]

def jk_home_edit(m, text, rows):
    cap = bool(getattr(m.message, "photo", None))
    ok = False
    try:
        ok = jk_edit(m.message.chat.id, m.message.id, text, rows, "primary", caption=cap)
    except Exception as e:
        print(f"jk_home_edit: {e}")
    if not ok:       # لو API الملون فشل نعدل بالطريقة العادية
        jk_edit_cb(m, text, jk_py_kb(rows))

def jk_home_restore(m, uid):
    try:
        chat_type = getattr(m.message.chat.type, "value", m.message.chat.type)
        if str(chat_type).lower() == "private":
            return jk_private_show_start(m, uid)
    except Exception:
        pass
    return jk_home_edit(m, jk_start_caption(uid), jk_home_rows(uid))

def jk_home_cb(m, action, parts, uid):
    t = JK_I18N[jk_lang(uid)]
    if action == "home":
        jk_home_restore(m, uid)
        m.answer()
    elif action == "lang":
        rows = [[("English 🇺🇸", "cb", f"jkm:l:en:{uid}"), ("🇪🇬 عربي", "cb", f"jkm:l:ar:{uid}")],
                [(t["back"], "cb", f"jkm:home:{uid}")]]
        jk_home_edit(m, t["pick"], rows)
        m.answer()
    else:            # l : اختيار اللغة
        lg = parts[2] if len(parts) > 3 else ""
        if lg in JK_I18N:
            r.set(f"{uid}:jklang:{hmshelp}", lg)
            m.answer(JK_I18N[lg]["picked"])
            jk_home_restore(m, uid)
        else:
            m.answer()

JK_MAR_AGAIN_H = [   # الراجل المتجوز عايز يتجوز تاني -> بنكلم مراته
    "{sp} الحقي! جوزك {me} عايز يتجوز عليكي 😏 شكلك مش مالية عينه يا حبيبتي",
    "يا {sp} جوزك {me} كتب ز! عايز عروسة تانية وانتي لسه موجودة 🙄 دي مش اهانة بس دي فضيحة 😂",
    "{sp} شوفي جوزك {me}، الاكل بقى ممل عنده وعايز يغير المنيو 😏🍽",
    "جوزك {me} يا {sp} فاكر نفسه شاطر؟ عايز يتجوز وانتي لسه على ذمته 😂 جيبي الشبشب 🩴",
    "{sp} سيبي اللي في ايدك، جوزك {me} بيدور على عروسة جديدة 👀 ولا زهق منك؟ 😏",
    "لو كنتي تعرفي ان {me} هيعمل كده يا {sp} كنتي سبتيه ياكل لوحده 😂 عايز يتجوز عليكي!",
    "{sp} فتحي عينك، جوزك {me} بيبص بره البيت 😏 اعملي حسابك ✋",
    "{me} عايز يتجوز تاني؟! سمعتي يا {sp}؟ شكلك محتاجة تشتغلي على نفسك شوية 💅😂",
    "يا {sp} جوزك {me} مش مكتفي بيكي؟ دي اهانة للجمال كله 😏💅",
    "{sp} انا مش بنمّ بس جوزك {me} كتب ز! اتصرفي 🏃‍♀️😂",
]

JK_MAR_AGAIN_W = [   # الست المتجوزة عايزة تتجوز تاني -> بنكلم جوزها
    "{sp} شوف مراتك {me} عايزة تتجوز تاني 😏 شكلك مش مالي عينها يا باشا",
    "يا {sp} مراتك {me} كتبت ز! عايزة عريس جديد وانت لسه موجود 🙄 ده انت اتحرقت يا معلم 😂",
    "{sp} الحق مراتك {me}، زهقت من الروتين وعايزة تغير 😏",
    "مراتك {me} يا {sp} بتدور على عريس جديد 👀 شكلك قصرت في حاجات كتير 😂",
    "{sp} ركز! مراتك {me} مش مكتفية بيك؟ لازم مجهود اكبر 💪😂",
    "يا {sp} مراتك {me} عايزة تتجوز تاني؟ شكلها شافت حد احسن منك 😏🔥",
    "{me} لسه على ذمة {sp} وبتدور على تاني؟ دي جراءة 😂 يلا يا {sp} اتصرف!",
    "{me} عايزة عريس جديد! {sp} سمعت يا بطل؟ هتسيب اللقب بالسهولة دي؟ 😏",
    "{sp} الحق مراتك {me}، شكلها فتحت باب التوظيف 😂💍",
    "يا {sp} مراتك {me} كتبت ز وانا ما صدقتش.. انت عملتلها ايه بالظبط؟ 😏",
]

JK_MAR_AGAIN_N = [
    "انت متجوز اصلا يا {me}، ده {sp} هيزعل منك 😏",
    "{sp} الحق {me} عايز/ة يتجوز تاني! شكلك مش مالي/ة عينه/ها 😏😂",
]

JK_MAR_TARGET_H = [  # حد بيعرض الجواز على راجل متجوز ({me}) -> بنكلم مراته
    "{sp} الحقي! {x} بيعرض الجواز على جوزك {me} 😏 شكلك مش مالية عينه",
    "يا {sp} فيه حد بيرمي شباكه على جوزك {me}: {x} 👀 افتحي عينك ✋",
    "{x} مش شايف ان {me} متجوز؟ {sp} اتصرفي قبل ما الخطيبة تبقى ضرة 😂",
    "{sp} ده {x} بيعاكس جوزك {me}! جيبي الشبشب 🩴😂",
]

JK_MAR_TARGET_W = [  # حد بيعرض الجواز على ست متجوزة ({me}) -> بنكلم جوزها
    "{sp} الحق! {x} بيعرض الجواز على مراتك {me} 😏 شكلك مش مالي عينها",
    "يا {sp} فيه حد بيرمي شباكه على مراتك {me}: {x} 👀 فوق يا بطل",
    "{x} مش شايف ان {me} متجوزة؟ {sp} اتصرف قبل ما تلاقي نفسك سنجل 😂",
    "{sp} ده {x} بيعاكس مراتك {me}! شمّر كمّك 💪😂",
]

JK_MAR_TARGET_N = ["{me} متجوز/ة اصلا يا {x} 😂 روح دور في مكان تاني، و{sp} واقف/ة اهو 😏"]

JK_MAR_DIV_H = [     # الراجل طلق -> {me} الراجل ، {sp} مراته
    "يا {sp} الحقي، جوزك {me} طلقك! شكلك مش مالية عينه... بس يمكن ضغط زرار الطلاق بالغلط 😂",
    "{me} يا عم، طلقت {sp} قبل ما تسمعوا بعض؟ و{sp} متزعليش، دي جلسة صلح ولا طلاق رسمي؟ 😂",
    "يا {sp} جوزك {me} بيقول طلاق... هو الشاي اتأخر ولا إيه؟ هديها يا {me} 😏",
    "تم الطلاق بين {me} و{sp} في اللعبة، قوموا اتصالحوا قبل ما العدة تخلص 😂",
    "يا {me} شكلك زهقت من {sp}؟ يا {sp} متزعليش، يمكن هو بس عايز اهتمام زيادة 😏",
    "يا {sp} مش مالي عينك؟ لا لا، العكس! يا {me} خليك صاحي قبل ما تخسر الكوين 😂",
    "يا {me} طلقت {sp}؟ يا {sp} الشبشب فين؟ بهزر، خليها قعدة صلح وقهوة ☕",
    "هَدّوا يا {me} ويا {sp}، دي لعبة زواج مش محكمة الأسرة، رجعوا الكلام الحلو 😅",
    "يا {sp} يا خسارة، {me} فلت من الشبكة؟ يا {me} ارجع اعتذر يمكن قلبها يلين 😂",
    "يا {me}، {sp} كانت مستحملاك ومكملة! فكر تاني قبل ما الكل يشهد عليك 😏",
    "يا {sp} شكلك مكنتيش مالية عين {me}؟ يا {me} دي هزار، روح صالحها بكلمتين حلوين 😂",
    "خلاص يا {me} ويا {sp}، اتطلقتوا في اللعبة بس لسه الصلح ببلاش.. مين هيبدأ؟ 😄",
]

JK_MAR_DIV_W = [     # الست طلقت -> {me} الست ، {sp} جوزها
    "يا {sp} الحقي، مراتك {me} طلقتك! شكلك مش مالي عينها... بس يمكن عايزة وردة واعتذار 😂",
    "{me} طلقْتي {sp}؟ يا {sp} هدي اللعب، لسه القهوة تصلح كل حاجة ☕😅",
    "يا {sp} مراتك {me} قالت طلاق... انت نسيت عيد جوازكم ولا دي إشاعة؟ 😂",
    "تم الطلاق بين {me} و{sp}، يا جماعة دي لعبة، تصالحوا قبل ما أجيب المأذون 😏",
    "يا {me} شكلك مش مالي عين {sp}، ويا {sp} اديها فرصة تجيبلك شوكولاتة 🍫😂",
    "يا {sp} مراتك {me} مش مستحملة تأجيل الخروجة؟ يا {me} اعتذار وكلمتين حلوين ينقذوا الموقف 😜",
    "يا {me} رميتي {sp} ورا ضهرك؟ يا {sp} ما تزعلش، هات وردة وروح صالحها 😂",
    "يا {me} ويا {sp} هدوها، لا طلاق ولا زعل.. اعملوا شاي واتكلموا 😅",
    "يا {sp} مراتك {me} طلبت الطلاق، دي مش نهاية العالم، بس هات علبة شوكولاتة بسرعة 😂",
    "يا {me} لو زهقتي من {sp} اديله إجازة من النق، ويا {sp} اغسل المواعين يمكن تصالحك 😂",
    "يا {sp} شكلك مش مالي عين {me}؟ بهزر يا معلم، اتكلموا مع بعض بدل ما البوت يولعها 😄",
    "خلاص يا {me} ويا {sp}، دي طلقة لعبة مش حقيقة.. تصالحوا وأنا هبطل نمّ شوية 😂",
]

JK_MAR_DIV_N = [
    "💔 تم الطلاق بين {me} و{sp} 😂 بس هدوها، دي لعبة.. الصلح بينكم أحلى من الزعل",
    "يا {me} ويا {sp} شكلكم مش ماليين عين بعض 😏 بهزر، اتصالحوا قبل ما أجيب المأذون 😂",
    "اتطلقتوا يا {me} و{sp}؟ خدوا نفس، اشربوا شاي، وارجعوا اتكلموا زي الناس 😅",
    "الطلاق وقع بين {me} و{sp} في اللعبة.. مين هيبعت أول رسالة صلح؟ 😂",
]

JK_MAR_NOT_MARRIED = [
    "تطلق ايه يا حبيبي وانت اصلا سنجل 😂",
    "طلاق من مين يا بطل؟ انت لسه سنجل بائس 💔😂",
    "حتى مفيش حد يطلقك، انت سنجل من يوم ما اتولدت 😂",
    "ماشاء الله بتتخيل انك متجوز! روح نام يا عم 😴",
]

JK_MAR_SINGLE = [
    "💔😢 انت لسه سنجل بائس",
    "سنجل من يوم ما اتولدت 😂 محدش بص لك",
    "انت سنجل واتعودت، حتى البوت مش لاقي حد يرضى 😂💔",
    "سنجل يا معلم! حسّن نفسك الاول وبعدين كلمني 😏",
]

def jk_mar_text(kind, role, me, sp, x=None):
    """رد عشوائي ساخر حسب النوع (again/target/div) وحسب دور اللي كتب الامر (h=عريس / w=عروسة)"""
    pools = {
        "again": {"h": JK_MAR_AGAIN_H, "w": JK_MAR_AGAIN_W},
        "target": {"h": JK_MAR_TARGET_H, "w": JK_MAR_TARGET_W},
        "div": {"h": JK_MAR_DIV_H, "w": JK_MAR_DIV_W},
    }
    fallback = {"again": JK_MAR_AGAIN_N, "target": JK_MAR_TARGET_N, "div": JK_MAR_DIV_N}
    pool = pools[kind].get(role) or fallback[kind]
    joke = jk_pick(pool, f"mar_{kind}_{role}").format(me=me, sp=sp, x=x or "")
    parts = [f"👤 صاحب الأمر:\n{me}", f"💍 الطرف الآخر:\n{sp}"]
    if x:
        parts.insert(1, f"💌 مقدم العرض:\n{x}")
    return "💍 لعبة الزواج\n━━━━━━━━━━\n\n" + "\n\n".join(parts) + f"\n\n💬 تعليق البوت:\n{joke}"

from pyrogram.raw import functions as _jk_rf, types as _jk_rt

JK_WHO_WORDS = ("مين في الكول", "مين في الكال", "من في الكول", "مين في المكالمه", "مين في المكالمة")

JK_WHO_NOT_ADMIN = "يجب ان تكون ادمن لتنفيذ الامر"

async def _jk_who_fetch(cid, username):
    """يرجع None لو مفيش مكالمة، او لستة (id, الاسم, بيتكلم؟)"""
    cli = JK_ASSIST["cli"]
    err = await _ensure_in_chat(cid, username)      # الحساب المساعد لازم يكون في الجروب
    if err:
        raise RuntimeError(err)
    peer = await cli.resolve_peer(cid)
    if isinstance(peer, _jk_rt.InputPeerChannel):
        full = await cli.invoke(_jk_rf.channels.GetFullChannel(channel=peer))
    else:
        full = await cli.invoke(_jk_rf.messages.GetFullChat(chat_id=peer.chat_id))
    call = getattr(full.full_chat, "call", None)
    if not call:
        return None
    users, chats, parts, offset = {}, {}, [], ""
    while True:
        res = await cli.invoke(_jk_rf.phone.GetGroupParticipants(
            call=call, ids=[], sources=[], offset=offset, limit=100))
        for u in res.users:
            users[u.id] = u
        for ch in res.chats:
            chats[ch.id] = ch
        parts.extend(res.participants)
        offset = res.next_offset
        if not offset or not res.participants or len(parts) >= res.count:
            break
    out = []
    for p in parts:
        if getattr(p, "left", False):
            continue
        pid = getattr(p.peer, "user_id", None) or getattr(p.peer, "channel_id", None) or getattr(p.peer, "chat_id", None)
        if isinstance(p.peer, _jk_rt.PeerUser):
            u = users.get(pid)
            nm = " ".join(x for x in (getattr(u, "first_name", None), getattr(u, "last_name", None)) if x) or str(pid)
        else:
            ch = chats.get(pid)
            nm = getattr(ch, "title", None) or str(pid)
        speaking = not getattr(p, "muted", True)      # المايك مفتوح = يتحدث
        out.append((pid, nm, speaking, isinstance(p.peer, _jk_rt.PeerUser)))
    return out

def _jk_who_is_admin(c, m, cid):
    if m.from_user is None:                            # ادمن مجهول
        sc = getattr(m, "sender_chat", None)
        return bool(sc and sc.id == cid)
    uid = m.from_user.id
    if admin_pls(uid, cid):                            # رتب البوت
        return True
    try:                                               # او ادمن/مالك في تيليجرام
        mem = c.get_chat_member(cid, uid)
        return mem.status in (_enums.ChatMemberStatus.ADMINISTRATOR, _enums.ChatMemberStatus.OWNER)
    except Exception:
        return False

def _jk_who_work(c, m):
    _H = _enums.ParseMode.HTML
    cid = m.chat.id
    if not _jk_who_is_admin(c, m, cid):
        return m.reply(JK_WHO_NOT_ADMIN, quote=True)
    if not JK_ASSIST.get("cli"):
        return m.reply(jk_assist_unavailable_text(), quote=True)
    wait = m.reply("⚡ انتظر قليلا", quote=True)
    try:
        data = jk_run(_jk_who_fetch(cid, m.chat.username), 60)
    except Exception as e:
        return wait.edit_text(f"حصل خطأ: {str(e)[:120]}")
    if data is None:
        return wait.edit_text("لا يوجد مكالمة صوتية مفتوحة الان")
    if not data:
        return wait.edit_text("لا يوجد احد في المكالمة الان")
    head = "- المتواجدون في المكالمة الآن .\n\n"
    lines = []
    for i, (pid, nm, sp, is_user) in enumerate(data, 1):
        nm = _html.escape(nm)
        who = f'<a href="tg://user?id={pid}">{nm}</a>' if is_user else nm
        lines.append(f"{i} : {who} {'يتحدث' if sp else 'ساكت'}")
    # تقسيم لو الرسالة طويلة (حد تيليجرام 4096)
    chunks, cur = [], head
    for ln in lines:
        if len(cur) + len(ln) + 1 > 3800:
            chunks.append(cur)
            cur = ""
        cur += ln + "\n"
    chunks.append(cur)
    wait.edit_text(chunks[0], parse_mode=_H, disable_web_page_preview=True)
    for extra in chunks[1:]:
        m.reply(extra, quote=False, parse_mode=_H, disable_web_page_preview=True)

@app.on_message(filters.group & filters.text, group=-405)
def jk_who_in_call(c, m):
    t = (m.text or "").strip()
    nm = get_bot_name()
    if nm and t.startswith(nm + " "):
        t = t[len(nm) + 1:].strip()
    if t not in JK_WHO_WORDS:
        return
    if not r.get(f"{m.chat.id}:enable:{hmshelp}"):     # البوت مفعل في الجروب؟
        return
    _th.Thread(target=_jk_who_work, args=(c, m), daemon=True).start()
    m.stop_propagation()
