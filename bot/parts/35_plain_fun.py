# -*- coding: utf-8 -*-
"""التسلية بنص طبيعي من غير بادئات: بدل «◂ فزورة: ...» / «◂ العقاب: ...» / «◂ التحدي: ...» البوت يبعت السؤال نفسه.

شغال في الخاص والجروبات (الاتنين بينادوا JK_ENT). الالعاب اللي لها اجابة بتفضل زي ما هي:
الاجابة الغلط على رسالة البوت = «اجابه خاطئة / الاجابه هي : ...» وتنتهي الجولة.
ملف مستقل غير محمي بختم الحقوق (الاصل في 13_assistant_player.py المحمي).
"""


def _jk35_plain(text):
    """يشيل اي بادئة زخرفية (◂ ▸ « • ...) من اول السطر بس لو فضلت من الداتا"""
    t = str(text or "").strip()
    while t[:1] in ("◂", "▸", "◄", "►", "▪", "•") and len(t) > 1:
        t = t[1:].lstrip()
    return t


def _ent35_tweet(c, m): m.reply(_jk35_plain(jk_pick_nr(m.chat.id, "tweet", JK_TWEET_POOL)), quote=True)


def _ent35_saraha(c, m): m.reply(_jk35_plain(jk_pick_nr(m.chat.id, "saraha", JK_SARAHA_POOL)), quote=True)


def _ent35_relig(c, m): m.reply(_jk35_plain(jk_pick_nr(m.chat.id, "relig", JK_RELIGIOUS)), quote=True)


def _ent35_qa(c, m):
    q, a, alts = _jk_qa_unpack(jk_pick_nr(m.chat.id, "qa", JK_QA))
    jk_game_set(m.chat.id, [a] + alts, a, wrong_reply=_jk_wr(m))
    try:   # زي لعبة الاعلام: الجولة لصاحبها، واي اجابة منه غلط → «اجابه خاطئة / الاجابه هي» وتنتهي الجولة
        if m.chat.type != _enums.ChatType.PRIVATE and m.from_user:
            _k = f"{m.chat.id}:jkgame:{hmshelp}"
            _raw = r.get(_k)
            _d = _json.loads(_raw) if _raw else None
            if isinstance(_d, dict):
                _d["flag_game"] = True
                _d["owner"] = int(m.from_user.id)
                r.set(_k, _json.dumps(_d, ensure_ascii=False), ex=600)
    except Exception as _e:
        print(f"qa owner state: {_e}")
    m.reply(_jk35_plain(q), quote=True)


def _ent35_proverb(c, m):
    p, mean = jk_pick_nr(m.chat.id, "proverb", JK_PROVERBS)
    m.reply(f"{_jk35_plain(p)}\n\nمعناه: ||{mean}||", quote=True, parse_mode=_enums.ParseMode.MARKDOWN)


def _ent35_joke(c, m): m.reply(_jk35_plain(jk_pick_nr(m.chat.id, "joke", JK_JOKES)), quote=True)


def _ent35_riddle(c, m):
    q, a, alts = _jk_qa_unpack(jk_pick_nr(m.chat.id, "riddle", JK_RIDDLES))
    jk_game_set(m.chat.id, [a] + alts, a, wrong_reply=_jk_wr(m))
    m.reply(_jk35_plain(q), quote=True)


def _ent35_punish(c, m): m.reply(_jk35_plain(jk_pick_nr(m.chat.id, "punish", JK_PUNISH)), quote=True)


def _ent35_challenge(c, m): m.reply(_jk35_plain(jk_pick_nr(m.chat.id, "challenge", JK_CHALLENGE)), quote=True)


def _ent35_wyr(c, m): m.reply(_jk35_plain(jk_pick_nr(m.chat.id, "wyr", JK_WYR_POOL)), quote=True)


JK_ENT.update({
    "تويت": _ent35_tweet, "صراحه": _ent35_saraha, "معلومات دينيه": _ent35_relig,
    "اسئله": _ent35_qa, "امثله": _ent35_proverb, "نكته": _ent35_joke, "فزوره": _ent35_riddle,
    "عقاب": _ent35_punish, "تحدي": _ent35_challenge, "لو خيروك": _ent35_wyr,
})
