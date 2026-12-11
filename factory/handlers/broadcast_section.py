# -*- coding: utf-8 -*-
"""«قسم الاذاعه» في لوحة المصنع بنفس شكل وردود البوتات (84_broadcast_section).

    • اذاعه عام •
    • اذاعه للمجموعات •   • اذاعه للمستخدمين •
    • توجيه عام •
    • توجيه للمجموعات •   • توجيه للمستخدمين •
    • رجوع للقائمة الرئيسيه •

  للمستخدمين = مستخدمين المصنع نفسه.
  للمجموعات  = مجموعات كل البوتات النشطة (بتتبعت عن طريق كل بوت).
  عام        = الاتنين مع بعض + مستخدمين البوتات، وتقرير واحد.
  التوجيه للمستخدمين توجيه حقيقي؛ اما مجموعات البوتات فبتوصلها نسخة (تيليجرام ما بيسمحش لبوت يوجّه رسالة من بوت تاني).

  الردود زي البوت: «« ارسل الاذاعة الحين» ← «جار الاذاعة..» ← «« اذاعة ناجحة ✅ / وصلت / فشلت»،
  والالغاء بكلمة «الغاء» («« تم الغيت كل شي»)، ومهلة الانتظار 5 دقايق.
الاوامر القديمة (توجه عام / اذاعة عام / اذاعة عام بجميع البوتات / اذاعه للمطورين) لسه شغالة لو اتكتبت.
"""
import asyncio
import time

from .. import app as _appmod
from .. import db, formatcopy
from ..app import route, state_handler, set_state, clear_state, kb, user_panel, EN_TO_AR

K = "«"
WAIT_SEC = 300

BTN_SECTION = "قسم الاذاعه"
B_ALL, B_GRP, B_USR = "اذاعه عام", "اذاعه للمجموعات", "اذاعه للمستخدمين"
F_ALL, F_GRP, F_USR = "توجيه عام", "توجيه للمجموعات", "توجيه للمستخدمين"
BACK = "رجوع للقائمة الرئيسيه"
ROWS = [[B_ALL], [B_GRP, B_USR], [F_ALL], [F_GRP, F_USR], [BACK]]

# زر الزر -> (توجيه؟, مستخدمين المصنع؟, مستخدمين/مجموعات البوتات)
MODES = {
    B_USR: (False, True, ()),
    B_GRP: (False, False, ("groups",)),
    B_ALL: (False, True, ("users", "groups")),
    F_USR: (True, True, ()),
    F_GRP: (True, False, ("groups",)),
    F_ALL: (True, True, ("users", "groups")),
}

# ازرار اللوحة القديمة اللي القسم بيحل محلها (عربي + انجليزي)
OLD_BUTTONS = {"توجه عام", "اذاعة عام", "اذاعة عام بجميع البوتات", "اذاعه للمطورين",
               "Forward", "Broadcast", "Broadcast to all bots", "Broadcast to developers"}
EN_LABEL = "Broadcast section"
EN_TO_AR[EN_LABEL] = BTN_SECTION
EN_TO_AR["Back to main menu"] = BACK


def _label(b):
    return b if isinstance(b, str) else getattr(b, "text", str(b))


def patch_rows(rows, english=False):
    """يشيل ازرار الاذاعة القديمة ويحط زر القسم مكان اول واحد."""
    out, placed = [], False
    for row in rows:
        keep = [b for b in row if _label(b) not in OLD_BUTTONS]
        if len(keep) != len(row) and not placed:
            out.append([EN_LABEL if english else BTN_SECTION])
            placed = True
        if keep:
            out.append(keep)
    if not placed:
        out.insert(min(7, len(out)), [EN_LABEL if english else BTN_SECTION])
    return out


def _install_button():
    orig = _appmod.admin_panel
    if getattr(orig, "_bcsec_patched", False):
        return

    def admin_panel(programmer=False, lang="ar"):
        markup = orig(programmer=programmer, lang=lang)
        try:
            markup.keyboard[:] = patch_rows(markup.keyboard, english=(lang == "en"))
        except Exception:
            pass
        return markup

    admin_panel._bcsec_patched = True
    for flag in ("_adhan_patched", "_ustats_patched"):
        if hasattr(orig, flag):
            setattr(admin_panel, flag, True)
    _appmod.admin_panel = admin_panel


_install_button()


@route(BTN_SECTION, admin=True)
async def section(c, m):
    await m.reply("أهلا بك عزيزي المطور\nهنا قسم الاذاعه تحكم بالازار", quote=True, reply_markup=kb(ROWS))


@route(BACK, admin=True)
async def back_main(c, m):
    await m.reply("- مرحباً بك عزيزي المطور\n- يمكنك التحكم ف البوت من خلال الازرار .",
                  reply_markup=user_panel(m.from_user.id))


def _arm(mode):
    async def handler(c, m):
        set_state(m.from_user.id, "adm_bcsec", mode=mode, ts=time.time())
        if MODES[mode][0]:
            await m.reply("- ارسل الرسالة اللي عايز توجهها الحين\n- او ارسل (الغاء)", quote=True)
        else:
            await m.reply(f"{K} ارسل الاذاعة الحين", quote=True)
    return handler


for _mode in MODES:
    route(_mode, admin=True)(_arm(_mode))


async def _send_users(c, m, forward):
    """مستخدمين المصنع: توجيه حقيقي او نسخة بكل التنسيقات. اللي حظر المصنع بيتشال من القايمة."""
    from pyrogram import errors
    from .blocked_users import forget_if_blocked
    ok = bad = 0
    for uid in [u["id"] for u in db.q("SELECT id FROM users WHERE banned=0")]:
        for attempt in (1, 2):
            try:
                if forward:
                    await m.forward(uid)
                else:
                    await formatcopy.copy(c, m, uid)
                ok += 1
                break
            except errors.FloodWait as f:
                await asyncio.sleep(min(int(getattr(f, "value", 3) or 3), 30) + 1)
                if attempt == 2:
                    bad += 1
            except Exception as e:
                forget_if_blocked(uid, e)
                bad += 1
                break
        await asyncio.sleep(0.07)
    return ok, bad


async def run_broadcast(c, m, mode):
    """بيرجع نص التقرير النهائي."""
    forward, to_users, kinds = MODES[mode]
    ok = bad = 0
    note = ""
    if to_users:
        a, b = await _send_users(c, m, forward)
        ok, bad = ok + a, bad + b
    if kinds:
        from .broadcast import broadcast_from_factory, NO_TARGETS_MSG
        sent, failed, _bots, error = await broadcast_from_factory(c, m, kinds)
        if error and error != NO_TARGETS_MSG:
            return f"{K} {error}"
        ok, bad = ok + sent, bad + failed
        if forward and (sent or failed):
            note = "\n- ملحوظة: مجموعات البوتات بتوصلها نسخة (تيليجرام ما بيسمحش بالتوجيه من بوت لبوت)"
    head = "اذاعة بالتوجيه ناجحة ✅" if forward else "اذاعة ناجحة ✅"
    return f"{K} {head}\n{K} وصلت: {ok}\n{K} فشلت: {bad}{note}"


@state_handler("adm_bcsec")
async def do_section_broadcast(c, m, data):
    clear_state(m.from_user.id)
    if (m.text or "").strip() in ("الغاء", "• الغاء •"):
        return await m.reply(f"{K} تم الغيت كل شي")
    if time.time() - float(data.get("ts") or 0) > WAIT_SEC:
        return await m.reply("- انتهت مهلة الاذاعة، اختار من قسم الاذاعه من جديد")
    rep = await m.reply("جار الاذاعة..")

    async def run():
        try:
            text = await run_broadcast(c, m, data["mode"])
        except Exception as e:
            text = f"{K} فشلت الاذاعة: {type(e).__name__}: {str(e)[:150]}"
        try:
            await rep.edit(text)
        except Exception:
            await c.send_message(m.from_user.id, text)
    asyncio.create_task(run())
