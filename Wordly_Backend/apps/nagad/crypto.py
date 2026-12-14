"""Nagad message crypto (guide 5.2).

sensitiveData: the JSON payload RSA-encrypted (PKCS#1 v1.5) with Nagad's public key, Base64.
signature: the same JSON signed with the merchant private key, SHA256withRSA (PKCS#1 v1.5), Base64.
The guide says SHA1, but the sandbox signs and expects SHA256, so SHA256 is used both ways.
Responses are decrypted with the merchant private key and Nagad's signature must verify.
"""
import base64
import binascii
import json
import secrets

from Crypto.Cipher import AES, PKCS1_v1_5
from Crypto.Hash import SHA256
from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15
from Crypto.Util.Padding import unpad


class NagadCryptoError(Exception):
    pass


def read_key(value):
    content = (value or '').strip()
    if not content:
        raise NagadCryptoError('Nagad keys are not configured (NAGAD_MERCHANT_PRIVATE_KEY / NAGAD_GATEWAY_PUBLIC_KEY).')
    if content.startswith('-----BEGIN '):
        return RSA.import_key(content)
    return RSA.import_key(base64.b64decode(content))


def to_json_bytes(payload):
    return json.dumps(payload, separators=(',', ':'), ensure_ascii=False).encode('utf-8')


def seal(plaintext, gateway_public, merchant_private):
    """Returns (sensitiveData, signature) for raw JSON bytes."""
    encrypted = PKCS1_v1_5.new(gateway_public).encrypt(plaintext)
    signature = pkcs1_15.new(merchant_private).sign(SHA256.new(plaintext))
    return base64.b64encode(encrypted).decode('ascii'), base64.b64encode(signature).decode('ascii')


def open_sealed(sensitive_data, signature, merchant_private, gateway_public):
    """Decrypts sensitiveData and checks Nagad's signature. Returns the bytes, or None if the signature is not Nagad's."""
    sentinel = secrets.token_bytes(16)
    try:
        plaintext = PKCS1_v1_5.new(merchant_private).decrypt(base64.b64decode(sensitive_data), sentinel)
    except (ValueError, binascii.Error, TypeError):
        return None
    if plaintext is sentinel:
        return None
    try:
        pkcs1_15.new(gateway_public).verify(SHA256.new(plaintext), base64.b64decode(signature))
    except (ValueError, TypeError, binascii.Error):
        return None
    return plaintext


def decrypt_token(hex_token, hex_key, hex_iv):
    """Guide 5.2.7: the callback token is HEX, AES-CBC with PKCS7 padding, key and IV in HEX."""
    cipher = AES.new(bytes.fromhex(hex_key.strip()), AES.MODE_CBC, bytes.fromhex(hex_iv.strip()))
    plain = unpad(cipher.decrypt(bytes.fromhex(hex_token.strip())), AES.block_size)
    return plain.decode('utf-8')


def new_challenge():
    return secrets.token_hex(20).upper()


def new_order_id(prefix):
    """Letters and digits only, 18 characters (guide: 5 to 20)."""
    return prefix + secrets.token_hex(8).upper()
