# -*- coding: utf-8 -*-
"""زرار 🔁 في مشغّل الموسيقى = تشغيل/ايقاف «التكرار» للاغنية الحالية، ويرد: «تم تفعيل التكرار 🔁 بواسطة <الادمن>».

قبل كده الزرار كان بيعيد تشغيل الاغنية مرة واحدة بس ويرد «تم اعادة التشغيل»، عكس باقي البوتات اللي بتفعّل التكرار.
الملف ده بيغلّف دوال 13_assistant_player.py من غير ما يعدّل فيه (الملف الاصلي متحمي بالتوقيع):
  • jk_control(cid, "replay")  → يبدّل التكرار (يشتغل / يقف).
  • _next(cid) (بتتندهي لما الاغنية تخلص)  → لو التكرار شغال بتعيد نفس الاغنية بدل ما تروح للتالية.
  • تخطي / ايقاف / انتهاء القائمة  → بيلغوا التكرار.
"""

JK119_REPEAT = set()      # الشاتات اللي فيها التكرار شغال

_jk119_orig_control = jk_control
_jk119_orig_next = _next
_jk119_orig_stop = _stop_chat


async def _jk119_loop_again(cid):
    """نفس الاغنية من الاول (برابط ستريم جديد لو بتتجاب من يوتيوب، لأن الرابط القديم ممكن يكون انتهى)."""
    item = JK_NOW.get(cid)
    if not item:
        JK119_REPEAT.discard(cid)
        return None
    if item.get("query") and not item.get("local"):
        try:
            fresh = await _aio.get_running_loop().run_in_executor(None, jk_resolve, item["query"], item["video"])
            item["stream"] = fresh["stream"] or item["stream"]
            item["audio"] = fresh.get("audio")
            item["headers"] = fresh.get("headers")
        except Exception:
            pass
    await _play_item(cid, item)
    return item


async def _next(cid):
    if cid in JK119_REPEAT and JK_NOW.get(cid):
        return await _jk119_loop_again(cid)
    return await _jk119_orig_next(cid)


async def _stop_chat(cid):
    JK119_REPEAT.discard(cid)
    return await _jk119_orig_stop(cid)


def jk_control(cid, action):
    if action == "replay":
        if cid in JK119_REPEAT:
            JK119_REPEAT.discard(cid)
            JK_ACT_TXT["replay"] = "تم ايقاف التكرار 🔁"
        elif JK_NOW.get(cid):
            JK119_REPEAT.add(cid)
            JK_ACT_TXT["replay"] = "تم تفعيل التكرار 🔁"
        return True
    if action in ("skip", "stop"):
        JK119_REPEAT.discard(cid)           # التخطي والايقاف دايما بيكسروا التكرار
    return _jk119_orig_control(cid, action)


# ---- رد زرار التكرار بالظبط زي بوت COBRA: «تم تفعيل التكرار بواسطة <الادمن>» (من غير ايموجي ومن غير بولد) ----
# الهاندلر الاصلي (13_assistant_player.py، group=-48) بيرد بالبولد + ايموجي ومحمي بالتوقيع، فبنمسك ضغطة 🔁 قبله (group=-49).
JK119_TXT = {True: "تم تفعيل التكرار", False: "تم ايقاف التكرار"}


@app.on_callback_query(filters.regex(r"^jkc:replay:"), group=-49)
def jk119_repeat_cb(c, m):
    try:
        cid = int(m.data.split(":")[2])
    except Exception:
        return
    if not jk_assist_ready() or cid not in JK_NOW:
        m.answer("لا يوجد شئ قيد التشغيل الان 🖱️", show_alert=True)
        m.stop_propagation()
    _uid = m.from_user.id if m.from_user else 0
    ok_admin = bool(_uid) and admin_pls(_uid, cid)
    in_channel = m.message.chat.type == _enums.ChatType.CHANNEL or cid in JK_CH_IDS
    if not ok_admin and in_channel and _uid:
        try:
            mem = c.get_chat_member(cid, _uid)
            ok_admin = mem.status in (_enums.ChatMemberStatus.ADMINISTRATOR, _enums.ChatMemberStatus.OWNER)
        except Exception:
            ok_admin = False
    if not ok_admin:
        m.answer("بس كخ روح العب بعيد 😂😁" if in_channel else "يجب انت تكون ادمن للقيام بذلك", show_alert=True)
        m.stop_propagation()
    try:
        jk_control(cid, "replay")
        on = cid in JK119_REPEAT
        m.answer(JK119_TXT[on])
        who = jk_actor(m.from_user) if m.from_user else "المشرف"
        m.message.reply(f"{JK119_TXT[on]} بواسطة {who}", quote=True, parse_mode=_enums.ParseMode.HTML)
    except Exception as e:
        print(f"jk119_repeat_cb: {type(e).__name__}: {e}", flush=True)
        try:
            m.answer("حصل خطأ، جرب تاني", show_alert=True)
        except Exception:
            pass
    m.stop_propagation()
