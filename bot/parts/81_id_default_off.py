# -*- coding: utf-8 -*-
"""الايدي (كلمة «ا») مقفول افتراضيا في كل جروب لحد ما الادمن يكتب «تفعيل الايدي».

الحالة بقت مفتاح تفعيل `{chat}:enableID:{bot}` (غايب = معطل) بدل `disableID`.
قايمة «التفعيل والتعطيل» (12_source_identity مختوم) بتتعدل هنا في مكانها عشان تقرا نفس المفتاح.
"""

try:
    for _i, _item in enumerate(JK_ENABLES):
        if _item[1] in ("disableID", "enableID"):
            JK_ENABLES[_i] = (_item[0], "enableID", "en")
except Exception as _e81:
    print(f"jk81 enable menu: {_e81}", flush=True)
