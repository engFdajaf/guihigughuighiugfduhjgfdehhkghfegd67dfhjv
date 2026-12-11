# -*- coding: utf-8 -*-
"""حماية من بوتات التصفية: بوت (مش بوتنا) بيحظر اعضاء ورا بعض = يتحظر هو + الادمن اللي رفعه.

القديم (04_callbacks.monitor_admin_behavior) كان بيتجاهل اي حظر بيعمله بوت (admin.is_bot)، فبوت تصفية رفعه مشرف عادي
كان بيصفي الجروب والحماية مش بتحس. هنا:
  * بنعد حظر البوت (نفس عداد المشرفين JK_KICK_LIMIT خلال 24 ساعة).
  * عند الحد: بنحظر البوت، وبنحظر كمان اللي رفعه (promoted_by) لو مش محمي، وبنبلّغ مالك الجروب.
  * ما بنلمسش: بوتنا، مبرمج السورس/المطورين، بوت رفعه مالك الجروب او بوتنا بنفسه (اضافة مقصودة)، ولا المالك نفسه.
الـ handler في group=-7061 (واحد لكل group) وبيكمل للقديم من غير stop_propagation.
"""
import threading as _o61_th


def jk61_targets(actor_id, promoter_id, protected):
    """ايدي من هيتحظروا: البوت اولا ثم اللي رفعه (لو مش محمي). protected(id) -> bool."""
    out = [actor_id]
    if promoter_id and promoter_id != actor_id and not protected(promoter_id):
        out.append(promoter_id)
    return out


async def _jk61_ban(client, cid, uid):
    try:
        await client.ban_chat_member(cid, uid)
    except Exception:
        await client.promote_chat_member(cid, uid, privileges=jk_no_priv())
        await client.ban_chat_member(cid, uid)


def _jk61_alert(c, chat, bot_user, promoter, banned, failed):
    try:
        owners = jk_owner_ids(c, chat.id)
        lines = [f"<b>🚨 تنبيه تصفيه بواسطة بوت 🚨</b>",
                 f"<b>البوت : {jk_p_mention(bot_user)}</b>",
                 f"<b>حظر {JK_KICK_LIMIT} اعضاء ورا بعض - ده بيصفي الجروب!</b>"]
        if promoter is not None:
            lines.append(f"<b>اللي رفعه : {jk_p_mention(promoter)}</b>")
        if banned:
            lines.append("<b>تم حظر: " + "، ".join(banned) + " ✅</b>")
        if failed:
            lines.append("<b>⚠️ ما قدرت احظر: " + "، ".join(failed) + " - احظرهم يدوي فورا</b>")
        if owners:
            lines.append("<b>تم ابلاغ مالك الجروب: </b>" + " ".join(f'<a href="tg://user?id={i}">المالك</a>' for i in owners))
        txt = "\n".join(lines)
        try:
            c.send_message(chat.id, txt, parse_mode=JK_HTML, disable_web_page_preview=True)
        except Exception as e:
            print(f"jk61 alert group: {e}")
        priv = f"<b>🚨 تنبيه امني من البوت</b>\n\n<b>الجروب : {jk_p_esc(chat.title)}</b>\n" + txt
        for oid in owners:
            try:
                c.send_message(oid, priv, parse_mode=JK_HTML, disable_web_page_preview=True)
            except Exception as e:
                print(f"jk61 alert owner {oid}: {e}")
    except Exception as e:
        print(f"jk61 alert: {e}")


@app.on_chat_member_updated(group=-7061)
async def jk61_bot_purge_guard(client, upd):
    try:
        old, new = upd.old_chat_member, upd.new_chat_member
        if not (old and new and new.status == ChatMemberStatus.BANNED
                and old.status in (ChatMemberStatus.MEMBER, ChatMemberStatus.RESTRICTED)):
            return
        actor, chat = upd.from_user, upd.chat
        if chat.type == ChatType.CHANNEL:
            return
        if not actor or not actor.is_bot or actor.id == client.me.id or actor.id == new.user.id:
            return
        if actor.id == PROGRAMMER_ID or jk_dev_safe(actor.id, chat.id):
            return
        event_key = f"{chat.id}:kickEventHandled:{new.user.id}:{actor.id}{hmshelp}"
        if r.get(event_key):
            r.delete(event_key)
            return
        am = await client.get_chat_member(chat.id, actor.id)
        if am.status != ChatMemberStatus.ADMINISTRATOR:
            return
        promoter = getattr(am, "promoted_by", None)
        pid = getattr(promoter, "id", None)
        if pid:
            if pid == client.me.id:
                return                      # بوتنا بنفسه رفعه: اضافة مقصودة
            try:
                pm = await client.get_chat_member(chat.id, pid)
                if pm.status == ChatMemberStatus.OWNER:
                    return                  # مالك الجروب رفعه بنفسه
            except Exception:
                pass
        n = jk_kick_inc(chat.id, actor.id)
        await client.send_message(chat.id, jk_kick_notice(new.user, n))
        if n < JK_KICK_LIMIT:
            return

        def protected(uid):
            return (uid in (client.me.id, PROGRAMMER_ID) or bool(jk_dev_safe(uid, chat.id)))

        banned, failed = [], []
        for tid in jk61_targets(actor.id, pid, protected):
            who = actor if tid == actor.id else promoter
            try:
                if tid != actor.id:
                    tm = await client.get_chat_member(chat.id, tid)
                    if tm.status == ChatMemberStatus.OWNER:
                        continue
                await _jk61_ban(client, chat.id, tid)
                banned.append(jk_p_mention(who))
            except Exception as e:
                print(f"jk61 ban {tid}: {type(e).__name__}: {e}")
                failed.append(jk_p_mention(who))
                jk_sync_admin(chat.id, tid, ChatMemberStatus.ADMINISTRATOR)
        jk_kick_reset(chat.id, actor.id)
        _o61_th.Thread(target=_jk61_alert, args=(client, chat, actor, promoter, banned, failed), daemon=True).start()
    except Exception as e:
        print(f"jk61_bot_purge_guard: {type(e).__name__}: {e}")
