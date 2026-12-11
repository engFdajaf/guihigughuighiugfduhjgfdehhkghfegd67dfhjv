# -*- coding: utf-8 -*-
"""اسكات رسايل «تعديل صلاحية البوت» — الرسايل بس، من غير ما نلمس اي منطق.

لما حد يعدّل صلاحيات البوت في مجموعة مفعّلة وتنقص عن المطلوب، 07.get_bot_status كان بيعمل 3 حاجات:
    1) يبعت في المجموعة: «من「 ... 」 تم تعطيل المجموعة تلقائياً»
    2) يعطّل المجموعة (r.delete enable)                       <- بيفضل شغال زي ما هو
    3) يبلّغ المطور: «قام بتعديل صلاحية البوت بمجموعة : ... تم مسح جميع بيانات المجموعة»

هنا بنمنع (1) و(3) بس. التعطيل نفسه وكل باقي الاشعارات (تفعيل / طرد / تنزيل من الادمن) زي ما هي.

07 مختوم بالحقوق فمش بنعدّل فيه: بنلف jk_dev_notify / jk_dev_notify_async و get_bot_status من فوق (نفس مساحة التشغيل).
"""

_JK95_GROUP_MARK = "تم تعطيل المجموعة تلقائياً"
_JK95_DEV_MARK = "قام بتعديل صلاحية البوت بمجموعة"


def jk95_is_dev_perm_notice(text):
    return isinstance(text, str) and _JK95_DEV_MARK in text


def jk95_is_group_disable_notice(text):
    return isinstance(text, str) and _JK95_GROUP_MARK in text


_JK95_orig_notify = jk_dev_notify
_JK95_orig_notify_async = jk_dev_notify_async


def jk_dev_notify(c, text, *a, **kw):
    if jk95_is_dev_perm_notice(text):
        return True
    return _JK95_orig_notify(c, text, *a, **kw)


async def jk_dev_notify_async(c, text, *a, **kw):
    if jk95_is_dev_perm_notice(text):
        return True
    return await _JK95_orig_notify_async(c, text, *a, **kw)


class _JK95QuietClient:
    """غلاف على الكلاينت: send_message بيتجاهل رسالة «تم تعطيل المجموعة تلقائياً»، وكل حاجة تانية بتمر زي ما هي."""

    __slots__ = ("_c",)

    def __init__(self, client):
        object.__setattr__(self, "_c", client)

    def send_message(self, chat_id, text=None, *a, **kw):
        if jk95_is_group_disable_notice(text):
            return None
        return self._c.send_message(chat_id, text, *a, **kw)

    def __getattr__(self, name):
        return getattr(self._c, name)


_JK95_orig_get_bot_status = get_bot_status


def get_bot_status(c, m, k):
    return _JK95_orig_get_bot_status(_JK95QuietClient(c), m, k)
