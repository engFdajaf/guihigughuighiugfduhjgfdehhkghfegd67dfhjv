# -*- coding: utf-8 -*-
"""مسح بيانات نظام التقييم القديمة (لايكات/ديسلايكات/أصوات/قايمة المشاهير) من الداتابيز مرة واحدة.

النظام نفسه اتشال من الكود، فالمفاتيح دي ملهاش قارئ. بيشتغل مرة واحدة لكل بوت (علامة `migration:purge-rating:v1`).
"""

_JK105_PATTERNS = ("user:*:likes", "user:*:dislikes", "user:*:voter:*", "daily_top_rated_users")


def jk105_purge_rating_data(client):
    marker = "migration:purge-rating:v1"
    if client.get(marker):
        return 0
    removed = 0
    backend = getattr(client, "_backend", None)
    for pattern in _JK105_PATTERNS:
        try:
            scoped = list(client.keys(pattern) or [])
            if scoped:
                client.delete(*scoped)
                removed += len(scoped)
            if backend is not None:                      # مفاتيح قديمة من قبل عزل البوتات (من غير bot:ID:)
                legacy = list(backend.keys(pattern) or [])
                if legacy:
                    backend.delete(*legacy)
                    removed += len(legacy)
        except Exception as _e105:
            print(f"jk105 purge {pattern}: {_e105}", flush=True)
            return removed                              # من غير علامة: يعيد المحاولة عند التشغيل الجاي
    client.set(marker, "done")
    return removed


try:
    _jk105_n = jk105_purge_rating_data(r)
    if _jk105_n:
        print(f"jk105: removed {_jk105_n} old rating keys", flush=True)
except Exception as _e105:
    print(f"jk105 purge failed: {_e105}", flush=True)
