# Lab 6: Digital Signatures with Ed25519 via OpenSSL
# Private key signs; anyone with the public key can verify authenticity & integrity.

$ErrorActionPreference = "Stop"
$OutDir = Join-Path $PSScriptRoot "output"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$PrivKey  = Join-Path $OutDir "ed25519_private.pem"
$PubKey   = Join-Path $OutDir "ed25519_public.pem"
$MsgFile  = Join-Path $OutDir "msg.txt"
$TampFile = Join-Path $OutDir "msg.tampered.txt"
$SigFile  = Join-Path $OutDir "msg.sig"

[IO.File]::WriteAllText($MsgFile, "Attack at dawn")
[IO.File]::WriteAllText($TampFile, "Attack at dusk")

Write-Host "=== 1. Generate Ed25519 Key Pair ==="
openssl genpkey -algorithm ED25519 -out $PrivKey
openssl pkey -in $PrivKey -pubout -out $PubKey
Write-Host "Private key saved to: $PrivKey"
Write-Host "Public key saved to : $PubKey"

Write-Host "`n=== 2. Sign Message with Private Key ==="
openssl pkeyutl -sign -inkey $PrivKey -rawin -in $MsgFile -out $SigFile
Write-Host "Signature size (bytes): $((Get-Item $SigFile).Length)"

Write-Host "`n=== 3. Verify Original Message (expect SUCCESS) ==="
openssl pkeyutl -verify -pubin -inkey $PubKey -rawin -in $MsgFile -sigfile $SigFile
Write-Host "Exit code: $LASTEXITCODE"

Write-Host "`n=== 4. Verify Tampered Message (expect FAILURE) ==="
# Temporarily relax ErrorActionPreference because OpenSSL writes failure to stderr/stdout with exit code 1
$ErrorActionPreference = "Continue"
openssl pkeyutl -verify -pubin -inkey $PubKey -rawin -in $TampFile -sigfile $SigFile
$TamperExit = $LASTEXITCODE
$ErrorActionPreference = "Stop"
Write-Host "Exit code: $TamperExit (non-zero = tampering detected!)"
