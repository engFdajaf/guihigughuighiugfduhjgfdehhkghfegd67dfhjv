# -*- coding: utf-8 -*-
"""«قسم الاحصائيات» في لوحة المطور.

زر «الاحصائيات» بقى قسم: أول ما المطور يدوس عليه بتظهر الارقام (مستخدمين / مجموعات / قنوات) وتحتها ازرار:

    [المجموعات] [المستخدمين]
    [القنوات]
    [رجوع للوحة التحكم]

  * «المجموعات» و«المستخدمين» اتنقلوا من اللوحة الرئيسية لجوه القسم (نفس القوائم القديمة).
  * «القنوات» قائمة جديدة: اسم القناة (هو نفسه اللينك: اليوزر او رابط الدعوة الموجود، من غير ما ننشئ روابط جديدة) + الايدي.
  * القوائم التلاتة (مجموعات/قنوات/مستخدمين): الاسم لينك مباشر ومفيش لينك بيتبعت تحته.
  * قائمة المجموعات بقت من غير القنوات (القنوات بتتسجل كمان في enablelist للاذاعة).
  * كتابة «الاحصائيات» كنص لسه بترد بالارقام زي الاول، فالكيبورد القديم عند اي مطور مش هيبوظ.

الملفات المقفولة بختم الحقوق (21 و22) ما اتلمستش؛ كل التعديل هنا وقت التحميل.
"""

JK56_BTN_SECTION = "قسم الاحصائيات"
JK56_BTN_CHANNELS = "القنوات"
JK56_LIST_LIMIT = 100


def jk56_patch_rows(rows):
    """يستبدل زر الاحصائيات بزر القسم ويشيل صف (المجموعات/المستخدمين) من اللوحة. بيعدل القايمة مكانها."""
    out = []
    for row in rows:
        labels = [str(x).strip() for x in (row if isinstance(row, (list, tuple)) else [row])]
        if labels == ["المجموعات", "المستخدمين"] or labels == ["المستخدمين", "المجموعات"]:
            continue
        if labels == ["الاحصائيات"]:
            out.append([JK56_BTN_SECTION])
            continue
        out.append(row)
    rows[:] = out
    return rows


try:
    jk56_patch_rows(FP_OWNER_ROWS)
    FP_LABELS.update({JK56_BTN_SECTION, JK56_BTN_CHANNELS, "المجموعات", "المستخدمين"})
except Exception as _e56:
    print(f"jk56 panel rows: {_e56}", flush=True)

try:
    FS_OWNER_ONLY.update({JK56_BTN_SECTION, JK56_BTN_CHANNELS})
    FS_ALL_BTNS |= {JK56_BTN_SECTION, JK56_BTN_CHANNELS}
except Exception as _e56:
    print(f"jk56 owner-only: {_e56}", flush=True)

try:
    _DV_CMDS[_dv_norm(JK56_BTN_SECTION)] = "stsec"
    _DV_CMDS[_dv_norm(JK56_BTN_CHANNELS)] = "chans"
except Exception as _e56:
    print(f"jk56 commands: {_e56}", flush=True)


def jk56_stats_kb():
    return _FpBlue([
        [("المجموعات"), ("المستخدمين")],
        [(JK56_BTN_CHANNELS)],
        [(BTN_BACK)],
    ], resize_keyboard=True)


def jk56_section(m, uid):
    summary = jk_stats_text(jk_k())
    m.reply(f"{summary}\n\n- هنا قسم الاحصائيات، اختار القائمة اللي عايزها .", quote=True,
            reply_markup=jk56_stats_kb())


def jk56_ids(key):
    out = []
    for x in (r.smembers(key) or []):
        try:
            out.append(int(x))
        except Exception:
            pass
    return sorted(set(out), reverse=True)


import html as _jk56_html


def jk56_link(name, url):
    """الاسم نفسه هو اللينك (HTML)؛ من غير ما يتبعت اللينك تحته. لو مفيش لينك بيرجع الاسم عادي."""
    label = _jk56_html.escape(str(name or "-").replace("\n", " ").strip() or "-")
    if not url:
        return label
    return f'<a href="{_jk56_html.escape(str(url), quote=True)}">{label}</a>'


def jk56_pm():
    try:
        return JK_HTML
    except NameError:
        return "html"


def jk56_send_lines(m, header, lines, limit=3500):
    """بيبعت القايمة رسايل HTML (الاسم لينك مباشر)؛ لو طويلة بتتقسم على اكتر من رسالة."""
    chunks, cur, size = [], [header], len(header)
    for line in lines:
        if size + len(line) + 1 > limit and len(cur) > 1:
            chunks.append("\n".join(cur))
            cur, size = [], 0
        cur.append(line)
        size += len(line) + 1
    if cur:
        chunks.append("\n".join(cur))
    for i, text in enumerate(chunks):
        m.reply(text, quote=(i == 0), parse_mode=jk56_pm(), disable_web_page_preview=True)


def jk56_chat_line(n, cid, with_info):
    line = f"{n}- {cid}"
    if not with_info:
        return line
    info, err = jk_promo_api("getChat", {"chat_id": cid}, tries=1)
    if info:
        title = (info.get("title") or "").strip() or str(cid)
        if info.get("username"):
            url = f"https://t.me/{info['username']}"
        else:
            url = info.get("invite_link")
        line = f"{n}- {jk56_link(title, url)} | {cid}"
    return line


def jk56_chat_list(m, ids, title, empty_text, fname):
    if not ids:
        return m.reply(empty_text, quote=True)
    lines = []
    for n, cid in enumerate(ids, 1):
        try:
            lines.append(jk56_chat_line(n, cid, n <= JK56_LIST_LIMIT))
        except Exception:
            lines.append(f"{n}- {cid}")
    jk56_send_lines(m, f"{title} ({len(ids)}) :\n", lines)


def _dv_users(c, m):
    """قايمة المستخدمين: الاسم لينك مباشر للحساب (يوزر او tg://user)."""
    ids = []
    for x in (r.smembers(f"{hmshelp}:UsersList") or []):
        try:
            ids.append(int(x))
        except Exception:
            pass
    if not ids:
        return m.reply("- مفيش مستخدمين لسه", quote=True)
    names = {}

    def _nm(u):
        return " ".join(x for x in (u.first_name, u.last_name) if x) or "-"

    for i in range(0, min(len(ids), 300), 100):
        try:
            for u in c.get_users(ids[i:i + 100]):
                names[u.id] = (_nm(u), u.username)
        except Exception:
            for uid in ids[i:i + 100]:
                try:
                    u = c.get_users(uid)
                    names[u.id] = (_nm(u), u.username)
                except Exception:
                    pass
    lines = []
    for n, uid in enumerate(ids, 1):
        nm, un = names.get(uid, ("-", None))
        url = f"https://t.me/{un}" if un else f"tg://user?id={uid}"
        lines.append(f"{n}- {jk56_link(nm, url)} | {uid}" + (f" | @{un}" if un else ""))
    jk56_send_lines(m, f"قائمة مستخدمين البوت ({len(ids)}) :\n", lines)


def _dv_groups(c, m):
    chans = jk_channels_set()
    ids = [x for x in jk56_ids(f"enablelist:{hmshelp}") if x not in chans]
    return jk56_chat_list(m, ids, "قائمة مجموعات البوت", "- مفيش مجموعات لسه", "groups.txt")


def _dv_channels(c, m):
    ids = sorted(jk_channels_set(), reverse=True)
    return jk56_chat_list(m, ids, "قائمة قنوات البوت", "- مفيش قنوات لسه", "channels.txt")


_jk56_orig_run = _dv_run_command


def _dv_run_command(c, m, uid, cmd):
    if cmd == "stsec":
        return jk56_section(m, uid)
    if cmd == "chans":
        return _dv_channels(c, m)
    return _jk56_orig_run(c, m, uid, cmd)
