import re

_MOBILE = re.compile(r'^01[3-9][0-9]{8}$')


def normalize(value):
    """A Bangladeshi mobile number as 8801XXXXXXXXX, or None when it is not one."""
    digits = re.sub(r'\D', '', str(value or ''))
    if digits.startswith('880'):
        digits = digits[2:]
    elif digits.startswith('88'):
        digits = digits[2:]
    if len(digits) == 10 and digits.startswith('1'):
        digits = '0' + digits
    return '88' + digits if _MOBILE.match(digits) else None


def username(normalized):
    """Wordly usernames are the last 10 digits (1XXXXXXXXX)."""
    return normalized[-10:]
