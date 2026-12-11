# -*- coding: utf-8 -*-
"""اسرع استجابة للاوامر والازرار: تقييم الفلاتر داخل نفس الـevent loop بدل thread hop لكل فلتر.

المشكلة: بايروجرام 2.0.x بيمرّ على كل handler مسجّل (عندنا اكتر من 150 handler في 70+ group) وبيشغّل كل فلتر عادي
(group / text / private / regex ...) جوه thread pool؛ والفلاتر المركّبة (group & text) بتعمل hop لكل فلتر جواها.
يعني الرسالة الواحدة بتعمل مئات الـthread hops قبل ما الامر الحقيقي ياخد دوره، وكل hop بيستنى دوره وسط خيوط الـhandlers
الشغالة (والـGIL)، فالرد بيتأخر خصوصا لما الجروبات تكون مشغولة.
الحل: الفلاتر هنا كلها بتاعة بايروجرام الجاهزة (بدون اي فلتر مخصص بيعمل شبكة) وخفيفة جدا، فبنقيّمها مباشرة بدون hop.
  * الـhandlers نفسها بتشتغل زي ما هي (sync في الـthread pool، async في الـloop) من غير اي تغيير.
  * فلتر async بيتعمل له await زي الاول؛ فلتر sync بس هو اللي بيتقيّم مباشرة.
  * فحص ذاتي وقت التحميل: لو النتيجة مش زي المتوقع بنرجّع الاصل. ولو عايز تقفله: JK_FAST_DISPATCH=0
"""
import inspect as _p77_inspect
import os as _p77_os

JK77_STATE = {"on": False, "why": ""}


async def _p77_eval(flt, client, update):
    call = flt.__call__
    if _p77_inspect.iscoroutinefunction(call):
        return await flt(client, update)
    return flt(client, update)


def _p77_install():
    if _p77_os.environ.get("JK_FAST_DISPATCH", "1") == "0":
        JK77_STATE["why"] = "disabled by JK_FAST_DISPATCH=0"
        return
    import pyrogram.filters as _f
    from pyrogram.handlers.handler import Handler as _H
    for nm in ("AndFilter", "OrFilter", "InvertFilter"):
        if not hasattr(_f, nm):
            JK77_STATE["why"] = f"pyrogram.filters.{nm} missing"
            return
    if not hasattr(_H, "check"):
        JK77_STATE["why"] = "Handler.check missing"
        return
    originals = (_f.AndFilter.__call__, _f.OrFilter.__call__, _f.InvertFilter.__call__, _H.check)

    async def _and(self, client, update):
        x = await _p77_eval(self.base, client, update)
        if not x:
            return False
        return bool(await _p77_eval(self.other, client, update))

    async def _or(self, client, update):
        x = await _p77_eval(self.base, client, update)
        if x:
            return True
        return bool(await _p77_eval(self.other, client, update))

    async def _inv(self, client, update):
        return not (await _p77_eval(self.base, client, update))

    async def _check(self, client, update):
        flt = self.filters
        if callable(flt):
            return await _p77_eval(flt, client, update)
        return True

    def _restore():
        _f.AndFilter.__call__, _f.OrFilter.__call__, _f.InvertFilter.__call__, _H.check = originals

    _f.AndFilter.__call__, _f.OrFilter.__call__, _f.InvertFilter.__call__, _H.check = _and, _or, _inv, _check
    try:
        import asyncio as _aio
        import types as _types
        msg = _types.SimpleNamespace(text="x", chat=_types.SimpleNamespace(type=None))
        probe = (_f.text & ~_f.regex(r"^zzz")) | _f.regex(r"^never$")
        want = _aio.new_event_loop().run_until_complete(_H(lambda *a: None, probe).check(_types.SimpleNamespace(), msg))
        bad = _aio.new_event_loop().run_until_complete(
            _H(lambda *a: None, _f.text & _f.regex(r"^zzz")).check(_types.SimpleNamespace(), msg))
        if want is not True or bad is not False:
            raise RuntimeError(f"self-check mismatch {want!r}/{bad!r}")
    except Exception as e:
        _restore()
        JK77_STATE["why"] = f"self-check failed, original kept: {type(e).__name__}: {e}"
        return
    JK77_STATE["on"] = True


try:
    _p77_install()
except Exception as _p77_e:
    JK77_STATE["why"] = f"{type(_p77_e).__name__}: {_p77_e}"
print(f"fast dispatch: {'ON' if JK77_STATE['on'] else 'off (' + JK77_STATE['why'] + ')'}", flush=True)
