"""The two recurring Nagad jobs, every 15 minutes: nagad-renewal-reminders and nagad-renewals.

No concurrent runs (a DB-wide named lock per job) and no automatic retry: a failed run is logged and the
next run 15 minutes later starts fresh.
"""
import contextlib
import logging

from django.core.cache import cache
from django.db import connection

from .service import NagadSubscriptionService

logger = logging.getLogger(__name__)

JOBS = {
    'nagad-renewal-reminders': lambda service: service.send_reminders(),
    'nagad-renewals': lambda service: service.renew_due(),
}


@contextlib.contextmanager
def _lock(name):
    """Yields True when this process holds the job's lock."""
    if connection.vendor == 'mysql':
        with connection.cursor() as cursor:
            cursor.execute('SELECT GET_LOCK(%s, 0)', ['wordly:' + name])
            got = cursor.fetchone()[0] == 1
        try:
            yield got
        finally:
            if got:
                with connection.cursor() as cursor:
                    cursor.execute('SELECT RELEASE_LOCK(%s)', ['wordly:' + name])
        return
    key = 'job-lock:' + name
    got = cache.add(key, 1, 3600)
    try:
        yield got
    finally:
        if got:
            cache.delete(key)


def run(name, service=None):
    """Runs one job unless it is already running. Returns (ran, result)."""
    with _lock(name) as got:
        if not got:
            logger.info('Job %s is already running; skipped.', name)
            return False, None
        try:
            return True, JOBS[name](service or NagadSubscriptionService())
        except Exception:  # noqa: BLE001 - no automatic retry; the next run tries again
            logger.exception('Job %s failed.', name)
            return True, 'error'
