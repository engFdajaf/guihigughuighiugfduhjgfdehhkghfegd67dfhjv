# -*- coding: utf-8 -*-
"""بحث توربو + ربط كل المنصات بالتوازي (سباق بدل طابور).

المشكلة قبل كده (24_multi_platform): لو يوتيوب بطيء او حاجبك، البوت بيجرب 3 عملاء يوتيوب ورا بعض، بعدين Piped، بعدين
Invidious، بعدين SoundCloud — يعني ممكن تستنى 20-40 ثانية قبل ما يطلع اي نتيجة، وبيختار اول نتيجة بحث من غير ما يتأكد انها
فعلا الاغنية المطلوبة.

دلوقتي:
  1) البحث بيتم على كذا منصة في نفس الوقت (YouTube / YouTube Music / Piped / Invidious / SoundCloud) والاسرع بيكسب.
     المنصات الاساسية بتبدأ فورا، والاحتياطي بيبدأ لو الاساسي اتأخر اكتر من JK_HEDGE ثانية (hedged requests).
  2) النتايج بتتقيّم (تطابق الكلمات عربي/انجليزي بعد التطبيع + المدة + مشاهدات + استبعاد ريمكس/ردود فعل/كاريوكي لو مش مطلوبة)
     وبنجيب احسن 3 مرشحين، مش اول نتيجة وخلاص.
  3) تشغيل المرشح بيحصل بسباق بين كل الطرق (yt-dlp بـ3 عملاء + Piped + Invidious)؛ اول واحد يجيب ستريم شغال يكسب.
     لو المرشح فشل في كل الطرق ينتقل للتاني، ولو الكل فشل ينزل لمنصات تانية (SoundCloud ...) بنفس الاسم.
  4) كاش للنتيجة (JK_TURBO_TTL ثانية) + دمج الطلبات المتطابقة في نفس اللحظة (10 ناس يطلبوا نفس الاغنية = بحث واحد).
  5) قاطع دائرة: منصة فشلت 3 مرات ورا بعض بتتخطى دقيقة، وبترجع لوحدها.
  6) التحميل (يوت / تحميل / فيديو): الطريقة القديمة + طريقة بديلة بتبدأ لو القديمة اتأخرت، والاسرع بينهم بيكسب.
  7) وضع الافلام (فيد + اسم): بيضيف Dailymotion و Archive.org للبحث، وبيبحث كمان بـ«فيلم كامل / full movie»، وبيفضّل المدد الطويلة
     ويستبعد التريلر لو مش مطلوب.
  8) امر البحث بقى بيعرض نتايج من اسرع منصة متاحة بدل يوتيوب بس.

من غير ما نلمس الملفات المختومة: بنعيد تعريف jk_resolve / jk_ydl_download / jk_cmd_search (الـhandlers بتقراهم بالاسم وقت التشغيل).
يتحمّل بعد 24 و37 (آخر ملف في manifest.json).

متغيرات بيئة اختيارية:
  JK_TURBO=0           رجوع للسلوك القديم بالكامل
  JK_TURBO_TTL=1200    عمر كاش النتيجة بالثواني
  JK_HEDGE=0.7         بعد كام ثانية يبدأ الاحتياطي لو الاساسي لسه ما رجعش
  JK_TURBO_TIMEOUT=14  اقصى وقت لمحاولة واحدة
  JK_EXTRA_SEARCH=     منصات بحث yt-dlp اضافية مفصولة بفاصلة، مثال: bilisearch5,nicosearch5
"""
import math as _t_math
import os as _t_os
import re as _t_re
import threading as _t_th
import time as _t_time
import unicodedata as _t_ud
import urllib.parse as _t_up
import concurrent.futures as _t_cf

JK116_ON = _t_os.environ.get("JK_TURBO", "1") != "0"
JK116_TTL = float(_t_os.environ.get("JK_TURBO_TTL", "1200"))
JK116_HEDGE = max(0.2, float(_t_os.environ.get("JK_HEDGE", "0.7")))
JK116_TIMEOUT = max(5.0, float(_t_os.environ.get("JK_TURBO_TIMEOUT", "14")))
JK116_EXTRA = [s.strip() for s in _t_os.environ.get("JK_EXTRA_SEARCH", "").split(",") if s.strip()]

_JK116_POOL = _t_cf.ThreadPoolExecutor(max_workers=32, thread_name_prefix="jk116")
_JK116_LOCK = _t_th.Lock()
_JK116_CACHE = {}      # (q, video) -> (ts, item)
_JK116_SCACHE = {}     # q -> (ts, [cands])
_JK116_FLIGHT = {}     # (q, video) -> Future
_JK116_HEALTH = {}     # provider -> [fail_streak, last_fail_ts, ok_count, avg_ms]

_jk116_prev_resolve = jk_resolve
_jk116_prev_download = jk_ydl_download
_jk116_prev_search = globals().get("jk_cmd_search")


# ------------------------------------------------------------------ تطبيع النص ومطابقة الكلمات
_AR_DIAC = _t_re.compile(r"[ؐ-ًؚ-ٰٟۖ-ۭـ]")
_AR_MAP = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ئ": "ي", "ؤ": "و", "ة": "ه", "گ": "ك", "ک": "ك",
                         "ی": "ي", "پ": "ب", "چ": "ج", "ڤ": "ف"})
_NOISE = {"official", "video", "audio", "lyrics", "lyric", "music", "full", "hd", "hq", "4k", "clip", "كليب", "رسمي",
          "الرسمي", "كامل", "كاملة", "بدون", "موسيقي", "feat", "ft", "the", "a", "of", "and", "و", "في", "من", "يا"}
_UNWANTED = ("remix", "ريمكس", "cover", "كفر", "karaoke", "كاريوكي", "reaction", "ردة فعل", "instrumental", "slowed",
             "sped up", "8d", "nightcore", "تقليد", "بيانو", "piano", "tutorial", "شرح")
_WANT_LONG = ("mix", "full album", "live", "ساعة", "hour", "حفله", "حفلة", "مهرجان", "playlist", "جلسة", "كامل")


def jk116_norm(s):
    s = _t_ud.normalize("NFKC", str(s or "")).lower()
    s = _AR_DIAC.sub("", s).translate(_AR_MAP)
    return _t_re.sub(r"\s+", " ", _t_re.sub(r"[^\w\s]", " ", s)).strip()


def _tokens(s):
    return [t for t in jk116_norm(s).split() if t and t not in _NOISE]


_MOVIE_HINT = ("فيلم", "افلام", "مسلسل", "حلقه", "حلقة", "موسم", "movie", "film", "series", "episode", "season", "full")
_TRAILER = ("trailer", "تريلر", "اعلان", "إعلان", "promo", "teaser", "اعلان")


def jk116_is_movie(q, video):
    """وضع الافلام: فيديو + الاسم فيه كلمة فيلم/مسلسل/movie ..."""
    if not video:
        return False
    qn = jk116_norm(q)
    return any(h in qn.split() or h in qn for h in _MOVIE_HINT)


def jk116_score(q_tokens, q_norm, e, movie=False):
    """0..~2: كل ما زاد كان اقرب للمطلوب"""
    title = str(e.get("title") or "")
    who = str(e.get("uploader") or e.get("channel") or "")
    t_norm = jk116_norm(title + " " + who)
    t_set = set(t_norm.split())
    if not q_tokens:
        base = 0.5
    else:
        hit = 0.0
        for tok in q_tokens:
            if tok in t_set:
                hit += 1
            elif len(tok) >= 4 and any(tok in w or (len(w) >= 4 and w in tok) for w in t_set):
                hit += 0.6
        base = hit / len(q_tokens)
    s = base
    if q_norm and q_norm in t_norm:
        s += 0.35
    dur = e.get("duration")
    try:
        dur = float(dur) if dur not in (None, "") else None
    except Exception:
        dur = None
    wants_long = any(w in q_norm for w in _WANT_LONG)
    if movie and any(w in t_norm for w in _TRAILER) and not any(w in q_norm for w in _TRAILER):
        s -= 0.5
    if dur is not None:
        if dur < 40 and not movie:
            s -= 0.5
        elif dur > 3600 and not wants_long and not movie:
            s -= 0.35
        elif movie:
            if dur >= 2400:
                s += 0.45
            elif dur < 1200:
                s -= 0.3
        elif 90 <= dur <= 600:
            s += 0.1
    for w in _UNWANTED:
        if w in t_norm and w not in q_norm:
            s -= 0.4
            break
    try:
        v = float(e.get("view_count") or 0)
        if v > 0:
            s += min(0.25, _t_math.log10(v + 1) / 40.0)
    except Exception:
        pass
    return s


def jk116_rank(q, cands, limit=3, movie=False):
    qn = jk116_norm(q)
    qt = _tokens(q)
    seen, out = set(), []
    for e in cands:
        key = e.get("id") or e.get("url")
        if not key or key in seen:
            continue
        seen.add(key)
        out.append((jk116_score(qt, qn, e, movie), e))
    out.sort(key=lambda x: -x[0])
    return [e for _, e in out[:limit]]


# ------------------------------------------------------------------ صحة المنصات (قاطع دائرة)
def _h_ok(name, ms):
    with _JK116_LOCK:
        h = _JK116_HEALTH.setdefault(name, [0, 0.0, 0, 0.0])
        h[0] = 0
        h[2] += 1
        h[3] = ms if h[2] == 1 else h[3] * 0.7 + ms * 0.3


def _h_fail(name):
    with _JK116_LOCK:
        h = _JK116_HEALTH.setdefault(name, [0, 0.0, 0, 0.0])
        h[0] += 1
        h[1] = _t_time.time()


def _h_down(name):
    with _JK116_LOCK:
        h = _JK116_HEALTH.get(name)
    return bool(h and h[0] >= 3 and _t_time.time() - h[1] < 60)


def jk116_health_text():
    with _JK116_LOCK:
        rows = sorted(_JK116_HEALTH.items(), key=lambda kv: (kv[1][0] > 0, kv[1][3] or 9e9))
    if not rows:
        return "لسه مفيش قياسات"
    return "\n".join(f"{'🔴' if h[0] >= 3 else '🟢'} {n} — نجاح {h[2]} • متوسط {int(h[3])}ms • فشل متتالي {h[0]}"
                     for n, h in rows)


# ------------------------------------------------------------------ السباق (hedged)
def jk116_race(groups, ok=bool, timeout=None):
    """groups = [[(name, fn), ...], [...]]. المجموعة الاولى بتبدأ فورا، والتالية بعد JK116_HEDGE او لو الاولى خلصت فاشلة.
    بترجع (النتيجة, اسم المنصة) لاول نتيجة تعدّي ok، او (None, None)."""
    timeout = timeout or JK116_TIMEOUT
    live = [[(n, f) for n, f in g if not _h_down(n)] or list(g) for g in groups if g]
    live = [g for g in live if g]
    if not live:
        return None, None
    deadline = _t_time.time() + timeout
    pending, started = {}, {}
    gi = 0

    def launch(g):
        for name, fn in g:
            t0 = _t_time.time()
            fut = _JK116_POOL.submit(fn)
            pending[fut] = name
            started[fut] = t0

    launch(live[0])
    gi = 1
    next_launch = _t_time.time() + JK116_HEDGE
    try:
        while (pending or gi < len(live)) and _t_time.time() < deadline:
            now = _t_time.time()
            wait_t = (min(deadline, next_launch) if gi < len(live) else deadline) - now
            if pending:
                done, _ = _t_cf.wait(list(pending), timeout=max(0.01, wait_t), return_when=_t_cf.FIRST_COMPLETED)
            else:
                done = set()
            for fut in done:
                name = pending.pop(fut)
                try:
                    res = fut.result()
                except Exception:
                    _h_fail(name)
                    continue
                if ok(res):
                    _h_ok(name, (_t_time.time() - started[fut]) * 1000)
                    return res, name
                _h_fail(name)
            if gi < len(live) and (_t_time.time() >= next_launch or not pending):
                launch(live[gi])
                gi += 1
                next_launch = _t_time.time() + JK116_HEDGE
        return None, None
    finally:
        for fut in pending:
            fut.cancel()


# ------------------------------------------------------------------ مصادر البحث (قوايم مرشحين)
def _yt_url(v):
    return f"https://www.youtube.com/watch?v={v}"


def _flat_search(spec):
    import yt_dlp
    opts = {**jk_ydl_base(), "extract_flat": True, "skip_download": True, "ignore_no_formats_error": True,
            "socket_timeout": 8, "retries": 1, "extractor_retries": 1, "fragment_retries": 1}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(spec, download=False)
    return (info or {}).get("entries") or []


def _norm_flat(entries, src):
    out = []
    for e in entries:
        if not isinstance(e, dict):
            continue
        url = e.get("url") or e.get("webpage_url")
        vid = e.get("id") if src in ("yt", "ytm") else None
        if src in ("yt", "ytm"):
            vid = vid or _jk_yt_id(url or "")
            if not vid:
                continue
            url = _yt_url(vid)
        if not url or not e.get("title"):
            continue
        out.append({"id": vid or url, "yt": vid if src in ("yt", "ytm") else None, "url": url, "title": e.get("title"),
                    "uploader": e.get("uploader") or e.get("channel"), "channel": e.get("channel") or e.get("uploader"),
                    "duration": e.get("duration"), "view_count": e.get("view_count"), "src": src})
    return out


def _s_yt(q):
    return _norm_flat(_flat_search(f"ytsearch8:{q}"), "yt")


def _s_yt_q(q):
    return _norm_flat(_flat_search(f"ytsearch8:{q}"), "yt")


def _s_ytm(q):
    return _norm_flat(_flat_search("https://music.youtube.com/search?q=" + _t_up.quote(q) + "#songs"), "ytm")


def _s_sc(q):
    return _norm_flat(_flat_search(f"scsearch8:{q}"), "sc")


def _s_extra(spec, q):
    return _norm_flat(_flat_search(f"{spec}:{q}"), "x")


def _s_piped(base, q):
    out = []
    for flt in ("music_songs", "videos"):
        r = _jk_http_get(f"{base}/search?q={_t_up.quote(q)}&filter={flt}", timeout=7).json()
        for it in (r.get("items") or []):
            v = _jk_yt_id(it.get("url") or "")
            if v and it.get("title"):
                out.append({"id": v, "yt": v, "url": _yt_url(v), "title": it.get("title"), "uploader": it.get("uploaderName"),
                            "channel": it.get("uploaderName"), "duration": it.get("duration"), "view_count": it.get("views"),
                            "src": "piped"})
        if out:
            break
    return out


def _s_inv(base, q):
    r = _jk_http_get(f"{base}/api/v1/search?q={_t_up.quote(q)}&type=video", timeout=7).json()
    out = []
    for it in (r or []):
        v = it.get("videoId")
        if v and it.get("title"):
            out.append({"id": v, "yt": v, "url": _yt_url(v), "title": it.get("title"), "uploader": it.get("author"),
                        "channel": it.get("author"), "duration": it.get("lengthSeconds"), "view_count": it.get("viewCount"),
                        "src": "inv"})
    return out


def _s_dm(q):
    """Dailymotion API العام (من غير مفتاح) - مصدر افلام/مسلسلات/حلقات"""
    r = _jk_http_get("https://api.dailymotion.com/videos?limit=10&fields=id,title,duration,views_total,owner.screenname"
                     "&search=" + _t_up.quote(q), timeout=7).json()
    out = []
    for it in (r.get("list") or []):
        if it.get("id") and it.get("title"):
            out.append({"id": "dm:" + it["id"], "yt": None, "url": "https://www.dailymotion.com/video/" + it["id"],
                        "title": it["title"], "uploader": it.get("owner.screenname"), "channel": it.get("owner.screenname"),
                        "duration": it.get("duration"), "view_count": it.get("views_total"), "src": "dm"})
    return out


def _s_archive(q):
    """Archive.org (افلام وملكية عامة) - بيتشغّل بـ yt-dlp"""
    qq = f'({q}) AND mediatype:(movies)'
    r = _jk_http_get("https://archive.org/advancedsearch.php?rows=8&output=json&fl[]=identifier&fl[]=title&fl[]=downloads&q="
                     + _t_up.quote(qq), timeout=7).json()
    out = []
    for it in ((r.get("response") or {}).get("docs") or []):
        if it.get("identifier") and it.get("title"):
            t = it["title"] if isinstance(it["title"], str) else " ".join(it["title"])
            out.append({"id": "ia:" + it["identifier"], "yt": None, "url": "https://archive.org/details/" + it["identifier"],
                        "title": t, "uploader": "archive.org", "channel": "archive.org", "duration": None,
                        "view_count": it.get("downloads"), "src": "ia"})
    return out


def _movie_variant(q):
    ar = bool(_t_re.search(r"[\u0600-\u06FF]", q))
    if any(w in jk116_norm(q) for w in ("فيلم", "movie", "film", "مسلسل", "full")):
        return q + (" كامل" if ar else " full movie")
    return q + (" فيلم كامل" if ar else " full movie")


def jk116_candidates(q, video=False, movie=False):
    """مرشحين من اسرع منصة بترد؛ بترجع [] لو كل المنصات فشلت"""
    key = (jk116_norm(q), bool(video), bool(movie))
    hit = _JK116_SCACHE.get(key)
    if hit and _t_time.time() - hit[0] < 600:
        return list(hit[1])
    p0 = [("s:yt", lambda: _s_yt(q))]
    if JK_PIPED:
        p0.append(("s:piped", lambda: _s_piped(JK_PIPED[0], q)))
    if JK_INVIDIOUS:
        p0.append(("s:inv", lambda: _s_inv(JK_INVIDIOUS[0], q)))
    p1 = [("s:ytm", lambda: _s_ytm(q)), ("s:sc", lambda: _s_sc(q))]
    if video:
        p1 = [("s:dm", lambda: _s_dm(q)), ("s:ia", lambda: _s_archive(q))]     # SoundCloud/YTM صوت بس، مش للفيديو
        if movie:
            mv = _movie_variant(q)
            p0.append(("s:yt-movie", lambda: _s_yt_q(mv)))
    p1 += [(f"s:piped{i}", (lambda b=b: _s_piped(b, q))) for i, b in enumerate(JK_PIPED[1:], 1)]
    p1 += [(f"s:inv{i}", (lambda b=b: _s_inv(b, q))) for i, b in enumerate(JK_INVIDIOUS[1:], 1)]
    p1 += [(f"s:{spec}", (lambda s=spec: _s_extra(s.split("search")[0] + "search" + (s.split("search")[1] or "5"), q)))
           for spec in JK116_EXTRA]
    res, _ = jk116_race([p0, p1], ok=lambda r: bool(r))
    res = res or []
    if res:
        if len(_JK116_SCACHE) > 2000:
            _JK116_SCACHE.clear()
        _JK116_SCACHE[key] = (_t_time.time(), res)
    return list(res)


# ------------------------------------------------------------------ مصادر الستريم (لفيديو يوتيوب معروف)
def _stream_yt(vid, q, video, client):
    import yt_dlp
    opts = {**jk_with_client({**jk_ydl_base(), "skip_download": True}, client), "ignore_no_formats_error": True,
            "socket_timeout": 8, "retries": 1, "extractor_retries": 1, "fragment_retries": 1}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(_yt_url(vid), download=False)
    stream, audio, hdrs, isv = _jk_pick(info, video)
    if not stream:
        raise RuntimeError("no playable formats")
    it = _jk_item(info, q, video, stream, audio, hdrs, isv)
    it["duration_s"] = info.get("duration")
    it["id"] = vid
    return it


def _stream_piped(base, vid, q, video):
    d = _jk_http_get(f"{base}/streams/{vid}", timeout=14).json()
    d["_id"] = vid
    it = _jk_fmt_piped(d, q, video)
    if not it:
        raise RuntimeError("piped: no streams")
    it["duration_s"] = d.get("duration")
    it["id"] = vid
    return it


def _stream_inv(base, vid, q, video):
    d = _jk_http_get(f"{base}/api/v1/videos/{vid}?local=true", timeout=14).json()
    comb_urls = {f.get("url") for f in d.get("formatStreams", [])}
    fixed = []
    for f in d.get("formatStreams", []) + d.get("adaptiveFormats", []):
        u = f.get("url")
        if not u:
            continue
        if u.startswith("/"):
            u = base + u
        mt = str(f.get("type") or "")
        res = str(f.get("resolution") or "")
        h = int(res.rstrip("p") or 0) if res.endswith("p") and res.rstrip("p").isdigit() else 0
        fixed.append({"url": u, "protocol": "https", "vcodec": "avc" if mt.startswith("video") else "none",
                      "acodec": "mp4a" if ("audio" in mt or f.get("url") in comb_urls) else "none", "height": h,
                      "abr": int(f.get("bitrate") or 0) // 1000 if mt.startswith("audio") else 0,
                      "tbr": int(f.get("bitrate") or 0) // 1000})
    info = {"title": d.get("title"), "duration": d.get("lengthSeconds"), "view_count": d.get("viewCount"),
            "uploader": d.get("author"), "formats": fixed, "webpage_url": _yt_url(vid),
            "thumbnail": (d.get("videoThumbnails") or [{}])[0].get("url")}
    stream, audio, hdrs, isv = _jk_pick(info, video)
    if not stream:
        raise RuntimeError("invidious: no streams")
    it = _jk_item(info, q, video, stream, audio, hdrs, isv)
    it["duration_s"] = d.get("lengthSeconds")
    it["id"] = vid
    return it


def jk116_stream_for(vid, q, video):
    """سباق بين كل طرق جلب ستريم فيديو يوتيوب. المجموعة 0 اسرع/اوثق الطرق، المجموعة 1 احتياطي"""
    ok = lambda r: bool(r and r.get("stream"))
    g0 = [("yt:default", lambda: _stream_yt(vid, q, video, None)), ("yt:android", lambda: _stream_yt(vid, q, video, ["android"]))]
    g1 = [("yt:ios", lambda: _stream_yt(vid, q, video, ["ios"]))]
    for i, b in enumerate(JK_PIPED):
        (g0 if i == 0 else g1).append((f"piped:{i}", (lambda b=b: _stream_piped(b, vid, q, video))))
    for i, b in enumerate(JK_INVIDIOUS):
        (g0 if i == 0 else g1).append((f"inv:{i}", (lambda b=b: _stream_inv(b, vid, q, video))))
    res, _ = jk116_race([g0, g1], ok=ok, timeout=min(JK116_TIMEOUT, 12))
    return res


def _stream_other(cand, q, video):
    """مرشح من منصة غير يوتيوب (SoundCloud ...): yt-dlp مباشر على رابطه"""
    it = _jk_ytdlp_generic(cand["url"], q, video)
    it["duration_s"] = cand.get("duration")
    return it


# ------------------------------------------------------------------ الـ resolver الجديد
def _copy(it):
    return dict(it) if it else it


def _resolve_core(q, video):
    last = None
    movie = jk116_is_movie(q, video)
    search_q = q
    # روابط منصات الموسيقى المحمية (Spotify/Apple/...) -> الاسم
    if _jk_is_url(q) and _jk_is_meta(q):
        name = _jk_meta_query(q)
        if not name:
            raise RuntimeError("مقدرتش اقرا اسم الاغنية من الرابط ده، اكتب اسمها بدل الرابط")
        search_q = name
    # رابط يوتيوب مباشر
    if _jk_is_url(search_q) and _jk_is_yt(search_q):
        vid = _jk_yt_id(search_q)
        if vid:
            it = jk116_stream_for(vid, q, video)
            if it:
                it["query"] = q
                return it
        # يوتيوب فشل: ندوّر بعنوان الفيديو على باقي المنصات
        title = _jk_oembed_title(search_q)
        if not title:
            raise RuntimeError("مقدرتش اجيب الفيديو ده ولا اعرف اسمه، جرب اكتب اسم الاغنية")
        search_q = title
    # رابط منصة تانية (SoundCloud / TikTok / Instagram ...): الطريقة الجاهزة (yt-dlp مباشر) ثم بحث بالاسم
    elif _jk_is_url(search_q):
        try:
            return _jk116_prev_resolve(q, video)
        except Exception as e:
            last = e
        name = _jk_meta_query(search_q)
        if not name:
            raise RuntimeError(jk_clean_err(last) if last else "الرابط ده مش مدعوم")
        search_q = name

    cands = jk116_rank(search_q, jk116_candidates(search_q, video, movie), limit=3, movie=movie)
    for cand in cands:
        try:
            if cand.get("yt"):
                it = jk116_stream_for(cand["yt"], q, video)
            else:
                it = _stream_other(cand, q, video)
            if it and it.get("stream"):
                it["query"] = q
                return it
        except Exception as e:
            last = e
    # اخر محاولة: كل المنصات التانية بنفس الاسم (SoundCloud ...) ثم السلسلة القديمة
    try:
        others = jk116_rank(search_q, [c for c in jk116_candidates(search_q, video, movie) if not c.get("yt")], limit=2, movie=movie)
        for cand in others:
            try:
                it = _stream_other(cand, q, video)
                if it and it.get("stream"):
                    it["query"] = q
                    return it
            except Exception as e:
                last = e
    except Exception as e:
        last = e
    try:
        it = _jk116_prev_resolve(search_q, video)
        if it:
            it["query"] = q
            return it
    except Exception as e:
        last = e
    raise RuntimeError("مقدرتش اجيب الاغنية من اي منصة، جرب اسم تاني او رابط مباشر" +
                       (f"\n({jk_clean_err(last)[:80]})" if last else ""))


def jk_resolve(q, video=False):
    q = (q or "").strip()
    if not JK116_ON or not q:
        return _jk116_prev_resolve(q, video)
    key = (jk116_norm(q) if not _jk_is_url(q) else q, bool(video))
    now = _t_time.time()
    hit = _JK116_CACHE.get(key)
    if hit and now - hit[0] < JK116_TTL:
        it = _copy(hit[1])
        it["query"] = q
        return it
    with _JK116_LOCK:
        fut = _JK116_FLIGHT.get(key)
        owner = fut is None
        if owner:
            fut = _t_cf.Future()
            _JK116_FLIGHT[key] = fut
    if not owner:
        return _copy(fut.result(timeout=JK116_TIMEOUT * 3))
    try:
        it = _resolve_core(q, video)
        if len(_JK116_CACHE) > 1000:
            _JK116_CACHE.clear()
        _JK116_CACHE[key] = (_t_time.time(), it)
        fut.set_result(it)
        return _copy(it)
    except BaseException as e:
        fut.set_exception(e)
        raise
    finally:
        with _JK116_LOCK:
            _JK116_FLIGHT.pop(key, None)


# ------------------------------------------------------------------ التحميل: الطريقة القديمة + بديلة تتسابق
def _http_download(item, out_base, want_video, max_size, cancel):
    import shutil
    import subprocess
    import requests
    px = _t_os.environ.get("JK_PROXY")
    proxies = {"http": px, "https": px} if px else None

    def grab(url, path):
        h = {"User-Agent": _JK_UA, **(item.get("headers") or {})}
        with requests.get(url, headers=h, stream=True, timeout=20, proxies=proxies) as r:
            r.raise_for_status()
            size = int(r.headers.get("Content-Length") or 0)
            if max_size and size and size > max_size:
                raise RuntimeError("file too large")
            got = 0
            with open(path, "wb") as f:
                for chunk in r.iter_content(1 << 16):
                    if cancel.is_set():
                        raise RuntimeError("cancelled")
                    got += len(chunk)
                    if max_size and got > max_size:
                        raise RuntimeError("file too large")
                    f.write(chunk)
        return path

    ff = shutil.which("ffmpeg")
    main = grab(item["stream"], out_base + (".mp4" if want_video else ".m4a"))
    if item.get("audio"):
        aud = grab(item["audio"], out_base + ".audio")
        if ff:
            merged = out_base + ".merged.mp4"
            subprocess.run([ff, "-y", "-loglevel", "error", "-i", main, "-i", aud, "-c", "copy", merged], check=True, timeout=300)
            _t_os.replace(merged, main)
        _t_os.remove(aud)
    return main


def jk116_download_alt(q, fmts, extra, cancel):
    want_video = any(("height" in f or "mp4" in f) for f in fmts[:2])
    it = jk_resolve(q, want_video)
    _t_os.makedirs(JK_TMP, exist_ok=True)
    base = _t_os.path.join(JK_TMP, f"t116_{abs(hash((q, _t_time.time())))}")
    path = _http_download(it, base, want_video and it.get("video"), (extra or {}).get("max_filesize"), cancel)
    pps = (extra or {}).get("postprocessors") or []
    if any(p.get("key") == "FFmpegExtractAudio" for p in pps):
        import shutil
        import subprocess
        ff = shutil.which("ffmpeg")
        if ff:
            mp3 = base + ".mp3"
            subprocess.run([ff, "-y", "-loglevel", "error", "-i", path, "-vn", "-b:a", "128k", mp3], check=True, timeout=300)
            if _t_os.path.exists(mp3):
                path = mp3
    dur = it.get("duration_s")
    try:
        dur = int(float(dur)) if dur not in (None, "") else 0
    except Exception:
        dur = 0
    info = {"title": it.get("title"), "duration": dur, "webpage_url": it.get("url"), "original_url": it.get("url"),
            "uploader": it.get("uploader"), "channel": it.get("uploader"), "thumbnail": it.get("thumb"),
            "view_count": it.get("views"), "id": it.get("id") or ""}
    return info, path


def jk_ydl_download(q, fmts, extra=None):
    q = (q or "").strip()
    if not JK116_ON:
        return _jk116_prev_download(q, fmts, extra)
    cancel = _t_th.Event()
    primary = _JK116_POOL.submit(_jk116_prev_download, q, fmts, extra)
    futs = {primary: "classic"}
    alt = None
    started_alt = False
    deadline = _t_time.time() + JK116_TIMEOUT * 4
    errors = []
    t_alt = _t_time.time() + JK116_HEDGE * 2
    won = None
    try:
        while futs and _t_time.time() < deadline:
            if not started_alt and (_t_time.time() >= t_alt or primary.done()):
                alt = _JK116_POOL.submit(jk116_download_alt, q, list(fmts), extra, cancel)
                futs[alt] = "alt"
                started_alt = True
            done, _ = _t_cf.wait(list(futs), timeout=0.2, return_when=_t_cf.FIRST_COMPLETED)
            for f in done:
                name = futs.pop(f)
                try:
                    res = f.result()
                except Exception as e:
                    errors.append(e)
                    _h_fail("dl:" + name)
                    continue
                if res and res[1] and _t_os.path.exists(res[1]):
                    _h_ok("dl:" + name, 0)
                    won = res
                    return res
                errors.append(RuntimeError("empty download"))
        raise errors[-1] if errors else RuntimeError("download failed")
    finally:
        cancel.set()
        for f in futs:
            f.cancel()

        def _cleanup(fs, winner):
            for f in fs:
                try:
                    r = f.result(timeout=600)
                    if r and r[1] and (winner is None or r[1] != winner[1]):
                        for ext in ("", ".mp3", ".m4a", ".mp4"):
                            p = _t_os.path.splitext(r[1])[0] + ext
                            if winner and p == winner[1]:
                                continue
                            if _t_os.path.exists(p):
                                _t_os.remove(p)
                except Exception:
                    pass
        if futs:
            _t_th.Thread(target=_cleanup, args=(list(futs), won), daemon=True).start()


# ------------------------------------------------------------------ امر البحث: اسرع منصة
def jk116_search_entries(q, limit=5):
    cands = jk116_rank(q, jk116_candidates(q), limit=limit)
    return [{"title": c["title"], "url": c["url"], "duration": c.get("duration"), "view_count": c.get("view_count"),
             "channel": c.get("channel") or c.get("uploader")} for c in cands]


def jk_cmd_search(m, q):
    if not JK116_ON and callable(_jk116_prev_search):
        return _jk116_prev_search(m, q)
    blocked = globals().get("_fp_blocked")
    try:
        if callable(blocked) and blocked(m, "yt"):
            return
    except Exception:
        pass
    try:
        nsfw = globals().get("jk_is_nsfw")
        if callable(nsfw) and nsfw(q):
            return m.reply(f"<b>{JK_NSFW_MSG}</b>", quote=True, parse_mode=_enums.ParseMode.HTML)
    except Exception:
        pass
    try:
        blocks = jk37_search_blocks(jk116_search_entries(q, JK37_SEARCH_MAX))
        if not blocks:
            return m.reply(f"{jk_k()} مفيش نتائج", quote=True)
        return m.reply("\n\n".join(blocks), quote=True, disable_web_page_preview=True)
    except Exception as e:
        return m.reply(f"{jk_k()} خطأ في البحث: {str(e)[:120]}", quote=True)
