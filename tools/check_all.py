# -*- coding: utf-8 -*-
"""يفحص كل ملفات البوت (compile) ويتأكد من ختم الحقوق — من غير تشغيل"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bot import loader, rights_guard
ok = rights_guard.verify(fatal=False)
print("rights:", "OK" if ok else "BROKEN")
print("units compiled:", loader.check_all())
if not ok:
    raise SystemExit("Rights integrity check failed. Review protected files and reseal only as the source programmer.")
