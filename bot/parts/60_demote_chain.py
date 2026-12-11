# -*- coding: utf-8 -*-
"""منع التصفية: تنزيل كل الادمنية اللي البوت يقدر ينزلهم، مباشرة او بالسلسلة، بما فيهم البوتات.

تليجرام بيسمح للادمن ينزّل اللي رفعهم هو مباشرة او اللي رفعهم ادمنية هو رفعهم (غير مباشر). يعني لو البوت رفع X،
وX رفع بوت تصفية، البوت يقدر ينزّل الاتنين، بشرط ان السلسلة لسه شغالة.
القديم (18_moderator_addons، مختوم) كان:
  * بيتخطى كل البوتات (u.is_bot)، فبوت التصفية اللي رفعه X عمره ما كان بيتنزل.
  * بينزل بترتيب القائمة، فلو نزل X الاول السلسلة بتنقطع وبوت التصفية بيفضل.
هنا: بنقرا promoted_by لكل ادمن، ونرتب بالاعمق الاول (اللي رفعه حد رفعه حد...) ونخلي X في الاخر،
وبنضم البوتات (ماعدا البوت نفسه والبوتات اللي صاحب الامر رفعها بنفسه). اللي تليجرام يرفض ينزله بيتبلّغ بيه بعبارة صحيحة.
التنزيل بس من غير حظر؛ بعده صاحب الامر يرفع اللي يبيهم بـ «رفع ادمن» فيبقى البوت هو اللي رافعهم.
الـ handler في group=-1667 (واحد لكل group في Pyrogram) وبيسبق القديم اللي في -1664 لنفس الزرار.
"""


def jk60_chain_depths(admins, me_id):
    """admins: {user_id: promoter_id or None}. بيرجّع {user_id: عمق}: 0 = رفعه البوت/مالك، 1 = رفعه ادمن رفعه البوت..."""
    depth = {}
    for uid in admins:
        d, cur, seen = 0, uid, set()
        while True:
            pb = admins.get(cur)
            if pb is None or pb == me_id or pb not in admins or pb in seen:
                break
            seen.add(cur)
            d += 1
            cur = pb
            if d > 20:
                break
        depth[uid] = d
    return depth


def jk60_order(members, me_id, issuer_id, skip):
    """members: [(user, promoted_by_id)]. بيرجّع القائمة بالاعمق الاول، مع استبعاد skip(user)."""
    admins = {u.id: pb for u, pb in members}
    depth = jk60_chain_depths(admins, me_id)
    keep = []
    for u, pb in members:
        if u.id in (me_id, issuer_id) or skip(u, pb):
            continue
        keep.append(u)
    keep.sort(key=lambda u: -depth.get(u.id, 0))
    return keep



@app.on_callback_query(filters.regex(r"^jkap:(y|n):(-?\d+):(\d+)$"), group=-1667)
def jk60_ap_cb(c, cq):
    try:
        act = cq.matches[0].group(1)
        cid, uid = int(cq.matches[0].group(2)), int(cq.matches[0].group(3))
        if not jk_p_allowed(cq, cid, uid):
            cq.answer(JK_P_ONLY_ISSUER, show_alert=True)
        elif act == "n":
            cq.message.edit_text("<b>تم الالغاء ❌</b>", parse_mode=JK_HTML)
            cq.answer()
        else:
            bot = jk_p_bot_privs(c, cid)
            if not bot or not bot.get("can_promote_members"):
                cq.answer("لازم البوت يكون مشرف بصلاحية اضافة المشرفين", show_alert=True)
            else:
                cq.message.edit_text("<b>جاري تنزيل الادمنية... استنى ⏳</b>", parse_mode=JK_HTML)
                cq.answer()
                members = []
                for mem in c.get_chat_members(cid, filter=_enums.ChatMembersFilter.ADMINISTRATORS):
                    if not mem.user or mem.status == ChatMemberStatus.OWNER:
                        continue
                    pb = getattr(getattr(mem, "promoted_by", None), "id", None)
                    members.append((mem.user, pb))

                def skip(u, pb):
                    if u.id == JK_PROG_ID or jk_dev_safe(u.id, cid):
                        return True
                    return bool(u.is_bot and pb == uid)      # بوت صاحب الامر رفعه بنفسه: يفضل

                done, failed = [], []
                for u in jk60_order(members, c.me.id, uid, skip):
                    try:
                        jk_demote_admin(c, cid, u.id)
                        jk_sync_admin(cid, u.id, ChatMemberStatus.MEMBER)
                        done.append(u)
                    except Exception as e:
                        print(f"jk60 demote {u.id}: {type(e).__name__}: {e}")
                        failed.append(u)
                    _tm.sleep(0.5)
                bots = sum(1 for u in done if u.is_bot)
                txt = f"<b>🛡 منع التصفيه</b>\n\n<b>تم تنزيل {len(done)} ادمن ✅</b>"
                if bots:
                    txt += f"<b> (منهم {bots} بوت)</b>"
                txt += "\n"
                if done:
                    txt += "<b>" + "، ".join(jk_p_mention(u) for u in done[:25]) + "</b>\n"
                if failed:
                    txt += (f"\n<b>⚠️ تليجرام ما سمحش لي انزل {len(failed)} (مش في سلسلة اللي رفعتهم انا) - نزلهم يدوي:</b>\n"
                            "<b>" + "، ".join(jk_p_mention(u) for u in failed[:25]) + "</b>\n")
                txt += "\n<b>دلوقتي ارفع اللي تبيهم بـ: رفع ادمن</b>"
                cq.message.edit_text(txt, parse_mode=JK_HTML, disable_web_page_preview=True)
    except Exception as e:
        print(f"jk60_ap_cb: {type(e).__name__}: {e}")
        try:
            cq.answer("حصل خطأ، جرب تاني", show_alert=True)
        except Exception:
            pass
    cq.stop_propagation()
