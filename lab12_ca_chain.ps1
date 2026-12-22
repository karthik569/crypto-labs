# Lab 12: Mini Certificate Authority (CA) & Chain of Trust via OpenSSL
# Upgrades Lab 7's self-signed cert into a real Root CA -> Server Cert trust chain.

$ErrorActionPreference = "Stop"
$OutDir = Join-Path $PSScriptRoot "output"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$CaKey      = Join-Path $OutDir "ca.key"
$CaCert     = Join-Path $OutDir "ca.crt"
$SrvKey     = Join-Path $OutDir "chain_server.key"
$SrvCsr     = Join-Path $OutDir "chain_server.csr"
$SrvCert    = Join-Path $OutDir "chain_server.crt"
$SrvExtFile = Join-Path $OutDir "chain_server_ext.cnf"

Write-Host "=== 1. Create a Root Certificate Authority (CA) ==="
$ErrorActionPreference = "Continue"
openssl req -x509 -newkey ed25519 -nodes -keyout $CaKey -out $CaCert -days 365 -subj "/CN=CryptoLabs Root CA" 2>&1 | Out-Null
$Rc = $LASTEXITCODE
$ErrorActionPreference = "Stop"
if ($Rc -ne 0) { throw "CA generation failed (exit $Rc)" }
Write-Host "Root CA cert: $CaCert"

Write-Host "`n=== 2. Generate Server Key + Certificate Signing Request (CSR) ==="
$ErrorActionPreference = "Continue"
openssl req -newkey ed25519 -nodes -keyout $SrvKey -out $SrvCsr -subj "/CN=localhost" 2>&1 | Out-Null
$Rc = $LASTEXITCODE
$ErrorActionPreference = "Stop"
if ($Rc -ne 0) { throw "CSR generation failed (exit $Rc)" }

# Modern browsers require Subject Alternative Name (SAN), not just CN
[IO.File]::WriteAllText($SrvExtFile, "subjectAltName=DNS:localhost,IP:127.0.0.1`nbasicConstraints=CA:FALSE`n")

Write-Host "`n=== 3. Root CA Signs the Server CSR ==="
$ErrorActionPreference = "Continue"
openssl x509 -req -in $SrvCsr -CA $CaCert -CAkey $CaKey -CAcreateserial -out $SrvCert -days 30 -extfile $SrvExtFile 2>&1 | Out-Null
$Rc = $LASTEXITCODE
$ErrorActionPreference = "Stop"
if ($Rc -ne 0) { throw "Certificate signing failed (exit $Rc)" }
openssl x509 -in $SrvCert -noout -subject -issuer -ext subjectAltName

Write-Host "`n=== 4. Verify Chain WITH Trusted CA (expect OK) ==="
openssl verify -CAfile $CaCert $SrvCert

Write-Host "`n=== 5. Verify WITHOUT Trusted CA (expect FAILURE) ==="
$ErrorActionPreference = "Continue"
openssl verify $SrvCert
$FailRc = $LASTEXITCODE
$ErrorActionPreference = "Stop"
Write-Host "Exit code without CA trust: $FailRc (non-zero = untrusted issuer rejected!)"
