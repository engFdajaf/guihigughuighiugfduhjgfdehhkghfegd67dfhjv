# -*- coding: utf-8 -*-
"""شكل كارت التشغيل (صورة «PlAYiNg»): خلفية واضحة غير مطموسة + خط عريض.

القديم: الخلفية كانت متغبشة جدا (Blur 28) وغامقة، والخط Noto/DejaVu.
الجديد (زي المثال):
  • الخلفية = صورة الاغنية بتغبيش خفيف (Blur 7) وعليها تعتيم خفيف، يعني الصورة بتبان وراها.
  • الصورة المربعة بإطار رمادي فاتح على الشمال، والنصوص عريضة على اليمين: العنوان الكبير ثم اسم الاغنية ثم القناة ثم المشاهدات.
  • شريط التقدم بخط رفيع ومعاه 00:00 والمدة.
  • الخط: Raleway Bold لو ملفه موجود في bot/assets/fonts/ (ضعه هناك باسم Raleway-Bold.ttf)، وإلا Poppins Bold المرفق.
    النص العربي بيفضل بخط Noto Arabic زي ما كان.
الرجوع للشكل القديم: JK_CARD_STYLE=0 ، وتغيير التغبيش: JK_CARD_BLUR=7
"""
import os as _g104_os

JK104_ON = _g104_os.environ.get("JK_CARD_STYLE", "1") != "0"
try:
    JK104_BLUR = float(_g104_os.environ.get("JK_CARD_BLUR", "7"))
except (TypeError, ValueError):
    JK104_BLUR = 7.0
JK104_DIM = 0.42            # تعتيم الخلفية (0 = من غير تعتيم)
JK104_FONT_NAMES = ("Raleway-Bold.ttf", "Raleway-ExtraBold.ttf", "Raleway-SemiBold.ttf", "Poppins-Bold.ttf")


def jk104_font_dirs():
    dirs = []
    try:
        from bot import loader as _L
        dirs.append(_g104_os.path.join(_L.BOT_DIR, "assets", "fonts"))
    except Exception:
        pass
    dirs += [_g104_os.path.join(_g104_os.getcwd(), "bot", "assets", "fonts"),
             _g104_os.path.join(_g104_os.getcwd(), "assets", "fonts"),
             "/usr/share/fonts/truetype/google-fonts", "/usr/share/fonts/truetype/raleway"]
    return dirs


_JK104_FONT_CACHE = {}


def jk104_latin_font(size):
    """الخط العريض للنص اللاتيني (None لو مفيش اي ملف خط متاح)."""
    if size in _JK104_FONT_CACHE:
        return _JK104_FONT_CACHE[size]
    font = None
    try:
        from PIL import ImageFont
        for name in JK104_FONT_NAMES:
            for d in jk104_font_dirs():
                p = _g104_os.path.join(d, name)
                if _g104_os.path.isfile(p):
                    try:
                        font = ImageFont.truetype(p, size)
                        break
                    except Exception:
                        continue
            if font:
                break
    except Exception:
        font = None
    _JK104_FONT_CACHE[size] = font
    return font


def jk104_is_arabic(text):
    return any("؀" <= ch <= "ۿ" for ch in str(text))


def jk104_font(size, text=""):
    if not jk104_is_arabic(text):
        f = jk104_latin_font(size)
        if f is not None:
            return f
    return jk_font(size)


def jk104_fit(text, font, maxw):
    """يقص النص بالبيكسل (مش بعدد الحروف) عشان ما يخرجش بره الكارت."""
    text = str(text or "")
    try:
        if font.getlength(jk_shape(text)) <= maxw:
            return text
        while text and font.getlength(jk_shape(text + "…")) > maxw:
            text = text[:-1]
        return text.rstrip() + "…"
    except Exception:
        return text[:30]


def jk104_text(d, xy, text, size, fill, anchor_right=False):
    f = jk104_font(size, text)
    shaped = jk_shape(text)
    if jk104_is_arabic(text):
        jk_draw_text(d, xy, shaped, f, fill)           # عربي: نفس الرسم القديم (raqm / reshaper)
        return
    x, y = xy
    if anchor_right:
        x = x - f.getlength(shaped)
    d.text((x, y), shaped, font=f, fill=fill)


def jk104_render(item, thumb_im, dev_im):
    """بيرسم الكارت ويرجّع صورة PIL (1280x720)."""
    from PIL import Image, ImageDraw, ImageFilter, ImageOps
    base = thumb_im if thumb_im is not None else dev_im
    W, H = 1280, 720
    bg = ImageOps.fit(base, (W, H)).filter(ImageFilter.GaussianBlur(JK104_BLUR))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), JK104_DIM)
    # الصورة المربعة بإطار رمادي فاتح
    frame = Image.new("RGB", (396, 396), (224, 224, 224))
    frame.paste(ImageOps.fit(dev_im or base, (372, 372)), (12, 12))
    bg.paste(frame, (100, 150))
    d = ImageDraw.Draw(bg)
    x0, maxw = 560, 690
    try:
        jk_draw_heading(bg, d, x0, 168, jk_card_name(), maxw=maxw)
    except Exception as e:
        print(f"card name: {e}", flush=True)
        jk104_text(d, (x0, 168), "PlAYiNg", 58, (255, 255, 255))
    title = jk104_fit(item.get("title", ""), jk104_font(36, item.get("title", "")), maxw)
    jk104_text(d, (x0, 262), title, 36, (226, 226, 226))
    sub = jk104_fit(item.get("uploader", ""), jk104_font(34, item.get("uploader", "")), maxw)
    if sub:
        jk104_text(d, (x0, 332), sub, 34, (226, 226, 226))
    if item.get("views"):
        try:
            jk104_text(d, (x0, 402), f"{int(item['views']):,} views", 34, (226, 226, 226))
        except Exception:
            pass
    # شريط التقدم
    d.line((x0, 481, 1131, 481), fill=(224, 224, 224), width=5)
    d.ellipse((940, 470, 962, 492), fill=(224, 224, 224))
    jk104_text(d, (x0, 506), "00:00", 30, (255, 255, 255))
    jk104_text(d, (1125, 506), str(item.get("dur", "")), 30, (255, 255, 255), anchor_right=True)
    return bg


_JK104_ORIG_MAKE_CARD = jk_make_card


def jk_make_card(item, cid):
    if not JK104_ON:
        return _JK104_ORIG_MAKE_CARD(item, cid)
    try:
        from PIL import Image
        dev_path = None
        try:
            dev_path = jk_user_photo(app, jk_owner_id())      # الصورة المربعة = صورة المطور دايما (زي القديم)
        except Exception:
            pass
        if not dev_path:
            try:
                dev_path = jk_bot_photo_path(app)
            except Exception:
                pass
        dev_im = Image.open(dev_path).convert("RGB") if dev_path else None
        thumb_im = None
        if item.get("thumb"):
            try:
                thumb_im = Image.open(_io.BytesIO(requests.get(item["thumb"], timeout=3).content)).convert("RGB")
            except Exception:
                thumb_im = None
        if thumb_im is None and dev_im is None:
            return None
        bg = jk104_render(item, thumb_im, dev_im)
        _os.makedirs(JK_TMP, exist_ok=True)
        path = _os.path.join(JK_TMP, f"card_{cid}.jpg")
        bg.save(path, "JPEG", quality=90)
        return path
    except Exception as e:
        print(f"card style: {type(e).__name__}: {e}", flush=True)
        return _JK104_ORIG_MAKE_CARD(item, cid)
