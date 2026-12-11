# -*- coding: utf-8 -*-
"""رسائل تفعيل/تعطيل التواصل في لوحة المطور (نفس صيغة البوت المرجعي).

- التواصل مفعل/معطل بالفعل -> نفس رسالة التفعيل/التعطيل (مفيش «من قبل»)
- تفعيل / تعطيل        -> «✅ تم تفعيل التواصل» / «✅ تم تعطيل التواصل»
الرسالة القديمة (شرح الرد بالـ Reply) اتشالت. آلية التحويل نفسها (21_source_programmer) ما اتغيرتش.
"""

JK80_CT_ON_ALREADY = "✅ تم تفعيل التواصل"
JK80_CT_OFF_ALREADY = "✅ تم تعطيل التواصل"
JK80_CT_ON_OK = "✅ تم تفعيل التواصل"
JK80_CT_OFF_OK = "✅ تم تعطيل التواصل"

_jk80_orig_run = _dv_run_command


def _dv_run_command(c, m, uid, cmd):
    if cmd in ("ct1", "ct0"):
        key = f"{hmshelp}:ContactOn"
        on = bool(_dv_val(key))
        if cmd == "ct1":
            if on:
                return m.reply(JK80_CT_ON_ALREADY, quote=True)
            r.set(key, 1)
            return m.reply(JK80_CT_ON_OK, quote=True)
        if not on:
            return m.reply(JK80_CT_OFF_ALREADY, quote=True)
        r.delete(key)
        return m.reply(JK80_CT_OFF_OK, quote=True)
    return _jk80_orig_run(c, m, uid, cmd)
