# -*- coding: utf-8 -*-
"""مبرمج السورس بس: بعد أي تعديل شرعي في ملفات الحقوق شغّل ده لإعادة الختم"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bot import rights_guard
print("sealed:", rights_guard.seal())
