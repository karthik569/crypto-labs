# Lab 15: Envelope Encryption (How AWS KMS / GCP KMS / Vault Work)
# 1. Encrypt data once with a random Data Encryption Key (DEK).
# 2. Wrap (encrypt) the DEK with a master Key Encryption Key (KEK_v1).
# 3. Rotate KEK_v1 -> KEK_v2 by re-wrapping ONLY the tiny DEK (never the data!).

$ErrorActionPreference = "Stop"
$OutDir = Join-Path $PSScriptRoot "output"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$DataFile      = Join-Path $OutDir "env_data.txt"
$DataEncFile   = Join-Path $OutDir "env_data.enc"
$DataDecFile   = Join-Path $OutDir "env_data.dec.txt"
$DekFile       = Join-Path $OutDir "env_dek.bin"
$DekUnwrapFile = Join-Path $OutDir "env_dek_unwrapped.bin"
$Kek1File      = Join-Path $OutDir "env_kek_v1.bin"
$Kek2File      = Join-Path $OutDir "env_kek_v2.bin"
$WrappedV1     = Join-Path $OutDir "env_dek_wrapped_v1.enc"
$WrappedV2     = Join-Path $OutDir "env_dek_wrapped_v2.enc"

[IO.File]::WriteAllText($DataFile, "Sensitive customer database backup payload")

Write-Host "=== 1. Generate DEK + KEK_v1 and Encrypt Data with DEK ==="
openssl rand -out $DekFile 32
openssl rand -out $Kek1File 32
openssl enc -aes-256-cbc -pbkdf2 -salt -in $DataFile -out $DataEncFile -pass "file:$DekFile"
openssl enc -aes-256-cbc -pbkdf2 -salt -in $DekFile -out $WrappedV1 -pass "file:$Kek1File"
$DataHashBefore = (Get-FileHash -Algorithm SHA256 $DataEncFile).Hash
Write-Host "Encrypted data SHA-256 : $DataHashBefore"
Write-Host "Wrapped DEK size (B)   : $((Get-Item $WrappedV1).Length)"

Write-Host "`n=== 2. Rotate Master Key (KEK_v1 -> KEK_v2) ==="
openssl rand -out $Kek2File 32
openssl enc -d -aes-256-cbc -pbkdf2 -in $WrappedV1 -out $DekUnwrapFile -pass "file:$Kek1File"
openssl enc -aes-256-cbc -pbkdf2 -salt -in $DekUnwrapFile -out $WrappedV2 -pass "file:$Kek2File"
Remove-Item -Force $DekFile, $DekUnwrapFile  # pretend plaintext DEK is wiped from memory

$DataHashAfter = (Get-FileHash -Algorithm SHA256 $DataEncFile).Hash
Write-Host "Encrypted data unchanged? $($DataHashBefore -eq $DataHashAfter)"

Write-Host "`n=== 3. Decrypt Data Using KEK_v2 ==="
openssl enc -d -aes-256-cbc -pbkdf2 -in $WrappedV2 -out $DekUnwrapFile -pass "file:$Kek2File"
openssl enc -d -aes-256-cbc -pbkdf2 -in $DataEncFile -out $DataDecFile -pass "file:$DekUnwrapFile"
Remove-Item -Force $DekUnwrapFile
Write-Host "Decrypted payload : $([IO.File]::ReadAllText($DataDecFile))"
