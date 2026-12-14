"""Settings for the Nagad unit tests: SQLite, no real SMS, no Sentry. Run:
    .venv/Scripts/python.exe manage.py test apps.nagad --settings=quiz_project.settings_test
"""
import os

os.environ['SENTRY_DSN'] = ''
os.environ['REVE_SMS_LOG_ONLY'] = 'True'
os.environ['OTP_HASH_SECRET'] = 'test-hash-secret'
os.environ['NAGAD_MERCHANT_ID'] = '683002007104225'
os.environ['NAGAD_JOBS_TOKEN'] = 'test-jobs-token'

from .settings import *  # noqa: E402,F401,F403

DATABASES = {
    'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'},
    'reporting': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'},
}
DATABASE_ROUTERS = []


class _NoMigrations:
    """Build tables straight from the models (the real migrations target MySQL)."""
    def __contains__(self, item):
        return True

    def __getitem__(self, item):
        return None


MIGRATION_MODULES = _NoMigrations()
CACHES = {'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'}}
PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']
