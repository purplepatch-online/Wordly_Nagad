"""Encrypts saved Nagad tokens at rest (purpose "Wordly.NagadToken.v1").

The master key lives in NAGAD_TOKEN_KEY_DIR (a persistent folder or volume). Losing that folder means
saved tokens can no longer be decrypted, so renewals would stop: back it up with the database.
"""
import base64
import os
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from django.conf import settings

from . import conf

PURPOSE = b'Wordly.NagadToken.v1'
_KEY_FILE = 'nagad-token-master.key'


def _key_dir():
    return Path(conf.NAGAD_TOKEN_KEY_DIR or os.path.join(settings.BASE_DIR, 'secrets', 'keys'))


def _master_key():
    folder = _key_dir()
    path = folder / _KEY_FILE
    if not path.exists():
        folder.mkdir(parents=True, exist_ok=True)
        path.write_bytes(base64.b64encode(os.urandom(32)))
    return base64.b64decode(path.read_bytes().strip())


def _fernet():
    derived = HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=PURPOSE).derive(_master_key())
    return Fernet(base64.urlsafe_b64encode(derived))


def protect(plain):
    return _fernet().encrypt(plain.encode('utf-8')).decode('ascii')


def unprotect(protected):
    try:
        return _fernet().decrypt(protected.encode('ascii')).decode('utf-8')
    except InvalidToken as exc:
        raise ValueError('Saved Nagad token cannot be decrypted (token key folder changed?)') from exc
