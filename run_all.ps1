# Runs all 24 cryptography hands-on labs in sequence.

$ErrorActionPreference = "Stop"

$Labs = @(
    @{ Name = "Lab 1: Encoding vs Hashing (SHA-256 & scrypt)";        Type = "py";  File = "lab1_encoding_hashing.py" },
    @{ Name = "Lab 2: XOR / One-Time Pad";                            Type = "py";  File = "lab2_xor_otp.py" },
    @{ Name = "Lab 3: AES-256-CBC + PBKDF2 (OpenSSL)";                Type = "ps1"; File = "lab3_aes_openssl.ps1" },
    @{ Name = "Lab 4: HMAC-SHA256 Authentication";                    Type = "py";  File = "lab4_hmac.py" },
    @{ Name = "Lab 5: Diffie-Hellman Key Exchange";                   Type = "py";  File = "lab5_diffie_hellman.py" },
    @{ Name = "Lab 6: Ed25519 Digital Signatures (OpenSSL)";          Type = "ps1"; File = "lab6_ed25519_signatures.ps1" },
    @{ Name = "Lab 7: Self-Signed X.509 Certificate";                 Type = "ps1"; File = "lab7_x509_cert.ps1" },
    @{ Name = "Lab 8: RSA From Scratch";                              Type = "py";  File = "lab8_rsa_scratch.py" },
    @{ Name = "Lab 9: JWT Signing & Attacks (HS256)";                 Type = "py";  File = "lab9_jwt_hs256.py" },
    @{ Name = "Lab 10: HKDF-SHA256 Key Derivation";                   Type = "py";  File = "lab10_hkdf.py" },
    @{ Name = "Lab 11: X25519 Key Exchange (OpenSSL)";                Type = "ps1"; File = "lab11_x25519_openssl.ps1" },
    @{ Name = "Lab 12: Root CA & Certificate Chain (OpenSSL)";        Type = "ps1"; File = "lab12_ca_chain.ps1" },
    @{ Name = "Lab 13: TOTP / 2FA From Scratch (RFC 6238)";           Type = "py";  File = "lab13_totp_2fa.py" },
    @{ Name = "Lab 14: CBC Bit-Flipping Attack vs Encrypt-then-MAC";  Type = "ps1"; File = "lab14_cbc_bitflip_attack.ps1" },
    @{ Name = "Lab 15: Envelope Encryption (KMS Pattern)";            Type = "ps1"; File = "lab15_envelope_encryption.ps1" },
    @{ Name = "Lab 16: Password Hashing Cost Benchmark";              Type = "py";  File = "lab16_password_kdf_benchmark.py" },
    @{ Name = "Lab 17: Merkle Trees & Inclusion Proofs";              Type = "py";  File = "lab17_merkle_tree.py" },
    @{ Name = "Lab 18: Shamir's Secret Sharing (k-of-n)";             Type = "py";  File = "lab18_shamir_secret_sharing.py" },
    @{ Name = "Lab 19: Commit-Reveal Protocol (Fair Coin Flip)";      Type = "py";  File = "lab19_commit_reveal.py" },
    @{ Name = "Lab 20: Mutual TLS (mTLS) Locally (OpenSSL)";          Type = "ps1"; File = "lab20_mtls_openssl.ps1" },
    @{ Name = "Lab 21: Zero-Knowledge Proof (Schnorr & Fiat-Shamir)"; Type = "py";  File = "lab21_zkp_schnorr.py" },
    @{ Name = "Lab 22: SHA-256 Length Extension Attack";              Type = "py";  File = "lab22_sha256_length_extension.py" },
    @{ Name = "Lab 23: Chaum RSA Blind Signatures";                   Type = "py";  File = "lab23_blind_signatures.py" },
    @{ Name = "Lab 24: Post-Quantum Toy Preview (LWE)";               Type = "py";  File = "lab24_pqc_lwe_preview.py" }
)

foreach ($Lab in $Labs) {
    Write-Host "`n============================================================" -ForegroundColor Cyan
    Write-Host $Lab.Name -ForegroundColor Cyan
    Write-Host "============================================================" -ForegroundColor Cyan
    $Path = Join-Path $PSScriptRoot $Lab.File
    if ($Lab.Type -eq "py") {
        python $Path
        if ($LASTEXITCODE -ne 0) { throw "$($Lab.File) failed with exit code $LASTEXITCODE" }
    } else {
        & $Path
    }
}

Write-Host "`nAll 24 labs completed. Generated files are in: $(Join-Path $PSScriptRoot 'output')" -ForegroundColor Green
