# استيراد كل الأقسام (كل ملف = قسم من أوامر المصنع)
from .. import lifecycle as _lifecycle  # لازم الاول: بيركّب حذف/حظر (مسح البيانات) على runner قبل ما الاقسام تستخدمه
from . import user_stats  # لازم الاول: بيضيف زر «الاحصائيات» (مستخدمين بس) للوحة الادارة
from . import panel_cleanup  # بيشيل ازرار تفعيل/تعطيل الاشتراك من اللوحة (تفعيل/تعطيل الصانع بس)
from . import broadcast_section  # بيستبدل ازرار الاذاعة في اللوحة بزر «قسم الاذاعه» (زي البوتات)
from . import adhan_panel  # لازم الاول: بيضيف زر «قسم الاذان» للوحة المبرمج قبل ما باقي الاقسام تستورد admin_panel
from . import start, make_bot, my_bot, delete_bot, language, source_info, contact
from . import admin_panel, admin2, source_assets, subscriptions, backup, fun_media
from . import channel_media, token_refresh, channel_memory
from . import moved_bots  # «فحص البوتات المنقولة»: بوتات توكنها اتلغى او اتنقلت لنظام تاني + مسح بياناتها بعد التأكيد
from . import blocked_users  # مستخدم حظر المصنع = يتشال من قايمة المستخدمين
from . import router  # لازم يتسجل اخر واحد عشان يشوف كل الـ ROUTES

from bot import msg_guard as _msg_guard
_msg_guard.install()   # MESSAGE_NOT_MODIFIED (ضغط الزر مرتين / نفس النص) بقى بيتجاهل بدل ما يطبع Traceback
from .. import started_card as _started_card  # كارت «تم تشغيل بوتك بنجاح» مع كل تشغيل لأي بوت
from .. import mirror as _mirror
_mirror.start_background()   # نسخة سحابية دورية لسجل المصنع (بتتأخر 30 ثانية قبل اول حفظ)

from .. import health as _health
from ..app import app as _app
_health.start_background(_app)   # حارس اتصال المصنع بتيليجرام (إعادة اتصال/تشغيل تلقائي لو المصنع وقف يرد)

from .. import assets_sync as _assets_sync
_assets_sync.start_background()   # ملصقات/فيديو السورس/ملفات الاذان بتتحفظ سحابيا وبترجع بعد اي ايقاف/تشغيل

from .. import sessionguard as _sessionguard, config as _config
_sessionguard.protect(_app, _config)   # ملف الجلسة مقفول بنسخة تانية؟ استنى او اشتغل بجلسة الذاكرة بدل ما المصنع يقع

from .. import janitor as _janitor
_janitor.start_background()   # كل 10 ثواني: مسح ملفات البوتات المحذوفة + المؤقت + اللوج الكبير (شوف janitor.py)

from .. import botwatch as _botwatch
_botwatch.start_background()   # بوت عمليته حية بس متجمد (heartbeat قديم) = اعادة تشغيل تلقائية (شوف botwatch.py)
