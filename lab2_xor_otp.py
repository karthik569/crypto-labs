"""Lab 2: Symmetric Encryption Intuition (XOR / One-Time Pad).

Demonstrates:
1. XOR encryption and decryption with a truly random key.
2. Why reusing the same key across two messages is catastrophically insecure.
"""

import secrets


def xor_bytes(a: bytes, b: bytes) -> bytes:
    if len(a) != len(b):
        raise ValueError("Inputs must have the same length")
    return bytes(x ^ y for x, y in zip(a, b))


def main() -> None:
    plaintext = b"Meet me at 9pm!"
    key = secrets.token_bytes(len(plaintext))

    print("=== 1. One-Time Pad (Single-Use Random Key) ===")
    ciphertext = xor_bytes(plaintext, key)
    decrypted = xor_bytes(ciphertext, key)
    print(f"Plaintext  : {plaintext.decode()}")
    print(f"Key (hex)  : {key.hex()}")
    print(f"Ciphertext : {ciphertext.hex()}")
    print(f"Decrypted  : {decrypted.decode()}")

    print("\n=== 2. DANGER: Key Reuse Leaks (m1 XOR m2) ===")
    m1 = b"PAY ALICE $100 "
    m2 = b"PAY ALICE $999 "
    c1 = xor_bytes(m1, key)
    c2 = xor_bytes(m2, key)
    c_xor = xor_bytes(c1, c2)
    m_xor = xor_bytes(m1, m2)
    print(f"c1 XOR c2 (hex)     : {c_xor.hex()}")
    print(f"m1 XOR m2 (hex)     : {m_xor.hex()}")
    print(f"Identical?          : {c_xor == m_xor}")
    print("Where m1 == m2, XOR is 0x00 - an attacker instantly sees unchanged positions!")


if __name__ == "__main__":
    main()
