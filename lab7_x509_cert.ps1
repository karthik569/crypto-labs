# Lab 7: Self-Signed X.509 Certificate (PKI / TLS Foundation) via OpenSSL

$ErrorActionPreference = "Stop"
$OutDir = Join-Path $PSScriptRoot "output"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$KeyFile  = Join-Path $OutDir "server.key"
$CertFile = Join-Path $OutDir "server.crt"

Write-Host "=== 1. Generate Self-Signed Ed25519 Certificate for localhost ==="
# OpenSSL writes progress output ("-----") to stderr, which PS 5.1 treats as an error when ErrorActionPreference=Stop
$ErrorActionPreference = "Continue"
openssl req -x509 -newkey ed25519 -nodes -keyout $KeyFile -out $CertFile -days 30 -subj "/CN=localhost" 2>&1 | Out-Null
$ReqExit = $LASTEXITCODE
$ErrorActionPreference = "Stop"
if ($ReqExit -ne 0) { throw "openssl req failed with exit code $ReqExit" }
Write-Host "Key saved to : $KeyFile"
Write-Host "Cert saved to: $CertFile"

Write-Host "`n=== 2. Inspect Certificate Fields ==="
openssl x509 -in $CertFile -noout -subject -issuer -dates -pubkey -fingerprint -sha256
