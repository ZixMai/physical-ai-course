"""Настройки только для локального стенда Taski."""
import os
from .settings import *

DEBUG = False
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "backend"]
SECRET_KEY = os.environ["DJANGO_SECRET"]
STATIC_ROOT = "/staticfiles/static"
DATABASES = {"default": {
    "ENGINE": "django.db.backends.postgresql",
    "NAME": os.environ["POSTGRES_DB"],
    "USER": os.environ["POSTGRES_USER"],
    "PASSWORD": os.environ["POSTGRES_PASSWORD"],
    "HOST": "db",
    "PORT": 5432,
}}
