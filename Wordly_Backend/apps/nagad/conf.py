"""Settings for Nagad, renewals, Reve SMS and OTP login.

Secrets (Nagad keys, Reve keys, OTP hash secret) come from environment variables or the
git-ignored secrets/local.env file (loaded by quiz_project/settings.py). Never commit them.
"""
import datetime
import json

from decouple import config, Csv


def _int_list(value):
    return [int(x) for x in str(value).replace('[', '').replace(']', '').split(',') if x.strip()]


# ------------------------------------------------------------------ Nagad
NAGAD_BASE_URL = config('NAGAD_BASE_URL', default='http://sandbox.mynagad.com:30001')
NAGAD_MERCHANT_ID = config('NAGAD_MERCHANT_ID', default='')
NAGAD_MERCHANT_PRIVATE_KEY = config('NAGAD_MERCHANT_PRIVATE_KEY', default='')
NAGAD_GATEWAY_PUBLIC_KEY = config('NAGAD_GATEWAY_PUBLIC_KEY', default='')
NAGAD_SYMMETRIC_KEY = config('NAGAD_SYMMETRIC_KEY', default='')
NAGAD_SYMMETRIC_IV = config('NAGAD_SYMMETRIC_IV', default='')
NAGAD_CLIENT_IP_V4 = config('NAGAD_CLIENT_IP_V4', default='127.0.0.1')
NAGAD_CLIENT_TYPE = config('NAGAD_CLIENT_TYPE', default='PC_WEB')
NAGAD_API_VERSION = config('NAGAD_API_VERSION', default='v-4.0.1')
NAGAD_LOCALE = config('NAGAD_LOCALE', default='EN')
# Absolute URL of this backend's callback, e.g. https://newbackend.quizard.live/wordly/nagad/callback
NAGAD_CALLBACK_URL = config('NAGAD_CALLBACK_URL', default='http://localhost:8000/wordly/nagad/callback')
# Folder holding the key that encrypts saved Nagad tokens. Keep it on a persistent volume:
# without it, saved tokens cannot be decrypted and renewals stop.
NAGAD_TOKEN_KEY_DIR = config('NAGAD_TOKEN_KEY_DIR', default='')

# ------------------------------------------------------------------ Renewals
RENEWAL_PERIOD_DAYS = config('RENEWAL_PERIOD_DAYS', default=7, cast=int)
RENEWAL_REMINDER_TIME_OF_DAY = datetime.time.fromisoformat(config('RENEWAL_REMINDER_TIME_OF_DAY', default='10:00'))
RENEWAL_RETRY_AFTER_HOURS = _int_list(config('RENEWAL_RETRY_AFTER_HOURS', default='6,24,48'))
RENEWAL_REMINDER_TEMPLATE = config(
    'RENEWAL_REMINDER_TEMPLATE',
    default='Wordly: your {game} subscription renews tomorrow, {date}. BDT {amount} will be taken from your '
            'Nagad account. To unsubscribe, visit {url}')
RENEWAL_PAID_TEMPLATE = config(
    'RENEWAL_PAID_TEMPLATE',
    default='Wordly: BDT {amount} for {game} was paid with Nagad. Next payment: {date}.')
RENEWAL_FAILED_TEMPLATE = config(
    'RENEWAL_FAILED_TEMPLATE',
    default='Wordly: we could not take BDT {amount} for {game} from your Nagad account. We will try again on {date}.')
RENEWAL_MANAGE_URL = config('RENEWAL_MANAGE_URL', default='https://wordly.quizard.live/?page=unsubscribe')

# ------------------------------------------------------------------ Reve SMS
REVE_SMS_BASE_URL = config('REVE_SMS_BASE_URL', default='https://smpp.revesms.com:7790')
REVE_SMS_API_KEY = config('REVE_SMS_API_KEY', default='')
REVE_SMS_SECRET_KEY = config('REVE_SMS_SECRET_KEY', default='')
REVE_SMS_CALLER_ID = config('REVE_SMS_CALLER_ID', default='WORDLY')
REVE_SMS_LOG_ONLY = config('REVE_SMS_LOG_ONLY', default=True, cast=bool)

# ------------------------------------------------------------------ OTP
OTP_LENGTH = config('OTP_LENGTH', default=6, cast=int)
OTP_VALID_MINUTES = config('OTP_VALID_MINUTES', default=5, cast=int)
OTP_MAX_ATTEMPTS = config('OTP_MAX_ATTEMPTS', default=5, cast=int)
OTP_RESEND_SECONDS = config('OTP_RESEND_SECONDS', default=30, cast=int)
OTP_MAX_PER_HOUR = config('OTP_MAX_PER_HOUR', default=6, cast=int)
OTP_HASH_SECRET = config('OTP_HASH_SECRET', default='')
OTP_RATE_LIMIT_PER_MINUTE = config('OTP_RATE_LIMIT_PER_MINUTE', default=10, cast=int)
OTP_MESSAGE_TEMPLATE = config(
    'OTP_MESSAGE_TEMPLATE', default='Your Wordly code is {code}. It expires in {minutes} minutes. Do not share it.')
# Internal test numbers that may skip the code. Honoured only when DEBUG is on (local development).
OTP_DEV_SKIP_NUMBERS = config('OTP_DEV_SKIP_NUMBERS', default='', cast=Csv())

# ------------------------------------------------------------------ Fees and games
# Weekly fee of each game (service type), in BDT. Same amounts the bKash flow charged.
FEES = {
    'Wordly': 30, 'Tournament': 30, 'SpellingBee': 40, 'MemoryMatch': 30,
    'SudokuEasy': 20, 'SudokuMedium': 25, 'SudokuHard': 30, 'SudokuExpert': 35,
}
FEES.update({k: int(v) for k, v in json.loads(config('FEES_JSON', default='{}')).items()})

# Each separately subscribed game: service type -> (event id, name shown in SMS).
GAMES = {
    'Wordly': (67, 'Wordly'),
    'Tournament': (150, 'Wordly Tournament'),
    'SpellingBee': (134, 'Spelling Bee'),
    'MemoryMatch': (151, 'Memory Match'),
    'SudokuEasy': (152, 'Sudoku Easy'),
    'SudokuMedium': (153, 'Sudoku Medium'),
    'SudokuHard': (154, 'Sudoku Hard'),
    'SudokuExpert': (155, 'Sudoku Expert'),
}

# Numbers that never see Nagad (subscribe without paying). Empty by default.
WHITELIST_NUMBERS = [n[-10:] for n in config('WHITELIST_NUMBERS', default='', cast=Csv()) if n]

# Shared secret for the cron URLs that run the jobs (same style as Wordly's other cron URLs).
NAGAD_JOBS_TOKEN = config('NAGAD_JOBS_TOKEN', default='')
