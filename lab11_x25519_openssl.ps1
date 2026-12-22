# Lab 11: Real-World Elliptic-Curve Key Exchange (X25519) via OpenSSL
# Upgrades Lab 5's tiny prime Diffie-Hellman to modern Curve25519 ECDHE.

$ErrorActionPreference = "Stop"
$OutDir = Join-Path $PSScriptRoot "output"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$AlicePriv = Join-Path $OutDir "x25519_alice_priv.pem"
$AlicePub  = Join-Path $OutDir "x25519_alice_pub.pem"
$BobPriv   = Join-Path $OutDir "x25519_bob_priv.pem"
$BobPub    = Join-Path $OutDir "x25519_bob_pub.pem"
$AliceSec  = Join-Path $OutDir "x25519_alice_secret.bin"
$BobSec    = Join-Path $OutDir "x25519_bob_secret.bin"

Write-Host "=== 1. Generate X25519 Key Pairs for Alice & Bob ==="
openssl genpkey -algorithm X25519 -out $AlicePriv
openssl pkey -in $AlicePriv -pubout -out $AlicePub
openssl genpkey -algorithm X25519 -out $BobPriv
openssl pkey -in $BobPriv -pubout -out $BobPub
Write-Host "Key pairs created in: $OutDir"

Write-Host "`n=== 2. Derive Shared Secrets Independently ==="
openssl pkeyutl -derive -inkey $AlicePriv -peerkey $BobPub -out $AliceSec
openssl pkeyutl -derive -inkey $BobPriv -peerkey $AlicePub -out $BobSec

$AliceHex = ([BitConverter]::ToString([IO.File]::ReadAllBytes($AliceSec))).Replace("-", "").ToLower()
$BobHex   = ([BitConverter]::ToString([IO.File]::ReadAllBytes($BobSec))).Replace("-", "").ToLower()

Write-Host "Alice shared secret (32B): $AliceHex"
Write-Host "Bob   shared secret (32B): $BobHex"
Write-Host "Secrets match?           : $($AliceHex -eq $BobHex)"
Write-Host "`nNext step in real protocols (TLS 1.3, Signal, WireGuard): feed this into HKDF (Lab 10)!"
