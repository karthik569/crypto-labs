"""Lab 8: RSA From Scratch (Textbook Math + Why Padding Matters).

Demonstrates:
1. Generating an RSA key pair (p, q, n, phi, e, d) using modular arithmetic.
2. Encrypting and decrypting an integer message (m^e mod n, c^d mod n).
3. Signing and verifying a small message digest (h^d mod n, s^e mod n).

NOTE: Real-world RSA uses 2048-4096 bit moduli and randomized padding
(OAEP for encryption, PSS for signatures). Never use raw "textbook RSA".
"""


def main() -> None:
    # Small primes for readability (real RSA uses random 1024+ bit primes)
    p = 61
    q = 53
    n = p * q                    # modulus (public)
    phi = (p - 1) * (q - 1)      # Euler's totient (SECRET!)
    e = 17                       # public exponent (coprime to phi)
    d = pow(e, -1, phi)          # private exponent: (e * d) mod phi == 1

    print("=== 1. RSA Key Generation ===")
    print(f"Primes (secret)     : p={p}, q={q}")
    print(f"Modulus (public)    : n={n}")
    print(f"Totient (secret)    : phi(n)={phi}")
    print(f"Public key  (e, n)  : ({e}, {n})")
    print(f"Private key (d, n)  : ({d}, {n})")
    print(f"Check (e*d)%phi == 1: {(e * d) % phi == 1}")

    print("\n=== 2. Encrypt & Decrypt ===")
    message = 42  # must be < n
    ciphertext = pow(message, e, n)
    decrypted = pow(ciphertext, d, n)
    print(f"Original message    : {message}")
    print(f"Ciphertext (m^e%n)  : {ciphertext}")
    print(f"Decrypted  (c^d%n)  : {decrypted}")
    print(f"Round-trip match?   : {decrypted == message}")

    print("\n=== 3. Sign & Verify (Reverse Roles of d and e) ===")
    digest = 1234  # stand-in for hash(message) mod n
    signature = pow(digest, d, n)   # signed with PRIVATE key
    recovered = pow(signature, e, n)  # verified with PUBLIC key
    print(f"Message digest      : {digest}")
    print(f"Signature (h^d%n)   : {signature}")
    print(f"Recovered (s^e%n)   : {recovered}")
    print(f"Signature valid?    : {recovered == digest}")

    print("\nNote: Textbook RSA is deterministic & malleable (c1*c2 == (m1*m2)^e mod n).")
    print("Production systems always use OAEP (encryption) or PSS (signatures).")


if __name__ == "__main__":
    main()
