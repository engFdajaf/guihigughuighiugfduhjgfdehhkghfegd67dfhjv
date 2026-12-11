# -*- coding: utf-8 -*-
"""قسم الاذاعه بنفس شكل بوت نافا، بازرار زرقاء زي لوحة التحكم.

    • اذاعه عام •
    • اذاعه للمجموعات •   • اذاعه للمستخدمين •
    • توجيه عام •
    • توجيه للمجموعات •   • توجيه للمستخدمين •
    • رجوع للقائمة الرئيسيه •

  اذاعه للمستخدمين / للمجموعات  = «اذاعة بالخاص» / «اذاعة بالجروبات» القديمين (نفس التنسيقات).
  توجيه للمستخدمين / للمجموعات  = «اذاعه بالتوجيه بالخاص / بالجروبات» القديمين.
  اذاعه عام / توجيه عام         = مستخدمين + مجموعات (وقنوات التفعيل) مرة واحدة من غير تكرار، وتقرير واحد.
الاوامر القديمة (حتى «اذاعه صوتيه») لسه شغالة لو اتكتبت.
21 و22 مختومين بالحقوق فمش بنعدّل فيهم: بنعيد تعريف _dv_bcast_section ونلف _dv_run_command من فوق.
"""

JK84_B_ALL = "اذاعه عام"
JK84_B_GRP = "اذاعه للمجموعات"
JK84_B_USR = "اذاعه للمستخدمين"
JK84_F_ALL = "توجيه عام"
JK84_F_GRP = "توجيه للمجموعات"
JK84_F_USR = "توجيه للمستخدمين"
JK84_BACK = "رجوع للقائمة الرئيسيه"
JK84_ROWS = [
    [JK84_B_ALL],
    [JK84_B_GRP, JK84_B_USR],
    [JK84_F_ALL],
    [JK84_F_GRP, JK84_F_USR],
    [JK84_BACK],
]
JK84_ALL_KEY = "allBroadcast"
JK84_ALL_FWD_KEY = "allForward"

try:
    for _row in JK84_ROWS:
        FP_LABELS.update(_row)
    FP_ALIAS[_dv_norm(JK84_BACK)] = "رجوع للوحه التحكم"
    _DV_CMDS[_dv_norm(JK84_B_ALL)] = "ball"
    _DV_CMDS[_dv_norm(JK84_B_GRP)] = "bgp"
    _DV_CMDS[_dv_norm(JK84_B_USR)] = "bpv"
    _DV_CMDS[_dv_norm(JK84_F_ALL)] = "fall"
    _DV_CMDS[_dv_norm(JK84_F_GRP)] = "fgp"
    _DV_CMDS[_dv_norm(JK84_F_USR)] = "fpv"
    _DV_CMDS[_dv_norm(JK84_BACK)] = "home"
except Exception as _e84:
    print(f"jk84 labels: {_e84}", flush=True)


def _dv_bcast_section(m, uid):
    kb = _fp_markup(JK84_ROWS)
    m.reply("أهلا بك عزيزي المطور\nهنا قسم الاذاعه تحكم بالازار", quote=True, reply_markup=kb)


def jk84_key(m, uid, name):
    return f"{m.chat.id}:{name}:{uid}{hmshelp}"


def jk84_targets():
    out, seen = [], set()
    for key in (f"{hmshelp}:UsersList", f"enablelist:{hmshelp}"):
        for x in (r.smembers(key) or []):
            try:
                v = int(x)
            except Exception:
                continue
            if v not in seen:
                seen.add(v)
                out.append(v)
    return out


_jk84_orig_run = _dv_run_command


def _dv_run_command(c, m, uid, cmd):
    k = jk_k()
    if cmd in ("bpv", "bgp"):
        name = "pvBroadcast" if cmd == "bpv" else "gpBroadcast"
        r.set(jk84_key(m, uid, name), 1, ex=300)
        return m.reply(f"{k} ارسل الاذاعة الان", quote=True)
    if cmd == "ball":
        r.set(jk84_key(m, uid, JK84_ALL_KEY), 1, ex=300)
        return m.reply(f"{k} ارسل الاذاعة الان", quote=True)
    if cmd == "fall":
        r.set(jk84_key(m, uid, JK84_ALL_FWD_KEY), 1, ex=300)
        return m.reply("- ارسل الرسالة اللي عايز توجهها الان\n- او ارسل (الغاء)", quote=True)
    return _jk84_orig_run(c, m, uid, cmd)


@app.on_message(filters.private, group=-2017)
async def jk84_all_broadcast(c, m):
    try:
        if not m.from_user:
            return
        uid = m.from_user.id
        is_copy = bool(r.get(jk84_key(m, uid, JK84_ALL_KEY)))
        is_fwd = bool(r.get(jk84_key(m, uid, JK84_ALL_FWD_KEY)))
        if not (is_copy or is_fwd) or not dev2_pls(uid, m.chat.id):
            return
        r.delete(jk84_key(m, uid, JK84_ALL_KEY))
        r.delete(jk84_key(m, uid, JK84_ALL_FWD_KEY))
        k = jk_k()
        if m.text and m.text.strip() == "الغاء":
            await m.reply(f"تم الالغاء ✅")
            return m.stop_propagation()
        rep = await m.reply("جار الاذاعة..")
        ok = bad = 0
        for t in jk84_targets():
            try:
                if is_fwd:
                    await m.forward(t)
                else:
                    await jk72_copy(c, m, t)
                ok += 1
            except errors.FloodWait as f:
                await asyncio.sleep(min(int(getattr(f, "value", 3) or 3), 30) + 1)
            except Exception:
                bad += 1
        head = "اذاعة بالتوجيه ناجحة ✅" if is_fwd else "اذاعة ناجحة ✅"
        await rep.edit(f"{k} {head}\n{k} وصلت: {ok}\n{k} فشلت: {bad}")
        return m.stop_propagation()
    except Exception as e:
        if type(e).__name__ == "StopPropagation":
            raise
        print(f"jk84 all broadcast: {type(e).__name__}: {e}", flush=True)
