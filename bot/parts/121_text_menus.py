# -*- coding: utf-8 -*-
"""Extra-commands page written as one flat list (like the reference bot) with a single back button
(no section buttons: the bank has its own menu, see 122_bank_menu.py).

* The commands «العاب» / «الالعاب» open the games menu (123_games_menu.py); the bank has its own menu (122_bank_menu.py).
* Only commands that really exist in this bot are listed.
"""
import re as _jk121_re

JK121_DOTS = ".... .... .... .... .... .... .... .... .... ...."

JK121_EXTRA_LINES = (
    "• صراحه » سؤال تجاوب عليه بصراحة",
    "• تويت » اسئله سخيفة تضحك عليها",
    "• اعلام » شوف صورة علم واعرف بلد مين",
    "• لغز » الغاز محتاجة تفكير",
    "• لاعب » اعرف اللاعب من صورته",
    "• لو خيروك » اختار من اتنين",
    "• تحدي » البوت هيديك تحدي تعمله",
    "• مختلف » شوف الرموز واختار المختلف",
    "• امثله » مثل شعبي ناقص كمّله",
    "• تفكيك » كلمة مقلوبة رتّبها",
    "• فزوره » فزورة مشهورة جاوب عليها",
    "• اسئله » اسئله عامة تختبر معلوماتك",
    "• صارحني » رابط خاص يبعتولك عليه رسايل من غير ما يعرفوك",
)


JK121_GAMES_HINT = "اكتب : ( العاب ) او ( الالعاب ) عشان تشوف باقي الالعاب"


def jk121_extra_text():
    return ("الاوامر الإضافية :\n" + JK121_DOTS + "\n\n" + "\n".join(JK121_EXTRA_LINES)
            + "\n\n" + JK121_DOTS + "\n\n" + JK121_GAMES_HINT + "\n" + JK121_DOTS)


def jk121_apply():
    try:
        JK_NP_PAGES["ex"] = jk121_extra_text()
    except Exception as e:
        print(f"jk121 ex page: {type(e).__name__}: {e}")


if "jk_np_build" in globals():              # keep the text-only page if the pages are ever rebuilt
    _jk121_orig_build = jk_np_build

    def jk_np_build():
        pages = _jk121_orig_build()
        try:
            pages["ex"] = jk121_extra_text()
        except Exception as e:
            print(f"jk121 rebuild: {type(e).__name__}: {e}")
        return pages


if "jk_np_markup" in globals():             # extras page = list + one «العوده» button, nothing else
    _jk121_orig_markup = jk_np_markup

    def jk_np_markup(uid, key):
        if key == "ex":
            return InlineKeyboardMarkup([[InlineKeyboardButton("العوده", callback_data=f"jkm:prev:main:{uid}")]])
        return _jk121_orig_markup(uid, key)


jk121_apply()
