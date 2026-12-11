# -*- coding: utf-8 -*-
"""اسماء اوامر المنع بنفس شكل بوت حماية سورس نافا.

منع الروابط / منع الاسائه / منع الاباحي / منع التوجيه  (وفتح X للتعطيل).
المشكلة اللي كانت ظاهرة: «منع الاسائه» كانت بتعدي لامر اضافة كلمة للمنع لان القفل
متسجل باسم «السب» بس. هنا بنضيف كل الاسماء المحتملة للقفل عشان المعالج المبكر
(jk_lock_cmd في 14) يلقطها قبل معالج منع الكلمة. الملف 13 مختوم فبنعدل وقت التشغيل.
"""


def jk89_install_lock_names():
    abuse = ("sb", "منع الاسائه", "رسائل مسيئه", "السب هنا", "mod", "lockSHTM")
    for name in ("السب", "الاسائه", "الاسائة", "الاساءه", "الاساءة", "الإساءة", "الإسائة"):
        JK_LOCKS[name] = abuse
    porn = JK_LOCKS["الاباحي"]
    for name in ("الاباحيه", "الاباحى"):
        JK_LOCKS[name] = porn
    JK_LOCK_BY_KIND.clear()
    JK_LOCK_BY_KIND.update({v[0]: v for v in JK_LOCKS.values()})


jk89_install_lock_names()


# ---- الاقفال القديمة (قفل/فتح X برسالة «تم قفلت») اتشالت من 03؛ بقت بالازرار بس ----
# قفلين ما كانش ليهم زرار في لوحة الاعدادات (والاثنين لسه بيشتغلوا في 03)، فبنضيفهم للصفحة التانية.
def jk89_add_missing_lock_buttons():
    have = {k for _, k in JK_LOCKS_P1 + JK_LOCKS_P2}
    for label, key in (("الكفر", "lockKFR"), ("دخول الوهمي", "lockJoinPersian")):
        if key not in have:
            JK_LOCKS_P2.append((label, key))


JK89_OLD_LOCK_HELP = "❨ اوامر القفل والفتح بالمسح ❩"
JK89_NEW_LOCK_HELP = ("❨ اوامر المنع ❩\n\n"
                      "⌯ منع ↣ ↢ فتح  الروابط\n"
                      "⌯ منع ↣ ↢ فتح  الاسائه\n"
                      "⌯ منع ↣ ↢ فتح  الاباحي\n"
                      "⌯ منع ↣ ↢ فتح  التوجيه\n\n"
                      "⌯ باقي الاقفال بالازرار من قائمة الاعدادات")


def jk89_fix_lock_help_text(text):
    import re as _re
    return _re.sub(_re.escape(JK89_OLD_LOCK_HELP) + r".*?(?=\n\n❨|\Z)", lambda _m: JK89_NEW_LOCK_HELP, text, count=1, flags=_re.S)


def jk89_fix_lock_help():
    for _k, _v in list(JK_PAGES.items()):
        if isinstance(_v, str):
            JK_PAGES[_k] = jk89_fix_lock_help_text(_v)
    for _name in ("JK_PAGE_A", "JK_PAGE_B", "JK_PAGE_C", "JK_PAGE_D", "JK_PAGE_E", "JK_PAGE_F", "JK_PAGE_G"):
        _v = globals().get(_name)
        if isinstance(_v, str):
            globals()[_name] = jk89_fix_lock_help_text(_v)


jk89_add_missing_lock_buttons()
jk89_fix_lock_help()
