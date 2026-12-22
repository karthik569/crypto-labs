"""Lab 1: Encoding != Encryption & Cryptographic Hashing (SHA-256 + scrypt).

Demonstrates:
1. Base64 encoding is trivially reversible with no key (not security).
2. SHA-256 produces a fixed-length fingerprint with the avalanche effect.
3. Slow, salted hashing (scrypt) is used for passwords instead of raw SHA-256.
"""

import base64
import hashlib
import secrets


def main() -> None:
    msg1 = b"Attack at dawn"
    msg2 = b"Attack at dawN"  # Only one character case changed

    print("=== 1. Base64 Encoding (NOT Encryption) ===")
    encoded = base64.b64encode(msg1)
    decoded = base64.b64decode(encoded)
    print(f"Original : {msg1!r}")
    print(f"Encoded  : {encoded!r}")
    print(f"Decoded  : {decoded!r}  (no key needed!)")

    print("\n=== 2. SHA-256 Avalanche Effect ===")
    h1 = hashlib.sha256(msg1).digest()
    h2 = hashlib.sha256(msg2).digest()
    differing_bits = sum(bin(a ^ b).count("1") for a, b in zip(h1, h2))
    print(f"msg1     : {msg1.decode()}")
    print(f"SHA-256  : {h1.hex()}")
    print(f"msg2     : {msg2.decode()}")
    print(f"SHA-256  : {h2.hex()}")
    print(f"Bits flipped: {differing_bits} / 256 ({differing_bits / 256:.1%})")

    print("\n=== 3. Password Hashing with Salted scrypt ===")
    password = b"correct-horse-battery-staple"
    salt1 = secrets.token_bytes(16)
    salt2 = secrets.token_bytes(16)
    dk1 = hashlib.scrypt(password, salt=salt1, n=2**14, r=8, p=1, dklen=32)
    dk2 = hashlib.scrypt(password, salt=salt2, n=2**14, r=8, p=1, dklen=32)
    print(f"Same password, salt1: {salt1.hex()} -> {dk1.hex()[:32]}...")
    print(f"Same password, salt2: {salt2.hex()} -> {dk2.hex()[:32]}...")
    print(f"Hashes differ? {dk1 != dk2}")


if __name__ == "__main__":
    main()
