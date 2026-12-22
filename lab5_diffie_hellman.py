"""Lab 5: Diffie-Hellman Key Exchange (from scratch).

Demonstrates how Alice and Bob derive the same shared secret over a public channel.
Uses a tiny prime for readability; real-world systems use 2048+ bit primes or
elliptic curves such as X25519 (ECDHE), paired with authentication (signatures/certs).
"""

import secrets


def main() -> None:
    # Public parameters (tiny prime for demonstration only — NOT secure!)
    p = 23
    g = 5

    # Alice generates private secret a and public value A = g^a mod p
    a = secrets.randbelow(p - 2) + 1
    A = pow(g, a, p)

    # Bob generates private secret b and public value B = g^b mod p
    b = secrets.randbelow(p - 2) + 1
    B = pow(g, b, p)

    # Both compute the shared secret independently
    alice_secret = pow(B, a, p)  # (g^b)^a mod p
    bob_secret = pow(A, b, p)    # (g^a)^b mod p

    print("=== Diffie-Hellman Key Exchange ===")
    print(f"Public parameters   : p={p}, g={g}")
    print(f"Alice private (kept): a={a}")
    print(f"Alice public  (sent): A={A}")
    print(f"Bob   private (kept): b={b}")
    print(f"Bob   public  (sent): B={B}")
    print(f"Public channel sees : p={p}, g={g}, A={A}, B={B}")
    print(f"Alice shared secret : {alice_secret}")
    print(f"Bob   shared secret : {bob_secret}")
    print(f"Secrets match?      : {alice_secret == bob_secret}")


if __name__ == "__main__":
    main()
