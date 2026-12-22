"""Lab 4: Message Authentication Codes (HMAC-SHA256).

Demonstrates:
1. Generating a keyed authentication tag (integrity + authenticity).
2. Detecting even tiny message tampering.
3. Using hmac.compare_digest() for constant-time comparison.
"""

import hashlib
import hmac
import secrets


def compute_hmac(key: bytes, message: bytes) -> str:
    return hmac.new(key, message, hashlib.sha256).hexdigest()


def verify_hmac(key: bytes, message: bytes, tag: str) -> bool:
    expected = compute_hmac(key, message)
    return hmac.compare_digest(tag, expected)


def main() -> None:
    shared_key = secrets.token_bytes(32)
    original = b"transfer=100&to=alice"
    tampered = b"transfer=999&to=eve"
    wrong_key = secrets.token_bytes(32)

    tag = compute_hmac(shared_key, original)
    print("=== HMAC-SHA256 Tag Generation & Verification ===")
    print(f"Message        : {original.decode()}")
    print(f"Tag (hex)      : {tag}")
    print(f"Original valid?: {verify_hmac(shared_key, original, tag)}")
    print(f"Tampered valid?: {verify_hmac(shared_key, tampered, tag)}")
    print(f"Wrong key?     : {verify_hmac(wrong_key, original, tag)}")


if __name__ == "__main__":
    main()
