# -*- coding: utf-8 -*-
"""مواقيت الصلاة بتوقيت القاهرة (مصر).

- المصدر الاساسي: aladhan.com بطريقة «الهيئة المصرية العامة للمساحة» (method=5) لمدينة القاهرة.
- لو الانترنت/الـAPI مش متاح (او رجّع حاجة غريبة) بيتحسب الموعد محليا بنفس الطريقة المصرية
  (الفجر 19.5° - العشاء 17.5° - العصر مذهب الجمهور) من غير اي اتصال.
- التوقيت الصيفي لمصر بيتعامل معاه تلقائي لان كل الحساب بيتحول لـ Africa/Cairo.

الملف مستقل (مفيش فيه اي اعتماد على باقي البوت) عشان يتختبر لوحده.
"""
import datetime as _dt
import math as _m
import threading as _th
import time as _t

TZ_NAME = "Africa/Cairo"
CITY = "Cairo"
COUNTRY = "Egypt"
LAT = 30.0444
LON = 31.2357
FAJR_ANGLE = 19.5          # الهيئة المصرية العامة للمساحة
ISHA_ANGLE = 17.5
SUNSET_ANGLE = 0.833
ALADHAN_METHOD = 5          # Egyptian General Authority of Survey
MAX_DRIFT_MIN = 12          # لو aladhan فرق عن الحساب المحلي اكتر من كده نتجاهله

KEYS = ("fajr", "dhuhr", "asr", "maghrib", "isha")
NAMES_AR = {"fajr": "الفجر", "dhuhr": "الظهر", "asr": "العصر", "maghrib": "المغرب", "isha": "العشاء"}
_ALADHAN_FIELDS = {"fajr": "Fajr", "dhuhr": "Dhuhr", "asr": "Asr", "maghrib": "Maghrib", "isha": "Isha"}

_WEEKDAYS = ("الاثنين", "الثلاثاء", "الاربعاء", "الخميس", "الجمعة", "السبت", "الاحد")
_MONTHS = ("يناير", "فبراير", "مارس", "ابريل", "مايو", "يونيو", "يوليو", "اغسطس", "سبتمبر", "اكتوبر", "نوفمبر", "ديسمبر")


def tz():
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(TZ_NAME)
    except Exception:
        import pytz
        return pytz.timezone(TZ_NAME)


def now():
    return _dt.datetime.now(_dt.timezone.utc).astimezone(tz())


def _local(date, hour, minute):
    zone = tz()
    naive = _dt.datetime(date.year, date.month, date.day, hour, minute)
    if hasattr(zone, "localize"):
        return zone.localize(naive)
    return naive.replace(tzinfo=zone)


# ---------------------------------------------------------------- الحساب المحلي
def _fix(a, b):
    a = a - b * _m.floor(a / b)
    return a


def _rad(d):
    return d * _m.pi / 180.0


def _deg(r):
    return r * 180.0 / _m.pi


def _julian(y, mo, d):
    if mo <= 2:
        y -= 1
        mo += 12
    a = y // 100
    b = 2 - a + a // 4
    return int(365.25 * (y + 4716)) + int(30.6001 * (mo + 1)) + d + b - 1524.5


def _sun(jd):
    d = jd - 2451545.0
    g = _fix(357.529 + 0.98560028 * d, 360)
    q = _fix(280.459 + 0.98564736 * d, 360)
    lam = _fix(q + 1.915 * _m.sin(_rad(g)) + 0.020 * _m.sin(_rad(2 * g)), 360)
    e = 23.439 - 0.00000036 * d
    ra = _fix(_deg(_m.atan2(_m.cos(_rad(e)) * _m.sin(_rad(lam)), _m.cos(_rad(lam)))) / 15.0, 24)
    decl = _deg(_m.asin(_m.sin(_rad(e)) * _m.sin(_rad(lam))))
    eqt = q / 15.0 - ra
    return decl, eqt


def compute(date, lat=LAT, lon=LON):
    """بيرجع {key: datetime بتوقيت القاهرة} محسوبة محليا (مقربة لاقرب دقيقة)."""
    jd = _julian(date.year, date.month, date.day) - lon / 360.0

    def mid(t):
        return _fix(12 - _sun(jd + t)[1], 24)

    def angle_time(angle, t, ccw=False):
        decl = _sun(jd + t)[0]
        v = (-_m.sin(_rad(angle)) - _m.sin(_rad(decl)) * _m.sin(_rad(lat))) / (_m.cos(_rad(decl)) * _m.cos(_rad(lat)))
        v = max(-1.0, min(1.0, v))
        return mid(t) + (-1 if ccw else 1) * _deg(_m.acos(v)) / 15.0

    def asr_time(t, factor=1):
        decl = _sun(jd + t)[0]
        angle = -_deg(_m.atan(1.0 / (factor + _m.tan(_rad(abs(lat - decl))))))
        return angle_time(angle, t)

    h = {"fajr": 5.0, "dhuhr": 12.0, "asr": 13.0, "sunset": 18.0, "isha": 18.0}
    for _ in range(3):
        h = {
            "fajr": angle_time(FAJR_ANGLE, h["fajr"] / 24.0, ccw=True),
            "dhuhr": mid(h["dhuhr"] / 24.0),
            "asr": asr_time(h["asr"] / 24.0),
            "sunset": angle_time(SUNSET_ANGLE, h["sunset"] / 24.0),
            "isha": angle_time(ISHA_ANGLE, h["isha"] / 24.0),
        }
    h["maghrib"] = h["sunset"]
    base = _dt.datetime(date.year, date.month, date.day, tzinfo=_dt.timezone.utc)
    out = {}
    zone = tz()
    for key in KEYS:
        utc = base + _dt.timedelta(hours=h[key] - lon / 15.0, seconds=30)      # +30ث = تقريب لاقرب دقيقة
        utc = utc.replace(second=0, microsecond=0)
        out[key] = utc.astimezone(zone)
    return out


# ---------------------------------------------------------------- aladhan
def fetch_aladhan(date, timeout=8):
    import requests
    url = f"https://api.aladhan.com/v1/timingsByCity/{date.strftime('%d-%m-%Y')}"
    res = requests.get(url, params={"city": CITY, "country": COUNTRY, "method": ALADHAN_METHOD}, timeout=timeout)
    res.raise_for_status()
    timings = res.json()["data"]["timings"]
    out = {}
    for key, field in _ALADHAN_FIELDS.items():
        hh, mm = str(timings[field]).strip().split(" ")[0].split(":")[:2]
        out[key] = _local(date, int(hh), int(mm))
    return out


def _sane(remote, local):
    try:
        ordered = [remote[k] for k in KEYS]
        if any(ordered[i] >= ordered[i + 1] for i in range(len(ordered) - 1)):
            return False
        return all(abs((remote[k] - local[k]).total_seconds()) <= MAX_DRIFT_MIN * 60 for k in KEYS)
    except Exception:
        return False


_CACHE = {}
_LOCK = _th.Lock()
_FAIL = {"until": 0.0}
LAST_SOURCE = {"value": "local"}


def get_times(date, online=True):
    """مواقيت يوم معين (بتتخزن في الذاكرة). aladhan لو متاح ومنطقي، وإلا الحساب المحلي."""
    with _LOCK:
        hit = _CACHE.get(date)
        if hit:
            return dict(hit)
    local = compute(date)
    result, source = local, "local"
    if online and _t.time() >= _FAIL["until"]:
        try:
            remote = fetch_aladhan(date)
            if _sane(remote, local):
                result, source = remote, "aladhan"
            else:
                _FAIL["until"] = _t.time() + 600
        except Exception:
            _FAIL["until"] = _t.time() + 600       # مانحاولش تاني قبل 10 دقايق
    with _LOCK:
        if len(_CACHE) > 6:
            _CACHE.clear()
        # لو الحساب اتعمل من غير نت نخزنه لفترة قصيرة بس عشان نرجع نجرب aladhan
        if source == "aladhan" or not online:
            _CACHE[date] = dict(result)
        LAST_SOURCE["value"] = source
    return dict(result)


def next_prayer(at=None):
    """(key, datetime) لاقرب صلاة جاية."""
    at = at or now()
    for key, when in sorted(get_times(at.date()).items(), key=lambda kv: kv[1]):
        if when > at:
            return key, when
    tomorrow = (at + _dt.timedelta(days=1)).date()
    return "fajr", get_times(tomorrow)["fajr"]


# ---------------------------------------------------------------- تنسيق
def fmt_12h(when):
    hour = when.hour % 12 or 12
    return f"{hour}:{when.minute:02d} {'ص' if when.hour < 12 else 'م'}"


def fmt_date_ar(when):
    return f"{_WEEKDAYS[when.weekday()]} {when.day} {_MONTHS[when.month - 1]} {when.year}"


def adhan_text(key):
    """نص رسالة الاذان اللي البوت بيبعتها بعد الملصق."""
    return f"حان الان موعد اذان {NAMES_AR[key]} بتوقيت القاهرة ♥🌿"


def table_text(date=None):
    at = now()
    date = date or at.date()
    times = get_times(date)
    lines = ["🕌 مواقيت الصلاة بتوقيت القاهرة", f"📅 {fmt_date_ar(_dt.datetime(date.year, date.month, date.day))}", ""]
    for key in KEYS:
        lines.append(f"• {NAMES_AR[key]}: {fmt_12h(times[key])}")
    return "\n".join(lines)
