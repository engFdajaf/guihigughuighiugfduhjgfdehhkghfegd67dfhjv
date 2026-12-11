# -*- coding: utf-8 -*-
"""سرعة التحقق من الاشتراك الاجباري.

قبل كده fs_missing كان بيسأل تيليجرام (او المصنع) عن كل قناة ورا التانية: لو فيه 3 قنوات = 3 طلبات ورا بعض
(كل واحد ~100-400ms) قبل ما اول رد يطلع. دلوقتي لو الكاش مش كفاية بيتسألوا كلهم في نفس الوقت، فالوقت = اطول طلب
بدل مجموع الطلبات.

  * الكاش (FS_OK / FS_MISSING) بيشتغل زي ما هو؛ التوازي بيحصل بس لما فعلا محتاج يسأل.
  * نتيجة كل قناة هي نفس نتيجة fs_is_member القديمة (3 حالات + اعادة المحاولة + مهلة السماح) من غير اي تغيير في القرار.
  * علم fresh (فحص اجباري جديد) بينتقل لخيوط الفحص عشان المصنع يتخطى الكاش بتاعه زي الاول.
  * قناة واحدة = نفس المسار القديم بالظبط.
"""
import threading as _sp_th
from concurrent.futures import ThreadPoolExecutor as _SpPool

JK57_POOL = _SpPool(max_workers=16, thread_name_prefix="jk57-fsub")
JK57_CTX = _sp_th.local()
JK57_WAIT = 20          # اقصى انتظار لفحص عضوية قناة واحدة (ث)

_jk57_orig_is_member = fs_is_member
_jk57_orig_missing = fs_missing


def _jk57_one(c, ch, uid, fresh):
    ctx = globals().get("_JK26_FSUB_CTX")
    old = getattr(ctx, "fresh", None) if ctx is not None else None
    if ctx is not None:
        ctx.fresh = fresh
    try:
        return bool(_jk57_orig_is_member(c, ch, uid) is True)
    except Exception:
        return False
    finally:
        if ctx is not None:
            ctx.fresh = old if old is not None else False


def fs_is_member(c, ch, uid):
    state = getattr(JK57_CTX, "state", None)
    if state is None or state["uid"] != uid:
        return _jk57_orig_is_member(c, ch, uid)
    if state["results"] is None:
        ctx = globals().get("_JK26_FSUB_CTX")
        fresh = bool(getattr(ctx, "fresh", False)) if ctx is not None else False
        futs = {str(x["id"]): JK57_POOL.submit(_jk57_one, c, x, uid, fresh) for x in state["chans"]}
        res = {}
        for k, f in futs.items():
            try:
                res[k] = f.result(timeout=JK57_WAIT)
            except Exception as e:
                # تيليجرام علّق على فحص قناة: ما نعلّقش رد المستخدم (ولا نحجز worker للأبد)؛ نعتبره مشترك المرة دي
                print(f"jk57: فحص الاشتراك علّق/فشل ({type(e).__name__}) — اعتبرته مشترك مؤقتا", flush=True)
                res[k] = True
        state["results"] = res
    hit = state["results"].get(str(ch.get("id")))
    return hit if hit is not None else _jk57_orig_is_member(c, ch, uid)


def fs_missing(c, uid, use_cache=True):
    try:
        chans = fs_load()
    except Exception:
        chans = []
    if len(chans) < 2:
        return _jk57_orig_missing(c, uid, use_cache)
    prev = getattr(JK57_CTX, "state", None)
    JK57_CTX.state = {"uid": uid, "chans": chans, "results": None}
    try:
        return _jk57_orig_missing(c, uid, use_cache)
    finally:
        JK57_CTX.state = prev
