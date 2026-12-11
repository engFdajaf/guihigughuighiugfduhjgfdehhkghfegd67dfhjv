# -*- coding: utf-8 -*-
"""تشغيل المصنع:  python run_factory.py"""
import os, sys, asyncio

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)


def main():
    from factory import config
    config.check_token()
    from factory import botlink
    if botlink.HAS_RIGHTS:
        botlink.rights_guard.verify()          # لو الحقوق اتغيرت المصنع مش هيشتغل
        if config.PROGRAMMER_ID != botlink.rights_guard.PROGRAMMER_ID:
            raise SystemExit("معرف مبرمج السورس في إعدادات المصنع لا يطابق الحقوق المختومة.")
    else:
        print("تنبيه: فولدر bot/ مش موجود - المصنع هيشتغل لكن تشغيل البوتات هيرد برسالة خطأ.", flush=True)
    from factory import db, runner
    db.init()
    try:        # ثبّت ntgcalls / py-tgcalls تلقائي لو ناقصين (الحساب المساعد محتاجهم). JK_AUTO_PIP=0 للايقاف
        from bot import deps
        if os.environ.get("JK_AUTO_PIP", "1") != "0":
            deps.ensure_in_background()
    except Exception as exc:
        print(f"auto-install: {type(exc).__name__}: {exc}", flush=True)
    from pyrogram import idle
    from factory.app import app
    from factory import handlers  # noqa  (تسجيل كل الأقسام)

    from bot import slowprobe
    slowprobe.install(app, "factory")      # يطبع اي handler بياخد اكتر من JK_SLOW_SEC ثانية

    async def amain():
        await app.start()
        me = await app.get_me()
        try:
            from pyrogram.types import BotCommand, BotCommandScopeAllPrivateChats
            await app.set_bot_commands([BotCommand("start", "بدء البوت")], scope=BotCommandScopeAllPrivateChats())
        except Exception as e:
            print(f"factory commands menu: {type(e).__name__}: {e}", flush=True)
        loop = asyncio.get_running_loop()

        def notify(uid, text):
            asyncio.run_coroutine_threadsafe(_safe_send(uid, text), loop)

        async def _safe_send(uid, text):
            try:
                await app.send_message(uid, text)
            except Exception:
                pass

        runner.notify = notify
        from factory import progphoto
        await progphoto.refresh(app)      # صورة مبرمج السورس (احتياطي لصورة البوتات)
        runner.start_background()
        print(f"المصنع شغال: @{me.username}", flush=True)
        await idle()
        await app.stop()

    app.run(amain())


if __name__ == "__main__":
    main()
