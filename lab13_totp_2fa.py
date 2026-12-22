"""Lab 13: TOTP / 2FA From Scratch (RFC 6238 — Google Authenticator).

Demonstrates the exact 6-digit code algorithm used by authenticator apps:
1. Shared Base32 secret between server and user's phone.
2. Current 30-second time step counter.
3. HMAC-SHA1 + dynamic truncation -> 6-digit OTP.
4. Verification with +/-1 step clock-skew tolerance and expired-code rejection.
"""

import base64
import hashlib
import hmac
import secrets
import struct
import time


def generate_totp(secret_b32: str, timestamp: float | None = None, step: int = 30, digits: int = 6) -> str:
    if timestamp is None:
        timestamp = time.time()
    key = base64.b32decode(secret_b32, casefold=True)
    counter = int(timestamp) // step
    counter_bytes = struct.pack(">Q", counter)  # 8-byte big-endian unsigned int

    digest = hmac.new(key, counter_bytes, hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    code_int = struct.unpack(">I", digest[offset : offset + 4])[0] & 0x7FFFFFFF
    return str(code_int % (10**digits)).zfill(digits)


def verify_totp(secret_b32: str, candidate: str, timestamp: float | None = None, window: int = 1) -> bool:
    if timestamp is None:
        timestamp = time.time()
    for delta in range(-window, window + 1):
        expected = generate_totp(secret_b32, timestamp + delta * 30)
        if hmac.compare_digest(expected, candidate):
            return True
    return False


def main() -> None:
    secret_b32 = base64.b32encode(secrets.token_bytes(20)).decode("ascii")
    now = time.time()
    remaining = 30 - (int(now) % 30)

    current_code = generate_totp(secret_b32, now)
    prev_code = generate_totp(secret_b32, now - 30)
    old_code = generate_totp(secret_b32, now - 120)  # 4 steps ago (expired)

    print("=== RFC 6238 TOTP (2FA) ===")
    print(f"Shared Base32 secret : {secret_b32}")
    print(f"Current 6-digit code : {current_code} (valid for ~{remaining}s)")
    print(f"Current valid?       : {verify_totp(secret_b32, current_code, now)}")
    print(f"Previous step valid? : {verify_totp(secret_b32, prev_code, now)}  (+/-1 clock skew)")
    print(f"2 minutes old valid? : {verify_totp(secret_b32, old_code, now)}")
    print(f"Wrong code '000000'? : {verify_totp(secret_b32, '000000', now)}")


if __name__ == "__main__":
    main()
