"""Lab 16: Password Hashing Cost Benchmark (SHA-256 vs PBKDF2 vs scrypt).

Demonstrates why fast hashes like SHA-256 are unsafe for storing passwords
while slow / memory-hard KDFs drastically reduce brute-force cracking speed.
"""

import hashlib
import secrets
import time


def benchmark(label: str, fn, runs: int) -> float:
    start = time.perf_counter()
    for _ in range(runs):
        fn()
    elapsed = time.perf_counter() - start
    ms_per_hash = (elapsed / runs) * 1000
    hashes_per_sec = runs / elapsed
    print(f"{label:<28} {ms_per_hash:9.3f} ms/hash  ({hashes_per_sec:12,.0f} hashes/sec)")
    return ms_per_hash


def main() -> None:
    password = b"Tr0ub4dor&3"
    salt = secrets.token_bytes(16)

    print("=== Password Hashing Cost Benchmark (this CPU) ===")
    t_sha = benchmark(
        "SHA-256 (UNSAFE)",
        lambda: hashlib.sha256(salt + password).digest(),
        runs=50_000,
    )
    t_pbkdf2 = benchmark(
        "PBKDF2-SHA256 (600k iters)",
        lambda: hashlib.pbkdf2_hmac("sha256", password, salt, 600_000, dklen=32),
        runs=2,
    )
    t_scrypt = benchmark(
        "scrypt (n=2^15, r=8, p=1)",
        lambda: hashlib.scrypt(password, salt=salt, n=2**15, r=8, p=1, maxmem=64 * 1024 * 1024, dklen=32),
        runs=3,
    )

    print(f"\nPBKDF2 slowdown vs SHA-256 : ~{t_pbkdf2 / t_sha:,.0f}x slower (plus resists rainbow tables via salt)")
    print(f"scrypt slowdown vs SHA-256 : ~{t_scrypt / t_sha:,.0f}x slower (plus ~32 MB RAM per hash defeats GPUs)")


if __name__ == "__main__":
    main()
