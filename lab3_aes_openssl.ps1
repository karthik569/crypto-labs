# Lab 3: Real Symmetric Encryption (AES-256-CBC + PBKDF2) via OpenSSL
# Note: In production apps, prefer AEAD ciphers like AES-256-GCM or ChaCha20-Poly1305
# so ciphertext is both encrypted AND authenticated against tampering.

$ErrorActionPreference = "Stop"
$OutDir = Join-Path $PSScriptRoot "output"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$MsgFile  = Join-Path $OutDir "msg.txt"
$Enc1File = Join-Path $OutDir "msg.enc"
$Enc2File = Join-Path $OutDir "msg_run2.enc"
$DecFile  = Join-Path $OutDir "msg.dec.txt"

[IO.File]::WriteAllText($MsgFile, "Attack at dawn")
$Password = "supersecret"

Write-Host "=== 1. Encrypt with AES-256-CBC + PBKDF2 + Random Salt ==="
openssl enc -aes-256-cbc -pbkdf2 -salt -in $MsgFile -out $Enc1File -pass "pass:$Password"
openssl enc -aes-256-cbc -pbkdf2 -salt -in $MsgFile -out $Enc2File -pass "pass:$Password"

$Hex1 = ([BitConverter]::ToString([IO.File]::ReadAllBytes($Enc1File))).Replace("-", "").ToLower()
$Hex2 = ([BitConverter]::ToString([IO.File]::ReadAllBytes($Enc2File))).Replace("-", "").ToLower()
$Magic = [Text.Encoding]::ASCII.GetString([IO.File]::ReadAllBytes($Enc1File)[0..7])

Write-Host "File header magic : $Magic"
Write-Host "Run 1 ciphertext  : $Hex1"
Write-Host "Run 2 ciphertext  : $Hex2"
Write-Host "Different ciphertexts for same plaintext + password? $($Hex1 -ne $Hex2)"

Write-Host "`n=== 2. Decrypt Back to Plaintext ==="
openssl enc -d -aes-256-cbc -pbkdf2 -in $Enc1File -out $DecFile -pass "pass:$Password"
Write-Host "Decrypted content : $([IO.File]::ReadAllText($DecFile))"
