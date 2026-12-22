# Cryptography Hands-On Labs

Seven runnable labs using **Python 3.13** (stdlib only) and **OpenSSL 3.2** (PowerShell). No extra packages required.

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

Generated keys, ciphertexts, signatures, and certificates are placed in `output/` (safe to delete anytime).
