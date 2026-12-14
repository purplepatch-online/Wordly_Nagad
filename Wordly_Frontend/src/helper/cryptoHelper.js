import CryptoJS from "crypto-js";

// [CRITICAL] Ensure this string matches EXACTLY the value of settings.PAYLOAD_ENCRYPT_SECRET_KEY in your Django settings.
const SECRET_KEY = "BKASH_PAYLOAD_ENCRYPTION_KEY";

export function encryptPayload(payload) {
  // 1. Convert payload to JSON string
  const jsonString = JSON.stringify(payload);

  // 2. Explicitly parse strings as UTF-8 to match Python's .encode('utf-8')
  const message = CryptoJS.enc.Utf8.parse(jsonString);
  const secret = CryptoJS.enc.Utf8.parse(SECRET_KEY);

  // 3. Generate SHA-256 key from secret (32 bytes / 256 bits)
  const key = CryptoJS.SHA256(secret);

  // 4. Generate random IV (16 bytes)
  const iv = CryptoJS.lib.WordArray.random(16);

  // 5. Encrypt using AES-256-CBC with PKCS7 padding
  const encrypted = CryptoJS.AES.encrypt(message, key, {
    iv: iv,
    mode: CryptoJS.mode.CBC,
    padding: CryptoJS.pad.Pkcs7
  });

  // 6. Combine IV and Ciphertext (Matching backend expectations: iv + ciphertext)
  const combined = CryptoJS.lib.WordArray.create()
    .concat(iv)
    .concat(encrypted.ciphertext);

  // 7. Base64 encode the combined result
  return CryptoJS.enc.Base64.stringify(combined);
}
