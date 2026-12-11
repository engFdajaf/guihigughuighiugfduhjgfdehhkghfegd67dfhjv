# -*- coding: utf-8 -*-
"""شيل ازرار من لوحة المصنع (تصفية البوتات اتشال نهائيا + الازرار المكررة): «تفعيل الاشتراك / تعطيل الاشتراك» و«تحديث بوت»: «تفعيل الصانع / تعطيل الصانع» هما المفتاح الوحيد.
(الازرار القديمة لو اتكتبت او كانت لسه ظاهرة عند ادمن بتشتغل كاسم تاني لنفس الامرين، شوف admin2.maker_on/off).
اللوحة بتتعدل من هنا (app.py مقفول بختم الحقوق)، والملف ده لازم يتستورد قبل الاقسام اللي بتستورد admin_panel."""
from .. import app as _appmod

# «تحديث بوت» = نفس «اعادة تشغيل بوت» بالظبط (admin2.ask_restart_bot) فبيتشال زرها وتفضل «اعادة تشغيل بوت»
HIDDEN = {"تفعيل الاشتراك", "تعطيل الاشتراك", "Enable subscription", "Disable subscription",
          "تحديث بوت", "Update bot",
          "تصفية البوتات", "تصفيه البوتات", "Clean bots"}      # الزر والوظيفة اتشالوا (الحظر بالايدي كفاية)


def _label(b):
    return b if isinstance(b, str) else getattr(b, "text", str(b))


def strip_rows(rows):
    out = []
    for row in rows:
        keep = [b for b in row if _label(b) not in HIDDEN]
        if keep:
            out.append(keep)
    return out


def _install():
    orig = _appmod.admin_panel
    if getattr(orig, "_panelclean_patched", False):
        return

    def admin_panel(programmer=False, lang="ar"):
        markup = orig(programmer=programmer, lang=lang)
        try:
            markup.keyboard[:] = strip_rows(markup.keyboard)
        except Exception:
            pass
        return markup

    admin_panel._panelclean_patched = True
    for flag in ("_adhan_patched", "_ustats_patched", "_bcsec_patched"):
        if hasattr(orig, flag):
            setattr(admin_panel, flag, True)
    _appmod.admin_panel = admin_panel


_install()
