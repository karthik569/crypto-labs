"""Lab 24: Post-Quantum Cryptography Toy Preview — Learning With Errors (LWE).

Demonstrates Regev-style public-key encryption built on noisy linear equations
(the mathematical foundation behind modern post-quantum standards like ML-KEM/Kyber).

Key idea:
  Public key  : matrix A (mod q) and vector b = A*s + e (mod q), small noise e.
  Encrypt bit : pick random subset S of rows; u = sum(A[i]), v = sum(b[i]) + bit*(q/2).
  Decrypt bit : compute (v - u*s) mod q; closer to 0 => 0, closer to q/2 => 1.
  Because the noise sum stays << q/4, decryption recovers the exact message!
"""

import secrets

# Tiny parameters for learning (NOT secure — real ML-KEM uses n=512..1024, q=3329)
N = 4        # secret vector dimension
M = 12       # number of equations (rows in A)
Q = 997      # prime modulus


def dot(a: list[int], b: list[int]) -> int:
    return sum(x * y for x, y in zip(a, b)) % Q


def keygen() -> tuple[tuple[list[list[int]], list[int]], list[int]]:
    s = [secrets.randbelow(Q) for _ in range(N)]
    A = [[secrets.randbelow(Q) for _ in range(N)] for _ in range(M)]
    e = [secrets.choice([-1, 0, 1]) for _ in range(M)]  # small error vector
    b = [(dot(A[i], s) + e[i]) % Q for i in range(M)]
    return (A, b), s


def encrypt_bit(pub: tuple[list[list[int]], list[int]], bit: int) -> tuple[list[int], int]:
    A, b = pub
    # Pick a random non-empty subset of rows
    subset = [i for i in range(M) if secrets.randbelow(2) == 1]
    if not subset:
        subset = [secrets.randbelow(M)]
    u = [sum(A[i][j] for i in subset) % Q for j in range(N)]
    v = (sum(b[i] for i in subset) + bit * (Q // 2)) % Q
    return u, v


def decrypt_bit(priv: list[int], ct: tuple[list[int], int]) -> int:
    u, v = ct
    diff = (v - dot(u, priv)) % Q
    # Distance to q/2 vs distance to 0 (wrapping mod q)
    dist_zero = min(diff, Q - diff)
    dist_half = abs(diff - Q // 2)
    return 1 if dist_half < dist_zero else 0


def main() -> None:
    pub, priv = keygen()
    message = "PQC!"
    bits = [int(ch) for byte in message.encode("ascii") for ch in f"{byte:08b}"]

    ciphertexts = [encrypt_bit(pub, bit) for bit in bits]
    recovered_bits = [decrypt_bit(priv, ct) for ct in ciphertexts]

    recovered_bytes = bytearray()
    for i in range(0, len(recovered_bits), 8):
        byte_val = int("".join(str(b) for b in recovered_bits[i : i + 8]), 2)
        recovered_bytes.append(byte_val)
    recovered_msg = recovered_bytes.decode("ascii")

    print("=== Post-Quantum Toy Preview: LWE Public-Key Encryption ===")
    print(f"Parameters       : n={N}, m={M}, q={Q}, noise in {{-1, 0, +1}}")
    print(f"Secret vector s  : {priv}")
    print(f"Original message : {message} ({len(bits)} bits)")
    print(f"Sample ct[0]     : u={ciphertexts[0][0]}, v={ciphertexts[0][1]}")
    print(f"Decrypted message: {recovered_msg}")
    print(f"Exact match?     : {recovered_msg == message}")


if __name__ == "__main__":
    main()
