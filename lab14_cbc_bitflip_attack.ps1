# Lab 14: CBC Bit-Flipping Attack vs. Encrypt-then-MAC (OpenSSL + Python)
# Shows why unauthenticated AES-CBC allows silent plaintext tampering,
# and why adding HMAC-SHA256 over (IV || ciphertext) stops it completely.

$ErrorActionPreference = "Stop"
$OutDir = Join-Path $PSScriptRoot "output"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$PlainFile  = Join-Path $OutDir "cbc_plain.txt"
$CipherFile = Join-Path $OutDir "cbc_cipher.bin"
$DecOkFile  = Join-Path $OutDir "cbc_dec_ok.txt"
$DecBadFile = Join-Path $OutDir "cbc_dec_flipped.txt"

# Exactly 16 bytes (1 AES block) so the padding block stays completely untouched
[IO.File]::WriteAllText($PlainFile, "role=user;ok=yes")

# Generate random 256-bit key and 128-bit IV (hex)
$KeyHex = (python -c "import secrets; print(secrets.token_hex(32))").Trim()
$IvHex  = (python -c "import secrets; print(secrets.token_hex(16))").Trim()

Write-Host "=== 1. Encrypt Plaintext with AES-256-CBC ==="
openssl enc -aes-256-cbc -in $PlainFile -out $CipherFile -K $KeyHex -iv $IvHex
openssl enc -d -aes-256-cbc -in $CipherFile -out $DecOkFile -K $KeyHex -iv $IvHex
Write-Host "Original decrypted : $([IO.File]::ReadAllText($DecOkFile))"

Write-Host "`n=== 2. Attacker Flips IV Bytes (NO KEY NEEDED!) ==="
# Flip bytes 5..8 ("user" -> "admn") by XORing IV with (b"user" ^ b"admn")
$FlippedIvHex = (python -c "
iv = bytearray.fromhex('$IvHex')
for i, (orig, target) in enumerate(zip(b'user', b'admn'), start=5):
    iv[i] ^= orig ^ target
print(iv.hex())
").Trim()

Write-Host "Original IV : $IvHex"
Write-Host "Flipped  IV : $FlippedIvHex"

openssl enc -d -aes-256-cbc -in $CipherFile -out $DecBadFile -K $KeyHex -iv $FlippedIvHex
Write-Host "Tampered decrypted : $([IO.File]::ReadAllText($DecBadFile))  <-- silent privilege escalation!"

Write-Host "`n=== 3. Fix: Encrypt-then-MAC (HMAC-SHA256 over IV || Ciphertext) ==="
python -c "
import hashlib, hmac, secrets
mac_key = secrets.token_bytes(32)
ct = open(r'$CipherFile', 'rb').read()
iv_ok = bytes.fromhex('$IvHex')
iv_bad = bytes.fromhex('$FlippedIvHex')

tag = hmac.new(mac_key, iv_ok + ct, hashlib.sha256).digest()
check_ok  = hmac.compare_digest(tag, hmac.new(mac_key, iv_ok + ct, hashlib.sha256).digest())
check_bad = hmac.compare_digest(tag, hmac.new(mac_key, iv_bad + ct, hashlib.sha256).digest())
print('Original (IV, CT) HMAC valid? :', check_ok)
print('Tampered (IV, CT) HMAC valid? :', check_bad, '<-- attack blocked before decryption!')
"
