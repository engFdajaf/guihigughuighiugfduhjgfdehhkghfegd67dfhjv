# -*- coding: utf-8 -*-
"""مساعدات تسجيل الدخول برقم الهاتف (كود تيليجرام): تظبيط الرقم لاي دولة، وصف طريقة وصول الكود، واعادة الارسال بطريقة تانية.

مفيش اي تقييد بدولة معينة: الكود بيتبعت لاي رقم تيليجرام بيقبله. لكن تيليجرام بيبعت الكود افتراضيا *جوه التطبيق*
(رسالة من Telegram / 777000 على جهاز تاني مسجل بنفس الرقم) مش SMS، فكتير بيفتكروا ان الكود ما وصلش.
علشان كده بنقول للمستخدم الكود اتبعت ازاي، وبنسمح بكلمة «ارسال» لطلب SMS/مكالمة.
"""
import unicodedata

RESEND_WORDS = {"ارسال", "إرسال", "اعادة", "اعادة ارسال", "إعادة إرسال", "اعاده", "اعادة الارسال", "سمس", "sms", "resend", "code"}


def is_resend(text):
    return " ".join((text or "").strip().lower().split()) in RESEND_WORDS


def normalize_phone(text):
    """رقم دولي بصيغة +<كود الدولة><الرقم>. بيقبل ارقام عربية/هندية، مسافات، شرطات، اقواس، 00 بدل +.
    ولو الرقم مصري محلي (01xxxxxxxxx) بيضيف +20 تلقائي. اي دولة تانية لازم تتكتب بكود دولتها."""
    raw = (text or "").strip()
    digits = []
    for ch in raw:
        try:
            digits.append(str(unicodedata.digit(ch)))
        except (TypeError, ValueError):
            pass
    d = "".join(digits)
    if not d:
        return ""
    if raw.lstrip().startswith("+"):
        pass
    elif d.startswith("00"):
        d = d[2:]
    elif d.startswith("01") and len(d) == 11:        # مصري محلي: 01012345678
        d = "20" + d[1:]
    if d.startswith("200") and len(d) >= 13:         # +2001012345678 (صفر زيادة بعد كود مصر)
        d = "20" + d[3:]
    return "+" + d


def describe_sent(sent):
    """(وصف طريقة وصول الكود, هل في طريقة تانية متاحة للاعادة)."""
    def name(v):
        return str(getattr(v, "name", v) or "").upper()
    t, nxt = name(getattr(sent, "type", None)), name(getattr(sent, "next_type", None))
    if "APP" in t:
        how = ("الكود اتبعت جوه تطبيق تيليجرام (رسالة من «Telegram» / 777000) على أي جهاز مسجل دخول بنفس الرقم — مش SMS. "
               "لو الرقم مش مفتوح على جهاز تاني ماهيجيش.")
    elif "FLASH" in t or "MISSED" in t:
        how = "تيليجرام هيرن على الرقم مكالمة والكود هو آخر ارقام الرقم اللي رن."
    elif "CALL" in t:
        how = "تيليجرام هيتصل بيك ويقرا الكود صوت."
    elif "SMS" in t:
        how = "الكود اتبعت برسالة SMS على الرقم."
    elif "EMAIL" in t:
        how = "الكود اتبعت على الايميل المربوط بالحساب."
    else:
        how = "الكود اتبعت."
    return how, bool(nxt and nxt not in ("NONE", ""))


def resend_hint(has_next):
    return "\nلو الكود ما وصلش اكتب: ارسال — وتيليجرام هيبعته بطريقة تانية (SMS أو مكالمة)." if has_next else ""


async def resend(client, phone, phone_hash):
    """اعادة ارسال بالطريقة التالية. بيرجع (SentCode جديد)."""
    return await client.resend_code(phone, phone_hash)
