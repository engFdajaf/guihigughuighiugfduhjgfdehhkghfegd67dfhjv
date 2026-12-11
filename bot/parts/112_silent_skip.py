# -*- coding: utf-8 -*-
"""التخطي من غير رسالة «« تم التخطي ⏭ بواسطة ...».

لما اللي بيتخطى ينجح، كارت التشغيل بتاع الاغنية الجديدة (بالازرار) بيظهر لوحده، فرسالة التأكيد زيادة.
الرسالة بتتبعت من ملف 13 المختوم (امر «تخطي» + زر التخطي)، فبنعترض Message.reply / reply_text هنا ونتجاهل
رسالة التخطي الناجح بس. «خلصت القائمة» و«قائمة التشغيل فارغة» وباقي الرسايل زي ما هي.
"""
try:
    from pyrogram.types import Message as _P112Msg

    _p112_orig_reply_text = _P112Msg.reply_text

    def _p112_is_skip_notice(text):
        return isinstance(text, str) and "تم التخطي" in text and "بواسطة" in text

    def _p112_reply_text(self, text, *a, **kw):
        if _p112_is_skip_notice(text):
            return None
        return _p112_orig_reply_text(self, text, *a, **kw)

    _P112Msg.reply_text = _p112_reply_text
    _P112Msg.reply = _p112_reply_text
except Exception as _p112_e:
    print(f"silent skip patch failed: {_p112_e}", flush=True)
