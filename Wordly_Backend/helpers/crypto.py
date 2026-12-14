import base64
import hashlib
import json

from Crypto.Cipher import AES
from django.conf import settings


def decrypt_payload(base64_payload: str) -> dict:
    """
    Decrypt an AES-256-CBC encrypted payload produced by the frontend.

    The frontend encrypts as follows:
        key  = SHA-256(SECRET_KEY)
        iv   = random 16 bytes  (prepended to ciphertext before Base64)
        mode = AES-CBC with PKCS7 padding

    The combined Base64 string is: Base64( iv || ciphertext ).

    Args:
        base64_payload: Base64-encoded string of iv + ciphertext.

    Returns:
        Decrypted payload as a Python dict.

    Raises:
        ValueError: If decryption or JSON parsing fails.
    """
    try:
        secret = settings.PAYLOAD_ENCRYPT_SECRET_KEY
        key = hashlib.sha256(secret.encode()).digest()

        raw = base64.b64decode(base64_payload)

        iv = raw[:16]
        ciphertext = raw[16:]

        cipher = AES.new(key, AES.MODE_CBC, iv)
        decrypted = cipher.decrypt(ciphertext)

        # Remove PKCS7 padding
        padding_len = decrypted[-1]
        decrypted = decrypted[:-padding_len]

        payload = json.loads(decrypted.decode("utf-8"))
        print("Payload decrypted successfully")
        return payload
    except Exception as exc:
        print("Failed to decrypt payload: %s", exc)
        raise ValueError("Invalid or tampered encrypted payload.") from exc
