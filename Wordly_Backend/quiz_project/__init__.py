from decouple import config

TELEGRAM_BOT_TOKEN = config('TELEGRAM_BOT_TOKEN', default='')

# Monkeypatch CursorWrapper.nextset for PostgreSQL compatibility
try:
    from django.db.backends.utils import CursorWrapper
    def _safe_nextset(self):
        if hasattr(self.cursor, 'nextset'):
            try:
                return self.cursor.nextset()
            except Exception:
                return None
        return None
    CursorWrapper.nextset = _safe_nextset
except Exception:
    pass
