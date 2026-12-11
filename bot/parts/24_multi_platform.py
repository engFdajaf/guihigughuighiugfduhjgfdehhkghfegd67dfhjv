# -*- coding: utf-8 -*-
"""تشغيل من كل المنصات: بيعمل override لـ jk_resolve / jk_ydl_download / jk_ydl_base / jk_cookies
من غير ما نعدّل ملف 13 (المختوم). لازم يتحمّل بعد 13 (آخر ملف في manifest.json).

ترتيب المحاولات لما المطلوب اسم اغنية او رابط يوتيوب:
  1) الطريقة الاصلية (yt-dlp بكل عملاء يوتيوب + cookies + proxy لو متوفرين)
  2) Piped / Invidious (بدون cookies)
  3) SoundCloud بالاسم (بدون cookies)
اما روابط المنصات التانية فبتتحول لـ:
  - Spotify / Apple Music / Deezer / Anghami / Shazam ... -> بنجيب الاسم من الصفحة ونبحث عنه
  - SoundCloud / TikTok / Instagram / Facebook / Twitter / Vimeo / Twitch / Dailymotion ... -> yt-dlp مباشرة
متغيرات بيئة اختيارية:
  JK_PROXY            مثال: http://user:pass@host:port  (او socks5://...)
  YT_COOKIES          محتوى ملف cookies.txt كامل
  YT_COOKIES_B64      نفس الشيء بس base64
  JK_PIPED            روابط Piped API مفصولة بفاصلة
  JK_INVIDIOUS        روابط Invidious مفصولة بفاصلة
"""
import os as _mp_os
import re as _mp_re
import json as _mp_json
import base64 as _mp_b64
import tempfile as _mp_tmp
import urllib.parse as _mp_up

_JK_ORIG_RESOLVE = jk_resolve
_JK_ORIG_COOKIES = jk_cookies
_JK_ORIG_YDL_BASE = jk_ydl_base
_JK_ORIG_DOWNLOAD = jk_ydl_download

JK_PIPED = [u.strip().rstrip("/") for u in (_mp_os.environ.get("JK_PIPED") or
            "https://pipedapi.kavin.rocks,https://pipedapi.adminforge.de,https://api.piped.yt").split(",") if u.strip()]
JK_INVIDIOUS = [u.strip().rstrip("/") for u in (_mp_os.environ.get("JK_INVIDIOUS") or
                "https://inv.nadeko.net,https://yewtu.be,https://invidious.nerdvpn.de").split(",") if u.strip()]

_JK_UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) "
          "Chrome/124.0 Mobile Safari/537.36")

_JK_YT_HOSTS = ("youtube.com", "youtu.be", "youtube-nocookie.com")
# منصات لازم نجيب منها الاسم ونبحث عنه (محمية DRM او مش بتدي ملف صوت)
_JK_META_HOSTS = ("spotify.com", "spotify.link", "music.apple.com", "itunes.apple.com", "deezer.com", "deezer.page.link",
                  "anghami.com", "play.anghami.com", "shazam.com", "tidal.com", "music.amazon", "napster.com",
                  "audiomack.com/song", "genius.com")


def _jk_host(u):
    try:
        h = (_mp_up.urlparse(u).netloc or "").lower()
        return h[4:] if h.startswith("www.") else h
    except Exception:
        return ""


def _jk_is_url(q):
    return bool(_mp_re.match(r"^https?://", (q or "").strip(), _mp_re.I))


def _jk_is_yt(q):
    h = _jk_host(q)
    return any(h == d or h.endswith("." + d) for d in _JK_YT_HOSTS)


def _jk_is_meta(q):
    s = (q or "").lower()
    h = _jk_host(q)
    return any(d in h or d in s.split("?")[0] for d in _JK_META_HOSTS)


def _jk_yt_id(q):
    m = _mp_re.search(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([A-Za-z0-9_-]{11})", q or "")
    return m.group(1) if m else None


# ---------- cookies / proxy ----------
def jk_cookies():
    p = _JK_ORIG_COOKIES()
    if p:
        return p
    raw = _mp_os.environ.get("YT_COOKIES")
    b64 = _mp_os.environ.get("YT_COOKIES_B64")
    try:
        if not raw and b64:
            raw = _mp_b64.b64decode(b64).decode("utf-8", "ignore")
        if raw and raw.strip():
            path = _mp_os.path.join(_mp_tmp.gettempdir(), "jk_cookies_env.txt")
            if not _mp_os.path.exists(path) or open(path, encoding="utf-8").read() != raw:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(raw)
            return path
    except Exception as e:
        print(f"jk cookies env: {e}")
    return None


def jk_ydl_base():
    base = _JK_ORIG_YDL_BASE()
    px = _mp_os.environ.get("JK_PROXY")
    if px:
        base["proxy"] = px
    base.setdefault("geo_bypass", True)
    base["extractor_retries"] = 2
    return base


# ---------- helpers ----------
def _jk_http_get(url, timeout=12, **kw):
    import requests
    px = _mp_os.environ.get("JK_PROXY")
    proxies = {"http": px, "https": px} if px else None
    return requests.get(url, timeout=timeout, headers={"User-Agent": _JK_UA, "Accept-Language": "en,ar;q=0.8"},
                        proxies=proxies, **kw)


def _jk_meta_query(url):
    """يجيب 'اسم الاغنية + الفنان' من صفحة Spotify/Apple/Deezer/Anghami... عن طريق og tags"""
    try:
        r = _jk_http_get(url, timeout=15, allow_redirects=True)
        html = r.text[:400000]
    except Exception:
        return None

    def og(prop):
        m = _mp_re.search(r'<meta[^>]+(?:property|name)=["\']%s["\'][^>]+content=["\']([^"\']+)["\']' % prop, html, _mp_re.I) or \
            _mp_re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\']%s["\']' % prop, html, _mp_re.I)
        return _jk_unesc(m.group(1)) if m else ""

    title, desc = og("og:title"), og("og:description")
    if not title:
        m = _mp_re.search(r"<title>([^<]+)</title>", html, _mp_re.I)
        title = _jk_unesc(m.group(1)) if m else ""
    if not title:
        return None
    for junk in (" | Spotify", " on Apple Music", " - Apple Music", " | Deezer", " on Anghami", "| Shazam", " - song and lyrics by"):
        title = title.replace(junk, "")
    title = _mp_re.sub(r"\s+(?:by|-)\s+Apple Music.*$", "", title).strip()
    extra = ""
    if desc and "spotify" in url.lower():
        # مثال Spotify: "Artist · Song · 2021"
        extra = " ".join(p.strip() for p in desc.split("·")[:1])
    q = f"{title} {extra}".strip()
    return q[:150] or None


def _jk_unesc(s):
    import html as _h
    return _h.unescape(s or "").strip()


def _jk_oembed_title(url):
    """عنوان فيديو يوتيوب بدون ما نمر على يوتيوب نفسه المحجوب (noembed) - لاستخدامه في البحث على SoundCloud"""
    for api in ("https://noembed.com/embed?url=", "https://www.youtube.com/oembed?format=json&url="):
        try:
            d = _jk_http_get(api + _mp_up.quote(url, safe=""), timeout=8).json()
            t = d.get("title")
            if t:
                return t if not d.get("author_name") or d["author_name"].lower() in t.lower() else f"{t} {d['author_name']}"
        except Exception:
            continue
    return None


def _jk_has(f, k):
    return f.get(k) not in (None, "none")


def _jk_pick(info, video):
    fl = [f for f in (info.get("formats") or []) if f.get("url") and f.get("protocol") != "mhtml"
          and "storyboard" not in str(f.get("format_note") or "").lower()]
    comb = [f for f in fl if _jk_has(f, "vcodec") and _jk_has(f, "acodec")]
    vonly = [f for f in fl if _jk_has(f, "vcodec") and not _jk_has(f, "acodec")]
    aonly = [f for f in fl if _jk_has(f, "acodec") and not _jk_has(f, "vcodec")]
    key_v = lambda f: ((f.get("height") or 0), (f.get("tbr") or 0))
    key_a = lambda f: ((f.get("abr") or 0), (f.get("tbr") or 0))
    # http(s) مباشر افضل من m3u8 لو متاح
    def pref(lst):
        d = [f for f in lst if str(f.get("protocol") or "").startswith("http") and "m3u8" not in str(f.get("protocol"))]
        return d or lst
    if video:
        c = [f for f in comb if (f.get("height") or 0) <= 720] or comb
        if c:
            f = max(pref(c), key=key_v)
            return f["url"], None, f.get("http_headers"), True
        v = [f for f in vonly if (f.get("height") or 0) <= 480] or vonly
        if v and aonly:
            fv, fa = max(pref(v), key=key_v), max(pref(aonly), key=key_a)
            return fv["url"], fa["url"], fv.get("http_headers"), True
    if aonly:
        f = max(pref(aonly), key=key_a)
        return f["url"], None, f.get("http_headers"), False
    if comb:
        f = min(pref(comb), key=key_v)
        return f["url"], None, f.get("http_headers"), False
    if fl:
        f = fl[-1]
        return f["url"], None, f.get("http_headers"), bool(_jk_has(f, "vcodec"))
    if info.get("url"):
        return info["url"], None, info.get("http_headers"), bool(_jk_has(info, "vcodec"))
    return None, None, None, False


def _jk_item(info, q, video, stream, audio, hdrs, is_video):
    return {
        "title": info.get("title") or "Unknown", "dur": jk_fmt_dur(info.get("duration")),
        "url": info.get("webpage_url") or info.get("original_url") or q, "stream": stream, "audio": audio,
        "headers": hdrs or info.get("http_headers"), "thumb": info.get("thumbnail"),
        "uploader": info.get("uploader") or info.get("channel") or info.get("artist") or "",
        "views": info.get("view_count"), "query": q, "video": bool(video and is_video), "local": False,
    }


def _jk_ytdlp_generic(target, q, video):
    """yt-dlp مباشر (لأي منصة مدعومة) من غير extractor_args بتاعة يوتيوب"""
    import yt_dlp
    opts = {**jk_ydl_base(), "skip_download": True, "ignore_no_formats_error": True}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(target, download=False)
    if info.get("entries"):
        info = next((e for e in info["entries"] if e), None) or info
    stream, audio, hdrs, isv = _jk_pick(info, video)
    if not stream:
        raise RuntimeError("no playable formats")
    return _jk_item(info, q, video, stream, audio, hdrs, isv)


# ---------- Piped / Invidious ----------
def _jk_fmt_piped(d, q, video):
    aud = [s for s in d.get("audioStreams", []) if s.get("url")]
    vid = [s for s in d.get("videoStreams", []) if s.get("url")]
    comb = [s for s in vid if not s.get("videoOnly")]
    info = {"title": d.get("title"), "duration": d.get("duration"), "thumbnail": d.get("thumbnailUrl"),
            "uploader": d.get("uploader"), "view_count": d.get("views"),
            "webpage_url": f"https://www.youtube.com/watch?v={d.get('_id')}" if d.get("_id") else q}
    if video and comb:
        s = max([x for x in comb if (x.get("height") or 0) <= 720] or comb, key=lambda x: x.get("height") or 0)
        return _jk_item(info, q, video, s["url"], None, None, True)
    if video and vid and aud:
        vo = max([x for x in vid if (x.get("height") or 0) <= 480] or vid, key=lambda x: x.get("height") or 0)
        return _jk_item(info, q, video, vo["url"], max(aud, key=lambda x: x.get("bitrate") or 0)["url"], None, True)
    if aud:
        return _jk_item(info, q, video, max(aud, key=lambda x: x.get("bitrate") or 0)["url"], None, None, False)
    return None


def _jk_piped(q, video):
    vid = _jk_yt_id(q) if _jk_is_url(q) else None
    for base in JK_PIPED:
        try:
            v = vid
            if not v:
                r = _jk_http_get(f"{base}/search?q={_mp_up.quote(q)}&filter=music_songs", timeout=12).json()
                items = r.get("items") or []
                if not items:
                    r = _jk_http_get(f"{base}/search?q={_mp_up.quote(q)}&filter=videos", timeout=12).json()
                    items = r.get("items") or []
                v = _jk_yt_id(items[0]["url"]) if items else None
            if not v:
                continue
            d = _jk_http_get(f"{base}/streams/{v}", timeout=15).json()
            d["_id"] = v
            it = _jk_fmt_piped(d, q, video)
            if it:
                return it
        except Exception:
            continue
    return None


def _jk_invidious(q, video):
    vid = _jk_yt_id(q) if _jk_is_url(q) else None
    for base in JK_INVIDIOUS:
        try:
            v = vid
            if not v:
                r = _jk_http_get(f"{base}/api/v1/search?q={_mp_up.quote(q)}&type=video", timeout=12).json()
                v = r[0]["videoId"] if r else None
            if not v:
                continue
            d = _jk_http_get(f"{base}/api/v1/videos/{v}?local=true", timeout=15).json()
            fmts = d.get("formatStreams", []) + d.get("adaptiveFormats", [])
            fixed = []
            comb_urls = {f.get("url") for f in d.get("formatStreams", [])}
            for f in fmts:
                u = f.get("url")
                if not u:
                    continue
                if u.startswith("/"):
                    u = base + u
                mt = str(f.get("type") or "")
                h = int(str(f.get("resolution") or "0p").rstrip("p") or 0) if str(f.get("resolution") or "").endswith("p") else 0
                fixed.append({"url": u, "protocol": "https", "vcodec": "avc" if mt.startswith("video") else "none",
                              "acodec": "mp4a" if ("audio" in mt or f.get("url") in comb_urls) else "none",
                              "height": h, "abr": int(f.get("bitrate") or 0) // 1000 if mt.startswith("audio") else 0,
                              "tbr": int(f.get("bitrate") or 0) // 1000})
            info = {"title": d.get("title"), "duration": d.get("lengthSeconds"), "view_count": d.get("viewCount"),
                    "uploader": d.get("author"), "formats": fixed,
                    "webpage_url": f"https://www.youtube.com/watch?v={v}",
                    "thumbnail": (d.get("videoThumbnails") or [{}])[0].get("url")}
            stream, audio, hdrs, isv = _jk_pick(info, video)
            if stream:
                return _jk_item(info, q, video, stream, audio, hdrs, isv)
        except Exception:
            continue
    return None


# ---------- الـ resolver الجديد ----------
def _jk_search_title(q):
    """الاسم المستخدم للبحث البديل (SoundCloud)"""
    if not _jk_is_url(q):
        return q
    if _jk_is_yt(q):
        return _jk_oembed_title(q)
    return _jk_meta_query(q)


def jk_resolve(q, video=False):
    q = (q or "").strip()
    last = None
    # 1) روابط منصات الموسيقى المحمية -> نجيب الاسم ونكمل كأنه بحث
    search_q = q
    if _jk_is_url(q) and _jk_is_meta(q):
        name = _jk_meta_query(q)
        if not name:
            raise RuntimeError("مقدرتش اقرا اسم الاغنية من الرابط ده، اكتب اسمها بدل الرابط")
        search_q = name
    # 2) رابط من منصة غير يوتيوب -> yt-dlp مباشر (SoundCloud/TikTok/Instagram/Facebook/Twitter/Vimeo/...)
    if _jk_is_url(search_q) and not _jk_is_yt(search_q):
        try:
            it = _jk_ytdlp_generic(search_q, q, video)
            return it
        except Exception as e:
            last = e
        name = _jk_meta_query(search_q)
        if name:
            search_q = name
        else:
            raise RuntimeError(jk_clean_err(last) if last else "الرابط ده مش مدعوم")
    # 3) يوتيوب (او بحث بالاسم): الطريقة الاصلية
    try:
        it = _JK_ORIG_RESOLVE(search_q, video)
        if it and it.get("stream"):
            it["query"] = q
            return it
    except Exception as e:
        last = e
    # 4) Piped ثم Invidious
    it = _jk_piped(search_q, video) or _jk_invidious(search_q, video)
    if it:
        it["query"] = q
        return it
    # 5) SoundCloud بالاسم
    name = _jk_search_title(search_q)
    if name:
        try:
            it = _jk_ytdlp_generic(f"scsearch1:{name}", q, video)
            it["query"] = q
            return it
        except Exception as e:
            last = e
    raise RuntimeError("مقدرتش اجيب الاغنية من اي منصة، جرب اسم تاني او رابط مباشر" +
                       (f"\n({jk_clean_err(last)[:80]})" if last else ""))


# ---------- التحميل (اوامر تحميل / يوت / فيديو) ----------
def jk_ydl_download(q, fmts, extra=None):
    import yt_dlp
    q = (q or "").strip()
    search_q = q
    if _jk_is_url(q) and _jk_is_meta(q):
        name = _jk_meta_query(q)
        if not name:
            raise RuntimeError("مقدرتش اقرا اسم الاغنية من الرابط ده، اكتب اسمها بدل الرابط")
        search_q = name
    last = None
    if not _jk_is_url(search_q) or _jk_is_yt(search_q):
        try:
            return _JK_ORIG_DOWNLOAD(search_q, fmts, extra)
        except Exception as e:
            last = e
        name = _jk_search_title(search_q)
        targets = [f"scsearch1:{name}"] if name else []
    else:
        targets = [search_q]
    _mp_os.makedirs(JK_TMP, exist_ok=True)
    selectors = list(dict.fromkeys(list(fmts) + ["best", "worst"]))[:5]
    for target in targets:
        for f in selectors:
            opts = {**jk_ydl_base(), "outtmpl": _mp_os.path.join(JK_TMP, "%(id)s.%(ext)s"), "format": f,
                    "ignore_no_formats_error": False, **(extra or {})}
            try:
                with yt_dlp.YoutubeDL(opts) as ydl:
                    info = ydl.extract_info(target, download=True)
                    if info.get("entries"):
                        info = info["entries"][0]
                    path = ydl.prepare_filename(info)
                base = _mp_os.path.splitext(path)[0]
                for cand in (path, base + ".mp3", base + ".mp4", base + ".m4a", base + ".mkv", base + ".webm", base + ".opus"):
                    if _mp_os.path.exists(cand):
                        return info, cand
            except Exception as e:
                last = e
    raise last or RuntimeError("download failed")
