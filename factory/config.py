# -*- coding: utf-8 -*-
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import factory_token as T


def _env(name, default):
    return os.environ.get(name) or default


FACTORY_TOKEN = _env("FACTORY_TOKEN", T.FACTORY_TOKEN)
API_ID = int(_env("API_ID", T.API_ID))
API_HASH = _env("API_HASH", T.API_HASH)
DATABASE_URL = _env("DATABASE_URL", "")
# This ID is part of the sealed source rights; it is not overridable by an environment variable.
PROGRAMMER_ID = int(T.PROGRAMMER_ID)
FACTORY_NAME = T.FACTORY_NAME
SUPPORT_USERNAME = T.SUPPORT_USERNAME
DEFAULT_MODE = T.DEFAULT_MODE
MAX_RUNNING_BOTS = int(T.MAX_RUNNING_BOTS)

DATA_DIR = os.path.join(ROOT, "data")
INSTANCES_DIR = os.path.join(DATA_DIR, "instances")
FACTORY_ASSETS_DIR = os.path.join(DATA_DIR, "factory_assets")
DB_PATH = os.path.join(DATA_DIR, "factory.db")
os.makedirs(INSTANCES_DIR, exist_ok=True)
os.makedirs(FACTORY_ASSETS_DIR, exist_ok=True)
# قاعدة جديدة محلية افتراضيًا؛ PostgreSQL يظل متاحًا عند ضبط DATABASE_URL صراحةً.
if not DATABASE_URL:
    DATABASE_URL = "sqlite://" + os.path.join(DATA_DIR, "bot_storage.sqlite3")


def check_token():
    missing = []
    if not FACTORY_TOKEN or ":" not in FACTORY_TOKEN:
        missing.append("FACTORY_TOKEN")
    if not API_HASH:
        missing.append("API_HASH")
    if not DATABASE_URL:
        missing.append("DATABASE_URL")
    if API_ID <= 0:
        missing.append("API_ID")
    if missing:
        raise SystemExit("أضف الإعدادات المطلوبة في Replit Secrets / Environment Variables: " + ", ".join(missing))
