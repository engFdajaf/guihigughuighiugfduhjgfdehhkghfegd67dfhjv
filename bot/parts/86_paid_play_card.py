# -*- coding: utf-8 -*-
"""البوت المدفوع: كارت التشغيل بجروب/قناة البوت وزر المطور باسم صاحب البوت، ورسالة تعيين الجروب/القناة بصيغة نافا.

  • الجروب والقناة اللي صاحب البوت المدفوع بيعينهم (تعيين جروب/قناة السورس من لوحته) بيظهروا في كارت التشغيل
    وفي قايمة /start معاً (قايمة /start كانت بتقراهم اصلا؛ كارت التشغيل هو اللي كان بيرجع لروابط السورس).
  • زر المطور تحت كارت التشغيل في البوت المدفوع = اسم صاحب البوت + رابط مباشر (tg://user) على حسابه.
    لو تليجرام رفض الرابط، 29/69 بيحوّله لرابط t.me تلقائي. البوت المجاني: زي ما هو (مبرمج السورس).
  • رسالة التعيين: «- تم تعين مجموعه البوت بنجاح 🖱️» / «- تم تعين قناه البوت بنجاح 🖱️».
13 و22 مختومين بالحقوق فمش بنعدّل فيهم: بنعيد تعريف jk_player_rows ونلف _fp_state_step من فوق.
"""

JK86_GRP_OK = "- تم تعين مجموعه البوت بنجاح 🖱️"
JK86_CHAN_OK = "- تم تعين قناه البوت بنجاح 🖱️"


def jk86_is_paid():
    try:
        return str(RUNTIME_CONFIG.get("plan") or "").lower() == "paid"
    except Exception:
        return False


def jk_player_rows(cid):
    paid = jk86_is_paid()
    chan = jk_oper_channel_url() if paid else jk_chan_url()
    grp = jk_oper_group_url() if paid else jk_group_url()
    if paid:
        dev = [(jk_dev_label(), "url", jk_owner_url(), "primary")]
    else:
        dev = [(SOURCE_DEV_NAME, "url", f"tg://user?id={PROGRAMMER_ID}", "primary")]
    return [
        [("▷", "cb", f"jkc:resume:{cid}", "primary"), ("II", "cb", f"jkc:pause:{cid}", "primary"),
         ("↻", "cb", f"jkc:replay:{cid}", "danger"),
         ("▷I", "cb", f"jkc:skip:{cid}", "primary"), ("▢", "cb", f"jkc:stop:{cid}", "primary")],
        [("- SoURCe .", "url", chan, "danger"), ("- Group .", "url", grp, "danger")],
        dev,
        [(", aDd Me To Your Group .", "url", jk_add_url(), "success")],
    ]


_jk86_orig_state = _fp_state_step


def _fp_state_step(c, m, uid, st):
    if st not in ("src_chan", "src_grp"):
        return _jk86_orig_state(c, m, uid, st)
    orig_reply = m.reply

    def _reply(text, *a, **kw):
        t = str(text)
        if "تم تعيين جروب بطاقة التشغيل" in t:
            text = JK86_GRP_OK
        elif "تم تعيين قناة بطاقة التشغيل" in t:
            text = JK86_CHAN_OK
        return orig_reply(text, *a, **kw)

    m.reply = _reply
    try:
        return _jk86_orig_state(c, m, uid, st)
    finally:
        try:
            m.__dict__.pop("reply", None)
        except Exception:
            m.reply = orig_reply
