"""Lab 10: HKDF-SHA256 (RFC 5869) Key Derivation Function.

Demonstrates how protocols like TLS 1.3 turn ONE shared secret (e.g., from
Diffie-Hellman / X25519) into multiple independent, domain-separated keys:
encryption key, MAC key, IV, etc.
"""

import hashlib
import hmac
import math
import secrets


def hkdf_extract(salt: bytes, input_key_material: bytes) -> bytes:
    """Extract a fixed-length pseudorandom key (PRK) from raw key material."""
    if not salt:
        salt = b"\x00" * hashlib.sha256().digest_size
    return hmac.new(salt, input_key_material, hashlib.sha256).digest()


def hkdf_expand(prk: bytes, info: bytes, length: int) -> bytes:
    """Expand a PRK into `length` bytes bound to context label `info`."""
    hash_len = hashlib.sha256().digest_size
    n = math.ceil(length / hash_len)
    if n > 255:
        raise ValueError("Cannot expand to more than 255 * hash_len bytes")

    okm = bytearray()
    prev = b""
    for counter in range(1, n + 1):
        prev = hmac.new(prk, prev + info + bytes([counter]), hashlib.sha256).digest()
        okm.extend(prev)
    return bytes(okm[:length])


def hkdf_sha256(ikm: bytes, salt: bytes, info: bytes, length: int) -> bytes:
    return hkdf_expand(hkdf_extract(salt, ikm), info, length)


def main() -> None:
    # Stand-in for a raw X25519/Diffie-Hellman shared secret
    shared_secret = secrets.token_bytes(32)
    session_salt = secrets.token_bytes(32)

    enc_key = hkdf_sha256(shared_secret, session_salt, b"app v1 encryption key", 32)
    mac_key = hkdf_sha256(shared_secret, session_salt, b"app v1 mac key", 32)
    iv      = hkdf_sha256(shared_secret, session_salt, b"app v1 iv", 12)

    print("=== HKDF-SHA256 Domain-Separated Key Derivation ===")
    print(f"Input shared secret : {shared_secret.hex()}")
    print(f"Encryption key (32B): {enc_key.hex()}")
    print(f"MAC key        (32B): {mac_key.hex()}")
    print(f"Nonce / IV     (12B): {iv.hex()}")
    print(f"Keys independent?   : {enc_key != mac_key}")

    # Deterministic: same inputs always derive the exact same key
    enc_key_again = hkdf_sha256(shared_secret, session_salt, b"app v1 encryption key", 32)
    print(f"Deterministic?      : {enc_key == enc_key_again}")


if __name__ == "__main__":
    main()
