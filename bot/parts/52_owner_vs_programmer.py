# -*- coding: utf-8 -*-
"""«المطور» = صاحب البوت اللي صنعه من المصنع، «مبرمج السورس / مطور السورس» = مبرمج السورس. لكل الناس بما فيهم مبرمج السورس نفسه.

  * زر «المطور» في /start وفي قائمة اللغات وفي القائمة الرئيسية بيفتح صاحب البوت (مش مبرمج السورس).
  * في الجروبات كتابة «المطور» او «مطور» بتظهر كارت صاحب البوت لأي حد (القديم كان بيظهر مبرمج السورس لو اللي كتب هو مبرمج السورس).
  * «مبرمج السورس» و«مطور السورس» بيظهروا كارت مبرمج السورس (متعمل في 15_welcome_games).
ملفات 07/12/13 مختومة فمش بتتعدل: الدوال بتتعرف تاني هنا والـ handlers بتشتغل قبلها.
"""
import asyncio as _o52_asyncio
import inspect as _o52_inspect
import time as _o52_time

JK52_URL = {"id": None, "url": "", "ts": 0.0}
JK52_TTL = 600


def jk_owner_url(c=None):
    """رابط زر «المطور»: tg://user?id= دايما (بيفتح بروفايل صاحب البوت من غير سهم ↗).
    لو تليجرام رفض الرابط (صاحب البوت ما كلمش البوت) 29_start_ui_fixes بيحوله لـ t.me تلقائي."""
    try:
        oid = int(jk_owner_id())
    except Exception:
        oid = int(owner_id)
    return f"tg://user?id={oid}"


def jk_start_rows(uid):
    t = JK_I18N[jk_lang(uid)]
    return [[(t["cmds_btn"], "cb", "jkp:cmds")],
            [(t["group_btn"], "url", jk_oper_group_url()), (t["chan_btn"], "url", jk_oper_channel_url())],
            [(t["add_btn"], "url", jk_add_url())], [(t["dev_btn"], "url", jk_owner_url(), "primary")],
            [(t["lang_btn"], "cb", "jkp:lang")]]


@app.on_callback_query(filters.regex(r"^jkp:lang$"), group=-50)
def jk52_lang(c, m):
    uid = m.from_user.id
    t = JK_I18N[jk_lang(uid)]
    rows = [[("English 🇺🇸", "cb", "jkp:l:en"), ("🇪🇬 عربي", "cb", "jkp:l:ar")],
            [(JK_DEV_BTN, "url", jk_owner_url(c), "primary")]]
    jk_edit(m.message.chat.id, m.message.id, t["pick"], rows, "primary", caption=bool(m.message.photo))
    m.answer()
    m.stop_propagation()


# group=-403 لوحده: Pyrogram بيشغّل handler واحد بس في كل group، وجروب -400 واخده 13_assistant_player
# (jk_media_handler بيطابق اي نص) فكان handler ده عمره ما بيشتغل وكارت مبرمج السورس القديم (07_games) هو اللي بيرد.
@app.on_message(filters.text & filters.group, group=-403)
def jk52_group_owner_card(c, m):
    """«المطور» / «مطور» في الجروب = صاحب البوت، حتى لو اللي كتب مبرمج السورس."""
    if not m.from_user:
        return
    text = (m.text or "").strip()
    if jk_ent_resolve(text) != "المطور":
        return
    cid, uid = m.chat.id, m.from_user.id
    try:
        muted = bool(r.get(f"{uid}:mute:{cid}{hmshelp}") or r.get(f"{uid}:mute:{hmshelp}")
                     or (r.get(f"{cid}:mute:{hmshelp}") and not admin_pls(uid, cid)))
        if not muted:   # مكتوم: ما نردش، وبرضه ما نسيبش الكارت القديم (07_games) يرد
            try:
                _oid = int(jk_owner_id())
            except Exception:
                _oid = owner_id
            jk_dev_card(c, m, _oid, source_programmer=False)
    except Exception as e:
        print(f"jk52 owner card: {type(e).__name__}: {e}", flush=True)
    m.stop_propagation()
