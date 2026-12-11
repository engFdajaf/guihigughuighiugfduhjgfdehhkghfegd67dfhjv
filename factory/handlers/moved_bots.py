# -*- coding: utf-8 -*-
"""فحص البوتات اللي صحابها نقلوها لمصنع تاني (او الغوا التوكن) ومسح بياناتها بعد تأكيدك.

الامر: «فحص البوتات المنقولة» (للمبرمج والمطورين).

بيسأل تيليجرام عن كل بوت بتوكنه:
  - getMe رجّع 401/404  -> التوكن اتلغى او البوت اتمسح (مابقاش ينفع عندك).
  - getWebhookInfo فيه ويب هوك مفعل -> البوت شغال على نظام تاني (المصنع بتاعك مابيستخدمش ويب هوك).
  - تعذر الفحص (شبكة / حد معدل) -> مابيتحسبش مرشح ومايتحذفش.

المعاينة بتعرض القايمة من غير حذف. الحذف بعد زر التأكيد وبيعيد الفحص قبل ما يمسح. البوتات المدفوعة/الدائمة/المحمية
مابتتحذفش من هنا (بتتعرض بس عشان تراجعها بنفسك). الحذف = نفس حذف المصنع: بيوقف البوت ويمسح كل بياناته.

ملحوظة: لو التوكن لسه شغال وبوت تاني على مصنع مختلف بيستخدمه بجلسة عادية (بدون ويب هوك)، تيليجرام ما بيفرقش،
فمش هيتعرف هنا. دول بتحذفهم بالامر الموجود «حظر بوت» او «حذف بوت» بيوزر البوت.
"""
import asyncio
import json
import secrets
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from pyrogram import filters

from ..app import app, route, ikb, is_admin
from .. import db, runner

MOVED_PREVIEWS = {}
_PREVIEW_TTL = 600
_WORKERS = 8
_TIMEOUT = 8


def _tg(token, method):
    """(ok, data|None, http_code|None). مابيطبعش التوكن ومابيرميش استثناء."""
    url = f"https://api.telegram.org/bot{token}/{method}"
    try:
        with urllib.request.urlopen(url, timeout=_TIMEOUT) as resp:
            return True, json.loads(resp.read().decode("utf-8")), resp.status
    except urllib.error.HTTPError as exc:
        return False, None, exc.code
    except Exception:
        return False, None, None


def check_bot(token):
    """('ok'|'revoked'|'webhook'|'unknown', تفصيل)"""
    if not token:
        return "unknown", "مفيش توكن"
    ok, data, code = _tg(token, "getMe")
    if not ok:
        if code in (401, 404):
            return "revoked", "التوكن اتلغى او البوت اتمسح من تيليجرام"
        return "unknown", f"تعذر الفحص ({code or 'شبكة'})"
    ok, data, code = _tg(token, "getWebhookInfo")
    if not ok:
        if code in (401, 404):
            return "revoked", "التوكن اتلغى او البوت اتمسح من تيليجرام"
        return "unknown", f"تعذر فحص الويب هوك ({code or 'شبكة'})"
    url = str(((data or {}).get("result") or {}).get("url") or "").strip()
    if url:
        return "webhook", "ويب هوك مفعل: البوت شغال على نظام تاني"
    return "ok", ""


def _protected(b):
    return bool(b.get("force_paid") or b.get("protected"))


def _is_paid(b):
    try:
        plan = db.effective_plan(int(b["owner_id"]))
        return bool(plan and plan.get("id") == "paid")
    except Exception:
        return False


def _scan(bots):
    """يرجع [(bot, state, detail)] بالتوازي (٨ مرة واحدة)."""
    def one(b):
        state, detail = check_bot(str(b.get("token") or ""))
        return b, state, detail
    with ThreadPoolExecutor(max_workers=_WORKERS) as pool:
        return list(pool.map(one, bots))


def _split(results):
    deletable, review, unknown = [], [], 0
    for b, state, detail in results:
        if state == "unknown":
            unknown += 1
        elif state in ("revoked", "webhook"):
            (review if (_protected(b) or _is_paid(b)) else deletable).append((b, state, detail))
    return deletable, review, unknown


def _line(b, detail):
    return f"@{b.get('username') or 'بدون_يوزر'} [{b['bot_id']}] — {detail}"


@route("فحص البوتات المنقولة", admin=True)
async def moved_preview(c, m):
    wait = await m.reply("جاري فحص كل البوتات مع تيليجرام (من غير حذف)...")
    bots = db.q("SELECT * FROM bots WHERE status!='deleted' AND banned=0 ORDER BY created DESC")
    if not bots:
        return await wait.edit_text("مفيش بوتات للفحص.")
    try:
        results = await asyncio.to_thread(_scan, bots)
    except Exception as exc:
        print(f"moved_bots scan: {type(exc).__name__}", flush=True)
        return await wait.edit_text("تعذر الفحص دلوقتي؛ لم يتم حذف اي بوت.")
    deletable, review, unknown = _split(results)
    key = None
    if deletable:
        key = secrets.token_hex(4)
        MOVED_PREVIEWS[key] = {"uid": m.from_user.id, "ids": sorted(int(b["bot_id"]) for b, _s, _d in deletable),
                               "expires": time.time() + _PREVIEW_TTL}
    await wait.edit_text(
        "نتيجة فحص البوتات المنقولة — لم يُحذف اي بوت\n\n"
        f"- اجمالي البوتات المفحوصة: {len(results)}\n"
        f"- منقولة/ملغية (مرشحة للمسح): {len(deletable)}\n"
        f"- مدفوعة/دائمة/محمية محتاجة مراجعتك: {len(review)}\n"
        f"- تعذر فحصها (مش هتتمسح): {unknown}")
    for title, rows in (("مرشحة للمسح:", deletable), ("مدفوعة/دائمة/محمية — مش هتتمسح من هنا:", review)):
        if not rows:
            continue
        block = title + "\n"
        for b, _state, detail in rows:
            line = _line(b, detail)
            if len(block) + len(line) + 1 > 3500:
                await m.reply(block)
                block = ""
            block += line + "\n"
        await m.reply(block.rstrip())
    if not deletable:
        return await m.reply("مفيش بوتات مرشحة للمسح. اللي توكنه شغال ومفيهوش ويب هوك مش بيتعرف عليه تلقائي؛ "
                             "امسحه بالامر «حظر بوت» او «حذف بوت» بيوزره.")
    await m.reply(f"اضغط تأكيد لمسح {len(deletable)} بوت وكل بياناتهم:",
                  reply_markup=ikb([[(f"تأكيد مسح ({len(deletable)})", f"moved:confirm:{key}")],
                                    [("إلغاء", f"moved:cancel:{key}")]]))


@app.on_callback_query(filters.regex(r"^moved:(confirm|cancel):([a-f0-9]+)$"))
async def moved_confirm(c, q):
    if not is_admin(q.from_user.id):
        return await q.answer("للادارة فقط", show_alert=True)
    action, key = q.matches[0].group(1), q.matches[0].group(2)
    preview = MOVED_PREVIEWS.get(key)
    if not preview or preview["uid"] != q.from_user.id or preview["expires"] < time.time():
        MOVED_PREVIEWS.pop(key, None)
        return await q.answer("المعاينة انتهت؛ شغّل الفحص من جديد", show_alert=True)
    if action == "cancel":
        MOVED_PREVIEWS.pop(key, None)
        await q.answer("تم الإلغاء؛ لم يُحذف شيء")
        return await q.message.edit_reply_markup(None)
    await q.answer("أعيد الفحص قبل المسح...")
    MOVED_PREVIEWS.pop(key, None)
    ids = preview["ids"]
    bots = [b for b in (db.bot(i) for i in ids) if b and b.get("status") != "deleted"]
    try:
        results = await asyncio.to_thread(_scan, bots)
    except Exception as exc:
        print(f"moved_bots recheck: {type(exc).__name__}", flush=True)
        return await q.message.reply_text("تعذر إعادة الفحص؛ لم يتم حذف اي بوت. اعمل فحص جديد.")
    deletable, _review, _unknown = _split(results)
    deleted = 0
    for b, _state, _detail in deletable:      # بس اللي لسه مرشح بعد اعادة الفحص
        bid = int(b["bot_id"])
        try:
            await asyncio.to_thread(runner.delete, bid)
            db.x("UPDATE bots SET status='deleted' WHERE bot_id=?", (bid,))
            deleted += 1
        except Exception as exc:
            print(f"moved_bots delete {bid}: {type(exc).__name__}", flush=True)
    await q.message.edit_reply_markup(None)
    await q.message.reply_text(f"اكتمل المسح: اتمسح {deleted} من {len(ids)} بوت، "
                               "والباقي اتغيرت حالته او تعذر فحصه فاتساب زي ما هو.")
