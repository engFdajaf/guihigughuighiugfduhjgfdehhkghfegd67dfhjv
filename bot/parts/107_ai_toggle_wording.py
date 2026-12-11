# -*- coding: utf-8 -*-
"""«ردود السورس» مش ردود سورس اصلا: دي دردشة البوت بالذكاء الاصطناعي، فالاسم بقى «الذكاء الاصطناعي».

الامر: تفعيل الذكاء الاصطناعي / تعطيل الذكاء الاصطناعي (الاسم القديم لسه شغال).
12_source_identity مختوم فبنبدل الاسم في قايمة «التفعيل والتعطيل» وقت التحميل (نفس المفتاح srcRepliesOff).
"""
try:
    for _i, _item in enumerate(JK_ENABLES):
        if _item[1] == "srcRepliesOff":
            JK_ENABLES[_i] = ("الذكاء الاصطناعي",) + tuple(_item[1:])
except Exception as _e107:
    print(f"jk107 enable menu: {_e107}", flush=True)
