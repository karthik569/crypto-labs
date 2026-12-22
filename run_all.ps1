# Runs all 7 cryptography hands-on labs in sequence.

$ErrorActionPreference = "Stop"

$Labs = @(
    @{ Name = "Lab 1: Encoding vs Hashing (SHA-256 & scrypt)"; Type = "py";  File = "lab1_encoding_hashing.py" },
    @{ Name = "Lab 2: XOR / One-Time Pad";                     Type = "py";  File = "lab2_xor_otp.py" },
    @{ Name = "Lab 3: AES-256-CBC + PBKDF2 (OpenSSL)";         Type = "ps1"; File = "lab3_aes_openssl.ps1" },
    @{ Name = "Lab 4: HMAC-SHA256 Authentication";             Type = "py";  File = "lab4_hmac.py" },
    @{ Name = "Lab 5: Diffie-Hellman Key Exchange";            Type = "py";  File = "lab5_diffie_hellman.py" },
    @{ Name = "Lab 6: Ed25519 Digital Signatures (OpenSSL)";   Type = "ps1"; File = "lab6_ed25519_signatures.ps1" },
    @{ Name = "Lab 7: Self-Signed X.509 Certificate";          Type = "ps1"; File = "lab7_x509_cert.ps1" }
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

Write-Host "`nAll 7 labs completed. Generated files are in: $(Join-Path $PSScriptRoot 'output')" -ForegroundColor Green
