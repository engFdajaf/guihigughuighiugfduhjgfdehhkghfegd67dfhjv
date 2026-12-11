# -*- coding: utf-8 -*-
"""Source identity, bot start cards and media. Generated from the supplied bot source; loaded in manifest order."""

def jk_k():
    return r.get(f'{hmshelp}:botkey') or '«'

def jk_is_dev(uid, cid=None):
    try:
        return bool(dev2_pls(uid, cid if cid else uid))
    except Exception:
        return uid in (owner_id, JK_PROG_ID)

def jk_chan_url():
    return SOURCE_CHANNEL_URL or "https://t.me/T4_4C"

def jk_group_url():
    return SOURCE_GROUP_URL or jk_chan_url()

def jk_oper_channel_url():
    """قناة بطاقة التشغيل: إعداد خاص بالبوت المدفوع، مع fallback لرابط المصنع."""
    try:
        if str(RUNTIME_CONFIG.get("plan") or "").lower() == "paid":
            value = r.get(f"{hmshelp}:OperationSourceChannelUrl")
            if value:
                return value.decode() if isinstance(value, bytes) else str(value)
    except Exception:
        pass
    return jk_chan_url()

def jk_oper_group_url():
    """جروب بطاقة التشغيل: إعداد خاص بالبوت المدفوع، مع fallback لرابط المصنع."""
    try:
        if str(RUNTIME_CONFIG.get("plan") or "").lower() == "paid":
            value = r.get(f"{hmshelp}:OperationSourceGroupUrl")
            if value:
                return value.decode() if isinstance(value, bytes) else str(value)
    except Exception:
        pass
    return jk_group_url()

def jk_dev_url():
    """رابط المطور ثابت دايما لمبرمج السورس (مش بيتغير حسب صاحب البوت المصنوع من المصنع)."""
    return SOURCE_DEV_URL

def jk_add_url():
    return (f'https://t.me/{botUsername}?startgroup=Commands&admin=ban_users+restrict_members+'
            f'delete_messages+add_admins+change_info+invite_users+pin_messages+manage_call+'
            f'manage_chat+manage_video_chats+promote_members')

def jk_mention(u):
    try:
        return u.mention
    except Exception:
        return str(getattr(u, "id", ""))

def jk_pick(pool, key=None):
    """اختيار عشوائي من قائمة بدون تكرار نفس الرد مرتين ورا بعض"""
    if not pool:
        return ""
    if len(pool) == 1:
        return pool[0]
    last = JK_LAST_PICK.get(key)
    for _ in range(6):
        i = _rnd.randrange(len(pool))
        if i != last:
            break
    JK_LAST_PICK[key] = i
    return pool[i]

JK_LAST_PICK = {}

_JK_HTTP = requests.Session()
_JK_HTTP.mount("https://", requests.adapters.HTTPAdapter(pool_connections=4, pool_maxsize=32))

def jk_api(method, data=None, files=None, timeout=30):
    try:
        resp = _JK_HTTP.post(f"https://api.telegram.org/bot{token}/{method}",
                             data=data, files=files, timeout=timeout)
        return resp.json()
    except Exception as e:
        return {"ok": False, "description": str(e)}

def jk_kb(rows, style=None):
    """rows: [[(text, 'cb'|'url', value[, style]), ...], ...]"""
    out = []
    for row in rows:
        line = []
        for b in row:
            d = {"text": b[0]}
            d["callback_data" if b[1] == "cb" else "url"] = b[2]
            st = b[3] if len(b) > 3 else style
            if st:
                d["style"] = st
            line.append(d)
        out.append(line)
    return {"inline_keyboard": out}

def jk_py_kb(rows):
    out = []
    for row in rows:
        line = []
        for b in row:
            if b[1] == "cb":
                line.append(InlineKeyboardButton(b[0], callback_data=b[2]))
            else:
                line.append(InlineKeyboardButton(b[0], url=b[2]))
        out.append(line)
    return InlineKeyboardMarkup(out)

def jk_bold_ents(text):
    n = len((text or "").encode("utf-16-le")) // 2
    return _json.dumps([{"type": "bold", "offset": 0, "length": n}]) if (text or "").strip() else None

JK_AI_KEY = ""

JK_AI_URL = "https://api.groq.com/openai/v1/chat/completions"

JK_AI_MODEL = "llama-3.3-70b-versatile"

JK_AI_FREE_URL = "https://text.pollinations.ai/openai"

JK_AI_FREE_MODEL = "openai"

JK_AI_URL_DEF = JK_AI_URL

JK_AI_MODEL_DEF = JK_AI_MODEL

JK_AI_SRC = {"s": "-"}

def _jk_ai_call(url, key, model, msgs, max_tokens, temperature):
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    resp = None
    try:
        resp = requests.post(url, headers=headers,
                             json={"model": model, "messages": msgs, "max_tokens": max_tokens, "temperature": temperature},
                             timeout=20)
        data = resp.json()
        txt = (data["choices"][0]["message"]["content"] or "").strip()
        return txt or None
    except Exception as e:
        try:
            JK_LAST_ERR["ai"] = (str(e) + " | " + (resp.text[:200] if resp is not None else ""))[:300]
        except Exception:
            JK_LAST_ERR["ai"] = str(e)[:300]
        return None

def jk_ai(messages, system=None, max_tokens=150, temperature=0.95):
    msgs = ([{"role": "system", "content": system}] if system else []) + list(messages)
    if JK_AI_KEY:
        txt = _jk_ai_call(JK_AI_URL, JK_AI_KEY, JK_AI_MODEL, msgs, max_tokens, temperature)
        if txt:
            JK_LAST_ERR["ai"] = ""
            JK_AI_SRC["s"] = "Groq"
            return txt
    txt = _jk_ai_call(JK_AI_FREE_URL, "", JK_AI_FREE_MODEL, msgs, max_tokens, temperature)
    if txt:
        JK_LAST_ERR["ai"] = ""
        JK_AI_SRC["s"] = "مجاني"
        return txt
    return None

def jk_persona():
    name = get_bot_name() or "البوت"
    return (
        f"انت عضو عادي ومحترم في جروب تليجرام اسمك {name}. بتتكلم بالعامية المصرية بشكل طبيعي وهادي زي أي شخص عادي، "
        "وبتفهم الكلام وبترد على اللي اتقال فعلا ردود مفيدة ومنطقية. ردودك قصيرة (جملة او اتنين وكحد اقصى 35 كلمة). "
        "لو حد سألك سؤال جاوبه بجد وبوضوح. لو حد زعلان او مخنوق اتعاطف معاه بهدوء من غير هزار. "
        "متتريقش على حد ومتستخدمش اي الفاظ زي (غبي / عبيط / حمار)، ومتهزرش الا لو الشخص بيهزر معاك. "
        "ايموجي واحد على الاكتر ولو مفيش داعي متكتبش. ممنوع الشتايم او الاساءة للدين او العيلة او اي كلام جنسي او سياسي. "
        "لو حد سألك انت بوت ولا لأ قول ايوه انا بوت. متكتبش بالفصحى ومتشرحش."
    )

JK_PROG_SARCASM = [
    "{u} لا يمكنني تنفيذ هذا الامر على مبرمج السورس 🎸",
    "{u} مبرمج السورس محمي، مينفعش الامر ده يتنفذ عليه",
    "{u} لا يمكنني حظر او طرد او كتم مبرمج السورس 🎸",
    "{u} الامر ده غير متاح على مبرمج السورس، جرب على حد تاني",
    "{u} آسف، مبرمج السورس خارج نطاق الاوامر دي 🎸",
    "{u} مقدرش انفذ الامر ده لان الشخص ده مبرمج السورس",
    "{u} ممنوع تنفيذ الاوامر دي على مبرمج السورس 🎸",
    "{u} لا يمكن تنفيذ الامر، رتبة مبرمج السورس اعلى من كل الرتب",
]

def jk_prog_reply(u_mention, cmd_text):
    """رد هادي ومحترم (من القائمة) لما حد يحاول ينفذ امر على مبرمج السورس"""
    return jk_pick(JK_PROG_SARCASM, "prog").replace("{u}", u_mention)

JK_PAGE_A = '❨ اوامر الرفع والتنزيل ❩\n\n⌯ رفع ↣ ↢ تنزيل مشرف\n⌯ رفع ↣ ↢ تنزيل مالك اساسي\n⌯ رفع ↣ ↢ تنزيل مالك\n⌯ رفع ↣ ↢ تنزيل مدير\n⌯ رفع ↣ ↢ تنزيل ادمن\n⌯ رفع ↣ ↢ تنزيل مميز\n⌯ تنزيل الكل  ↢ بالرد  ↢ لتنزيل الشخص من جميع رتبه\n⌯ مسح الكل  ↢ بدون رد  ↢ لتنزيل كل رتب المجموعة\n\n❨ اوامر المسح ❩\n\n⌯ مسح المالكيين\n⌯ مسح المدراء\n⌯ مسح الادمنيه\n⌯ مسح المميزين\n⌯ مسح المحظورين\n⌯ مسح المكتومين\n⌯ مسح قائمة المنع\n⌯ مسح رتبه\n⌯ مسح الرتب\n⌯ مسح الردود\n⌯ مسح الاوامر\n⌯ مسح + العدد\n⌯ مسح بالرد\n⌯ مسح الترحيب\n⌯ مسح قائمة التثبيت\n\n❨ اوامر الطرد الحظر الكتم ❩\n\n⌯ حظر ↢ ❨ بالرد،بالمعرف،بالايدي ❩\n⌯ طرد ↢ ❨ بالرد،بالمعرف،بالايدي ❩\n⌯ كتم ↢ ❨ بالرد،بالمعرف،بالايدي ❩\n⌯ تقيد ↢ ❨ بالرد،بالمعرف،بالايدي ❩\n⌯ الغاء الحظر ↢ ❨ بالرد،بالمعرف،بالايدي ❩\n⌯ الغاء الكتم ↢ ❨ بالرد،بالمعرف،بالايدي ❩\n⌯ الغاء التقييد ↢ ❨ بالرد،بالمعرف،بالايدي ❩\n⌯ رفع القيود ↢ لحذف الكتم,الحظر,التقييد\n⌯ منع الكلمة\n⌯ منع بالرد على قيف او ستيكر\n⌯ الغاء منع الكلمة\n⌯ طرد البوتات\n⌯ كشف البوتات\n\n❨ اوامر النطق ❩\n\n⌯ انطقي + الكلمة\n⌯ وش يقول؟ + بالرد على فويس لترجمه المحتوى\n\n❨ اوامر اخرى ❩\n\n⌯ الرابط\n⌯ معلومات الرابط\n⌯ انشاء رابط\n⌯ بايو\n⌯ بايو عشوائي\n⌯ ايدي\n⌯ الانشاء\n⌯ مجموعاتي\n⌯ ابلاغ\n⌯ نقل ملكية\n⌯ صوره\n⌯ افتاري\n⌯ افتار + باليوزر او الرد\n⌯ مين ضافني؟\n⌯ شازام، قرآن، سورة + اسم السورة'

JK_PAGE_B = '❨ اوامر الوضع ❩\n\n⌯ وضع ترحيب\n⌯ وضع قوانين\n⌯ تغيير رتبه\n⌯ تغيير امر\n\n❨ اوامر رؤية الاعدادات ❩\n\n⌯ المطورين\n⌯ المالكيين الاساسيين\n⌯ المالكيين\n⌯ الادمنيه\n⌯ المدراء\n⌯ المشرفين\n⌯ المميزين\n⌯ القوانين\n⌯ قائمه المنع\n⌯ المكتومين\n⌯ المطور\n⌯ معلوماتي\n⌯ الاعدادت\n⌯ المجموعه\n⌯ الساعه\n⌯ التاريخ\n⌯ صلاحياتي\n⌯ لقبي\n⌯ صلاحياته + بالرد'

JK_PAGE_C = '❨ اوامر الردود ❩\n\n⌯ الردود ↢ تشوف كل الردود المضافه\n⌯ الردود المتعدده ↢ تشوف كل الردود المتعدده المضافه\n⌯ اضف رد ↢ عشان تضيف رد\n⌯ اضف رد متعدد ↢ عشان تضيف أكثر من رد\n⌯ اضف رد متعدد ↢ خاص بالاعضاء\n⌯ مسح رد ↢ عشان تمسح الرد\n⌯ مسح رد متعدد ↢ عشان تمسح رد متعدد\n⌯ مسح ردي ↢ عشان تمسح ردك اذا كان بردود الأعضاء\n⌯ مسح الردود ↢ تمسح كل الردود\n⌯ مسح الردود المتعدده ↢ عشان تمسح كل الردود المتعدده\n⌯ الرد + كلمة الرد\n-\n\n❨ اوامر القفل والفتح بالمسح ❩\n\n⌯ قفل ↣ ↢ فتح  التعديل\n⌯ قفل ↣ ↢ فتح  الفويسات\n⌯ قفل ↣ ↢ فتح  الفيديو\n⌯ قفل ↣ ↢ فتح  الـصــور\n⌯ قفل ↣ ↢ فتح  الملصقات\n⌯ قفل ↣ ↢ فتح  الدخول\n⌯ قفل ↣ ↢ فتح  الفارسية\n⌯ قفل ↣ ↢ فتح  الملفات\n⌯ قفل ↣ ↢ فتح  المتحركات\n⌯ قفل ↣ ↢ فتح  تعديل الميديا\n⌯ قفل ↣ ↢ فتح  تعديل الميديا بالتقييد\n⌯ قفل ↣ ↢ فتح  الدردشه\n⌯ قفل ↣ ↢ فتح  الروابط\n⌯ قفل ↣ ↢ فتح  الهشتاق\n⌯ قفل ↣ ↢ فتح  البوتات\n⌯ قفل ↣ ↢ فتح  اليوزرات\n⌯ قفل ↣ ↢ فتح  الاشعارات\n⌯ قفل ↣ ↢ فتح  الكلام الكثير\n⌯ قفل ↣ ↢ فتح  التكرار\n⌯ قفل ↣ ↢ فتح  التوجيه\n⌯ قفل ↣ ↢ فتح  الانلاين\n⌯ قفل ↣ ↢ فتح  الجهات\n⌯ قفل ↣ ↢ فتح  الــكـــل\n⌯ قفل ↣ ↢ فتح  السب\n⌯ قفل ↣ ↢ فتح  الاضافه\n⌯ قفل ↣ ↢ فتح  الصوت\n⌯ قفل ↣ ↢ فتح  القنوات\n⌯ قفل ↣ ↢ فتح الايراني\n⌯ قفل ↣ ↢ فتح الإباحي\n\n❨ اوامر التفعيل والتعطيل ❩\n\n⌯ تفعيل ↣ ↢ تعطيل الترحيب\n⌯ تفعيل ↣ ↢ تعطيل الردود\n⌯ تفعيل ↣ ↢ تعطيل ردود الاعضاء\n⌯ تفعيل ↣ ↢ تعطيل الايدي\n⌯ تفعيل ↣ ↢ تعطيل الرابط\n⌯ تفعيل ↣ ↢ تعطيل اطردني\n⌯ تفعيل ↣ ↢ تعطيل الحماية\n⌯ تفعيل ↣ ↢ تعطيل المنشن\n⌯ تفعيل ↣ ↢ تعطيل التحقق\n⌯ تفعيل ↣ ↢ تعطيل ردود المطور\n⌯ تفعيل ↣ ↢ تعطيل التحذير\n⌯ تفعيل ↣ ↢ تعطيل البايو\n⌯ تفعيل ↣ ↢ تعطيل انطقي\n⌯ تفعيل ↣ ↢ تعطيل شازام\n⌯ تفعيل ↣ ↢ تعطيل ردود السورس\n⌯ تفعيل ↣ ↢ تعطيل الموسيقى'

JK_PAGE_D = '🍰 ⌯ رفع ↣ ↢ تنزيل كيكه\n🍯 ⌯ رفع ↣ ↢ تنزيل عسل\n💩 ⌯ رفع ↣ ↢ تنزيل زق\n🦓 ⌯ رفع ↣ ↢ تنزيل حمار\n🐄 ⌯ رفع ↣ ↢ تنزيل بقره\n🐩 ⌯ رفع ↣ ↢ تنزيل كلب\n🐒 ⌯ رفع ↣ ↢ تنزيل قرد\n🐐 ⌯ رفع ↣ ↢ تنزيل تيس\n🐂 ⌯ رفع ↣ ↢ تنزيل ثور\n🏅 ⌯ رفع ↣ ↢ تنزيل هكر\n🐓 ⌯ رفع ↣ ↢ تنزيل دجاجه\n🧱 ⌯ رفع ↣ ↢ تنزيل ملكه\n🔫 ⌯ رفع ↣ ↢ تنزيل صياد\n🐏 ⌯ رفع ↣ ↢ تنزيل خاروف\n❤️ ⌯ رفع لقلبي ↣ ↢ تنزيل من قلبي\n\n⌯ قائمة الكيك\n⌯ قائمة العسل\n⌯ قائمة الزق\n⌯ قائمة الحمير\n⌯ قائمة البقر\n⌯ قائمة الكلاب\n⌯ قائمة القرود\n⌯ قائمة التيس\n⌯ قائمة الثور\n⌯ قائمة الهكر\n⌯ قائمة الدجاج\n⌯ قائمة الهطوف\n⌯ قائمة الصيادين\n⌯ قائمة الخرفان\n\n⌯ تف ↢ بالرد على شخص لإظهار رد ساخر عشوائي\n\n❨ اوامر الالعاب ❩\n\n☤ تفعيل الالعاب\n☤ تعطيل الالعاب\n    ╼╾\n✽ جمل\n✽ كلمات\n✽ دين\n✽ عربي\n✽ اكمل\n✽ صور\n✽ كت تويت\n✽ مؤقت\n✽ اعلام\n✽ معاني\n✽ تخمين\n✽ احكام\n✽ ارقام\n✽ احسب\n✽ خواتم\n✽ انقليزي\n✽ ترتيب\n✽ انمي\n✽ تركيب\n✽ تفكيك\n✽ عواصم\n✽ روليت\n✽ سيارات\n✽ ايموجي\n✽ حجره\n✽ تشفير\n✽ لاعب\n✽ ديمون\n╼╾\n❖ فلوسي ↼ عشان تشوف فلوسك\n❖ بيع فلوسي + العدد ↼ للأستبدال'

JK_PAGE_E = '❨ اوامر المطورين ❩\n\n⌯ /start في الخاص ↢ لوحة التحكم\n⌯ رفع ↣ ↢ تنزيل مطور\n⌯ رفع ↣ ↢ تنزيل مطور ثانوي\n⌯ المطورين ↢ قائمة المطورين\n⌯ تفعيل ↣ ↢ تعطيل البوت الخدمي\n⌯ اذاعة بالخاص / اذاعة بالجروبات\n⌯ المحظورين عام / المكتومين عام\n⌯ وضع ↣ ↢ مسح فيديو السورس\n⌯ وضع ↣ ↢ مسح قناة السورس\n⌯ ربط الحساب المساعد ↢ لتشغيل الاغاني والافلام\n⌯ فصل الحساب المساعد\n⌯ حالة الحساب المساعد\n⌯ اضافة صور ↢ للرمزيات والصور\n⌯ عدد الرمزيات ↢ مسح صور'

JK_PAGE_F = '❨ اوامر التشغيل 🎵 ❩\n\n✜ التشغيل\n⌯ شغل + اسم الاغنية او الرابط ↢ تشغيل صوت\n⌯ فيد + اسم الفيلم او الرابط ↢ تشغيل فيديو\n⌯ شغل او فيد بالرد على ملف صوتي او فيديو\n\n✜ التحكم ( للادمنيه )\n⌯ ايقاف مؤقت ↢ استكمال\n⌯ تخطي ↢ ايقاف\n⌯ القائمة ↢ قائمة التشغيل\n⌯ نفس التحكم بالازرار تحت رسالة التشغيل\n\n✜ البحث والتحميل\n⌯ بحث + الاسم ↢ نتائج اليوتيوب\n⌯ تحميل + الاسم ↢ تحميل فيديو\n⌯ نزل + الاسم ↢ تحميل صوت\n\n✜ اعدادات التشغيل\n⌯ تفعيل ↣ ↢ تعطيل الموسيقى ( المدير وفوق )\n⌯ بنج ↢ سرعة الاستجابة\n⌯ القنوات: اكتب الامر داخل القناة والبوت مشرف'

JK_PAGE_G = '❨ الذكاء الاصطناعي ❩\n\n⌯ جوكر + الكلمه\n⌯ مثال :- جوكر كيف حالك\n\n❨ اوامر البنك ❩\n\n⌯ انشاء حساب بنكي  ↢ تسوي حساب وتقدر تحول فلوس مع مزايا ثانيه\n\n⌯ مسح حساب بنكي  ↢ تلغي حسابك البنكي\n\n⌯ تحويل ↢ تطلب رقم حساب الشخص وتحول له فلوس\n\n⌯ حسابي  ↢ يطلع لك رقم حسابك عشان تعطيه للشخص اللي بيحول لك\n\n⌯ فلوسي ↢ يعلمك كم فلوسك\n\n⌯ راتب ↢ يعطيك راتبك كل ٥ دقيقة\n\n⌯ بخشيش ↢ يعطيك بخشيش كل ٥ دقايق\n\n⌯ زرف ↢ تزرف فلوس اشخاص كل ٥ دقايق\n\n⌯ كنز ↢ يعطيك كنز كل ١٠ دقايق\n\n⌯ استثمار ↢ تستثمر بالمبلغ اللي تبيه مع نسبة ربح مضمونه من ١٪\u061c الى ١٥٪\u061c ( او استثمار فلوسي )\n\n⌯ حظ ↢ تلعبها بأي مبلغ ياتدبله ياتخسره انت وحظك ( او حظ فلوسي )\n\n⌯ عجله ↢ تلعب عجله الحظ ولو تشابهو ال ٣ ايموجيات تكسب من ١٠٠ الف لحد ٣٠٠ الف انت وحظك\n\n⌯ توب الفلوس ↢ يطلع توب اكثر ناس معهم فلوس بكل الجروبات\n\n⌯ توب الحراميه ↢ يطلع لك اكثر ناس زرفوا\n\n⌯ توب ↢ قائمة ازرار فيها كل التوبات ( فلوس - حراميه - متفاعلين - متزوجين - جروبات )\n\n⌯ عجله ↢ تلف العجلة كل ٥ دقايق وتكسب لحد ٥ مليون او سيارة او ماسة او x2 (ارباحك تتضاعف ٣ دقايق)\n\n⌯ ممتلكاتي ↢ تشوف ممتلكاتك وقيمتها ( او ممتلكاته بالرد )\n\n⌯ شراء 2 سيارة ↢ شراء وبيع واهداء ( سيارة - منزل - سفينة ) مثال: شراء 2 سيارة - بيع منزل - اهداء 2 سيارة بالرد\n\n⌯ سعر الاسهم ↢ يطلع سعر السهم وبيتغير كل ٥ دقايق ( شراء اسهم 2 - بيع اسهم 2 - اسهمي )\n\n⌯ قرض ↢ البوت يعطيك قرض عشوائي مع مهلة للسداد\n\n⌯ ديوني ↢ تشوف ديونك ( او ديونه بالرد )\n\n⌯ سداد ديوني ↢ تسدد ديونك ( او سداد ديونه بالرد تسدد عن غيرك )\n\n⌯ سجني ↢ تشوف حالتك، لو انسجنت ما تقدر تلعب بالبنك لين تسدد او يسددون عنك\n\n⌯ توب جروبات الالعاب ↢ اكثر ٢٠ جروب يلعبون العاب\n\n⌯ توب 10 متفاعلين ↢ اكثر ١٠ متفاعلين بالجروب\n\n❨ اوامر الزواج ❩\n\n⌯ ز او زواج  ↢ البوت يختارلك عروسة عشوائي من اعضاء الجروب (او رد على شخص)\n\n⌯ زواجي  ↢ يقولك متجوز مين\n\n⌯ زوجتي ↢ ينادي زوجتك\n\n⌯ زوجي ↢ ينادي زوجك\n\n⌯ طلاق ↢ يطلقك اذا متزوج'

from pyrogram import enums as _enums

JK_PAGE_G = JK_PAGE_G.replace("جوكر", str(get_bot_name() or "البوت"))

JK_MAIN_TEXT = (
    "- اهلاً بك عزيزي في قائمة الاوامر :\n"
    "────────────────\n\n"
    "◂ A : اوامر الرفع والتنزيل\n"
    "◂ B : اوامر الوضع والاعدادات\n"
    "◂ C : اوامر الردود - القفل - التفعيل\n"
    "◂ D : اوامر التسليه\n"
    "◂ E : اوامر Dev\n"
    "◂ F : اوامر التشغيل 🎵 ( اغاني - افلام - بحث - تحميل )\n"
    "◂ G : اوامر الذكاء - البنك - الزواج\n\n"
    "────────────────"
)

JK_PAGES = {"A": JK_PAGE_A, "B": JK_PAGE_B, "C": JK_PAGE_C, "D": JK_PAGE_D, "E": JK_PAGE_E, "F": JK_PAGE_F, "G": JK_PAGE_G}

JK_LOCKS_P1 = [("الكلايش", "lockMessages"), ("الانلاين", "lockInline"),
               ("الصوتيات", "lockAudios"), ("المتحركه", "lockAnimations"), ("الملفات", "lockFiles"),
               ("الدردشه", "mute"), ("الفيديو", "lockVideo"), ("الصور", "lockPhoto"),
               ("المعرفات", "lockTags"), ("التاك", "lockHashtags"), ("البوتات", "lockBots")]

JK_LOCKS_P2 = [("الفويسات", "lockVoice"), ("الملصقات", "lockStickers"),
               ("الجهات", "lockaddContacts"), ("الدخول", "lockJoin"), ("الاشعارات", "lockNot"),
               ("التعديل", "lockEdit"), ("تعديل الميديا", "lockEditM"), ("التكرار", "lockSpam"),
               ("الفارسيه", "lockPersian"), ("القنوات", "lockChannels")]

JK_ENABLES = [("الرابط", "disableLINK", "dis"), ("الترحيب", "disableWelcome", "dis"),
              ("الايدي", "disableID", "dis"), ("الردود", "lock_filter", "dis"),
              ("ردود المطور", "lock_global", "dis"), ("الرفع", "disableRanks", "dis"),
              ("اطردني", "enableKickMe", "en"), ("الالعاب", "disableGames", "dis"),
              ("التسلية", "disableFun", "dis"), ("المنشن", "disableALL", "dis"),
              ("ردود السورس", "srcRepliesOff", "dis"), ("الموسيقى", "musicOff", "dis")]

def jk_enable_state(cid, key, mode):
    has = bool(r.get(f"{cid}:{key}:{hmshelp}"))
    return has if mode == "en" else (not has)

JK_LOCK_TEXT = "◂ اعدادات المجموعه\n◂ علامة الـ(نعم) تعني مقفول\n◂ علامة الـ(لا) تعني مفتوح"

JK_EN_TEXT = "◂ التفعيل والتعطيل\n◂ علامة ✓ تعني الحالة الحالية\n◂ اضغط على الزر لتغيير الحالة"

def jk_menu_photo():
    """صورة البوت لرسالة قائمة الاوامر (None لو مفيش)"""
    try:
        return jk_bot_photo(app)
    except Exception as e:
        print(f"jk_menu_photo: {e}")
        return None

def jk_menu_swap(m, text, markup, photo=None):
    """تيليجرام مايسمحش نحول صورة لنص (او العكس) بالتعديل: نبعت الجديدة ونمسح القديمة"""
    msg = m.message
    cid = msg.chat.id
    rid = getattr(msg, "reply_to_message_id", None)
    new = None
    for rep in (rid, None):
        try:
            if photo:
                new = app.send_photo(cid, photo, caption=text, reply_markup=markup, reply_to_message_id=rep)
            else:
                new = app.send_message(cid, text, reply_markup=markup, reply_to_message_id=rep,
                                       disable_web_page_preview=True)
            break
        except Exception as e:
            print(f"jk_menu_swap: {e}")
    if new is not None:
        try:
            msg.delete()
        except Exception:
            pass
    return new is not None

def jk_edit_cb(m, text, markup):
    try:
        msg = m.message
        if not getattr(msg, "photo", None):
            # الرسالة نص (بعد صفحة طويلة): لو الصفحة الجديدة قصيرة نرجّع الصورة زي الشكل الاصلي
            if len(text) <= 1000 and "jkm:" in str(markup):
                photo = jk_menu_photo()
                if photo and jk_menu_swap(m, text, markup, photo):
                    return
            m.edit_message_text(text, reply_markup=markup, disable_web_page_preview=True)
        elif len(text) <= 1000:
            m.edit_message_caption(text, reply_markup=markup)      # الصورة تفضل
        else:
            jk_menu_swap(m, text, markup)                           # الصفحة طويلة: نص كامل
    except Exception as e:
        if "MESSAGE_NOT_MODIFIED" not in str(e).upper() and "not modified" not in str(e).lower():
            print(f"jk_edit_cb: {e}")

def jk_show_main(m, uid):
    markup = jk_main_markup(uid)
    text = jk_main_text(m.from_user)
    if getattr(m.message, "photo", None):
        return jk_edit_cb(m, text, markup)
    photo = jk_menu_photo()
    if photo and jk_menu_swap(m, text, markup, photo):
        return
    jk_edit_cb(m, text, markup)

@app.on_message(filters.text & filters.group, group=-900)
def jk_menu_cmd(c, m):
    if not m.from_user:
        return
    t = (m.text or "").strip()
    if t not in ("الاوامر", "/commands", "الأوامر") and t.lower() != f"/commands@{str(botUsername or '').lower()}":
        return
    if not r.get(f"{m.chat.id}:enable:{hmshelp}"):
        return
    sent = False
    photo = jk_menu_photo()
    text, markup = jk_main_text(m.from_user), jk_main_markup(m.from_user.id)
    if photo:
        try:
            m.reply_photo(photo, caption=text, quote=True, reply_markup=markup)
            sent = True
        except Exception as e:
            print(f"jk_menu_cmd photo: {e}")
    if not sent:
        m.reply(text, quote=True, reply_markup=markup)
    m.stop_propagation()

@app.on_callback_query(filters.regex(r"^jkm:"), group=-50)
def jk_menu_cb(c, m):
    try:
        parts = m.data.split(":")
        action = parts[1]
        uid = int(parts[-1])
    except Exception:
        return
    actor = m.from_user.id
    # اي حد يقدر يتصفح صفحات القائمة. الشاشة الرئيسية واللغة والاخفاء لصاحب القائمة بس
    if actor != uid and action in ("home", "lang", "l", "hide"):
        m.answer("هذي القائمة مو لك، اكتب الاوامر وافتح قائمتك 😂", show_alert=True)
        m.stop_propagation()
    cid = m.message.chat.id
    if action == "nop":
        m.answer()
    elif action in JK_NP_PAGES:
        jk_edit_cb(m, jk_np_text(action), jk_np_markup(uid, action))
        m.answer()
    elif action in ("home", "lang", "l"):
        jk_home_cb(m, action, parts, uid)
    elif action in JK_PAGES:
        jk_edit_cb(m, JK_PAGES[action], jk_tabs_markup(uid, action))
        m.answer()
    elif action == "main":
        jk_show_main(m, uid)
        m.answer()
    elif action == "hide":
        jk_edit_cb(m, "◂ تم اخفاء الاوامر بنجاح", None)
        m.answer()
    elif action in ("lk1", "lk2"):
        page = 1 if action == "lk1" else 2
        jk_edit_cb(m, JK_LOCK_TEXT, jk_lock_markup(cid, page, uid))
        m.answer()
    elif action == "tg":
        key, page = parts[2], int(parts[3])
        if not mod_pls(actor, cid):      # الصلاحية للي ضغط الزر مش لصاحب القائمة
            m.answer("هذا الامر يخص ( المدير وفوق ) بس", show_alert=True)
        elif key not in [k for _, k in JK_LOCKS_P1 + JK_LOCKS_P2]:
            m.answer()
        else:
            kk = f"{cid}:{key}:{hmshelp}"
            if r.get(kk):
                r.delete(kk)
                m.answer("تم الفتح ✅")
            else:
                r.set(kk, 1)
                m.answer("تم القفل 🔒")
            jk_edit_cb(m, JK_LOCK_TEXT, jk_lock_markup(cid, page, uid))
    elif action == "en":
        jk_edit_cb(m, JK_EN_TEXT, jk_enable_markup(cid, uid))
        m.answer()
    elif action == "es":
        idx, want = int(parts[2]), int(parts[3])
        if not mod_pls(actor, cid):      # الصلاحية للي ضغط الزر مش لصاحب القائمة
            m.answer("هذا الامر يخص ( المدير وفوق ) بس", show_alert=True)
        else:
            label, key, mode = JK_ENABLES[idx]
            kk = f"{cid}:{key}:{hmshelp}"
            # want=1 تفعيل , want=0 تعطيل
            if mode == "en":
                r.set(kk, 1) if want else r.delete(kk)
            else:
                r.delete(kk) if want else r.set(kk, 1)
            m.answer(("تم تفعيل " if want else "تم تعطيل ") + label)
            jk_edit_cb(m, JK_EN_TEXT, jk_enable_markup(cid, uid))
    m.stop_propagation()

JK_QUOTES = [
    "لا تُسئ اللفظ وإن ضاق عليك الرَّد",
    "الكلمة الطيبة صدقة",
    "من سار على الدرب وصل",
    "ابتسم، فالحياة اقصر من ان تحزن فيها",
    "خير الكلام ما قلّ ودلّ",
    "اللي ما يعرف الصقر يشويه",
]

JK_PHOTO_CACHE = {}

JK_PHOTO_TS = {}

def jk_user_photo(c, uid):
    p = JK_PHOTO_CACHE.get(uid)
    if p and _os.path.exists(p) and _tm.time() - JK_PHOTO_TS.get(uid, 0) < 600:
        return p
    try:
        chat = c.get_chat(uid)
        if chat.photo:
            path = c.download_media(chat.photo.big_file_id, file_name=f"jk_photo_{uid}_{int(_tm.time())}.jpg")
            if path:
                if p and p != path:
                    try:
                        _os.remove(p)
                    except Exception:
                        pass
                JK_PHOTO_CACHE[uid] = path
                JK_PHOTO_TS[uid] = _tm.time()
                return path
    except Exception as e:
        print(f"jk_user_photo: {e}")
    if p and _os.path.exists(p):
        return p
    return None

JK_BOTPIC_PATH = {}

def jk_bot_photo_path(c):
    """نفس الصورة بس كملف محلي (لكارت التشغيل)"""
    try:
        fid = jk_bot_photo(c)
        if fid and not _os.path.exists(str(fid)):
            p = JK_BOTPIC_PATH.get(fid)
            if not (p and _os.path.exists(p)):
                p = c.download_media(fid, file_name=f"jk_botpic_{abs(hash(fid))}.jpg")
                JK_BOTPIC_PATH[fid] = p
            return p
        return fid
    except Exception as e:
        print(f"jk_bot_photo_path: {e}")
        return jk_user_photo(c, JK_DEV_ID)

def jk_activation(c, m):
    """الرسالة اللي بتتبعت لما البوت يتفعل تلقائي (بعد رفعه مشرف)"""
    try:
        admins = 0
        try:
            for _ in c.get_chat_members(m.chat.id, filter=_enums.ChatMembersFilter.ADMINISTRATORS):
                admins += 1
        except Exception:
            admins = 0
        text = (f"◂ المجموعه تم تفعيلها تلقائي\n"
                f"◂ بواسطة ◂ {jk_mention(m.from_user)}\n"
                f"◂ عدد الادمنية ◂ {admins}\n-")
        link = None
        try:
            link = c.get_chat(m.chat.id).invite_link
        except Exception:
            pass
        if not link and getattr(m.chat, "username", None):
            link = f"https://t.me/{m.chat.username}"
        if link:
            btn = InlineKeyboardButton(m.chat.title or "Group", url=link)
        else:
            btn = InlineKeyboardButton("Commands", url=f"https://t.me/{botUsername}?start=Commands")
        c.send_message(m.chat.id, text, reply_markup=InlineKeyboardMarkup([[btn]]))
    except Exception as e:
        print(f"jk_activation: {e}")

def jk_send_added_card(c, m):
    try:
        try:
            name = c.me.first_name
        except Exception:
            name = get_bot_name() or "Bot"
        caption = (f"{_rnd.choice(JK_QUOTES)}\n\n"
                   f"NAME ≡ {name}\n"
                   f"USERNAME ≡ @{botUsername}\n"
                   f"Date ≡ {_dt.now().strftime('%d/%m/%Y')}\n\n"
                   f"◂ ارفعني مشرف ليتم تفعيل البوت ✨")
        photo = jk_bot_photo(c)
        try:
            target_id = int(jk_owner_id())
        except Exception:
            target_id = int(owner_id)
        owner_label = "صاحب البوت"
        owner_url = f"tg://user?id={target_id}"
        try:
            profile = c.get_chat(target_id)
            owner_label = " ".join(x for x in (getattr(profile, "first_name", None),
                                               getattr(profile, "last_name", None)) if x).strip() or owner_label
            username = getattr(profile, "username", None)
            if username:
                owner_url = f"https://t.me/{username}"
        except Exception as e:
            print(f"jk_send_added_card owner profile: {type(e).__name__}: {e}")
        rows = [[("𓏺 𝗚𝗥𝗢𝗨𝗣 .", "url", jk_oper_group_url()), ("𓏺 𝗖𝗛𝗔𝗡𝗡𝗘𝗟 .", "url", jk_oper_channel_url())],
                [(owner_label[:40], "url", owner_url, "primary")],
                [("❤️ اضف البوت الي مجموعتك", "url", jk_add_url())]]
        jk_send(m.chat.id, caption, rows=rows, photo=photo)
    except Exception as e:
        print(f"jk_send_added_card: {e}")

@app.on_message(filters.new_chat_members & filters.group, group=-30)
def jk_bot_added(c, m):
    try:
        if not any(u.id == jk_bot_id() for u in m.new_chat_members):
            return
    except Exception:
        return
    _th.Thread(target=jk_send_added_card, args=(c, m), daemon=True).start()

@app.on_chat_member_updated(group=-29)
def jk_log_bot_added(c, upd):
    """يسجل من أضاف البوت إلى قناة أو مجموعة ويرسل التفاصيل لجروب المطور."""
    try:
        chat = upd.chat
        chat_type = getattr(chat, "type", "")
        chat_type = str(getattr(chat_type, "value", chat_type)).lower()
        if "private" in chat_type:
            return
        member = upd.new_chat_member
        if not member or int(member.user.id) != int(jk_bot_id()):
            return
        old_status = getattr(upd.old_chat_member, "status", "")
        old_status = str(getattr(old_status, "value", old_status)).lower().split(".")[-1]
        new_status = getattr(member, "status", "")
        new_status = str(getattr(new_status, "value", new_status)).lower().split(".")[-1]
        if old_status not in ("left", "kicked", "restricted") or new_status in ("left", "kicked"):
            return

        kind = "قناة" if "channel" in chat_type else "مجموعة"
        title = getattr(chat, "title", None) or getattr(chat, "username", None) or str(chat.id)
        actor = getattr(upd, "from_user", None)
        if actor:
            actor_name = " ".join(x for x in (getattr(actor, "first_name", None),
                getattr(actor, "last_name", None)) if x).strip() or "مستخدم"
            actor_text = f"{actor_name} | ID: {actor.id}"
            if getattr(actor, "username", None):
                actor_text += f" | @{actor.username}"
        else:
            actor_text = "غير معروف"

        link = None
        try:
            current = c.get_chat(chat.id)
            link = getattr(current, "invite_link", None)
            if not link and getattr(current, "username", None):
                link = f"https://t.me/{current.username}"
        except Exception:
            pass

        text = (f"🤖 تمت إضافة بوتك إلى {kind}\n"
                f"الاسم: {title}\n"
                f"المعرف: {chat.id}\n"
                f"بواسطة: {actor_text}")
        if link:
            text += f"\nالرابط: {link}"
        markup = None
        if actor:
            markup = InlineKeyboardMarkup([[InlineKeyboardButton(
                (getattr(actor, "first_name", None) or "من أضاف البوت")[:64], user_id=actor.id)]])
        jk_dev_notify(c, text, reply_markup=markup)
    except Exception as e:
        print(f"jk_log_bot_added: {type(e).__name__}: {e}")

JK_I18N = {
    "ar": {
        "start": "≡ : اهلا بك عزيزي انا بوت اسمي {name}\n\n≡ : يمكنني تشغيل الموسيقى في الاتصال\n\n≡ : ادعم تشغيل منصات › يوتيوب › ولخ .",
        "cmds_btn": "‹ : الاوامر : ›", "chan_btn": "‹ : قناة البوت : ›", "add_btn": "‹ : اضف البوت الى مجموعتك : ›",
        "group_btn": "‹ : جروب البوت : ›",
        "dev_btn": "‹ : المطور : ›", "lang_btn": "‹ : لغات البوت : ›",
        "pick": "قم باختيار اللغه من الازرار .", "back": "العودة", "picked": "تم اختيار اللغة العربية 🇪🇬",
        "cmds": ("اوامر التشغيل ⚡:\n"
                 "» شغل + اسم الاغنية - لتشغيل الموسيقى\n"
                 "» فيد + اسم الفيلم - لتشغيل فيديو\n"
                 "» شغل بالرد على ملف صوتي او فيديو\n"
                 "» ايقاف مؤقت - استكمال - تخطي - ايقاف\n"
                 "» بحث + الاسم - للبحث عن نتائج في اليوتيوب\n"
                 "» تحميل + الاسم - لتحميل مقطع فيديو\n"
                 "» نزل + الاسم - لتحميل ملف صوتي\n"
                 "» بنج - عرض سرعة الاستجابة\n"
                 "» سورس - لعرض معلومات البوت\n"
                 "⚡ Developer by " + JK_NAME),
    },
    "en": {
        "start": "≡ : Hello dear, I'm a bot named {name}\n\n≡ : I can play music in voice chats\n\n≡ : I support platforms like YouTube and more .",
        "cmds_btn": "‹ : Commands : ›", "chan_btn": "‹ : Bot Channel : ›", "add_btn": "‹ : Add me to your group : ›",
        "group_btn": "‹ : Bot Group : ›",
        "dev_btn": "‹ : Developer : ›", "lang_btn": "‹ : Bot Languages : ›",
        "pick": "Please choose a language from the buttons .", "back": "Back", "picked": "English selected 🇺🇸",
        "cmds": ("Play commands ⚡:\n"
                 "» شغل + song name - play music\n"
                 "» فيد + movie name - play video\n"
                 "» شغل as a reply to an audio/video file\n"
                 "» ايقاف مؤقت - استكمال - تخطي - ايقاف\n"
                 "» بحث + name - search YouTube\n"
                 "» تحميل + name - download a video\n"
                 "» نزل + name - download an audio file\n"
                 "» بنج - check response speed\n"
                 "» سورس - bot info\n"
                 "⚡ Developer by " + JK_NAME),
    },
}

def jk_lang(uid):
    v = r.get(f"{uid}:jklang:{hmshelp}")
    return v if v in JK_I18N else "ar"

JK_ENT_ROWS = [["• السورس •"], ["• المطور •", "• مبرمج السورس •"], ["• تويت •", "• صراحه •"],
               ["• معلومات دينيه •"], ["• اسئله •", "• امثله •"], ["• نكته •", "• فزوره •"],
               ["• المختلف •"], ["• اعلام •", "• تفكيك •"], ["• رمزيه •", "• صور •"],
               ["• عقاب •", "• تحدي •"], ["• لو خيروك •"]]

def jk_ent_keyboard():
    return ReplyKeyboardMarkup(JK_ENT_ROWS, resize_keyboard=True)

def jk_send_ent_kb(chat_id, text, reply_to=None):
    """لوحة التسلية: كل الازرار حمرا (danger)"""
    rows = []
    for row in JK_ENT_ROWS:
        rows.append([{"text": b, "style": "danger"} for b in row])
    payload = {"chat_id": chat_id, "text": text,
               "reply_markup": _json.dumps({"keyboard": rows, "resize_keyboard": True})}
    ents = jk_bold_ents(text)
    if ents:
        payload["entities"] = ents
    if reply_to:
        payload["reply_parameters"] = _json.dumps({"message_id": reply_to, "allow_sending_without_reply": True})
    res = jk_api("sendMessage", payload)
    if not res.get("ok"):
        payload["reply_markup"] = _json.dumps({"keyboard": [[{"text": b} for b in row] for row in JK_ENT_ROWS], "resize_keyboard": True})
        res = jk_api("sendMessage", payload)
    return res.get("ok", False)

def jk_start_caption(uid):
    return JK_I18N[jk_lang(uid)]["start"].format(name=get_bot_name() or "Bot")

def jk_send_start(c, m):
    uid = m.from_user.id
    try:
        jk_send_ent_kb(m.chat.id, "صلي علي النبي وتبسم ✨♥", m.id)
    except Exception as e:
        print(f"jk_send_start(1): {e}")
    photo = jk_bot_photo(c)
    jk_send(uid, jk_start_caption(uid), rows=jk_start_rows(uid), style="primary", photo=photo)

JK_BIO_CACHE = {"txt": "", "ts": 0, "uid": None}

def jk_dev_bio(c, uid=None):
    """البايو بتاع مطور البوت الحالي (بيتجدد تلقائي كل 5 دقايق)"""
    try:
        target_id = PROGRAMMER_ID if uid == PROGRAMMER_ID else int(jk_owner_id())
    except Exception:
        target_id = owner_id
    if JK_BIO_CACHE.get("uid") == target_id and _tm.time() - JK_BIO_CACHE["ts"] < 300:
        return JK_BIO_CACHE["txt"]
    try:
        bio = (getattr(c.get_chat(target_id), "bio", None) or "").strip()
        JK_BIO_CACHE.update({"txt": bio, "ts": _tm.time(), "uid": target_id})
    except Exception as e:
        print(f"jk_dev_bio: {e}")
    return JK_BIO_CACHE["txt"]

JK_TWEET = [
    "ايه اكتر حاجة بتخليك تضحك لحد ما تدمع؟", "لو معاك مليون جنيه دلوقتي هتعمل بيهم ايه اول حاجة؟",
    "ايه اغرب حاجة اكلتها في حياتك؟", "مين اكتر شخص اثر في حياتك؟", "ايه اسوأ هدية اتلقيتها؟",
    "لو تقدر تسافر لاي بلد دلوقتي هتروح فين؟", "ايه اكتر موقف محرج حصلك؟", "ايه اول حاجة بتعملها لما تصحى؟",
    "ايه الاغنية اللي بتسمعها على طول الايام دي؟", "لو ينفع ترجع بالزمن هترجع لانهي سنة؟",
    "ايه الصفة اللي بتحبها في الناس؟", "ايه اكتر حاجة بتخليك تتعصب؟", "ايه حلمك اللي نفسك يتحقق السنة دي؟",
    "لو كنت اكلة هتبقى انهي اكلة؟", "ايه اجمل ذكرى من ايام المدرسة؟", "بتفضل الصيف ولا الشتا وليه؟",
    "ايه الفيلم اللي بتعيد مشاهدته كل شوية؟", "ايه اللقب اللي نفسك الناس تناديك بيه؟",
]

JK_SARAHA = [
    "صراحة، مين اكتر حد بتثق فيه؟", "صراحة، اخر مرة كدبت امتى وعلى مين؟", "صراحة، ايه اكتر عادة وحشة عندك؟",
    "صراحة، في حد في الجروب بتحبه اكتر من غيره؟", "صراحة، ايه الشيء اللي بتخبيه عن اهلك؟",
    "صراحة، اخر مرة عيطت كانت امتى؟", "صراحة، عمرك عملت حاجة ندمت عليها اوي؟", "صراحة، ايه اكتر صفة وحشة فيك؟",
    "صراحة، لو بتقدر تغير حاجة واحدة في شكلك ايه هي؟", "صراحة، بتسهر لحد امتى وبتعمل ايه؟",
    "صراحة، مين اول حد بتفتكره لما تكون زعلان؟", "صراحة، تقول عن نفسك ايه في 3 كلمات؟",
    "صراحة، ايه اكتر حاجة بتتمنى تقولها لحد ومقدرتش؟", "صراحة، بتحب تتكلم ولا تسمع؟",
]

JK_RELIGIOUS = [
    "اول ما نزل من القرآن الكريم هو اول آيات سورة العلق (اقرأ).", "عدد سور القرآن الكريم 114 سورة.",
    "اطول سورة في القرآن الكريم هي سورة البقرة.", "اقصر سورة في القرآن الكريم هي سورة الكوثر.",
    "اركان الاسلام خمسة: الشهادتان والصلاة والزكاة وصوم رمضان وحج البيت.", "اول مؤذن في الاسلام هو بلال بن رباح رضي الله عنه.",
    "نزل القرآن الكريم في شهر رمضان المبارك.", "ليلة القدر خير من الف شهر.", "الصلوات المفروضة خمس صلوات في اليوم والليلة.",
    "اول خليفة بعد النبي صلى الله عليه وسلم هو ابو بكر الصديق رضي الله عنه.", "سورة الفاتحة سبع آيات وتسمى ام الكتاب.",
    "اول مسجد بني في الاسلام هو مسجد قباء.", "ولد النبي صلى الله عليه وسلم في عام الفيل في مكة المكرمة.",
    "المسجد الاقصى هو اولى القبلتين وثالث الحرمين الشريفين.", "اطول آية في القرآن هي آية الدين في سورة البقرة.",
    "الهجرة النبوية من مكة الى المدينة كانت سنة 622 ميلادية.", "عدد الانبياء المذكورين بالاسم في القرآن الكريم خمسة وعشرون نبيا.",
]

JK_QA = [
    ("ما هي عاصمة اليابان؟", "طوكيو"), ("ما هو اكبر كوكب في المجموعة الشمسية؟", "المشتري"),
    ("كم عدد قارات العالم؟", "7 قارات"), ("ما هو الحيوان الملقب بملك الغابة؟", "الاسد"),
    ("ما هو اكبر محيط في العالم؟", "المحيط الهادئ"), ("كم عدد لاعبي فريق كرة القدم داخل الملعب؟", "11 لاعب"),
    ("ما هي عاصمة فرنسا؟", "باريس"), ("ما هو اسرع حيوان بري؟", "الفهد"), ("كم عدد اسنان الانسان البالغ؟", "32 سنا"),
    ("ما هو الغاز الذي نتنفسه ونحتاجه للحياة؟", "الاكسجين"), ("ما هي اكبر دولة في العالم مساحة؟", "روسيا"),
    ("كم دقيقة في الساعة الواحدة؟", "60 دقيقة"), ("ما هو الكوكب الاحمر؟", "المريخ"), ("ما هي عاصمة مصر؟", "القاهرة"),
    ("ما هو اكبر عضو في جسم الانسان؟", "الجلد"), ("كم عدد الوان قوس قزح؟", "7 الوان"),
    ("ما هي اللغة الاكثر انتشارا كلغة اولى في العالم؟", "الصينية (الماندرين)"), ("ما هي اصغر قارة؟", "استراليا"),
]

JK_PROVERBS = [
    ("العجلة من الشيطان", "التسرع يؤدي الى الخطأ"), ("الصبر مفتاح الفرج", "من صبر نال الفرج بإذن الله"),
    ("الوقت كالسيف ان لم تقطعه قطعك", "الوقت ثمين ويجب استغلاله"), ("الجار قبل الدار", "اختر جارك قبل ما تختار بيتك"),
    ("ابن الوز عوام", "الابن يشبه اباه في صفاته"), ("من جد وجد ومن زرع حصد", "الاجتهاد يوصل للنجاح"),
    ("القناعة كنز لا يفنى", "الرضا بما قسمه الله غنى حقيقي"), ("الحر تكفيه الاشارة", "الكريم يفهم من غير ما تشرحله"),
    ("الصاحب ساحب", "الصديق بيأثر على صاحبه"), ("اطعم الفم تستحي العين", "الكرم يخلي الناس تستحي منك"),
    ("من شب على شيء شاب عليه", "اللي يتعود على حاجة وهو صغير يكمل عليها"),
    ("اللي ايده في المية مش زي اللي ايده في النار", "اللي ما بيعاني مش بيحس بمعاناة غيره"),
]

JK_JOKES = [
    "واحد سأل صاحبه: ايه اصعب مادة في المدرسة؟ قاله: مادة الصحيان الصبح 😂",
    "ليه الكمبيوتر راح للدكتور؟ لانه جاله فيروس 😂",
    "واحد قابل صاحبه بعد سنين قاله: انت اتغيرت اوي! قاله: انا اسمي محمد مش احمد 😂",
    "المدرس: لو معاك 10 جنيه واستلفت 10 يبقى معاك كام؟ التلميذ: 10 يا استاذ، اللي بيسلف مابيرجعش 😂",
    "واحد راح للدكتور قاله: كل ما اشرب شاي عيني توجعني. الدكتور: جرب تشيل الملعقة من الكوباية 😂",
    "واحد كان بيعد الغنم عشان ينام، عد 100 خروف وبعدين صحي وقال: ياريتني كنت نمت من اول واحد 😂",
    "واحد بخيل لقى جنيه في الشارع، فضل يدور على اللي وقعه عشان يقوله خد الباقي 😂",
    "الام: ايه ده يا ولد انت جايب صفر في الامتحان؟ الولد: ما هو ماكانش فيه رقم اقل من كده يا ماما 😂",
    "ولد قال لابوه: عايز اكون مشهور. الاب: ابدأ بحل الواجب الاول يا مشهور 😂",
    "واحد غلبان قال لمراته: انتي عارفة ايه احلى حاجة فيكي؟ قالت: ايه؟ قال: انك مش بتسمعي كل اللي بقوله 😂",
]

JK_RIDDLES = [
    ("ايه الحاجة اللي كل ما تاخد منها بتكبر؟", "الحفرة"), ("حاجة بتمشي من غير رجلين وبتبكي من غير عينين؟", "السحاب"),
    ("ايه اللي يكتب ومايقرأش؟", "القلم"), ("له اسنان ولا يعض؟", "المشط"), ("ايه الشيء اللي كل ما زاد نقص؟", "العمر"),
    ("بيت من غير ابواب ولا شبابيك؟", "البيضة"), ("شيء في الليل يظهر وفي النهار يختفي؟", "النجوم"),
    ("يسمع بلا اذن ويتكلم بلا لسان؟", "الصدى"), ("ايه اللي بياكل من غير ما يشبع؟", "النار"),
    ("ايه اللي بيروح ويجي وما بيتحركش؟", "الطريق"), ("كلما غسلته اتسخ؟", "الماء"),
    ("ايه اللي له رقبة وماله راس؟", "الزجاجة"),
]

JK_ODD = [
    ("🍎 🍌 🍇 🚗", "🚗"), ("🐶 🐱 🐰 🌳", "🌳"), ("✈️ 🚗 🚢 🍕", "🍕"), ("⚽ 🏀 🎾 📚", "📚"),
    ("🌹 🌻 🌷 🪑", "🪑"), ("🍕 🍔 🍟 🧸", "🧸"), ("☀️ ⭐ 🌙 🍔", "🍔"), ("📱 💻 ⌚ 🍉", "🍉"),
    ("احمر - ازرق - اخضر - كرسي", "كرسي"), ("القاهرة - الرياض - باريس - النيل", "النيل"),
    ("اسد - نمر - فهد - بقرة", "بقرة"),
]

JK_FLAGS = [
    ("🇪🇬", "مصر"), ("🇸🇦", "السعودية"), ("🇦🇪", "الامارات"), ("🇰🇼", "الكويت"), ("🇶🇦", "قطر"), ("🇧🇭", "البحرين"),
    ("🇴🇲", "عمان"), ("🇯🇴", "الاردن"), ("🇱🇧", "لبنان"), ("🇸🇾", "سوريا"), ("🇮🇶", "العراق"), ("🇵🇸", "فلسطين"),
    ("🇾🇪", "اليمن"), ("🇱🇾", "ليبيا"), ("🇹🇳", "تونس"), ("🇩🇿", "الجزائر"), ("🇲🇦", "المغرب"), ("🇸🇩", "السودان"),
    ("🇹🇷", "تركيا"), ("🇫🇷", "فرنسا"), ("🇩🇪", "المانيا"), ("🇮🇹", "ايطاليا"), ("🇪🇸", "اسبانيا"), ("🇧🇷", "البرازيل"),
    ("🇯🇵", "اليابان"), ("🇺🇸", "امريكا"), ("🇬🇧", "بريطانيا"), ("🇨🇦", "كندا"), ("🇦🇷", "الارجنتين"), ("🇵🇹", "البرتغال"),
]

JK_WORDS = ["بابلو", "مدرسة", "كمبيوتر", "سيارة", "حديقة", "مستشفى", "جامعة", "شجرة", "طيارة", "قلم", "كتاب", "نافذة", "مطبخ",
            "صحراء", "جزيرة", "هاتف", "موسيقى", "فراشة", "سلحفاة", "قهوة", "مكتبة", "ملعب", "قطار", "مطار", "برتقال"]

JK_PUNISH = [
    "اتحداك تقول اخر رسالة جاتلك من مين ↠", "اتحداك تقول سر محدش يعرفه ↠", "ابعت اخر صورة في الاستوديو بتاعك 📸",
    "اكتب اسمك بالمقلوب في الجروب 😂", "ابعت فويس بتغني فيه اخر اغنية سمعتها 🎤", "غير اسمك في تليجرام لـ 'حمار' ساعة كاملة 🫏😂",
    "اتصل باخر حد كلمته وقوله بحبك 😂", "قول اكتر حاجة بتكسف منها ↠", "اكتب 'انا اسف' لاول 3 اشخاص في الجروب 🙈",
    "قلد صوت حيوان في فويس 🐔", "ابعت اخر 3 اشخاص بحثت عنهم في تليجرام ↠", "اتكلم بلهجة سعودية لمدة 5 رسايل 😂",
    "اعترف بأكتر كذبة قلتها السنة دي ↠", "اكتب قصيدة من بيتين عن اللي على يمينك في الجروب ✍️",
]

JK_CHALLENGE = [
    "اتحداك تقول اكتر اكله بتحبها 😹🤡", "اتحداك تتكلم بلهجة مختلفة لمدة دقيقة 😂❤️", "اتحداك تبعت فويس بتضحك فيه من غير ما تتوقف 🤣",
    "اتحداك تكتب جملة من غير حرف الالف 🧠", "اتحداك تقول 5 اسماء افلام في 10 ثواني ⏱️", "اتحداك تبعت صورة اخر حاجة اكلتها 🍕",
    "اتحداك تقول الابجدية بالعكس 😎", "اتحداك تحكي نكتة تضحك الجروب كله 😂", "اتحداك تغني مقطع من اغنيتك المفضلة 🎶",
    "اتحداك تقول اسم 10 دول عربية في 15 ثانية 🌍", "اتحداك تتكلم دقيقة من غير ما تقول كلمة 'انا' 🤐",
    "اتحداك تبعت ايموجي بيوصف حالتك دلوقتي 😅", "اتحداك تقول سر نجاحك في كلمتين ✨",
]

JK_WYR = [
    "لو خيروك بين تعيش في الصحرا او تعيش في الجليد؟ 🏜️❄️", "لو خيروك بين تعرف المستقبل او تغير الماضي؟ ⏳",
    "لو خيروك بين فلوس كتير وانت لوحدك او فلوس قليلة وانت وسط ناسك؟ 💰❤️", "لو خيروك بين السفر في الفضاء او الغوص في اعماق البحر؟ 🚀🌊",
    "لو خيروك بين تاكل بيتزا طول عمرك او برجر طول عمرك؟ 🍕🍔", "لو خيروك بين تطير او تبقى غير مرئي؟ 🕊️👻",
    "لو خيروك بين تنام 12 ساعة كل يوم او 4 ساعات بس؟ 😴", "لو خيروك بين تفقد موبايلك شهر او تفقد النت شهر؟ 📱🌐",
    "لو خيروك بين صديق وفي واحد او 100 معرفة؟ 🤝", "لو خيروك بين الشتا طول السنة او الصيف طول السنة؟ ☀️❄️",
    "لو خيروك بين تتكلم كل اللغات او تعزف كل الالات؟ 🎻🌍", "لو خيروك بين تعيش 200 سنة في الماضي او 200 سنة في المستقبل؟ 🔮",
]

JK_AVATAR_STYLES = ["avataaars", "adventurer", "big-ears", "lorelei", "micah", "notionists", "personas", "fun-emoji"]

JK_TWEET.extend([
    "ايه اكتر حاجة بتخليك سعيد في يومك؟", "لو هتكتب كتاب هيبقى اسمه ايه؟", "ايه الحاجة اللي بتندم انك ماعملتهاش؟",
    "مين صاحبك اللي بتحكيله كل حاجة؟", "ايه احسن نصيحة اتقالتلك في حياتك؟", "لو معاك يوم من غير مسؤوليات هتعمل فيه ايه؟",
    "ايه اكلتك المفضلة اللي ممكن تاكلها كل يوم؟", "ايه اكتر مكان نفسك تزوره قبل ما تموت؟", "لو بقيت مشهور هتبقى مشهور بايه؟",
    "ايه اكتر حاجة بتوحشك من ايام زمان؟", "ايه الكلمة اللي بتقولها كتير ومش واخد بالك؟", "لو ينفع تتعلم مهارة في ثانية هتختار ايه؟",
    "ايه اغرب حلم حلمته؟", "ايه الحاجة اللي بتحس انك شاطر فيها اوي؟", "لو هتغير اسمك هتختار ايه؟",
    "ايه اول حاجة بتبصلها في الشخص اللي بتقابله؟", "ايه اكتر تطبيق بتقضي عليه وقت؟", "ايه عادة نفسك تبطلها؟",
    "ايه الحاجة اللي بتفرحك بسرعة؟", "مين الشخص اللي نفسك تشكره ومش عارف تقوله؟", "ايه اكتر لعبة كنت بتحب تلعبها وانت صغير؟",
    "لو عندك قوة خارقة هتبقى ايه؟", "ايه الحاجة اللي مهما عملتها مابتزهقش منها؟", "ايه الاكلة اللي بتفكرك بحضن امك؟",
    "لو هتعيش في اي زمن هتختار انهي زمن؟", "ايه اكتر شيء بتخاف منه؟", "ايه الهدية اللي نفسك حد يجيبهالك؟",
    "ايه الجملة اللي بتحب تسمعها من اللي بتحبهم؟", "لو قابلت نفسك وانت صغير هتقوله ايه؟", "ايه اكتر موقف ضحكت فيه وماقدرتش توقف؟",
    "ايه الاكلة اللي مستحيل ترضى تدوقها؟", "ايه اكتر حاجة بتخليك تسهر؟", "ايه اللي بيخليك تحس بالراحة بعد يوم طويل؟",
    "لو هتفتح مشروع هيبقى ايه؟", "ايه الرحلة اللي عمرك ما هتنساها؟", "ايه المسلسل اللي خلصته في يوم واحد؟",
    "ايه اكتر حاجة بتحب تشتريها لنفسك؟", "ايه اللي بتعمله لما تحس بملل؟", "ايه الحاجة اللي بتحب تجمعها؟",
    "لو هتبعت رسالة لنفسك بعد 10 سنين هتكتب ايه؟", "ايه الاغنية اللي بتفكرك بحد معين؟", "ايه اللي نفسك تتعلمه السنة دي؟",
    "ايه اللي بيعصبك في المواصلات؟", "مين صاحبك اللي دايما بيضحكك؟", "ايه افضل هدية ممكن تقدمها لحد بتحبه؟",
    "ايه اللقب اللي صحابك بينادوك بيه؟", "ايه اكتر حاجة بتعملها وانت لوحدك؟", "لو هتسمي ابنك او بنتك هتسميهم ايه؟",
    "ايه اكتر يوم في الاسبوع بتحبه وليه؟", "ايه الحاجة اللي بتحس انها ضيعت وقتك السنة دي؟", "ايه الشيء الصغير اللي بيفرحك اوي؟",
    "ايه اول حاجة هتعملها لو كسبت اللوتاري؟", "ايه الاكلة اللي بتعرف تطبخها احسن من اي حد؟",
])

JK_SARAHA.extend([
    "صراحة، مين اكتر حد وحشك دلوقتي؟", "صراحة، بتحس بالغيرة من مين؟", "صراحة، ايه اكتر حاجة بتخبيها على صحابك؟",
    "صراحة، لو هتشيل حد من حياتك هيبقى مين؟", "صراحة، ايه اكبر غلطة عملتها وماحدش يعرفها؟", "صراحة، بتكلم نفسك لوحدك؟",
    "صراحة، ايه اكتر حاجة بتكسفك؟", "صراحة، بتتصنع الضحك قدام الناس؟", "صراحة، انت اجتماعي ولا بتحب العزلة؟",
    "صراحة، لو اتيحلك تبدأ حياتك من جديد هتغير ايه؟", "صراحة، بتثق في الناس بسهولة؟", "صراحة، ايه اكتر حاجة بتبكيك؟",
    "صراحة، بتدخل بروفايل حد كل شوية تشوفه؟", "صراحة، ايه اكتر كدبة بتقولها لما حد يسألك عامل ايه؟",
    "صراحة، ايه الحاجة اللي مش بتسامح فيها ابدا؟", "صراحة، عمرك خنت ثقة حد؟", "صراحة، مين اكتر حد اتجرحت منه؟",
    "صراحة، ايه اكتر حاجة بتخاف تخسرها؟", "صراحة، بتحب نفسك؟ ولا بتقسى عليها؟", "صراحة، لو هتوصف الجروب بكلمة واحدة هتقول ايه؟",
    "صراحة، مين اكتر حد بتحس انه فاهمك؟", "صراحة، بتصدق في الحب من اول نظرة؟", "صراحة، ايه اكتر قرار غلط خدته في حياتك؟",
    "صراحة، بتفضل تنام ولا تخرج؟", "صراحة، بتحب تتصدر ولا تفضل تسمع؟", "صراحة، ايه اكتر حاجة بتفقدك اعصابك؟",
    "صراحة، ايه اكتر حاجة ندمت انك قلتها لحد؟", "صراحة، بتشوف نفسك محظوظ؟", "صراحة، حد ضايقك هنا ومسكت نفسك؟",
    "صراحة، ايه اكتر حاجة بتحبها في نفسك؟", "صراحة، اخر مرة قلت لحد بحبك كانت امتى؟",
    "صراحة، بتفضل الصديق الصريح ولا المجامل؟", "صراحة، ايه اكتر حاجة بتضيع وقتك؟",
    "صراحة، لو هتتخلى عن حاجة واحدة من حياتك هتبقى ايه؟", "صراحة، حد قالك كلمة فضلت في بالك لحد دلوقتي؟",
    "صراحة، بتشوف نفسك لسه عيل ولا كبرت؟", "صراحة، ايه اكتر حاجة بتخليك تحس انك مش كفاية؟",
    "صراحة، اخر مرة اتخانقت مع حد كانت علشان ايه؟", "صراحة، بتفتكر مين اكتر في ذكريات المدرسة؟",
    "صراحة، لو هتعتذر لحد دلوقتي هتعتذر لمين؟", "صراحة، ايه اللي لسه مخليك صاحي لحد دلوقتي؟",
    "صراحة، بتحب المفاجآت ولا بتكرهها؟", "صراحة، ايه الحاجة اللي بتعملها بس محدش بيشوفها؟",
    "صراحة، بتحس انك مفهوم غلط من الناس؟", "صراحة، ايه اكتر حاجة بتنكرها على نفسك؟",
    "صراحة، في حد عملتله حاجة حلوة ومحدش عرف؟", "صراحة، بتغير رأيك بسهولة ولا عنيد؟",
    "صراحة، مين الشخص اللي بتتمنى تصالحه؟", "صراحة، ايه اكتر شيء بتحب تتحدث عنه ومحدش بيسألك فيه؟",
])

JK_RELIGIOUS.extend([
    "عدد آيات سورة البقرة 286 آية.", "عدد اجزاء القرآن الكريم 30 جزءا وعدد احزابه 60 حزبا.",
    "اول من اسلم من النساء هي ام المؤمنين خديجة بنت خويلد رضي الله عنها.",
    "اول من اسلم من الرجال الاحرار هو ابو بكر الصديق رضي الله عنه.",
    "غزوة بدر الكبرى وقعت في السنة الثانية للهجرة في شهر رمضان.",
    "سميت سورة الكهف بهذا الاسم لذكر قصة اصحاب الكهف فيها، ويستحب قراءتها يوم الجمعة.",
    "ابو الانبياء هو ابراهيم عليه السلام.", "النبي الذي ابتلعه الحوت هو يونس عليه السلام.",
    "اول رسول ارسله الله الى اهل الارض هو نوح عليه السلام.", "اخر الانبياء والمرسلين هو محمد صلى الله عليه وسلم.",
    "الحج فرض مرة واحدة في العمر على المستطيع.", "زكاة الفطر تخرج قبل صلاة عيد الفطر.",
    "مجموع ركعات الصلوات المفروضة في اليوم والليلة 17 ركعة.", "سورة الاخلاص تعدل ثلث القرآن كما جاء في الحديث الشريف.",
    "السورة الوحيدة التي تبدأ بدون بسملة هي سورة التوبة.", "الكعبة المشرفة في مكة المكرمة وهي قبلة المسلمين.",
    "ماء زمزم تفجر لاسماعيل عليه السلام وامه هاجر.", "ذكرت قصة ذي القرنين في سورة الكهف.",
    "لقب عمر بن الخطاب رضي الله عنه هو الفاروق.", "لقب عثمان بن عفان رضي الله عنه هو ذو النورين.",
    "الخليفة الرابع هو علي بن ابي طالب رضي الله عنه.", "سيف الله المسلول هو خالد بن الوليد رضي الله عنه.",
    "امين هذه الامة هو ابو عبيدة بن الجراح رضي الله عنه.", "شهر رمضان تسعة وعشرون يوما او ثلاثون حسب رؤية الهلال.",
    "فرضت الصلاة ليلة الاسراء والمعراج.", "اول من جمع القرآن في مصحف واحد هو ابو بكر الصديق رضي الله عنه.",
    "حبر الامة وترجمان القرآن هو الصحابي عبدالله بن عباس رضي الله عنهما.", "اختبأ النبي صلى الله عليه وسلم وصاحبه ابو بكر في غار ثور اثناء الهجرة.",
    "اسم والدة النبي صلى الله عليه وسلم هي آمنة بنت وهب.", "يوم الجمعة افضل ايام الاسبوع وفيه ساعة استجابة.",
    "سورة يس تسمى قلب القرآن.", "آية الكرسي هي اعظم آية في القرآن الكريم.",
    "عدد اسماء الله الحسنى تسعة وتسعون اسما.", "نبي الله ايوب عليه السلام يضرب به المثل في الصبر.",
    "اول ما يحاسب عليه العبد يوم القيامة الصلاة.", "الكعبة هي اول بيت وضع للناس لعبادة الله.",
    "فرض صيام رمضان في السنة الثانية للهجرة.", "جزء عم هو الجزء الثلاثون من القرآن الكريم.",
    "ام المؤمنين عائشة بنت ابي بكر الصديق رضي الله عنهما.", "اول شهر في السنة الهجرية هو شهر محرم.",
    "نبي الله موسى عليه السلام هو اكثر نبي ذكر اسمه في القرآن الكريم.", "قصة يوسف عليه السلام وصفها الله في القرآن بأنها احسن القصص.",
])

JK_QA.extend([
    ("ما هي عاصمة ايطاليا؟", "روما"), ("ما هي عاصمة المانيا؟", "برلين"), ("ما هي عاصمة اسبانيا؟", "مدريد"),
    ("ما هي عاصمة السعودية؟", "الرياض"), ("ما هي عاصمة العراق؟", "بغداد"), ("ما هي عاصمة المغرب؟", "الرباط"),
    ("ما هي عاصمة تركيا؟", "انقرة"), ("ما هي عاصمة كندا؟", "اوتاوا"), ("ما هي عاصمة استراليا؟", "كانبرا"),
    ("ما هي عاصمة البرازيل؟", "برازيليا"), ("ما هي عاصمة الاردن؟", "عمان"), ("ما هي عاصمة لبنان؟", "بيروت"),
    ("ما هي عاصمة السودان؟", "الخرطوم"), ("ما هي عاصمة الامارات؟", "ابوظبي"), ("ما هي عاصمة قطر؟", "الدوحة"),
    ("ما هي عاصمة سوريا؟", "دمشق"), ("ما هي عاصمة اليمن؟", "صنعاء"), ("ما هي عاصمة روسيا؟", "موسكو"),
    ("ما هي عاصمة الصين؟", "بكين"), ("ما هي عاصمة بريطانيا؟", "لندن"), ("ما هي عاصمة اليونان؟", "اثينا"),
    ("ما هو اقرب كوكب للشمس؟", "عطارد"), ("ما هو اكبر حيوان في العالم؟", "الحوت الازرق", ["الحوت"]),
    ("ما هو اطول نهر في افريقيا؟", "النيل"), ("ما هو الحيوان الذي يسمى سفينة الصحراء؟", "الجمل"),
    ("ما هو المعدن الذي يكون سائلا في درجة حرارة الغرفة؟", "الزئبق"), ("ما هي اكبر صحراء حارة في العالم؟", "الصحراء الكبرى", ["الكبرى"]),
    ("من هو مخترع المصباح الكهربائي؟", "اديسون", ["توماس اديسون"]), ("ما هي عملة اليابان؟", "الين"),
    ("ما هي عملة دول الاتحاد الاوروبي؟", "اليورو"), ("كم عدد حروف اللغة العربية؟", "28", ["ثمانية وعشرون", "28 حرف"]),
    ("ما هو اطول حيوان في العالم؟", "الزرافة"), ("ما هو الطائر الذي لا يطير ويعيش في القطب الجنوبي؟", "البطريق"),
    ("ما هو العضو المسؤول عن ضخ الدم في الجسم؟", "القلب"), ("ما هي لغة البرازيل الرسمية؟", "البرتغالية"),
    ("ما هو اكبر بلد عربي مساحة؟", "الجزائر"), ("ما هي اكبر قارة في العالم؟", "اسيا"),
    ("ما هو الكوكب المعروف بحلقاته؟", "زحل"), ("ما هو النجم الذي تدور حوله الارض؟", "الشمس"),
    ("ما هي الدولة التي تلقب ببلاد الشمس المشرقة؟", "اليابان"), ("ما هي الدولة التي تلقب ببلد المليون شهيد؟", "الجزائر"),
    ("ما هي الدولة التي تلقب بارض الكنانة؟", "مصر"), ("ما هو اعلى جبل في العالم؟", "ايفرست", ["افرست"]),
    ("من هو مكتشف الجاذبية؟", "نيوتن", ["اسحاق نيوتن"]), ("من رسم لوحة الموناليزا؟", "دافنشي", ["ليوناردو دافنشي"]),
    ("من هو اللاعب المصري الملقب بالفرعون؟", "محمد صلاح", ["صلاح"]),
    ("كم مرة فاز منتخب البرازيل بكاس العالم؟", "5", ["خمسة", "خمس مرات", "5 مرات"]),
    ("اي دولة استضافت كاس العالم 2022؟", "قطر"), ("ما هي اللغة الرسمية في مصر؟", "العربية"),
    ("ما هو البحر الذي يفصل بين مصر والسعودية؟", "البحر الاحمر", ["الاحمر"]), ("في اي دولة يقع برج ايفل؟", "فرنسا"),
    ("في اي دولة يقع تمثال الحرية؟", "امريكا", ["الولايات المتحدة"]), ("كم عدد اضلاع المثلث؟", "3", ["ثلاثة", "ثلاث"]),
    ("كم عدد اشهر السنة؟", "12", ["اثنا عشر", "اثنى عشر"]), ("كم ناتج 12 × 12؟", "144"),
    ("ما هو الشهر الذي يصوم فيه المسلمون؟", "رمضان"), ("ما هو اول شهر في السنة الهجرية؟", "محرم"),
    ("ما هو اكبر طائر في العالم؟", "النعامة"), ("ما هما العضوان المسؤولان عن التنفس؟", "الرئتان", ["الرئتين", "الرئة"]),
])

JK_PROVERBS.extend([
    ("اللي يتلسع من الشوربة ينفخ في الزبادي", "اللي اتضرر مرة بيبقى حذر من كل حاجة"),
    ("الباب اللي يجيك منه الريح سده واستريح", "ابعد عن اللي بيجيبلك المشاكل"),
    ("الطيور على اشكالها تقع", "كل واحد بيصاحب اللي يشبهه"), ("القرد في عين امه غزال", "كل واحد شايف ابنه احسن واحد"),
    ("على قد لحافك مد رجليك", "عيش في حدود امكانياتك"), ("الحركة بركة", "الشغل والنشاط فيهم خير"),
    ("درهم وقاية خير من قنطار علاج", "الوقاية احسن من العلاج"), ("خير الكلام ما قل ودل", "الكلام المختصر المفيد احسن"),
    ("اللي ما يعرف الصقر يشويه", "اللي ما يعرف قيمة الشيء بيضيعه"), ("الصاحب وقت الضيق", "الصديق الحقيقي اللي يقف جنبك في الشدة"),
    ("حبل الكذب قصير", "الكذب بيتكشف بسرعة"), ("اللي يزرع الشوك ما يحصد العنب", "اللي يعمل شر مش هيلاقي خير"),
    ("كل تأخيرة فيها خيرة", "التأخير ممكن يكون وراه خير مستخبي"), ("رب اخ لك لم تلده امك", "ممكن تلاقي صديق احسن من الاخ"),
    ("اذا كان الكلام من فضة فالسكوت من ذهب", "الصمت احيانا احسن من الكلام"), ("من سار على الدرب وصل", "اللي يستمر ويثابر هيوصل لهدفه"),
    ("الغريق يتعلق بقشة", "اللي في ازمة بيتعلق بأي امل"), ("يد واحدة ما تصفق", "التعاون ضروري للنجاح"),
    ("اللي فات مات", "ما تفكرش في الماضي كتير"), ("من فات قديمه تاه", "اللي يتخلى عن اصله يضيع"),
    ("اتلم المتعوس على خايب الرجا", "اتنين فاشلين اتجمعوا"), ("اللي يخاف من العفريت يطلع له", "اللي بيخاف من حاجة بتحصله"),
    ("ما حك جلدك مثل ظفرك", "اعتمد على نفسك"), ("من امن العقاب اساء الادب", "اللي مش خايف من العقاب بيغلط"),
    ("قل لي من تصاحب اقل لك من انت", "الصاحب بيدل على اخلاق صاحبه"), ("جحا اولى بلحم ثوره", "الاقربون اولى بالمعروف"),
    ("لا تؤجل عمل اليوم الى الغد", "نفذ شغلك في وقته"), ("الجنة من غير ناس ما تنداس", "حتى احلى مكان ما يحلاش من غير ناس"),
    ("اللي اختشوا ماتوا", "الحياء بقى قليل عند الناس"), ("العلم في الصغر كالنقش على الحجر", "اللي بيتعلمه الانسان صغير بيفضل معاه"),
    ("اطلبوا العلم ولو في الصين", "اسعى للعلم مهما كان بعيد"), ("الطمع يقل ما جمع", "الطماع بيخسر اللي في ايده"),
])

JK_JOKES.extend([
    "واحد قال لصاحبه: انا هعمل رجيم وهاكل بس الحاجات اللي بتبدأ بحرف الباء. قاله: ايه؟ قاله: بيتزا وبرجر وبسبوسة 😂",
    "مريض قال للدكتور: يا دكتور انا بنسى كل حاجة. الدكتور: من امتى؟ قاله: هو ايه اللي من امتى؟ 😂",
    "واحد دخل مطعم قال للجرسون: عايز اكلة من غير ملح. الجرسون: تحب نجيبلك طبق فاضي يا فندم؟ 😂",
    "واحد سأل صاحبه: ليه القمر بيطلع بالليل بس؟ قاله: عشان لو طلع بالنهار هيتحسب عليه غياب 😂",
    "واحد بخيل مات وكتب في وصيته: ادفنوني في مكان قريب عشان ماحدش يتكلف بنزين 😂",
    "اتنين صحاب: واحد قال امبارح حلمت اني كسبت مليون. التاني: وعملت بيهم ايه؟ قاله: صحيت قبل ما اصرفهم 😂",
    "التلميذ: انا مش عايز اروح المدرسة. الام: ليه؟ قال: عشان بيضحكوا عليا. الام: لازم تروح، انت المدير 😂",
    "الزوجة: انت مش بتسمعني خالص! الزوج: بسمعك والله... انتي قلتي ايه؟ 😂",
    "الدكتور للمريض: لازم تبطل تفكر في الاكل. المريض: وانا اشتغل بقى ايه؟ 😂",
    "واحد دخل الامتحان وسلم الورقة فاضية. المراقب: ليه؟ قاله: الاسئلة صعبة ومش عايز اظلم حد 😂",
    "واحد ركب مع السواق وقاله: اللي قدامنا ماشي بالراحة اوي. السواق: ده الاسعاف يا استاذ 😂",
    "الولد: يا بابا انا عايز اعمل مشروع. الاب: ابدأ بمصروفك. الولد: ما هو المشروع انك تزود المصروف 😂",
    "واحد سأل صاحبه: انت بتنام بدري؟ قاله: ايوه، بنام بدري بس بصحى متأخر جدا 😂",
    "واحدة قالت لجوزها: انت مش بتقولي بحبك خالص. قاله: انا قلتهالك يوم الفرح، ولو اتغير حاجة هبلغك 😂",
    "المدرس: مين يقولي ايه هو اطول نهر؟ تلميذ: نهر الواجب يا استاذ، عمره ما بيخلص 😂",
    "واحد قال لصاحبه: انا بحب النوم اوي. قاله: ليه؟ قاله: عشان الوحيد اللي مابيسألنيش عن الشغل 😂",
    "واحد وقف قدام المراية وقال: ايه الجمال ده! المراية قالت: انا ماقلتش حاجة والله 😂",
    "ام لابنها: خلصت مذاكرة؟ قال: ايوه. قالت: امال الكتاب فين؟ قال: هو انا كنت محتاج كتاب؟ 😂",
    "واحد قاله صاحبه: ايه اخبار الشغل؟ قاله: ماشي. قاله: وايه اخبار المرتب؟ قاله: هو كمان ماشي، بس بيمشي قبل الشهر ما يخلص 😂",
    "واحد سأل ابنه: عايز تبقى ايه لما تكبر؟ قاله: كبير يا بابا، عشان ماحدش يقولي نام بدري 😂",
    "الدكتور: انت عندك مشكلة في التركيز. المريض: بجد يا دكتور؟ ... هو انت بتتكلم عن ايه؟ 😂",
    "واحد دخل صيدلية وقال: عايز حاجة للصداع. الصيدلي: اشرب ماية. قاله: ما هو الصداع من الفاتورة اللي جاتلي 😂",
    "ولد سأل ابوه: هو احنا اغنيا ولا فقرا؟ الاب: احنا متوسطين. الولد: امال مين اللي بياخد المصروف كله؟ 😂",
    "واحد بيقول لصاحبه: انا عمري ما اتخانقت مع حد. قاله: بجد؟ قاله: ايوه، دايما هما اللي بيتخانقوا معايا 😂",
])

JK_RIDDLES.extend([
    ("شيء له عين ولا يرى؟", "الابرة"), ("ما هو الشيء الذي له عقارب ولا يلدغ؟", "الساعة"),
    ("ما هو الشيء الذي لا يمشي الا بالضرب؟", "المسمار"), ("ما هو الشيء الذي كلما جففته ابتل؟", "المنشفة", ["الفوطة"]),
    ("ما هو الشيء الذي يوجد في وسط باريس؟", "حرف الراء", ["الراء", "راء"]),
    ("شيء اذا قلت اسمه تلاشى؟", "الصمت"), ("ما هو الشيء الذي تملكه لكن الناس يستعملونه اكثر منك؟", "اسمك", ["الاسم"]),
    ("ايه اللي بيدخل البيت من غير استئذان؟", "الهواء", ["الهوا", "النور", "الضوء"]),
    ("ايه الحاجة اللي كل ما تحرقها تقصر؟", "الشمعة", ["الشمع", "السيجارة", "السجارة"]),
    ("ايه اللي بيسافر حوالين الدنيا وهو قاعد في مكانه؟", "الطابع", ["الطابع البريدي", "طابع البريد"]),
    ("ايه اللي بيعيش في الماء ولما تحطه فيه بيموت؟", "الملح"),
    ("ايه الحاجة المليانة ثقوب وبتمسك مية؟", "الاسفنجة", ["الاسفنج", "الليفة"]),
    ("ايه اللي ليه اربع رجلين ومش بيمشي؟", "الكرسي", ["الترابيزة", "الطاولة", "السرير", "الطربيزة"]),
    ("ايه اللي ممكن تسمعه من غير ما تشوفه؟", "الصوت"), ("ايه اللي بيجري ومش بيمشي؟", "النهر", ["الماء", "المية"]),
    ("ما هي الكلمة التي تكتب خطأ في كل القواميس؟", "كلمة خطأ", ["خطأ", "خطا"]),
    ("ايه اللي بيطلع في اول الشهر وبيختفي في اخره؟", "الهلال", ["القمر"]), ("ايه اللي بيطير من غير جناح؟", "الوقت", ["الزمن"]),
    ("ما هو الشيء الذي اذا لمسته صاح؟", "الجرس"), ("حيوان له ثلاثة قلوب؟", "الاخطبوط"),
    ("ما هو الشيء الذي يدخل الماء ولا يبتل؟", "الضوء", ["الظل"]),
    ("ما هو الحيوان الثديي الوحيد الذي يستطيع الطيران؟", "الخفاش"), ("ايه اللي له اوراق وماله اغصان؟", "الكتاب"),
])

JK_PUNISH.extend([
    "اكتب اسم اخر شخص كلمته في الجروب وقوله وحشتني 😂", "اعمل ستيكر بوشك وابعته في الجروب 🤪",
    "اكتب بيو مضحك في بروفايلك لمدة ساعة 😂", "ابعت فويس بتقول فيه 'انا اسف يا جماعة' بصوت عالي 🎙️",
    "حط صورة مضحكة كصورة بروفايل لمدة ساعة 🤡", "اكتب 'انا احلى واحد في الجروب' 3 مرات 😎",
    "اعترف بحاجة محرجة حصلتلك قريب ↠", "غني اغنية الاطفال المفضلة ليك في فويس 🎶",
    "قلد حد من الجروب في رسالة واحدة وخلينا نخمن مين 🕵️", "اكتب كل رسايلك الجاية بالفصحى لمدة 10 رسايل 📜",
    "اتكلم بالمقلوب (كل كلمة بالعكس) في 3 رسايل 🔁", "قول مين من الجروب بيشبهك وليه ↠",
    "اكتب مدح في اخر واحد اتكلم في الجروب 🥰", "مثل مشهد تمثيلي في فويس 20 ثانية 🎭",
    "اكتب 5 حاجات بتحبها في نفسك من غير ما تتكسف 💪", "ابعت ايموجي كل دقيقة لمدة 5 دقايق 😅",
    "اكتب اسم اي حد من الجروب بالانجليزي من غير غلطة 🔤", "قول اغرب حاجة خفت منها وانت صغير ↠",
    "ابعت فويس بتضحك فيه ضحكة الشرير 😈", "اكتب جملة من 5 كلمات كلها بتبدأ بحرف السين ✍️",
    "اعمل نفسك مذيع وقول اخبار اليوم في فويس 📺", "اكتب رسالة شكر لاول واحد يرد عليك في الجروب 🙏",
    "اتكلم بلهجة اهل الصعيد 3 رسايل 😂", "ابعت صورة اخر حاجة اشتريتها ↠",
])

JK_CHALLENGE.extend([
    "اتحداك تقول اسماء 5 مدن عربية في 10 ثواني 🌆", "اتحداك تكتب جملة من 10 كلمات كلها بتبدأ بحرف الميم ✍️",
    "اتحداك تعد من 1 لـ 20 بالانجليزي في 10 ثواني 🔢", "اتحداك تقول 5 حيوانات بتبدأ بحرف الباء في 10 ثواني 🦆",
    "اتحداك تكتب اسمك من غير ما تبص على الكيبورد ⌨️", "اتحداك ترسم قطة بالايموجي بس 🐱",
    "اتحداك تقول اسم فيلم بالايموجي ونخمن 🎬", "اتحداك تفضل ساكت 5 دقايق في الجروب 🤫",
    "اتحداك تحكي اخر حلم حلمته في 3 جمل 💭", "اتحداك تكتب 3 اسماء لاعبين كورة بيبدأوا بحرف الميم ⚽",
    "اتحداك تفضل من غير موبايل 10 دقايق 📵", "اتحداك تتكلم بصوت غريب في فويس 🎙️",
    "اتحداك تقول 10 اكلات مصرية في 20 ثانية 🍲", "اتحداك تحكي نكتة وانت مش بتضحك 🙃",
    "اتحداك تقول الشهور الميلادية بالعكس 📅", "اتحداك تقول اسماء 5 الوان بالانجليزي في 5 ثواني 🎨",
    "اتحداك تكتب جملة كلها ايموجي والجروب يفسرها 😎", "اتحداك تقول 5 اسماء مسلسلات في 10 ثواني 📺",
    "اتحداك تغني اغنية وانت ماسك انفك 🎶", "اتحداك تقول اسم كل اللي في الجروب من غير ما تبص عليهم 👥",
    "اتحداك تكتب كلمة من غير نقط بس 5 مرات 🔤", "اتحداك تقول اسم عاصمة لكل حرف من اسمك 🌍",
    "اتحداك تتكلم دقيقتين من غير ما تقول كلمة 'ايه' 🤐", "اتحداك تقول 3 حاجات بتحبها في كل واحد في الجروب ❤️",
])

JK_WYR.extend([
    "لو خيروك بين تفقد الذاكرة او تفقد الاحساس؟ 🧠", "لو خيروك بين تعيش في مدينة زحمة او قرية هادية؟ 🏙️🌾",
    "لو خيروك بين تكون اغنى واحد في بلدك او اشهر واحد في العالم؟ 💸🌍", "لو خيروك بين تتكلم بصدق دايما او تكدب كل مرة؟ 🤥",
    "لو خيروك بين تقرا افكار الناس او تتحكم في الزمن؟ ⏳🧠", "لو خيروك بين صاحب بيحبك بس بيقلل منك او عدو بيحترمك؟ 🤔",
    "لو خيروك بين تخسر كل صورك القديمة او كل رسايلك القديمة؟ 📸💬", "لو خيروك بين شغل بتحبه بمرتب قليل او شغل بتكرهه بمرتب كبير؟ 💼",
    "لو خيروك بين تعيش من غير موسيقى او من غير افلام؟ 🎵🎬", "لو خيروك بين ترجع طفل يوم او تشوف نفسك بعد 20 سنة؟ 👶👴",
    "لو خيروك بين العربية الفخمة او البيت الكبير؟ 🚗🏠", "لو خيروك بين السوشيال ميديا او الالعاب؟ 📱🎮",
    "لو خيروك بين تتعلم كل لغات العالم او كل علوم الدنيا؟ 📚", "لو خيروك بين تبقى جريء ومندم او حذر وتفوتك الفرص؟ 🎢",
    "لو خيروك بين تكون الاذكى بس وحيد او عادي وسط ناس بتحبك؟ 🧑‍🤝‍🧑", "لو خيروك بين تصحى بدري كل يوم او تسهر للفجر كل يوم؟ 🌅🌙",
    "لو خيروك بين حياة هادية او حياة مليانة مغامرات؟ 🏔️", "لو خيروك بين تكون ملك يوم او حر طول العمر؟ 👑",
    "لو خيروك بين تلبس نفس اللبس سنة او تاكل نفس الاكل سنة؟ 👕🍛", "لو خيروك بين شاطئ البحر او قمة الجبل؟ 🏖️⛰️",
    "لو خيروك بين تبقى لاعب كورة مشهور او ممثل مشهور؟ ⚽🎬", "لو خيروك بين تسمع كلام الناس وتزعل او تتجاهلهم وتعيش براحتك؟ 🙉",
    "لو خيروك بين تغني قدام الناس كلها او ترقص قدامهم؟ 🎤💃", "لو خيروك بين تعيش على جزيرة مع صحابك او في قصر لوحدك؟ 🏝️🏰",
    "لو خيروك بين تتنفس تحت الماء او تتنفس في الفضاء؟ 🐠🚀", "لو خيروك بين قهوة طول حياتك او شاي طول حياتك؟ ☕🍵",
    "لو خيروك بين تفقد صوتك يوم او تفقد سمعك يوم؟ 🔇", "لو خيروك بين تكتب مقالات تعجب الناس او ترسم لوحات؟ ✍️🎨",
    "لو خيروك بين تعرف كل الاجابات او تسأل احسن الاسئلة؟ ❓", "لو خيروك بين تسافر للماضي ساعة او للمستقبل ساعة؟ 🕰️",
    "لو خيروك بين موبايلك الجديد او صحابك القدام؟ 📱🤝", "لو خيروك بين تعيش في الشتا طول السنة وبيتك دافي او في الصيف وبيتك من غير تكييف؟ 🥵❄️",
    "لو خيروك بين تاكل بدون طعم او تشم من غير رائحة؟ 👃", "لو خيروك بين تبقى اقوى واحد او اسرع واحد؟ 💪⚡",
])

JK_WORDS.extend([
    "مفتاح", "شباك", "سرير", "وسادة", "ثلاجة", "غسالة", "تلفزيون", "موبايل", "شاشة", "مسطرة", "ممحاة", "حقيبة", "ساعة", "نظارة",
    "خاتم", "حذاء", "قميص", "جاكيت", "طماطم", "بطاطس", "خيار", "جزر", "بصل", "تفاح", "موز", "عنب", "مانجو", "فراولة", "بطيخ",
    "رمان", "زيتون", "عسل", "سكر", "ملح", "عصير", "جبنة", "خبز", "شوربة", "سمكة", "دجاجة", "بقرة", "حمار", "جمل", "ثعلب", "غزال",
    "زرافة", "دلفين", "عصفور", "حمامة", "طاووس", "بطة", "قطة", "ارنب", "ثلج", "مطر", "سحابة", "بركان", "جبل", "نهر", "صخرة",
    "شاطئ", "سفينة", "غواصة", "دراجة", "صاروخ", "كوكب", "مجرة", "ميزان", "مقص", "فرشاة", "مظلة", "شمعة", "مصباح", "مرآة",
])

JK_NR_LOCK = _th.Lock()

JK_NR_MEM = {}

def _jk_nr_order(n, seed, prev):
    o = list(range(n))
    _rnd.Random(seed).shuffle(o)
    if prev is not None and n > 1 and o[0] == prev:
        o[0], o[1] = o[1], o[0]          # اول عنصر في الدورة الجديدة مايبقاش هو اخر عنصر في الدورة اللي فاتت
    return o
