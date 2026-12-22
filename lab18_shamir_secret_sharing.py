"""Lab 18: Shamir's Secret Sharing (k-of-n Threshold Cryptography).

Splits a secret into `n` shares using a random polynomial of degree (k - 1)
over the finite field GF(p) (p = 2^127 - 1).
Any `k` shares reconstruct the exact secret via Lagrange interpolation;
`k - 1` or fewer shares reveal zero information.
"""

import secrets

PRIME = 2**127 - 1  # Mersenne prime (holds secrets up to 15 bytes)


def eval_poly(coeffs: list[int], x: int) -> int:
    acc = 0
    for coeff in reversed(coeffs):
        acc = (acc * x + coeff) % PRIME
    return acc


def split_secret(secret_bytes: bytes, k: int, n: int) -> list[tuple[int, int]]:
    secret_int = int.from_bytes(secret_bytes, "big")
    if secret_int >= PRIME:
        raise ValueError("Secret too large for chosen prime")
    coeffs = [secret_int] + [secrets.randbelow(PRIME) for _ in range(k - 1)]
    return [(x, eval_poly(coeffs, x)) for x in range(1, n + 1)]


def recover_secret_int(shares: list[tuple[int, int]]) -> int:
    """Lagrange interpolation at x = 0 modulo PRIME."""
    secret = 0
    for i, (xi, yi) in enumerate(shares):
        num, den = 1, 1
        for j, (xj, _) in enumerate(shares):
            if i != j:
                num = (num * (-xj)) % PRIME
                den = (den * (xi - xj)) % PRIME
        lagrange = (num * pow(den, -1, PRIME)) % PRIME
        secret = (secret + yi * lagrange) % PRIME
    return secret


def main() -> None:
    secret = b"launch-code-42"
    k, n = 3, 5
    shares = split_secret(secret, k, n)

    print(f"=== Shamir's Secret Sharing ({k}-of-{n}) ===")
    print(f"Original secret : {secret.decode()}")
    for idx, val in shares:
        print(f"  Share {idx}: ({idx}, {hex(val)[:22]}...)")

    # Reconstruct from two different subsets of k=3 shares
    subset_a = [shares[0], shares[2], shares[4]]
    subset_b = [shares[1], shares[3], shares[4]]
    rec_a = recover_secret_int(subset_a).to_bytes(len(secret), "big")
    rec_b = recover_secret_int(subset_b).to_bytes(len(secret), "big")

    print(f"\nRecovered from shares (1,3,5): {rec_a.decode()}  match={rec_a == secret}")
    print(f"Recovered from shares (2,4,5): {rec_b.decode()}  match={rec_b == secret}")

    # Only k-1 = 2 shares -> completely wrong result
    wrong_int = recover_secret_int(shares[:2])
    print(f"Attempt with only 2 shares   : {hex(wrong_int)[:22]}...  match={wrong_int == int.from_bytes(secret, 'big')}")


if __name__ == "__main__":
    main()
