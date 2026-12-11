# -*- coding: utf-8 -*-
"""لوحة المصنع الكاملة — مقصورة على مبرمج السورس + المطورين اللي يرفعهم (رفع مطور).
كل المجموعات زي ما هي في لوحة المصنع (admin_panel في app.py)."""
import asyncio, time
from pyrogram import filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from ..app import (app, route, state_handler, set_state, clear_state, cancel_kb,
                    admin_panel, user_panel, ikb, is_admin, is_programmer, fmt_time, days_left,
                    links_panel as _base_links_panel, kb)
from .. import db, runner, config
from .. import formatcopy, phonelogin
from .. import fsub_proxy as _fsub_proxy
from .my_bot import _state, bot_menu

try:
    _fsub_proxy.endpoint()
except Exception as _fsub_start_error:
    print(f"factory subscription verifier: {type(_fsub_start_error).__name__}", flush=True)

PROG_ONLY_MSG = "ده من صلاحيات مبرمج السورس بس."


def _fsub_scope():
    scope = str(db.get("force_sub_scope", "free") or "free").strip().lower()
    return scope if scope in {"free", "paid"} else "free"


def links_panel():
    """عرض اختيار الخطة داخل قسم قناة وجروب السورس دون تعديل لوحة المصنع المختومة."""
    base = _base_links_panel()
    rows = [[button if isinstance(button, str) else getattr(button, "text", str(button))
             for button in row] for row in base.keyboard]
    rows = [row for row in rows if not any(str(item).startswith("تطبيق الاشتراك على") for item in row)]
    scope = _fsub_scope()
    free = "تطبيق الاشتراك على المجاني" + (" ✅" if scope == "free" else "")
    paid = "تطبيق الاشتراك على المدفوع" + (" ✅" if scope == "paid" else "")
    back_at = next((i for i, row in enumerate(rows)
                    if any("رجوع" in str(item) for item in row)), len(rows))
    rows.insert(back_at, [free, paid])
    rows.insert(back_at + 1, ["فحص الاشتراك الاجباري"])
    return kb(rows)


# The sealed app module imports this panel in source_assets; replace that runtime alias only.
try:
    from . import source_assets as _fsub_source_assets
    from .. import app as _fsub_app_module
    _fsub_source_assets.links_panel = links_panel
    _fsub_app_module.links_panel = links_panel
except Exception as _fsub_exc:
    print(f"factory subscription panel install: {type(_fsub_exc).__name__}: {_fsub_exc}", flush=True)


# runner.py is sealed; wrap its config builder here so the selected tier reaches child bots.
_fsub_original_build_cfg = runner.build_cfg


def _fsub_build_cfg_for_selected_scope(bot):
    cfg = _fsub_original_build_cfg(bot)
    try:
        scope = _fsub_scope()
        channel = str(db.get("force_sub_channel", "") or "").strip()
        enabled = db.get("force_sub_enabled") == "1" and bool(channel) and cfg.get("plan") == scope
        cfg["force_sub"] = {"enabled": bool(enabled), "channel": channel if enabled else ""}
        if enabled:
            cfg["factory_fsub_proxy"] = _fsub_proxy.endpoint()
        else:
            cfg.pop("factory_fsub_proxy", None)
    except Exception as _fsub_exc:
        print(f"factory subscription scope: {type(_fsub_exc).__name__}: {_fsub_exc}", flush=True)
    return cfg


runner.build_cfg = _fsub_build_cfg_for_selected_scope


BAD_FSUB_CHANNEL = ("القناة لازم تكون يوزر عام (@channel) او ايدي رقمي (-100...). "
                    "روابط الدعوة الخاصة (+...) مش مدعومة لأن المصنع مش هيقدر يتحقق منها.")


async def _fsub_factory_access(c, channel):
    """(ok, text): can the factory bot itself read this channel's member list? Telegram needs it as admin."""
    ref = _fsub_proxy.normalize_channel(channel)
    if not ref:
        return False, BAD_FSUB_CHANNEL
    target = int(ref) if ref.lstrip("-").isdigit() else ref
    try:
        me = await c.get_chat_member(target, "me")
        status = str(getattr(me.status, "name", me.status)).upper()
        try:                                    # نحفظ بيانات القناة عشان تتعرف تلقائي بعد اي ريستارت
            from . import channel_memory as _cm0
            _chat0 = await c.get_chat(target)
            await _cm0.remember(_chat0.id)
        except Exception:
            pass
    except Exception:
        # بايروجرام ممكن ما يعرفش القناة بعد تشغيل جديد (مفيش ملف جلسة قديم) رغم ان المصنع مشرف فيها؛
        # 1) نرجّع بيانات القناة المحفوظة في قاعدة البيانات (channel_memory) ونعيد السؤال،
        # 2) وبعدها نسأل Bot API مباشرة، قبل ما نقول للمستخدم يضيفه تاني.
        from .. import botapi
        status = None
        try:
            from . import channel_memory as _cm
            chat = await _cm.resolve_chat(target)
            me2 = await c.get_chat_member(int(chat.id), "me")
            status = str(getattr(me2.status, "name", me2.status)).upper()
        except Exception:
            status = None
        direct = None
        if status is None:
            direct = await asyncio.to_thread(botapi.factory_status_in, target)
        if status is None and direct is None:
            return False, ("⚠️ بوت المصنع مش شايف القناة دي. ضيفه فيها كمشرف (مرة واحدة بس) "
                           "وإلا هيظهر لكل المستخدمين إنهم غير مشتركين.")
        if status is None:
            status = {"creator": "OWNER", "administrator": "ADMINISTRATOR"}.get(direct, direct.upper())
    if status in {"OWNER", "ADMINISTRATOR"}:
        return True, "✅ بوت المصنع مشرف في القناة، والتحقق التلقائي لكل البوتات شغال."
    return False, ("⚠️ بوت المصنع داخل القناة بس مش مشرف. ارفعه مشرف (مرة واحدة بس) "
                   "عشان تيليجرام يسمح له يتحقق من الأعضاء.")


@route("فحص الاشتراك الاجباري", admin=True)
async def fsub_check(c, m):
    ch = (db.get("force_sub_channel") or "").strip()
    scope = "المدفوعة" if _fsub_scope() == "paid" else "المجانية"
    on = db.get("force_sub_enabled") == "1" and bool(ch)
    lines = [f"- الحالة: {'شغال' if on else 'متوقف'}", f"- القناة: {ch or 'غير محددة'}", f"- مطبق على البوتات: {scope}"]
    if ch:
        ok, note = await _fsub_factory_access(c, ch)
        lines.append(note)
    err = _fsub_proxy.last_error()
    if err:
        lines.append(f"- آخر خطأ تحقق ({fmt_time(err[0])}): {err[1]}")
    plan_id = _fsub_scope()
    bots = db.q("SELECT * FROM bots WHERE status='active' AND banned=0")
    running = [b for b in bots if runner.is_running(b["bot_id"])]
    covered = sum(1 for b in running if (runner.build_cfg(b).get("force_sub") or {}).get("enabled"))
    lines.append(f"- البوتات الشغالة: {len(running)} | عليها الاشتراك الاجباري: {covered} (خطة {plan_id})")
    try:
        if ch and running:
            probe = {"channel": ch, "user_id": m.from_user.id, "plan": plan_id,
                     "bot_id": str(running[0]["bot_id"])}
            member = await asyncio.to_thread(_fsub_proxy.verify_payload, probe)
            if member.get("active"):
                lines.append(f"- تجربة حسابك عبر المصنع: {'مشترك' if member.get('member') else 'غير مشترك'}")
    except Exception as exc:
        lines.append(f"- تجربة حسابك عبر المصنع فشلت: {type(exc).__name__}")
    await m.reply("\n".join(lines))


def _only_programmer(uid):
    return is_programmer(uid)


# ============================================================ مجموعة 1: حظر/مطورين/تواصل
@route("حظر بوت", admin=True)
async def ask_ban_bot(c, m):
    set_state(m.from_user.id, "adm_act", action="ban_bot")
    await m.reply("- ابعت توكن البوت او معرفه :", reply_markup=cancel_kb())


@route("الغاء حظر بوت", admin=True)
async def ask_unban_bot(c, m):
    set_state(m.from_user.id, "adm_act", action="unban_bot")
    await m.reply("- ابعت توكن البوت او معرفه :", reply_markup=cancel_kb())


@route("حظر مستخدم", admin=True)
async def ask_ban_user(c, m):
    set_state(m.from_user.id, "adm_act", action="ban_user")
    await m.reply("- ابعت ايدي المستخدم للحظر :", reply_markup=cancel_kb())


@route("الغاء حظر مستخدم", admin=True)
async def ask_unban_user(c, m):
    set_state(m.from_user.id, "adm_act", action="unban_user")
    await m.reply("- ابعت ايدي المستخدم لفك الحظر :", reply_markup=cancel_kb())


@route("رفع مطور", admin=True)
async def ask_add_dev(c, m):
    if not _only_programmer(m.from_user.id):
        return await m.reply(PROG_ONLY_MSG)
    set_state(m.from_user.id, "adm_act", action="add_dev")
    await m.reply("- ابعت ايدي المستخدم عشان يبقى مطور (يشوف لوحة المصنع) :", reply_markup=cancel_kb())


@route("تنزيل مطور", admin=True)
async def ask_del_dev(c, m):
    if not _only_programmer(m.from_user.id):
        return await m.reply(PROG_ONLY_MSG)
    set_state(m.from_user.id, "adm_act", action="del_dev")
    await m.reply("- ابعت ايدي المطور اللي عايز تنزله :", reply_markup=cancel_kb())


@route("المطورين", admin=True)
async def list_devs(c, m):
    ids = db.devs()
    t = "مطورين المصنع:\n\n- " + str(config.PROGRAMMER_ID) + " (مبرمج السورس)"
    if ids:
        t += "\n" + "\n".join(f"- {i}" for i in ids)
    await m.reply(t)


@route("تفعيل التواصل", admin=True)
async def contact_on(c, m):
    db.put("contact_enabled", "1")
    from .contact import ON_MSG
    await m.reply(ON_MSG, quote=True)


@route("تعطيل التواصل", admin=True)
async def contact_off(c, m):
    db.put("contact_enabled", "0")
    from .contact import OFF_MSG
    await m.reply(OFF_MSG, quote=True)


@route("تعيين عدد التنصيب", admin=True)
async def ask_install_limit(c, m):
    set_state(m.from_user.id, "adm_act", action="install_limit")
    cur = db.get("install_limit") or "0 (بلا حد)"
    await m.reply(f"- الحد الحالي : {cur}\n- ابعت العدد الاقصى لبوتات كل مستخدم (0 = بلا حد ويرجع لحد الباقة) :", reply_markup=cancel_kb())


# ============================================================ مجموعة 2: التحكم في بوت معيّن
@route("تفعيل المدفوع لبوت", admin=True)
async def ask_force_paid_on(c, m):
    set_state(m.from_user.id, "adm_act", action="force_paid_on")
    await m.reply("- ابعت توكن البوت او معرفه (هيشتغل دايما حتى من غير اشتراك فعال) :", reply_markup=cancel_kb())


@route("تعطيل المدفوع لبوت", admin=True)
async def ask_force_paid_off(c, m):
    set_state(m.from_user.id, "adm_act", action="force_paid_off")
    await m.reply("- ابعت توكن البوت او معرفه :", reply_markup=cancel_kb())


@route("ايقاف بوت", admin=True)
async def ask_stop_bot(c, m):
    set_state(m.from_user.id, "adm_act", action="stop_bot")
    await m.reply("- ابعت توكن البوت او معرفه :", reply_markup=cancel_kb())


@route("تحديث بوت", "اعادة تشغيل بوت", admin=True)
async def ask_restart_bot(c, m):
    set_state(m.from_user.id, "adm_act", action="restart_bot")
    await m.reply("- ابعت توكن البوت او معرفه :", reply_markup=cancel_kb())


@route("تفعيل الحمايه", admin=True)
async def ask_protect(c, m):
    set_state(m.from_user.id, "adm_act", action="protect_toggle")
    await m.reply("- ابعت توكن البوت او معرفه (تفعيل/الغاء الحماية من الحذف) :", reply_markup=cancel_kb())


@route("اعادة تشغيل البوتات", admin=True)
async def restart_all(c, m):
    wait = await m.reply("جاري اعادة تشغيل كل البوتات الشغالة ...")
    bots = db.q("SELECT * FROM bots WHERE status!='deleted' AND banned=0")

    async def run():
        n = 0
        for b in bots:
            if runner.is_running(b["bot_id"]) or b["status"] == "active":
                ok, _ = await asyncio.to_thread(runner.restart, b["bot_id"])
                n += 1 if ok else 0
        await c.send_message(m.from_user.id, f"تم اعادة تشغيل {n} بوت.")
    asyncio.create_task(run())


@route("تحديث ملفات السورس", admin=True)
async def update_source_files(c, m):
    from .. import botlink
    why = botlink.missing()
    if why:
        return await m.reply(f"- تعذر التحديث: {why} .")
    ok = botlink.verify_rights()
    if not ok:
        return await m.reply("ختم حقوق السورس مكسور — مينفعش نحدث ولا نشغل اي بوت.")
    wait = await m.reply("جاري تحديث اعدادات كل البوتات واعادة تشغيلهم ...")
    bots = db.q("SELECT * FROM bots WHERE status='active' AND banned=0")

    async def run():
        n = 0
        for b in bots:
            await asyncio.to_thread(runner.restart, b["bot_id"])
            n += 1
        await c.send_message(m.from_user.id, f"اتحدثت ملفات {n} بوت (rights.lock سليم).")
    asyncio.create_task(run())


# ============================================================ مجموعة 3: الصانع والاشتراك
@route("صنع بوت", admin=True)
async def admin_make_bot(c, m):
    set_state(m.from_user.id, "adm_mkb_owner")
    await m.reply("- ابعت ايدي المستخدم اللي هينشأله البوت :", reply_markup=cancel_kb())


@state_handler("adm_mkb_owner")
async def admin_make_bot_owner(c, m, data):
    try:
        owner = int((m.text or "").strip())
    except Exception:
        return await m.reply("- ابعت ايدي رقمي.")
    set_state(m.from_user.id, "adm_mkb_days", owner=owner)
    await m.reply("- ابعت عدد ايام الاشتراك المدفوع (مثال: 30)\n- او ابعت ( دائم ) لو البوت هيشتغل دايما من غير انتهاء\n- او ابعت 0 لو بوت مجاني (متاح بس لما المصنع في الوضع المجاني) :", reply_markup=cancel_kb())


@state_handler("adm_mkb_days")
async def admin_make_bot_days(c, m, data):
    from .subscriptions import is_forever
    if is_forever(m.text):
        set_state(m.from_user.id, "adm_mkb_token", owner=data["owner"], days=-1)
        return await m.reply("- بوت دائم. دلوقتي ابعت توكن البوت (من @BotFather) :", reply_markup=cancel_kb())
    try:
        days = int((m.text or "").strip())
    except Exception:
        return await m.reply("- ابعت عدد ايام رقمي او ( دائم ).")
    if not 0 <= days <= 3650:
        return await m.reply("- عدد الايام من 0 الى 3650.")
    if days == 0 and not db.effective_plan(data["owner"]):
        return await m.reply("- المصنع في الوضع المدفوع (او اشتراك المستخدم منتهي) فلازم تحدد عدد ايام اكبر من 0.")
    set_state(m.from_user.id, "adm_mkb_token", owner=data["owner"], days=days)
    await m.reply("- دلوقتي ابعت توكن البوت (من @BotFather) :", reply_markup=cancel_kb())


@state_handler("adm_mkb_token")
async def admin_make_bot_token(c, m, data):
    import requests
    tok = (m.text or "").strip()
    try:
        j = await asyncio.to_thread(lambda: requests.get(f"https://api.telegram.org/bot{tok}/getMe", timeout=10).json())
        me = j.get("result") if j.get("ok") else None
    except Exception:
        me = None
    if not me:
        return await m.reply("التوكن غير صحيح.")
    bid = int(me["id"])
    from .. import install_guard as _ig
    if _ig.installed(bid, tok):                    # متنصب وشغال بنفس التوكن: بلّغ بس من غير تنصيب تاني
        clear_state(m.from_user.id)
        return await m.reply(f"- البوت @{me.get('username')} متنصب بالفعل وشغال ✅ (مفيش تنصيب تاني).",
                             reply_markup=admin_panel(is_programmer(m.from_user.id)))
    owner, days = data["owner"], data.get("days", 0)
    # الحد الاقصى لعدد البوتات حسب الباقة اللي هيكون عليها المستخدم
    forever = days < 0
    p = db.plan("paid") if days != 0 else db.effective_plan(owner)
    cap = db.get("install_limit")
    max_bots = p["max_bots"] if p else 1
    if cap and cap.isdigit() and int(cap) > 0:
        max_bots = min(max_bots, int(cap))
    others = [b for b in db.user_bots(owner) if b["bot_id"] != bid]
    if not forever and len(others) >= max_bots:
        clear_state(m.from_user.id)
        return await m.reply(f"- المستخدم {owner} وصل للحد الاقصى ({max_bots} بوت). "
                             "استخدم ( تفعيل المدفوع لبوت ) لو عايز بوت اضافي دايم.", reply_markup=admin_panel(is_programmer(m.from_user.id)))
    db.x("INSERT OR REPLACE INTO bots(bot_id,owner_id,token,username,name,status,created,force_paid) "
         "VALUES(?,?,?,?,?,'active',?,?)", (bid, owner, tok, me.get("username", ""), me.get("first_name", ""), time.time(), 1 if forever else 0))
    exp = None
    if days > 0:
        exp = await asyncio.to_thread(db.grant, owner, "paid", days)
    ok, why = await asyncio.to_thread(runner.start, bid)
    clear_state(m.from_user.id)
    extra = ("\n- مدفوع دائم (من غير انتهاء)" if forever
             else f"\n- اشتراك مدفوع {days} يوم، ينتهي: {fmt_time(exp)}" if exp else "\n- بوت مجاني")
    await m.reply(f"{'تم تشغيل' if ok else 'اتسجل بس ما اشتغلش: ' + why} @{me.get('username')} للمستخدم {owner}.{extra}", reply_markup=admin_panel(is_programmer(m.from_user.id)))
    try:
        note = f"الادارة عملتلك بوت @{me.get('username')} وهو شغال."
        if forever:
            note += "\nبوتك مدفوع دائم."
        elif exp:
            note += f"\nاشتراكك المدفوع {days} يوم وينتهي: {fmt_time(exp)}"
        await c.send_message(owner, note, reply_markup=user_panel(owner))
    except Exception:
        pass


@route("حذف بوت", admin=True)
async def ask_del_bot(c, m):
    set_state(m.from_user.id, "adm_act", action="del_bot")
    await m.reply("- ابعت توكن البوت او معرفه :", reply_markup=cancel_kb())


@route("تفعيل الصانع", "تعطيل الاشتراك", admin=True)
async def maker_on(c, m):
    # «تعطيل الاشتراك» (زرار قديم لسه ظاهر عند بعض الادمنز) = نفس تفعيل الصانع
    db.put("maker_enabled", "1")
    if db.mode() != "free":
        db.put("mode", "free")                 # المصنع على الوضع المجاني دايما؛ المفتاح الوحيد هو تفعيل/تعطيل الصانع
        asyncio.create_task(asyncio.to_thread(runner.enforce_all))
    await m.reply("تم تفعيل الوضع المجاني ⚡")


@route("تعطيل الصانع", "تفعيل الاشتراك", admin=True)
async def maker_off(c, m):
    # «تفعيل الاشتراك» (زرار قديم) = نفس تعطيل الصانع
    db.put("maker_enabled", "0")
    await m.reply("تم تفعيل الوضع المدفوع ⚡")


@route("تفعيل الاشتراك الاجباري", admin=True)
async def fsub_ask(c, m):
    ch = (db.get("force_sub_channel") or "").strip()
    if ch:
        db.put("force_sub_enabled", "1")
        scope = "المدفوعة" if db.get("force_sub_scope", "free") == "paid" else "المجانية"
        _ok, note = await _fsub_factory_access(c, ch)
        await m.reply(f"تم تفعيل الاشتراك الاجباري في {ch} على البوتات {scope} فقط.\n"
                      "التحقق مربوط بالمصنع؛ أضف بوت المصنع نفسه مشرفًا في القناة مرة واحدة فقط. لا تحتاج لترقية البوتات الفرعية.\n" + note,
                      reply_markup=links_panel())
        return asyncio.create_task(asyncio.to_thread(runner.sync_force_sub))
    set_state(m.from_user.id, "adm_act", action="fsub_on")
    await m.reply("- مفيش قناة اشتراك اجباري متضافة. ابعت يوزر القناة (مثال: @channel) :", reply_markup=cancel_kb())


@route("اضافة قناة الاشتراك الاجباري", admin=True)
async def fsub_add(c, m):
    set_state(m.from_user.id, "adm_act", action="fsub_on")
    await m.reply("- ابعت يوزر قناة الاشتراك الاجباري (مثال: @channel). التطبيق هيكون على الخطة المحددة من الزرين.\n"
                  "التحقق يتم ببوت المصنع؛ أضف بوت المصنع نفسه مشرفًا في القناة مرة واحدة فقط.",
                  reply_markup=cancel_kb())


@route("تطبيق الاشتراك على المجاني", "تطبيق الاشتراك على المجاني ✅", admin=True)
async def fsub_scope_free(c, m):
    db.put("force_sub_scope", "free")
    asyncio.create_task(asyncio.to_thread(runner.sync_force_sub))
    await m.reply("تم اختيار تطبيق الاشتراك الإجباري على البوتات المجانية. تقدر تختار المدفوعة من الزر المجاور.",
                  reply_markup=links_panel())


@route("تطبيق الاشتراك على المدفوع", "تطبيق الاشتراك على المدفوع ✅", admin=True)
async def fsub_scope_paid(c, m):
    db.put("force_sub_scope", "paid")
    asyncio.create_task(asyncio.to_thread(runner.sync_force_sub))
    await m.reply("تم اختيار تطبيق الاشتراك الإجباري على البوتات المدفوعة. تقدر تختار المجانية من الزر المجاور.",
                  reply_markup=links_panel())


@route("مسح قناة الاشتراك الاجباري", admin=True)
async def fsub_clear(c, m):
    db.put("force_sub_enabled", "0")
    db.put("force_sub_channel", "")
    await m.reply("تم مسح قناة الاشتراك الاجباري وتعطيله.")
    asyncio.create_task(asyncio.to_thread(runner.sync_force_sub))


@route("تعطيل الاشتراك الاجباري", admin=True)
async def fsub_off(c, m):
    db.put("force_sub_enabled", "0")
    await m.reply("تم تعطيل الاشتراك الاجباري (القناة محفوظة وتقدر تفعله تاني).")
    asyncio.create_task(asyncio.to_thread(runner.sync_force_sub))


# ---- استخراج جلسه الحساب برقم الهاتف
SESS_ACC = "جلسه حساب — تسجيل برقم الهاتف"
SESS_SITE = "جلسه حساب—عبر الموقع"
SESS_SITE_URL = "https://elnqyb.shop/telegram/session"


@route("استخراج جلسه", "• استخراج جلسه •")
async def session_menu(c, m):
    from ..app import kb, CANCEL
    await m.reply("- اختار نوع الجلسة :", reply_markup=kb([[SESS_ACC], [SESS_SITE], [CANCEL]]))


@route(SESS_SITE)
async def session_site(c, m):
    await m.reply(f"يمكنك استخراج جلسه من هذا الموقع\n\n{SESS_SITE_URL}", disable_web_page_preview=True)


@route(SESS_ACC)
async def session_acc(c, m):
    set_state(m.from_user.id, "sess_phone")
    await m.reply("« ابعت رقم الحساب المساعد مع كود الدولة (مثال: +201234567890)\n"
                  "« استخدم حساب احتياطي مش حسابك الاساسي\n"
                  "« للالغاء اكتب: الغاء", reply_markup=cancel_kb())


async def _back(m):
    await m.reply("- تم .", reply_markup=user_panel(m.from_user.id))


@state_handler("sess_bot_token")
async def sess_bot_token(c, m, data):
    from pyrogram import Client
    tok = (m.text or "").strip()
    clear_state(m.from_user.id)
    wait = await m.reply("جاري تسجيل الدخول ...")
    try:
        cl = Client("tmp_bot_sess", api_id=config.API_ID, api_hash=config.API_HASH, bot_token=tok, in_memory=True)
        await cl.start()
        s = await cl.export_session_string()
        await cl.stop()
        await wait.edit_text(f"جلسة البوت:\n\n`{s}`")
    except Exception as e:
        await wait.edit_text(f"فشل استخراج الجلسة: {e}")
    await _back(m)


@state_handler("sess_phone")
async def sess_phone(c, m, data):
    from pyrogram import Client
    phone = phonelogin.normalize_phone(m.text or "")    # اي دولة؛ 01xxxxxxxxx المصري بيتحول +20 تلقائي
    wait = await m.reply("جاري ارسال كود التفعيل ...")
    try:
        cl = Client("tmp_acc_sess", api_id=config.API_ID, api_hash=config.API_HASH, in_memory=True)
        await cl.connect()
        sent = await cl.send_code(phone)
        set_state(m.from_user.id, "sess_code", phone=phone, hash=sent.phone_code_hash, client=cl)
        await wait.edit_text("« تم إرسال الكود، ابعت الكود اللي وصلك.")
    except Exception as e:
        clear_state(m.from_user.id)
        await wait.edit_text(f"تعذر ارسال الكود: {e}")
        await _back(m)


@state_handler("sess_code")
async def sess_code(c, m, data):
    from pyrogram.errors import SessionPasswordNeeded
    cl = data["client"]
    if phonelogin.is_resend(m.text):
        try:
            sent = await phonelogin.resend(cl, data["phone"], data["hash"])
            set_state(m.from_user.id, "sess_code", phone=data["phone"], hash=sent.phone_code_hash, client=cl)
            how, has_next = phonelogin.describe_sent(sent)
            return await m.reply("- أعدت الإرسال. " + how + phonelogin.resend_hint(has_next))
        except Exception as e:
            return await m.reply(f"- تعذر إعادة الإرسال: {type(e).__name__}. انتظر دقيقتين وجرب تاني.")
    code = (m.text or "").strip().replace(" ", "")
    wait = await m.reply("جاري التحقق ...")
    try:
        await cl.sign_in(data["phone"], data["hash"], code)
        s = await cl.export_session_string()
        await cl.disconnect()
        clear_state(m.from_user.id)
        await wait.edit_text(f"جلسة الحساب:\n\n`{s}`")
        await _back(m)
    except SessionPasswordNeeded:
        set_state(m.from_user.id, "sess_pass", **data)
        await wait.edit_text("- الحساب عليه تحقق بخطوتين، ابعت الباسورد :")
    except Exception as e:
        clear_state(m.from_user.id)
        try:
            await cl.disconnect()
        except Exception:
            pass
        await wait.edit_text(f"كود غلط او خطأ: {e}")
        await _back(m)


@state_handler("sess_pass")
async def sess_pass(c, m, data):
    cl = data["client"]
    pw = (m.text or "").strip()
    wait = await m.reply("جاري التحقق ...")
    try:
        await cl.check_password(pw)
        s = await cl.export_session_string()
        await cl.disconnect()
        clear_state(m.from_user.id)
        await wait.edit_text(f"جلسة الحساب:\n\n`{s}`")
    except Exception as e:
        clear_state(m.from_user.id)
        try:
            await cl.disconnect()
        except Exception:
            pass
        await wait.edit_text(f"باسورد غلط او خطأ: {e}")
    await _back(m)


# ============================================================ مجموعة 4: احصائيات واذاعة
def _child_chat_ids(b):
    """Read private-user and enabled-chat IDs from this child bot's isolated Redis sets."""
    from .broadcast import _connect
    bot_id = int(b["bot_id"])
    token_id = str(b["token"]).split(":", 1)[0]
    routes = {
        f"bot:{bot_id}:{token_id}:UsersList": "users",
        f"bot:{bot_id}:enablelist:{token_id}": "chats",
        # Old token-specific keys are safe to associate with exactly this bot.
        f"{token_id}:UsersList": "users",
        f"enablelist:{token_id}": "chats",
    }
    result = {"users": set(), "chats": set()}
    conn = _connect()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT key, member FROM redis_sets WHERE key = ANY(%s)", (list(routes),))
            for key, member in cur.fetchall():
                try:
                    result[routes[key]].add(int(member))
                except (KeyError, TypeError, ValueError):
                    continue
    finally:
        conn.close()
    return result


def _inspect_child_chats(b):
    """Count private users and resolve enabled group/channel titles and existing direct links."""
    import concurrent.futures
    import requests
    ids = _child_chat_ids(b)
    token = b["token"]

    def resolve(chat_id):
        try:
            response = requests.post(
                f"https://api.telegram.org/bot{token}/getChat",
                json={"chat_id": chat_id}, timeout=8)
            payload = response.json()
            if not payload.get("ok"):
                return {"id": chat_id, "type": "unknown", "title": str(chat_id), "link": None, "public": False}
            chat = payload["result"]
            kind = chat.get("type", "unknown")
            username = chat.get("username") or next(iter(chat.get("active_usernames") or []), None)
            link = f"https://t.me/{username}" if username else chat.get("invite_link")
            title = chat.get("title") or chat.get("first_name") or str(chat_id)
            title = " ".join(str(title).split())[:100]
            return {"id": chat_id, "type": kind, "title": title, "link": link, "public": bool(username)}
        except Exception:
            return {"id": chat_id, "type": "unknown", "title": str(chat_id), "link": None, "public": False}

    chats = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        for item in pool.map(resolve, sorted(ids["chats"])):
            chats.append(item)
    groups = [x for x in chats if x["type"] in ("group", "supergroup")]
    channels = [x for x in chats if x["type"] == "channel"]
    unknown = [x for x in chats if x["type"] not in ("group", "supergroup", "channel")]
    return {"users": len(ids["users"]), "groups": groups, "channels": channels, "unknown": unknown}


def _chat_report(bot_username, stats, limit=3500):
    """تقرير محادثات البوت مترتب: القنوات (عامة ثم خاصة) ← المجموعات (عامة ثم خاصة) ← المستخدمين ← غير المعروفة.
    كل عنصر: رقم + الاسم (هو نفسه اللينك المباشر) من غير ما الرابط يتكرر تحته. بيرجع قايمة رسائل HTML (كل رسالة أقل من limit)."""
    import html

    def split(items):
        key = lambda x: (x["title"] or "").casefold()
        return (sorted([x for x in items if x.get("public")], key=key),
                sorted([x for x in items if not x.get("public")], key=key))

    ch_pub, ch_priv = split(stats["channels"])
    gr_pub, gr_priv = split(stats["groups"])
    unknown = sorted(stats["unknown"], key=lambda x: str(x["id"]))

    def item(i, x):
        name = html.escape(x["title"] or str(x["id"]))
        if x.get("link"):
            link = html.escape(x["link"], quote=True)
            return f'{i}. <a href="{link}">{name}</a>'
        return f"{i}. {name}\n    ID: <code>{x['id']}</code> • لا يوجد رابط متاح"

    def section(title, items, render=item):
        head = f"<b>{title} ({len(items)})</b>"
        if not items:
            return [head + "\n- لا يوجد"]
        blocks = [render(i, x) for i, x in enumerate(items, 1)]
        blocks[0] = head + "\n" + blocks[0]          # العنوان ما يفضلش لوحده في آخر رسالة
        return blocks

    summary = (f"<b>إحصائيات @{html.escape(str(bot_username or ''))}</b>\n\n"
               f"• القنوات : {len(ch_pub) + len(ch_priv)} (عامة {len(ch_pub)} • خاصة {len(ch_priv)})\n"
               f"• المجموعات : {len(gr_pub) + len(gr_priv)} (عامة {len(gr_pub)} • خاصة {len(gr_priv)})\n"
               f"• المستخدمون (الخاص) : {stats['users']}")
    if unknown:
        summary += f"\n• غير معروفة : {len(unknown)}"
    blocks = [summary]
    blocks += section("القنوات العامة", ch_pub)
    blocks += section("القنوات الخاصة", ch_priv)
    blocks += section("المجموعات العامة", gr_pub)
    blocks += section("المجموعات الخاصة", gr_priv)
    blocks.append(f"<b>المستخدمون (الخاص)</b>\n- العدد المسجل : {stats['users']}")
    if unknown:
        blocks += section("محادثات غير معروفة (البوت غادرها او مالوش صلاحية)", unknown,
                          lambda i, x: f"{i}. <code>{x['id']}</code>")
    chunks, current = [], ""
    for block in blocks:
        candidate = (current + "\n\n" + block) if current else block
        if len(candidate) > limit and current:
            chunks.append(current)
            current = block
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks


def _bot_admin_kb(b, show_tok=False):
    bid = b["bot_id"]
    return ikb([[("تشغيل", f"bot:start:{bid}"), ("ايقاف", f"bot:stop:{bid}")],
                [("ريستارت", f"bot:restart:{bid}"), ("سجل", f"bot:log:{bid}")],
                [(("الغاء حظر" if b.get("banned") else "حظر"), f"ab2:ban:{bid}"),
                 (("الغاء الحماية" if b.get("protected") else "حماية"), f"ab2:prot:{bid}")],
                [(("الغاء الدفع القسري" if b.get("force_paid") else "دفع قسري"), f"ab2:fp:{bid}")],
                [(("اخفاء التوكن" if show_tok else "التوكن"), f"ab2:{'view' if show_tok else 'tok'}:{bid}")],
                [("إحصائيات وروابط المحادثات", f"ab2:chats:{bid}")],
                [("حذف", f"bot:del:{bid}"), ("رجوع للقائمة", f"ab2:list:{_bot_kind(b)}:0")]])


def panel_text(b, extra=None, show_tok=False):
    """نص لوحة البوت (HTML) — بيتعدّل في نفس الرسالة بدل ما يتبعت جديد"""
    import html
    t = (f"@{html.escape(b['username'] or '')}\n- المالك : {b['owner_id']}\n- الحالة : {_state(b)}")
    if show_tok:
        t += f"\n- التوكن : <code>{html.escape(b['token'])}</code>"
    if extra:
        t += f"\n\n{extra}"
    return t


async def show_panel(q, bid, extra=None, show_tok=False):
    """يعدّل رسالة الكولباك نفسها للوحة البوت"""
    from pyrogram.enums import ParseMode
    b = db.bot(bid)
    if not b:
        return await q.message.edit_text("البوت ده مش موجود.")
    try:
        await q.message.edit_text(panel_text(b, extra, show_tok), reply_markup=_bot_admin_kb(b, show_tok),
                                  parse_mode=ParseMode.HTML)
    except Exception as e:
        if "MESSAGE_NOT_MODIFIED" not in str(e).upper():
            print(f"show_panel: {type(e).__name__}: {e}", flush=True)


BOTS_PAGE = 20
BOT_KINDS = {"paid": "البوتات المدفوعة", "free": "البوتات المجانية"}


def _paid_owners():
    """اصحاب الاشتراك المدفوع (فعال او منتهي): owner_id -> وقت الانتهاء.
    المنتهي بيفضل في قايمة المدفوع (بيظهر عليه منتهي الاشتراك) زي ما المصنع بيعامله في runner."""
    return {r["user_id"]: r["expires_at"] or 0 for r in db.q("SELECT user_id, expires_at FROM subs WHERE plan='paid'")}


def _bot_kind(b, paid=None):
    """'paid' = دفع قسري (دائم) او صاحبه عنده اشتراك مدفوع، وغير كده 'free'"""
    if b.get("force_paid"):
        return "paid"
    paid = _paid_owners() if paid is None else paid
    return "paid" if b["owner_id"] in paid else "free"


def _bot_button_text(b, kind, paid):
    text = f"@{b['username']} — {_state(b)}"
    if kind == "paid":
        if b.get("force_paid"):
            text += " — دائم"
        elif paid.get(b["owner_id"], 0) > time.time():
            text += f" — {days_left(paid[b['owner_id']])} يوم"
    return text


def _bots_page(kind, page=0):
    """قايمة البوتات المصنوعة (مدفوع او مجاني) بصفحات، كل بوت زر بيفتح لوحته"""
    paid = _paid_owners()
    bots = [b for b in db.q("SELECT * FROM bots WHERE status NOT IN ('deleted','invalid') ORDER BY created DESC")
            if _bot_kind(b, paid) == kind]
    pages = max(1, -(-len(bots) // BOTS_PAGE))
    page = min(max(int(page), 0), pages - 1)
    rows = [[(_bot_button_text(b, kind, paid), f"ab2o:{b['bot_id']}")]
            for b in bots[page * BOTS_PAGE:(page + 1) * BOTS_PAGE]]
    nav = []
    if page > 0:
        nav.append(("◀ السابق", f"ab2:list:{kind}:{page - 1}"))
    if page < pages - 1:
        nav.append(("التالي ▶", f"ab2:list:{kind}:{page + 1}"))
    if nav:
        rows.append(nav)
    text = (f"{BOT_KINDS[kind]}: {len(bots)}\n- شغالة الان : {runner.running_count()} / {config.MAX_RUNNING_BOTS}"
            + (f"\n- صفحة {page + 1} / {pages}" if pages > 1 else "")
            + ("" if bots else "\n\n- مفيش بوتات ."))
    return text, (ikb(rows) if rows else None)


@route("البوتات المدفوعة", admin=True)
async def paid_bots(c, m):
    text, kbd = _bots_page("paid")
    await m.reply(text, reply_markup=kbd)


@route("البوتات المجانية", admin=True)
async def free_bots(c, m):
    text, kbd = _bots_page("free")
    await m.reply(text, reply_markup=kbd)


@app.on_callback_query(filters.regex(r"^ab2:list(?::(paid|free):(\d+))?$"))
async def back_to_list(c, q):
    if not is_admin(q.from_user.id):
        return await q.answer("للادارة فقط", show_alert=True)
    kind, page = q.matches[0].group(1) or "paid", int(q.matches[0].group(2) or 0)
    text, kbd = _bots_page(kind, page)
    await q.answer()
    try:
        await q.message.edit_text(text, reply_markup=kbd)
    except Exception as e:
        if "MESSAGE_NOT_MODIFIED" not in str(e).upper():
            print(f"bots list: {type(e).__name__}: {e}", flush=True)


@app.on_callback_query(filters.regex(r"^ab2o:(\d+)$"))
async def open_bot_admin(c, q):
    if not is_admin(q.from_user.id):
        return await q.answer("للادارة فقط", show_alert=True)
    await q.answer()
    await show_panel(q, int(q.matches[0].group(1)))


@app.on_callback_query(filters.regex(r"^ab2:chats:(\d+)$"))
async def inspect_bot_chats(c, q):
    if not is_admin(q.from_user.id):
        return await q.answer("للادارة فقط", show_alert=True)
    bid = int(q.matches[0].group(1))
    b = db.bot(bid)
    if not b:
        return await q.answer("البوت مش موجود", show_alert=True)
    await q.answer("جاري فحص محادثات البوت...")
    try:
        stats = await asyncio.to_thread(_inspect_child_chats, b)
    except Exception as exc:
        print(f"inspect_bot_chats: {type(exc).__name__}: {exc}", flush=True)
        return await q.message.reply_text("تعذر قراءة بيانات محادثات البوت من قاعدة البيانات.")

    from pyrogram.enums import ParseMode
    for chunk in _chat_report(b["username"], stats):
        await q.message.reply_text(chunk, parse_mode=ParseMode.HTML, disable_web_page_preview=True)


@app.on_callback_query(filters.regex(r"^ab2:(ban|prot|fp|tok|view):(\d+)$"))
async def toggle_bot_flag(c, q):
    if not is_admin(q.from_user.id):
        return await q.answer("للادارة فقط", show_alert=True)
    act, bid = q.matches[0].group(1), int(q.matches[0].group(2))
    b = db.bot(bid)
    if not b:
        return await q.answer("البوت مش موجود", show_alert=True)
    if act in ("tok", "view"):
        await q.answer()
        return await show_panel(q, bid, show_tok=(act == "tok"))
    col = {"ban": "banned", "prot": "protected", "fp": "force_paid"}[act]
    new = 0 if b.get(col) else 1
    if col == "banned":
        if new:
            await asyncio.to_thread(runner.purge_banned, bid)        # حظر = مسح كل بيانات البوت
        elif not b.get("token"):
            await asyncio.to_thread(runner.delete, bid)               # مفيش توكن محفوظ: صاحبه يبعت التوكن من جديد
            await q.answer("اتشال الحظر. صاحب البوت لازم يبعت التوكن من جديد", show_alert=True)
            return await q.message.edit_text("تم فك الحظر. بيانات البوت اتمسحت وقت الحظر، صاحبه يبعت التوكن للمصنع من جديد.")
        else:
            db.x("UPDATE bots SET banned=0 WHERE bot_id=?", (bid,))
            await asyncio.to_thread(runner.start, bid)
    else:
        db.x(f"UPDATE bots SET {col}=? WHERE bot_id=?", (new, bid))
    await q.answer("تم")
    await show_panel(q, bid)


@route("توجه عام", admin=True)
async def fwd_all(c, m):
    set_state(m.from_user.id, "adm_fwd_all")
    await m.reply("- ابعت الرسالة اللي عايز توجهها (forward) لكل المستخدمين :", reply_markup=cancel_kb())


@state_handler("adm_fwd_all")
async def do_fwd_all(c, m, data):
    clear_state(m.from_user.id)
    users = [u["id"] for u in db.q("SELECT id FROM users WHERE banned=0")]
    await m.reply(f"- بدأ التوجيه لـ {len(users)} مستخدم ...", reply_markup=admin_panel())

    async def run():
        ok = 0
        for uid in users:
            try:
                await m.forward(uid)
                ok += 1
            except Exception as e:
                from .blocked_users import forget_if_blocked
                forget_if_blocked(uid, e)      # حظر المصنع = يتشال من القايمة
            await asyncio.sleep(0.07)
        await c.send_message(m.from_user.id, f"خلص التوجيه: وصل لـ {ok} من {len(users)}")
    asyncio.create_task(run())


@route("اذاعة عام", admin=True)
async def bc_all(c, m):
    set_state(m.from_user.id, "adm_bc_all")
    await m.reply("- ارسل رسالة الاذاعة (نص/صورة...) :", reply_markup=cancel_kb())


@state_handler("adm_bc_all")
async def do_bc_all(c, m, data):
    clear_state(m.from_user.id)
    users = [u["id"] for u in db.q("SELECT id FROM users WHERE banned=0")]
    await m.reply(f"- بدأت الاذاعة لـ {len(users)} مستخدم ...", reply_markup=admin_panel())

    async def run():
        ok = 0
        for uid in users:
            try:
                await formatcopy.copy(c, m, uid)
                ok += 1
            except Exception as e:
                from .blocked_users import forget_if_blocked
                forget_if_blocked(uid, e)      # حظر المصنع = يتشال من القايمة
            await asyncio.sleep(0.07)
        await c.send_message(m.from_user.id, f"خلصت الاذاعة: وصلت لـ {ok} من {len(users)}")
    asyncio.create_task(run())


@route("اذاعة عام بجميع البوتات", admin=True)
async def bc_owners(c, m):
    set_state(m.from_user.id, "adm_bc_owners")
    await m.reply("- ابعت رسالة نصية أو صورة/ملف/صوت/فيديو؛ هتتبعت لمستخدمي ومجموعات كل البوتات النشطة :", reply_markup=cancel_kb())


@state_handler("adm_bc_owners")
async def do_bc_owners(c, m, data):
    clear_state(m.from_user.id)
    await m.reply("- بدأت الإذاعة لمستخدمي ومجموعات البوتات النشطة ...", reply_markup=admin_panel())

    async def run():
        try:
            from .broadcast import broadcast_from_factory
            sent, failed, bot_count, error = await broadcast_from_factory(c, m)
            if error:
                report = error
            else:
                report = (f"اكتملت الإذاعة عبر {bot_count} بوت نشط.\n"
                          f"وصلت إلى: {sent}\nتعذر الإرسال إلى: {failed}")
            await c.send_message(m.from_user.id, report)
        except Exception as e:
            await c.send_message(m.from_user.id, f"فشلت الإذاعة بسبب خطأ داخلي: {type(e).__name__}: {str(e)[:180]}")
    asyncio.create_task(run())


@route("اذاعه للمطورين", admin=True)
async def bc_devs(c, m):
    set_state(m.from_user.id, "adm_bc_devs")
    await m.reply("- ارسل الرسالة اللي هتتبعت لمطورين المصنع :", reply_markup=cancel_kb())


@state_handler("adm_bc_devs")
async def do_bc_devs(c, m, data):
    clear_state(m.from_user.id)
    targets = db.admin_ids() - {m.from_user.id}
    await m.reply(f"- بدأت الاذاعة لـ {len(targets)} مطور ...", reply_markup=admin_panel())
    ok = 0
    for uid in targets:
        try:
            await formatcopy.copy(c, m, uid)
            ok += 1
        except Exception:
            pass
    await m.reply(f"خلصت: وصلت لـ {ok} من {len(targets)}")


@route("تنظيف التخزين", admin=True)
async def clean_storage(c, m):
    import os, shutil
    wait = await m.reply("جاري تنظيف تخزين البوتات المحذوفة ...")
    live = {str(r["bot_id"]) for r in db.q("SELECT bot_id FROM bots WHERE status!='deleted'")}
    def _sweep():                      # مسح المجلدات على خيط جانبي عشان الـevent loop (كل ردود المصنع) ما يتجمدش
        n = 0
        if os.path.isdir(config.INSTANCES_DIR):
            for d in os.listdir(config.INSTANCES_DIR):
                if d not in live:
                    shutil.rmtree(os.path.join(config.INSTANCES_DIR, d), ignore_errors=True)
                    n += 1
        return n
    n = await asyncio.to_thread(_sweep)
    await wait.edit_text(f"اتنظف {n} مجلد بيانات مش ليه بوت موجود.")


@route("التحقق من البوتات", admin=True)
async def check_bots(c, m):
    from .. import startcheck
    bots = db.q("SELECT * FROM bots WHERE status!='deleted'")
    if not bots:
        return await m.reply("- مفيش بوتات .")
    down = [b for b in bots if b["status"] in ("active", "crashed") and not runner.is_running(b["bot_id"])]
    run = sum(1 for b in bots if runner.is_running(b["bot_id"]))
    t = (f"- اجمالي البوتات : {len(bots)}\n- شغالة فعلا : {run}\n- واقفة (نشطة/متوقفة بخطأ) : {len(down)}"
         "\n\nلإحصائيات الخاص والمجموعات والقنوات وروابطها: افتح (البوتات المصنوعة) ثم اختر البوت واضغط (إحصائيات وروابط المحادثات).")
    for b in down[:8]:
        raw = runner.tail_log(b["bot_id"], 40)
        err = startcheck.friendly_text(raw) if raw.strip() else "مفيش سجل"
        t += f"\n\n@{b['username']} ({b['status']}):\n{err}"
    if len(down) > 8:
        t += f"\n\n... و{len(down) - 8} بوت تاني"
    await m.reply(t[:3900])


# ============================================================ معالج عام لحالات (adm_act) + (adm_bot/user ban)
@state_handler("adm_act")
async def do_adm_act(c, m, data):
    uid = m.from_user.id
    act = data["action"]
    txt = (m.text or "").strip()

    def need_bot():
        b = db.find_bot(txt)
        return b

    if act == "ban_bot":
        b = need_bot()
        if not b:
            return await m.reply("- مفيش بوت بالتوكن/المعرف ده.")
        await asyncio.to_thread(runner.purge_banned, b["bot_id"])
        await m.reply(f"تم حظر @{b['username']} ومسح كل بياناته من المصنع.")
    elif act == "unban_bot":
        b = need_bot()
        if not b:
            return await m.reply("- مفيش بوت بالتوكن/المعرف ده.")
        if not b.get("token"):
            await asyncio.to_thread(runner.delete, b["bot_id"])
            return await m.reply(f"تم فك حظر @{b['username']}. بياناته اتمسحت وقت الحظر، صاحبه يبعت التوكن للمصنع من جديد.")
        db.x("UPDATE bots SET banned=0, status='expired' WHERE bot_id=?", (b["bot_id"],))
        await asyncio.to_thread(runner.enforce_user, b["owner_id"])
        await m.reply(f"تم فك حظر @{b['username']}.")
    elif act == "ban_user":
        try:
            u = int(txt)
        except Exception:
            return await m.reply("- ابعت ايدي رقمي.")
        if is_admin(u):
            return await m.reply("- مينفعش تحظر مطور/مبرمج.")
        n = await asyncio.to_thread(runner.purge_user, u)
        await m.reply(f"تم حظر {u} وحذف {n} بوت بكل بياناتهم. (محفوظ بس ايدي المحظور عشان الحظر يفضل شغال)")
    elif act == "unban_user":
        try:
            u = int(txt)
        except Exception:
            return await m.reply("- ابعت ايدي رقمي.")
        db.x("UPDATE users SET banned=0 WHERE id=?", (u,))
        db.x("UPDATE bots SET status='expired' WHERE owner_id=? AND status='suspended'", (u,))
        await asyncio.to_thread(runner.enforce_user, u)
        await m.reply(f"تم فك حظر {u}.")
    elif act == "add_dev":
        try:
            u = int(txt)
        except Exception:
            return await m.reply("- ابعت ايدي رقمي.")
        db.add_dev(u)
        restarted, failed = await asyncio.to_thread(runner.refresh_active)
        await m.reply(f"{u} بقى مطور مصنع، وهيقدر يتحكم في مجموعات البوتات المصنوعة.\n"
                      f"تم تحديث {restarted} بوت شغال" + (f"، وفشل تحديث {failed}" if failed else "."))
        try:
            await c.send_message(u, "الادارة رفّعتك مطور، ابعت /start وهتلاقي لوحة المصنع.")
        except Exception:
            pass
    elif act == "del_dev":
        try:
            u = int(txt)
        except Exception:
            return await m.reply("- ابعت ايدي رقمي.")
        db.remove_dev(u)
        restarted, failed = await asyncio.to_thread(runner.refresh_active)
        await m.reply(f"تم تنزيل {u} من مطوري المصنع وإلغاء صلاحياته في بوتات المصنع.\n"
                      f"تم تحديث {restarted} بوت شغال" + (f"، وفشل تحديث {failed}" if failed else "."))
    elif act == "install_limit":
        if not txt.isdigit():
            return await m.reply("- ابعت رقم.")
        db.put("install_limit", txt)
        await m.reply(f"الحد الاقصى للبوتات بقى {txt if txt != '0' else 'بلا حد (حسب الباقة)'}.")
    elif act == "force_paid_on":
        b = need_bot()
        if not b:
            return await m.reply("- مفيش بوت بالتوكن/المعرف ده.")
        db.x("UPDATE bots SET force_paid=1 WHERE bot_id=?", (b["bot_id"],))
        await asyncio.to_thread(runner.restart, b["bot_id"])
        await m.reply(f"@{b['username']} بقى شغال دايما حتى من غير اشتراك.")
    elif act == "force_paid_off":
        b = need_bot()
        if not b:
            return await m.reply("- مفيش بوت بالتوكن/المعرف ده.")
        db.x("UPDATE bots SET force_paid=0 WHERE bot_id=?", (b["bot_id"],))
        await asyncio.to_thread(runner.enforce_user, b["owner_id"])
        await m.reply(f"@{b['username']} رجع تابع لاشتراك صاحبه.")
    elif act == "stop_bot":
        b = need_bot()
        if not b:
            return await m.reply("- مفيش بوت بالتوكن/المعرف ده.")
        await asyncio.to_thread(runner.stop, b["bot_id"], "stopped")
        await m.reply(f"تم ايقاف @{b['username']}.")
    elif act == "restart_bot":
        b = need_bot()
        if not b:
            return await m.reply("- مفيش بوت بالتوكن/المعرف ده.")
        ok, why = await asyncio.to_thread(runner.restart, b["bot_id"])
        await m.reply(f"{'تم تحديث' if ok else 'تعذر: ' + why} @{b['username']}.")
    elif act == "protect_toggle":
        b = need_bot()
        if not b:
            return await m.reply("- مفيش بوت بالتوكن/المعرف ده.")
        new = 0 if b.get("protected") else 1
        db.x("UPDATE bots SET protected=? WHERE bot_id=?", (new, b["bot_id"]))
        await m.reply(f"{'تم تفعيل الحماية' if new else 'تم الغاء الحماية'} على @{b['username']}.")
    elif act == "del_bot":
        b = need_bot()
        if not b:
            return await m.reply("- مفيش بوت بالتوكن/المعرف ده.")
        await asyncio.to_thread(runner.delete, b["bot_id"])
        db.x("UPDATE bots SET status='deleted' WHERE bot_id=?", (b["bot_id"],))
        await m.reply(f"تم حذف @{b['username']}.")
    elif act == "fsub_on":
        ch = txt if txt.startswith("@") or txt.startswith("http") or txt.startswith("-100") else f"@{txt}"
        if not _fsub_proxy.normalize_channel(ch):
            # Keep the state so the programmer can simply send a valid channel instead.
            return await m.reply("- " + BAD_FSUB_CHANNEL + "\nابعت القناة تاني او اضغط الغاء.")
        db.put("force_sub_enabled", "1")
        db.put("force_sub_channel", ch)
        scope = "المدفوعة" if db.get("force_sub_scope", "free") == "paid" else "المجانية"
        _ok, note = await _fsub_factory_access(c, ch)
        await m.reply(f"تم تفعيل الاشتراك الاجباري في {ch} على البوتات {scope} فقط.\n"
                      "التحقق مربوط بالمصنع؛ أضف بوت المصنع نفسه مشرفًا في القناة مرة واحدة فقط. لا تحتاج لترقية البوتات الفرعية.\n" + note,
                      reply_markup=links_panel())
        asyncio.create_task(asyncio.to_thread(runner.sync_force_sub))
    clear_state(uid)
