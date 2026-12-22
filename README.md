# Cryptography Hands-On Labs

Twenty-four runnable labs using **Python 3.13** (stdlib only) and **OpenSSL 3.2** (PowerShell), plus **Manim animations** and an **interactive browser visualizer** (`docs/index.html`).

## Animations & Interactive Visualizer
- **Interactive Web App:** Open [`docs/index.html`](docs/index.html) in any browser (or enable **GitHub Pages** on `/docs`) to play with SHA-256 bit-flips, Diffie-Hellman sliders, CBC bit-flipping vs. HMAC, clickable Merkle proofs, and Shamir 3-of-5 curves.
- **Manim Videos:** Source scenes live in [`visuals/manim_scenes.py`](visuals/manim_scenes.py); render to MP4 with `python -m manim -qm visuals/manim_scenes.py Sha256Avalanche` and convert to GIF with `python visuals/generate_gifs.py`.

| SHA-256 Avalanche (Lab 1) | Diffie-Hellman (Lab 5) | Merkle Proof (Lab 17) |
| --- | --- | --- |
| ![SHA-256 Avalanche](visuals/renders/sha256_avalanche.gif) | ![Diffie-Hellman](visuals/renders/diffie_hellman.gif) | ![Merkle Proof](visuals/renders/merkle_proof.gif) |

## Run Everything
```powershell
.\run_all.ps1
```

## Individual Labs
| Lab | Script | Concept |
| --- | --- | --- |
| 1 | `lab1_encoding_hashing.py` | Base64 vs SHA-256 avalanche effect vs salted `scrypt` |
| 2 | `lab2_xor_otp.py` | One-Time Pad (XOR) and why key reuse breaks confidentiality |
| 3 | `lab3_aes_openssl.ps1` | AES-256-CBC + PBKDF2 encryption/decryption & random salts |
| 4 | `lab4_hmac.py` | HMAC-SHA256 tamper detection & constant-time comparison |
| 5 | `lab5_diffie_hellman.py` | Diffie-Hellman shared secret agreement over a public channel |
| 6 | `lab6_ed25519_signatures.ps1` | Ed25519 keygen, signing, valid verification & tamper detection |
| 7 | `lab7_x509_cert.ps1` | Self-signed X.509 certificate creation & inspection |
| 8 | `lab8_rsa_scratch.py` | RSA math from scratch (keygen, encrypt/decrypt, sign/verify) |
| 9 | `lab9_jwt_hs256.py` | HS256 JWT signing, payload decoding, tampering & `alg: none` defense |
| 10 | `lab10_hkdf.py` | RFC 5869 HKDF-SHA256 domain-separated key derivation |
| 11 | `lab11_x25519_openssl.ps1` | Real-world Curve25519 (X25519) key exchange via OpenSSL |
| 12 | `lab12_ca_chain.ps1` | Mini Root CA, server CSR with SAN, signing & chain verification |
| 13 | `lab13_totp_2fa.py` | RFC 6238 TOTP (6-digit 2FA codes, clock skew & expiry) |
| 14 | `lab14_cbc_bitflip_attack.ps1` | AES-CBC IV bit-flipping attack vs. Encrypt-then-MAC |
| 15 | `lab15_envelope_encryption.ps1` | KMS-style envelope encryption (DEK/KEK) & master key rotation |
| 16 | `lab16_password_kdf_benchmark.py` | Cost benchmark: SHA-256 vs. PBKDF2 vs. `scrypt` |
| 17 | `lab17_merkle_tree.py` | Binary Merkle tree (domain-separated) & `O(log n)` inclusion proofs |
| 18 | `lab18_shamir_secret_sharing.py` | Shamir's Secret Sharing (`3-of-5`) via Lagrange interpolation |
| 19 | `lab19_commit_reveal.py` | SHA-256 commit-reveal fair coin flip protocol |
| 20 | `lab20_mtls_openssl.ps1` | Local Mutual TLS (mTLS) server requiring client certificates |
| 21 | `lab21_zkp_schnorr.py` | Schnorr zero-knowledge proof & Fiat-Shamir non-interactive transform |
| 22 | `lab22_sha256_length_extension.py` | Pure-Python SHA-256 length extension attack vs. HMAC |
| 23 | `lab23_blind_signatures.py` | Chaum RSA blind signatures (signing without seeing the message) |
| 24 | `lab24_pqc_lwe_preview.py` | Post-quantum toy preview: Learning With Errors (LWE) encryption |

Generated keys, ciphertexts, signatures, and certificates are placed in `output/` (safe to delete anytime).
