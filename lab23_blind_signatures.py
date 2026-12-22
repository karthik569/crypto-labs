"""Lab 23: Chaum RSA Blind Signatures.

Allows a signer (Bob) to sign a message WITHOUT ever seeing its contents
(used in anonymous e-cash, voting systems, and Cloudflare Privacy Pass).

Math:
  Alice blinds   : m' = (m * r^e) mod n       (random r coprime to n)
  Bob signs      : s' = (m')^d mod n          (Bob only sees random-looking m'!)
  Alice unblinds : s  = (s' * r^-1) mod n     (gives m^d mod n!)
  Anyone verifies: s^e mod n == m
"""

import hashlib
import math
import secrets


def main() -> None:
    # Verified primes for educational demo (real RSA uses 2048+ bit primes + FDH padding)
    p = 1_000_000_007
    q = 1_000_000_009
    n = p * q
    phi = (p - 1) * (q - 1)
    e = 65537
    d = pow(e, -1, phi)

    # Alice has a private message/token digest she wants Bob to sign blindly
    message = b"anonymous-transit-token-9876"
    m = int.from_bytes(hashlib.sha256(message).digest()[:6], "big") % n

    # Pick random blinding factor r coprime to n
    while True:
        r = secrets.randbelow(n - 2) + 2
        if math.gcd(r, n) == 1:
            break

    blinded = (m * pow(r, e, n)) % n       # Alice -> Bob
    blind_sig = pow(blinded, d, n)          # Bob -> Alice (never saw m!)
    unblinded_sig = (blind_sig * pow(r, -1, n)) % n
    verified_m = pow(unblinded_sig, e, n)

    print("=== Chaum RSA Blind Signature ===")
    print(f"Message digest m  : {m}")
    print(f"Blinded m' (seen) : {blinded}  (looks random to Bob!)")
    print(f"Blind signature s': {blind_sig}")
    print(f"Unblinded sig s   : {unblinded_sig}")
    print(f"Verified s^e % n  : {verified_m}")
    print(f"Signature valid?  : {verified_m == m}")
    print(f"Matches direct?   : {unblinded_sig == pow(m, d, n)}")


if __name__ == "__main__":
    main()
