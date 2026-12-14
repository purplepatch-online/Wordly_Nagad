"""Bangladesh time (UTC+6). The project runs with USE_TZ=False, so every stored time is a naive BD time."""
import datetime

BD_OFFSET = datetime.timedelta(hours=6)


def now():
    return (datetime.datetime.now(datetime.timezone.utc) + BD_OFFSET).replace(tzinfo=None)


def nagad_datetime(moment=None):
    """yyyyMMddHHmmss in Bangladesh time, as Nagad wants it."""
    return (moment or now()).strftime('%Y%m%d%H%M%S')


def parse_nagad_datetime(value):
    try:
        return datetime.datetime.strptime((value or '').strip(), '%Y%m%d%H%M%S')
    except ValueError:
        return None
