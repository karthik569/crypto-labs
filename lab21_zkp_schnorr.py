"""Lab 21: Zero-Knowledge Proof — Schnorr Identification & Fiat-Shamir.

Proves knowledge of secret `x` (where Y = g^x mod p) WITHOUT revealing `x`.
1. Interactive Schnorr protocol (commit -> random challenge -> response).
2. Non-interactive Fiat-Shamir transform (challenge derived from SHA-256).
3. Cheating prover without `x` fails verification.

Uses a small verified safe prime for readability (real systems use 2048+ bit
groups or elliptic curves like Ristretto255 / secp256k1).
"""

import hashlib
import secrets

# Verified safe prime: p = 2*q + 1, generator g=4 has prime order q
Q = 1_000_000_289
P = 2 * Q + 1  # 2_000_000_579
G = 4


def verify_proof(public_y: int, commitment_r: int, challenge_c: int, response_s: int) -> bool:
    lhs = pow(G, response_s, P)
    rhs = (commitment_r * pow(public_y, challenge_c, P)) % P
    return lhs == rhs


def fiat_shamir_challenge(public_y: int, commitment_r: int) -> int:
    digest = hashlib.sha256(f"{G}:{public_y}:{commitment_r}".encode()).digest()
    return int.from_bytes(digest, "big") % Q


def main() -> None:
    # Alice's secret key x and public key Y = g^x mod p
    x = secrets.randbelow(Q - 1) + 1
    Y = pow(G, x, P)

    print("=== 1. Interactive Schnorr Zero-Knowledge Proof ===")
    r = secrets.randbelow(Q - 1) + 1       # Alice picks random blinding nonce
    R = pow(G, r, P)                        # Alice sends commitment R
    c = secrets.randbelow(Q - 1) + 1       # Bob sends random challenge c
    s = (r + c * x) % Q                     # Alice responds with s (x stays secret!)
    print(f"Public key Y      : {Y}")
    print(f"Proof (R, c, s)   : ({R}, {c}, {s})")
    print(f"Valid proof?      : {verify_proof(Y, R, c, s)}")

    print("\n=== 2. Non-Interactive Proof (Fiat-Shamir Transform) ===")
    r2 = secrets.randbelow(Q - 1) + 1
    R2 = pow(G, r2, P)
    c2 = fiat_shamir_challenge(Y, R2)       # Challenge replaces Bob with SHA-256!
    s2 = (r2 + c2 * x) % Q
    print(f"Verifier checks   : {verify_proof(Y, R2, fiat_shamir_challenge(Y, R2), s2)}")

    print("\n=== 3. Cheating Prover (Doesn't Know x) ===")
    fake_s = secrets.randbelow(Q - 1) + 1
    print(f"Cheater accepted? : {verify_proof(Y, R, c, fake_s)}")


if __name__ == "__main__":
    main()
