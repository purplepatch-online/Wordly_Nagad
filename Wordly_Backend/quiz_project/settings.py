import os
from datetime import timedelta
from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
import sentry_sdk
from decouple import config, Csv

BASE_DIR = Path(__file__).resolve().parent.parent

# Local secrets (Nagad, Reve SMS, OTP, DB) live in git-ignored secrets/*.env files.
# Real environment variables always win over these files.
for _secrets_file in sorted((BASE_DIR / 'secrets').glob('*.env')) if (BASE_DIR / 'secrets').is_dir() else []:
    for _line in _secrets_file.read_text(encoding='utf-8').splitlines():
        _line = _line.strip()
        if _line and not _line.startswith('#') and '=' in _line:
            _key, _value = _line.split('=', 1)
            os.environ.setdefault(_key.strip(), _value.strip())

# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/4.2/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config('SECRET_KEY', default='')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = config('DEBUG', default=True, cast=bool)

# Behind nginx on ng.wordly.quizard.live the backend lives under /backend (nginx strips it before Django).
FORCE_SCRIPT_NAME = config('FORCE_SCRIPT_NAME', default=None) or None
if FORCE_SCRIPT_NAME:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    USE_X_FORWARDED_HOST = True

ALLOWED_HOSTS = config('ALLOWED_HOSTS', cast=Csv(), default='203.202.241.197,36.255.71.227,192.168.5.81,192.168.5.8,127.0.0.1,localhost,quizcms.purplepatch.online,bkashquiz.purplepatch.online,tds.purplepatch.online,quizcmstest.purplepatch.online,www.quizard.live,cms.quizard.live,quizard.live,tds.quizard.live,banglalink.quizard.live,mightychips.quizard.live,app.quizard.live,robi.quizard.live,robi.wordly.quizard.live,wordly.quizard.live,preview.quizard.live,test.quizard.live,192.168.5.71,testwordly.quizard.live,103.174.50.155,admin.quizard.live,35.238.30.126,newbackend.quizard.live')

# Application definition

INTERNAL_IPS = [
    "127.0.0.1",
]

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework.authtoken',
    'helpers',
    'corsheaders',
    'channels',
    'oauth2_provider',

    'apps.cms',
    'apps.quizapp',
    'apps.cms_users',
    'import_export',
    'apps.webhook',
    'apps.nagad',
    'apps.subscription',
    'apps.report',
    'apps.campaign',
    'apps.word',
    'apps.mails',
    'apps.allReportGraph',

    'api.questions',
    'api.rules',
    'api.accounts',
    'api.participants',
    'api.participantProfile',
    'api.participantProfileEdit',
    'api.leaderboard',
    'api.redeemedCode',
    'api.postback',
    'api.addition',

    'rest_framework',

    'crispy_forms',
    'crispy_bootstrap5',

    'tabular_permissions',
    'django_filters',

    # 'rest_framework_simplejwt',
    'drf_yasg'
]

INSTALLED_APPS += ['debug_toolbar']
INSTALLED_APPS += ['django_extensions']

ASGI_APPLICATION = 'quiz_project.asgi.application'

# CHANNEL_LAYERS = {
#     'default': {
#         'BACKEND': 'channels.layers.InMemoryChannelLayer',
#     },
# }

CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            "hosts": [('127.0.0.1', 6379)],  # Redis setup for Channels
        },
    },
}

CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"

CRISPY_TEMPLATE_PACK = "bootstrap5"

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework.authentication.TokenAuthentication',
        'quiz_project.authentication.ExpiringTokenAuthentication',

    ),
    'DEFAULT_FILTER_BACKENDS': ['django_filters.rest_framework.DjangoFilterBackend']
}

# REST_FRAMEWORK = {
#     'DEFAULT_PERMISSION_CLASSES': [
#         'rest_framework.permissions.IsAuthenticated',
#      ],
#       'DEFAULT_AUTHENTICATION_CLASSES': [
#         'rest_framework.authentication.SessionAuthentication',
#         'rest_framework_simplejwt.authentication.JWTAuthentication',
#     ]
# }

# REST_FRAMEWORK = {
#     'DEFAULT_AUTHENTICATION_CLASSES': [
#         'rest_framework_simplejwt.authentication.JWTAuthentication',
#     ],
#     'DEFAULT_PERMISSION_CLASSES': [
#         'rest_framework.permissions.IsAuthenticated'
#     ],
#     'DEFAULT_RENDERER_CLASSES': [
#             'rest_framework.renderers.JSONRenderer',
#             'rest_framework.renderers.BrowsableAPIRenderer',
#         ],
# }
#
# SIMPLE_JWT = {
#     'ALGORITHM': 'HS256',
#     'SIGNING_KEY': SECRET_KEY,
#     'VERIFYING_KEY': None,
# 'ACCESS_TOKEN_LIFETIME': timedelta(minutes=800),
#     'REFRESH_TOKEN_LIFETIME': timedelta(days=2),
# }
# OAUTH2_PROVIDER = {
#         'ACCESS_TOKEN_EXPIRE_SECONDS': 60 * 15,
#         'OAUTH_SINGLE_ACCESS_TOKEN': True,
#         'OAUTH_DELETE_EXPIRED': True
#  }

MESSAGE_STORAGE = 'django.contrib.messages.storage.session.SessionStorage'

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    "corsheaders.middleware.CorsMiddleware",
    'debug_toolbar.middleware.DebugToolbarMiddleware',
]

ROOT_URLCONF = 'quiz_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [
            'templates'
        ],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'quiz_project.wsgi.application'

# Database
# https://docs.djangoproject.com/en/4.2/ref/settings/#databases

# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.sqlite3',
#         'NAME': BASE_DIR / 'db.sqlite3',
#     }
# }
# local database
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.mysql',
#         'NAME': 'quiz_cms',
#         'USER': 'root',
#         'PASSWORD': '',
#         'HOST': 'localhost',
#         'PORT': '3306',
#     }
# }
#

default_db_engine = config('DB_ENGINE', default='django.db.backends.postgresql')

DATABASES = {
    'default': {
        'ENGINE': default_db_engine,
        'NAME': config('DB_NAME', default='pp_quiz_portal'),
        'USER': config('DB_USER', default='postgres'),
        'PASSWORD': config('DB_PASSWORD', default=''),
        'HOST': config('DB_HOST', default='127.0.0.1'),
        'PORT': config('DB_PORT', default='5432'),
        'CONN_MAX_AGE': 60,
    }
}

if 'mysql' in default_db_engine:
    DATABASES['default']['OPTIONS'] = {
        'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        'charset': 'utf8mb4',
    }

# Preserve the source MySQL session time zone on migrated connections.
for database_alias in ('default',):
    database = DATABASES[database_alias]
    if 'mysql' in database['ENGINE']:  # live and local both run Bangladesh time (+06:00)
        options = database.setdefault('OPTIONS', {})
        init_command = options.get('init_command')
        if init_command:
            options['init_command'] = init_command + ", time_zone='+06:00'"
        else:
            options['init_command'] = "SET SESSION time_zone='+06:00'"

DATABASE_ROUTERS = []


# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.postgresql',
#         'NAME': 'quizard',
#         'USER': 'postgres',
#         'PASSWORD': 'D3xt3r&0013',
#         'HOST': '103.174.50.155',
#         'PORT': '5432',  # Default PostgreSQL port is 5432
#     }
# }

# Password validation
# https://docs.djangoproject.com/en/4.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    # {
    #     'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    # },
    # {
    #     'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    # },
    # {
    #     'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    # },
    # {
    #     'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    # },
]

# Internationalization
# https://docs.djangoproject.com/en/4.2/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'Asia/Dhaka'

USE_I18N = True

USE_L10N = True

USE_TZ = False

# LOGGING = {
#     'loggers': {
#         'django.db.backends' : {
#             'level' : 'DEBUG',
#             'handlers' : ['console'],
#         },
#     },
# }

LOGIN_URL = 'cms_login'
# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/4.2/howto/static-files/

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

print(STATIC_ROOT)

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

STATICFILES_DIRS = [
    BASE_DIR / 'static',
]

# Default primary key field type
# https://docs.djangoproject.com/en/4.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

CRISPY_TEMPLATE_PACK = 'bootstrap5'

CORS_ALLOWED_ORIGINS = config('CORS_ALLOWED_ORIGINS', cast=Csv(), default='https://example.com,https://sub.example.com,http://localhost:8080,http://localhost:8000,http://127.0.0.1:5500,http://36.255.71.227,http://127.0.0.1:1000,http://192.168.5.8:8000,https://quizcms.purplepatch.online,https://quizcms.purplepatch.online,https://bkashquiz.purplepatch.online,https://quizcmstest.purplepatch.online,https://tds.purplepatch.online,https://cms.quizard.live,https://www.quizard.live,https://quizard.live,https://tds.quizard.live,https://banglalink.quizard.live,https://mightychips.quizard.live,https://app.quizard.live,https://wordly.quizard.live,https://preview.quizard.live,https://test.quizard.live,https://testwordly.quizard.live,https://admin.quizard.live,https://analytics.quizard.live,https://robi.quizard.live,https://robi.wordly.quizard.live,https://newbackend.quizard.live,https://gp.wordly.quizard.live')

CSRF_TRUSTED_ORIGINS = config('CSRF_TRUSTED_ORIGINS', cast=Csv(), default='https://newbackend.quizard.live,https://cms.quizard.live,https://admin.quizard.live,https://analytics.quizard.live')

# # Email Backend Configuration
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
#
# EMAIL_HOST = 'smtp.gmail.com'
# EMAIL_PORT = 587
# EMAIL_USE_TLS = True
# EMAIL_HOST_USER = 'baruahsweety08@gmail.com'
# EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')


# AUTH_USER_MODEL = 'accounts.CustomUser'
# AUTHENTICATION_BACKENDS = [
#     'apps.cms.backends.EmailAuthBackend',  # Add the path to your custom backend
#     'django.contrib.auth.backends.ModelBackend',
#
# ]


MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
MEDIA_URL = '/media/'

# TABULAR_PERMISSIONS_CONFIG = {
#     'template': 'tabular_permissions/tabular_permissions.html',
#     'exclude': {
#         'override': False,
#         'apps': [],
#         'models': [],
#         'function':'tabular_permissions.helpers.dummy_permissions_exclude'
#     },
#     'auto_implement': True,
#     'use_for_concrete': False,
#     'custom_permission_translation': 'tabular_permissions.helpers.custom_permissions_translator',
#     'apps_customization_func': 'tabular_permissions.helpers.apps_customization_func',
#     'custom_permissions_customization_func': 'tabular_permissions.helpers.custom_permissions_customization_func',
# }


# bKash settings removed: Wordly takes payments through Nagad (apps.nagad.conf, secrets/*.env).

# Payload encryption secret key (must match frontend CryptoJS SECRET_KEY)
PAYLOAD_ENCRYPT_SECRET_KEY = config('PAYLOAD_ENCRYPT_SECRET_KEY', default='BKASH_PAYLOAD_ENCRYPTION_KEY')

LISTED_MOBILE = [
    '01829616791',
    '1829616791',
    '01856564640',
    '1856564640',
    '1738246580',
    '1738246599',
    '01738246599',
    '1738246581',
    '01738246581',
    '01867125111',
    '1867125111',
    '01738246580',
    # '1831745473',
    # '01831745473',
    # '01843799816',
    # '01878046314',
    '1843799816',
    # '1878046314',
    # '1711082515',
    # '01711082515',
    '01760863687' ,
    '01719287725' ,
    '01681791286' ,
    # '01749387935' ,
    '01951600749' ,
    # '01962401320' ,
    '01764760467' ,


    '1760863687' ,
    '1719287725' ,
    '1681791286' ,
    '1749387935' ,
    '1951600749' ,
    '1962401320' ,
    '1764760467' ,

]

UNLIMITED = [
    '01829616791',
    '1829616791',
    '1867125111',
    '01867125111',
    '1738246580',
    '01738246580',
    '1738246581',
    '01738246581',
    # '01711082515',
    # '1711082515',
    # '1831745473',
    # '01831745473',
    '01988117755',
    '01962401320',
    '1962401320' ,
]

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        # 'rest_framework.authentication.BasicAuthentication',
        'rest_framework.authentication.TokenAuthentication',
        # 'rest_framework.authentication.SessionAuthentication',
    ],
}
# Email configuration using Gmail
EMAIL_BACKEND = config('EMAIL_BACKEND', default='django.core.mail.backends.smtp.EmailBackend')
EMAIL_HOST = config('EMAIL_HOST', default='smtp.gmail.com')
# # EMAIL_HOST_USER = 'b100arya@gmail.com'
# # EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
# # EMAIL_HOST_USER = 'eshrat.pp@gmail.com'
# # EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
EMAIL_USE_SSL = config('EMAIL_USE_SSL', default=False, cast=bool)

TENANT_ID = config('TENANT_ID', default="")
CLIENT_ID = config('CLIENT_ID', default="")
CLIENT_SECRET = config('CLIENT_SECRET', default="")
FROM_EMAIL = config('FROM_EMAIL', default="pp.alert@purplepatch.online")

SESSION_COOKIE_SECURE = True

sentry_dsn = config('SENTRY_DSN', default="https://aa679d8ad0fcb2b38873a42eb8faf8d5@o4508879744139264.ingest.de.sentry.io/4508879746105424")
if sentry_dsn:
    sentry_sdk.init(
        dsn=sentry_dsn,
        # Add data like request headers and IP for users,
        # see https://docs.sentry.io/platforms/python/data-management/data-collected/ for more info
        send_default_pii=True,
        # Set traces_sample_rate to 1.0 to capture 100%
        # of transactions for tracing.
        traces_sample_rate=1.0,
        _experiments={
            # Set continuous_profiling_auto_start to True
            # to automatically start the profiler on when
            # possible.
            "continuous_profiling_auto_start": True,
        },
    )

# List of recipients for weekly revenue growth emails
EMAIL_RECIPIENTS_TEST = ["tangina@digitalforgood.net"]
EMAIL_RECIPIENTS_PRODUCTION = [
    "zakir@digitalforgood.net",
    "azmain@digitalforgood.net",
]

CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
        'LOCATION': 'my_cache_table',
    }
}

# CACHES = {
#     'default': {
#         'BACKEND': 'django.core.cache.backends.memcached.MemcachedCache',
#         'LOCATION': '127.0.0.1:11211',
#     }
# }
#


LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'quizapp': {
            'handlers': ['console'],
            'level': 'DEBUG',
        },
    },
}

# bKash edge rejects generic client User-Agents (python-requests, curl) with HTTP 403.
# Identify this application on every outbound requests call. Added 2026-11-28;
# backup: settings.py.bak-20261128-ua. Explicit per-call User-Agent headers still win.
OUTBOUND_USER_AGENT = "PurplePatch-QuizardCMS/1.0 (+https://newbackend.quizard.live)"
import requests.utils as _requests_utils  # noqa: E402
_requests_utils.default_user_agent = lambda name="python-requests": OUTBOUND_USER_AGENT
