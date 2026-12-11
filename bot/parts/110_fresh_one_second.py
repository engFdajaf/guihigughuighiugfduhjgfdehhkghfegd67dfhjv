# -*- coding: utf-8 -*-
"""كل تحقق/تعرّف على عضو او رتبة بيتجدد كل ثانية على الاكثر، والرد بيفضل فوري.

القاعدة: الكاش اللي موجود بيتجاب فورا (من غير اي انتظار)، ولو عمره ثانية او اكتر بيتجدد من تيليجرام في الخلفية؛
ولو مفيش كاش خالص بيتسأل تيليجرام وقتها. يعني مفيش نظام بيعتمد على معلومة اقدم من ثانية لاكتر من امر واحد.
  * رتبة تيليجرام الحقيقية (48 / 49): كانت 15 و20 ثانية.
  * عضوية القناة في جروبات الاشتراك المدفوع (74): كانت 60 ثانية، والاعفاء 30.
  * صورة البروفايل (59) وصورة قائمة الاوامر (103) وصلاحيات البوت (101 / 97) ورتب السياسة (27) وادمنية القنوات (94).
  * الاشتراك الاجباري (16 / 109) وفحص الادمن (43): كل ثانية بالفعل.
الرجوع للسلوك القديم: JK_FRESH_1S=0
"""
import os as _o110
import threading as _th110
import time as _t110

JK110_ON = _o110.environ.get("JK_FRESH_1S", "1") != "0"
JK110_AGE = 1.0
_JK110_BUSY = set()
_JK110_LOCK = _th110.Lock()


def _jk110_swr(name, keyfn):
    """يلف الدالة: اخر قيمة معروفة فورا + تجديد في الخلفية كل JK110_AGE ثانية."""
    orig = globals().get(name)
    if not callable(orig) or getattr(orig, "_jk110", False):
        return
    cache = {}

    def wrapper(*args, **kwargs):
        if not JK110_ON:
            return orig(*args, **kwargs)
        try:
            key = keyfn(*args, **kwargs)
        except Exception:
            return orig(*args, **kwargs)
        hit = cache.get(key)
        now = _t110.time()
        if hit is None:
            val = orig(*args, **kwargs)
            if len(cache) > 20000:
                cache.clear()
            cache[key] = (now, val)
            return val
        if now - hit[0] >= JK110_AGE:
            bk = (name, key)
            with _JK110_LOCK:
                busy = bk in _JK110_BUSY
                if not busy:
                    _JK110_BUSY.add(bk)
            if not busy:
                def _bg():
                    try:
                        v = orig(*args, **kwargs)
                        cache[key] = (_t110.time(), v)
                    except Exception as e:
                        print(f"jk110 {name}: {type(e).__name__}", flush=True)
                    finally:
                        with _JK110_LOCK:
                            _JK110_BUSY.discard(bk)
                _th110.Thread(target=_bg, daemon=True).start()
        return hit[1]

    wrapper._jk110 = True
    wrapper._cache = cache
    wrapper.__wrapped__ = orig
    wrapper.__name__ = getattr(orig, "__name__", name)
    globals()[name] = wrapper


def _jk110_set(name, value):
    if name in globals():
        globals()[name] = value


if JK110_ON:
    # التجديد الحي نفسه لازم يسأل تيليجرام فعلا (الكاش الداخلي القديم يتقفل، والكاش الجديد فوقه)
    _jk110_set("JK48_TTL", 0)
    _jk110_set("JK49_TTL", 0.0)
    _jk110_set("JK74_OK_TTL", 0.5)
    _jk110_set("JK74_EXEMPT_TTL", 1)
    _jk110_set("JK74_CFG_TTL", 1)
    _jk110_set("JK59_TTL", 0)
    _jk110_set("JK103_FRESH", 1)
    _jk110_set("JK101_RIGHTS_FRESH", 1)
    _jk110_set("JK97_TTL", 1.0)
    _jk110_set("_RP_TTL", 1.0)
    _jk110_set("CH94_ADMIN_TTL", 1)
    _jk110_set("JK_ADM_TTL", 1)
    _jk110_set("JK_ADM_VER_TTL", 1)
    _jk110_set("JK_FAST_ADMIN_SEC", 1)

    _jk110_swr("jk48_level", lambda cid, uid, *a, **k: (int(cid), int(uid)))
    _jk110_swr("jk49_live", lambda cid, uid, *a, **k: (int(cid), int(uid)))
    _jk110_swr("jk_user_photo", lambda c, uid, *a, **k: int(uid))

    # عضوية القناة (74): العضو اللي عنده تأكيد قديم بيعدي فورا والتجديد في الخلفية؛ لو طلع خارج القناة التأكيد بيتشال
    _jk110_orig74 = globals().get("jk74_member_state")
    if callable(_jk110_orig74) and not getattr(_jk110_orig74, "_jk110", False):
        def jk74_member_state(c, cfg, uid):
            key = (cfg["id"], uid)
            t = JK74_OK.get(key)
            if t:
                if _t110.time() - t >= JK110_AGE:
                    bk = ("jk74", key)
                    with _JK110_LOCK:
                        busy = bk in _JK110_BUSY
                        if not busy:
                            _JK110_BUSY.add(bk)
                    if not busy:
                        def _bg74():
                            try:
                                _jk110_orig74(c, cfg, uid)      # لو مش عضو بيشيل JK74_OK[key] بنفسه
                            except Exception as e:
                                print(f"jk110 jk74: {type(e).__name__}", flush=True)
                            finally:
                                with _JK110_LOCK:
                                    _JK110_BUSY.discard(bk)
                        _th110.Thread(target=_bg74, daemon=True).start()
                return True, ""
            return _jk110_orig74(c, cfg, uid)
        jk74_member_state._jk110 = True


# ---- ادمن جديد يتعرف في نفس الثانية من غير ما نحجز workers -----------------------------------------------
# لما تيليجرام يبعت تحديث «اترقّى/اتنزّل» بنمسح القيمة القديمة من كاش الثانية، فالأمر الجاي يسأل تيليجرام (مرة واحدة).
if JK110_ON:
    try:
        @app.on_chat_member_updated(group=-3316)
        def jk110_member_drop_cache(c, upd):
            try:
                mem = upd.new_chat_member or upd.old_chat_member
                if not mem or not getattr(mem, "user", None):
                    return
                key = (int(upd.chat.id), int(mem.user.id))
                for fn in ("jk48_level", "jk49_live"):
                    cache = getattr(globals().get(fn), "_cache", None)
                    if cache is not None:
                        cache.pop(key, None)
            except Exception as e:
                print(f"jk110 member cache: {type(e).__name__}", flush=True)
    except Exception as e:
        print(f"jk110 member hook: {type(e).__name__}", flush=True)
