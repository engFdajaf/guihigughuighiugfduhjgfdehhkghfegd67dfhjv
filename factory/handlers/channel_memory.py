# -*- coding: utf-8 -*-
"""المصنع يفتكر القنوات اللي هو مشرف/عضو فيها حتى بعد مسح فولدر data او رفع الملفات من جديد.

المشكلة: تيليجرام ما بيدّي البوت access_hash القناة الا لما يوصله تحديث منها (اضافة البوت، منشور جديد...).
الـ access_hash متخزن في ملف جلسة المصنع (data/factory_session.session)، فلما الملف يتمسح المصنع
مابقاش يعرف يقرا القناة برقمها (-100...) ويقول «لا يستطيع قراءة القناة» لحد ما تضيفه تاني.

الحل (من غير اي تغيير في الملفات المحمية):
1) كل قناة المصنع يشوفها (تحديث عضوية، منشور، تحقق ناجح) نحفظ الـ access_hash بتاعها في جدول الاعدادات
   (settings.chpeers) — وده بيتنسخ تلقائي على Postgres ويتسترجع مع باقي سجل المصنع.
2) أول ما المصنع يشتغل بنرجّع الـ hashes دي في كاش بايروجرام، ونتحقق تلقائي من قنوات الرمزيات/الصور
   وقناة الاشتراك الاجباري، ونبلّغ مبرمج السورس بالنتيجة. من غير ما حد يضيف البوت تاني.
3) لو القناة مش محفوظة: بنجرب GetChannels، وبعدها يوزر القناة العام عن طريق Bot API.
زر «فحص القنوات» للمبرمج يعيد الفحص في اي وقت.
"""
import asyncio
import json
import re
import threading
import time

from pyrogram import filters, raw, utils as pg_utils

from ..app import app, route, is_programmer
from .. import db, botapi, runner, config, fsub_proxy as _fsub_proxy
from . import channel_media

KEY = "chpeers"
_lock = threading.Lock()
LAST_REPORT = []


def _load():
    try:
        data = json.loads(db.get(KEY, "{}") or "{}")
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _store(data):
    db.put(KEY, json.dumps(data, ensure_ascii=False, separators=(",", ":")))


def _is_channel_id(chat_id):
    try:
        return int(chat_id) < -1000000000000
    except (TypeError, ValueError):
        return False


async def remember(chat_id):
    """يحفظ access_hash القناة (لو موجود في كاش بايروجرام). يرجع True لو اتحفظ."""
    try:
        chat_id = int(chat_id)
        if not _is_channel_id(chat_id):
            return False
        row = app.storage.conn.execute(
            "SELECT access_hash, type, username FROM peers WHERE id=?", (chat_id,)).fetchone()
        if not row or not row[0]:
            return False
        value = [int(row[0]), str(row[1] or "channel"), row[2] or None]
        with _lock:
            data = _load()
            if data.get(str(chat_id)) == value:
                return True
            data[str(chat_id)] = value
            _store(data)
        return True
    except Exception as exc:
        print(f"channel_memory remember: {type(exc).__name__}: {exc}", flush=True)
        return False


async def restore_peers():
    """يرجّع القنوات المحفوظة في كاش بايروجرام. يرجع عددها."""
    data = _load()
    peers = []
    for cid, value in data.items():
        try:
            access_hash, ptype, username = value
            peers.append((int(cid), int(access_hash), ptype or "channel", username, None))
        except Exception:
            continue
    if peers:
        await app.storage.update_peers(peers)
    return len(peers)


def _as_id(ref):
    ref = str(ref or "").strip()
    return int(ref) if re.fullmatch(r"-?\d{5,20}", ref) else ref


async def resolve_chat(ref):
    """get_chat بكل الطرق المتاحة. بيرمي الخطأ الاصلي لو كلها فشلت."""
    ref = _as_id(ref)
    first = None
    try:
        chat = await app.get_chat(ref)
        await remember(chat.id)
        return chat
    except Exception as exc:
        first = exc
    if isinstance(ref, int) and _is_channel_id(ref):
        try:                                           # 1) المحفوظ
            await restore_peers()
            chat = await app.get_chat(ref)
            await remember(chat.id)
            return chat
        except Exception:
            pass
        try:                                           # 2) GetChannels (بايروجرام نفسه بيجربه بس ما بيحفظش النتيجة)
            res = await app.invoke(raw.functions.channels.GetChannels(
                id=[raw.types.InputChannel(channel_id=pg_utils.get_channel_id(ref), access_hash=0)]))
            await app.fetch_peers(res.chats)
            chat = await app.get_chat(ref)
            await remember(chat.id)
            return chat
        except Exception:
            pass
    # 3) قناة عامة: Bot API يرجّع اليوزر، وبايروجرام يحلّه
    try:
        info, err = await asyncio.to_thread(botapi.call, "getChat", {"chat_id": ref})
        username = (info or {}).get("username")
        if username:
            chat = await app.get_chat("@" + username)
            await remember(chat.id)
            return chat
    except Exception:
        pass
    raise first


async def resolve_factory_channel(raw_ref):
    """بديل _resolve_factory_channel: نفس الشرط (المصنع مشرف في القناة) لكن بيتعرف على القناة من غير ما تضيفه تاني."""
    chat = await resolve_chat(raw_ref)
    me = await app.get_me()
    member = await app.get_chat_member(int(chat.id), int(me.id))
    status = str(getattr(member, "status", "")).lower()
    if "administrator" not in status and "creator" not in status and "owner" not in status:
        raise PermissionError("factory bot is not an administrator in the channel")
    await remember(chat.id)
    return int(chat.id)


channel_media._resolve_factory_channel = resolve_factory_channel


def _watched():
    """(اسم, مرجع القناة) لكل قناة المصنع معتمد عليها"""
    out = []
    for kind, title in channel_media.CHANNEL_KINDS.items():
        ref = str(db.get(channel_media._channel_key(kind), "") or "").strip()
        if ref:
            out.append((f"قناة {title}", ref, kind))
    fs = str(db.get("force_sub_channel", "") or "").strip()
    if fs:
        out.append(("قناة الاشتراك الاجباري", fs, None))
    return out


async def verify_all():
    """يتحقق من كل القنوات المعتمد عليها. يرجع قايمة (اسم, مرجع, ok, تفاصيل)."""
    report = []
    try:
        await restore_peers()
    except Exception as exc:
        print(f"channel_memory restore: {type(exc).__name__}: {exc}", flush=True)
    me = await app.get_me()
    for label, ref, kind in _watched():
        try:
            chat = await resolve_chat(ref)
            member = await app.get_chat_member(int(chat.id), int(me.id))
            status = str(getattr(member, "status", "")).split(".")[-1].lower()
            is_admin = status in ("administrator", "owner")
            detail = f"{chat.title or ref} — {'مشرف' if is_admin else 'عضو'}"
            if kind and is_admin:
                if str(db.get(channel_media._channel_key(kind), "")) != str(chat.id):
                    db.put(channel_media._channel_key(kind), str(chat.id))
                try:
                    await channel_media._ensure_backfill(kind)
                except Exception as exc:
                    print(f"channel_memory backfill {kind}: {type(exc).__name__}: {exc}", flush=True)
            report.append((label, ref, bool(is_admin or not kind), detail if (is_admin or not kind) else detail + " (لازم يكون مشرف)"))
        except Exception as exc:
            name = type(exc).__name__
            if kind is None:
                # قناة الاشتراك الاجباري بيتحقق منها المصنع عن طريق Bot API (مش بايروجرام)، فلو Bot API أكد
                # ان المصنع مشرف فيها يبقى القناة سليمة حتى لو كاش بايروجرام لسه ما عرفهاش بعد التشغيل.
                try:
                    chat_ref = _fsub_proxy.normalize_channel(ref) or ref
                    direct = await asyncio.to_thread(botapi.factory_status_in, chat_ref)
                except Exception:
                    direct = None
                if direct in ("administrator", "creator"):
                    report.append((label, ref, True, f"{ref} — مشرف (تحقق عبر Bot API)"))
                    continue
            hint = ("المصنع مش لاقي بيانات القناة: انشر منشور واحد في القناة (او اعمل اي تغيير فيها) وهيتعرف عليها ويحفظها."
                    if name in ("PeerIdInvalid", "KeyError", "ChannelInvalid", "ChannelPrivate") else name)
            report.append((label, ref, False, hint))
    LAST_REPORT[:] = report
    return report


def _format(report, header):
    if not report:
        return header + "\nمفيش قنوات متسجلة للمصنع (رمزيات/صور/اشتراك اجباري)."
    lines = [header]
    for label, ref, ok, detail in report:
        lines.append(f"{'✅' if ok else '⚠️'} {label}: {detail}")
    return "\n".join(lines)


@route("فحص القنوات", admin=True)
async def check_channels(c, m):
    if not (m.from_user and is_programmer(m.from_user.id)):
        return
    wait = await m.reply("جاري فحص القنوات ...")
    report = await verify_all()
    try:
        await wait.edit_text(_format(report, "نتيجة فحص القنوات:"))
    except Exception:
        await m.reply(_format(report, "نتيجة فحص القنوات:"))


# --- حفظ الـ access_hash كل ما المصنع يشوف القناة ---
@app.on_chat_member_updated(group=-999999999999999980)
async def _member_updates(c, update):
    try:
        chat = update.chat
        if chat and _is_channel_id(chat.id):
            await remember(chat.id)
    except Exception as exc:
        print(f"channel_memory member update: {type(exc).__name__}: {exc}", flush=True)


@app.on_message(filters.channel, group=-999999999999999970)
async def _channel_posts(c, message):
    try:
        await remember(message.chat.id)
    except Exception as exc:
        print(f"channel_memory channel post: {type(exc).__name__}: {exc}", flush=True)


_startup_once = threading.Lock()
_startup_done = False
STARTUP_KEY = "chstartup_sig"


async def _startup():
    """تقرير القنوات بعد التشغيل: مرة واحدة بس في كل تشغيل، ومايتبعتش تاني لو النتيجة زي آخر مرة اتبعتت."""
    global _startup_done
    with _startup_once:
        if _startup_done:
            return
        _startup_done = True
    report = await verify_all()
    if not report:
        return
    bad = [r for r in report if not r[2]]
    header = ("تحقق المصنع تلقائيا من القنوات بعد التشغيل ✅" if not bad
              else "تحقق المصنع من القنوات بعد التشغيل، وفيه قنوات محتاجة انتباه:")
    text = _format(report, header)
    print(text, flush=True)
    sig = json.dumps([[r[0], bool(r[2]), r[3]] for r in report], ensure_ascii=False, sort_keys=True)
    try:
        if db.get(STARTUP_KEY, "") == sig:
            return                      # نفس النتيجة اللي اتبعتت قبل كده: مفيش رسالة مكررة
    except Exception:
        pass
    default = runner.notify
    for _ in range(60):
        if runner.notify is not default:
            break
        await asyncio.sleep(2)
    try:
        runner.notify(config.PROGRAMMER_ID, text)
        db.put(STARTUP_KEY, sig)        # نفتكر آخر نتيجة اتبعتت
    except Exception as exc:
        print(f"channel_memory notify: {type(exc).__name__}: {exc}", flush=True)


def _boot():
    for _ in range(900):
        time.sleep(1)
        if getattr(app, "is_connected", False):
            break
    else:
        return
    time.sleep(3)
    try:
        asyncio.run_coroutine_threadsafe(_startup(), app.loop)
    except Exception as exc:
        print(f"channel_memory boot: {type(exc).__name__}: {exc}", flush=True)


if not any(t.name == "channel-memory" for t in threading.enumerate()):     # ثريد واحد بس
    threading.Thread(target=_boot, daemon=True, name="channel-memory").start()
