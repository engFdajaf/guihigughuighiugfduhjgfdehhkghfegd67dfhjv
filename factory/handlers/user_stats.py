# -*- coding: utf-8 -*-
"""«الاحصائيات» في لوحة المصنع: المستخدمين بس + عددهم (من غير بوتات ولا جروبات ولا قنوات).

  * الزر بيتضاف للوحة الادارة من هنا (app.py المحمي ما اتلمسش)، فالملف ده لازم يتستورد قبل باقي الاقسام.
  * العدد ماخدش من كاش: بيتحسب من جدول users في قاعدة المصنع وقت الضغط، فهو دايما محدّث
    (والقاعدة بتتحفظ على Postgres وبترجع بعد مسح data/، شوف mirror.py).
  * القائمة بنفس شكل قائمة مستخدمين البوت: «رقم- الاسم | الايدي | @اليوزر» مرتبة بالايدي (الاكبر اولا)، على رسائل (3500 حرف للرسالة).
"""
import html
import time

from .. import app as _appmod
from .. import db
from ..app import route, is_admin

BTN_STATS = "الاحصائيات"
BTN_USERS = "المستخدمين"
BTN_BOTS = "مصنع البوتات"
CHUNK = 3500
MAX_MESSAGES = 30          # حماية: اقصى عدد رسائل في الضغطة الواحدة (الباقي بيتذكر عدده)


def _install_button():
    orig = _appmod.admin_panel
    if getattr(orig, "_ustats_patched", False):
        return

    def admin_panel(programmer=False, lang="ar"):
        markup = orig(programmer=programmer, lang=lang)
        try:
            rows = markup.keyboard
            if not any(BTN_USERS in [getattr(b, "text", b) for b in row] for row in rows):
                rows.insert(min(1, len(rows)), [BTN_USERS, BTN_BOTS])
        except Exception:
            pass
        return markup

    admin_panel._ustats_patched = True
    if hasattr(orig, "_adhan_patched"):
        admin_panel._adhan_patched = True
    _appmod.admin_panel = admin_panel


_install_button()


def user_counts():
    """(الكل, المحظورين, الجُدد خلال 24 ساعة)"""
    total = (db.one("SELECT COUNT(*) AS n FROM users") or {}).get("n", 0)
    banned = (db.one("SELECT COUNT(*) AS n FROM users WHERE banned=1") or {}).get("n", 0)
    day = (db.one("SELECT COUNT(*) AS n FROM users WHERE joined>?", (time.time() - 86400,)) or {}).get("n", 0)
    return int(total), int(banned), int(day)


def user_lines():
    """نفس شكل قائمة البوت:  رقم- الاسم (لينك للحساب) | الايدي | @اليوزر ، مرتبة بالايدي من الاكبر للاصغر."""
    rows = sorted(db.q("SELECT id, name, username, banned FROM users"),
                  key=lambda u: int(u["id"]), reverse=True)
    out = []
    for i, u in enumerate(rows, 1):
        name = html.escape((u["name"] or "").replace("\n", " ").strip() or "-")[:40]
        un = (u["username"] or "").strip().lstrip("@")
        url = f"https://t.me/{html.escape(un)}" if un else f"tg://user?id={u['id']}"
        tag = f" | @{html.escape(un)}" if un else ""
        ban = " 🚫" if u["banned"] else ""
        out.append(f'{i}- <a href="{url}">{name}</a> | {u["id"]}{tag}{ban}')
    return out


def chunks(lines, limit=CHUNK):
    pages, cur, size = [], [], 0
    for ln in lines:
        if cur and size + len(ln) + 1 > limit:
            pages.append("\n".join(cur))
            cur, size = [], 0
        cur.append(ln)
        size += len(ln) + 1
    if cur:
        pages.append("\n".join(cur))
    return pages


@route(BTN_STATS, BTN_USERS, admin=True)
async def users_stats(c, m):
    if not (m.from_user and is_admin(m.from_user.id)):
        return
    import asyncio
    total, banned, day = await asyncio.to_thread(user_counts)
    head = (f"- عدد المستخدمين : {total}\n"
            f"- جُدد خلال 24 ساعة : {day}\n- محظورين : {banned}")
    await m.reply(head, parse_mode=_html_mode())
    if not total:
        return
    title = f"قائمة مستخدمين المصنع ({total}) :\n"
    pages = chunks(await asyncio.to_thread(user_lines), CHUNK - len(title))
    if pages:
        pages[0] = title + "\n" + pages[0]
    for page in pages[:MAX_MESSAGES]:
        await m.reply(page, parse_mode=_html_mode(), disable_web_page_preview=True)
    if len(pages) > MAX_MESSAGES:
        await m.reply(f"- اتعرض {MAX_MESSAGES} رسالة بس من القائمة، العدد الكلي {total}.")


def _html_mode():
    from pyrogram.enums import ParseMode
    return ParseMode.HTML


def bot_lines():
    """«رقم- @يوزر_البوت ← @يوزر_صاحبه» لكل بوت مش محذوف، بترتيب الصنع (الاقدم اولا)."""
    bots = db.q("SELECT bot_id, owner_id, username FROM bots WHERE status IS NOT 'deleted' ORDER BY created, bot_id")
    owners = {u["id"]: u for u in db.q("SELECT id, name, username FROM users")}
    out = []
    for i, b in enumerate(bots, 1):
        bun = (b["username"] or "").strip().lstrip("@")
        bot_txt = f"@{html.escape(bun)}" if bun else str(b["bot_id"])
        u = owners.get(b["owner_id"]) or {}
        oun = (u.get("username") or "").strip().lstrip("@")
        if oun:
            own_txt = f"@{html.escape(oun)}"
        else:
            nm = html.escape((u.get("name") or "").replace("\n", " ").strip() or str(b["owner_id"]))[:30]
            own_txt = f'<a href="tg://user?id={b["owner_id"]}">{nm}</a>'
        out.append(f"{i}- {bot_txt} \u2192 {own_txt}")
    return out


@route(BTN_BOTS, admin=True)
async def factory_bots(c, m):
    if not (m.from_user and is_admin(m.from_user.id)):
        return
    import asyncio
    lines = await asyncio.to_thread(bot_lines)
    if not lines:
        return await m.reply("- مفيش بوتات متصنعة لسه.")
    total = len(lines)
    pages = chunks(lines, CHUNK - 200)
    pages[0] = "مصنع البوتات\n\n" + pages[0]
    pages[-1] += f"\n\n- الإجمالي: {total} بوت"
    for page in pages[:MAX_MESSAGES]:
        await m.reply(page, parse_mode=_html_mode(), disable_web_page_preview=True)
