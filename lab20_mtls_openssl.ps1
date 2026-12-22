# Lab 20: Mutual TLS (mTLS) Locally via OpenSSL
# Both server AND client present certificates signed by the same mini Root CA.
# Connects once WITH the client cert (succeeds) and once WITHOUT (rejected).

$ErrorActionPreference = "Stop"
$OutDir = Join-Path $PSScriptRoot "output"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$CaKey   = Join-Path $OutDir "mtls_ca.key"
$CaCert  = Join-Path $OutDir "mtls_ca.crt"
$SrvKey  = Join-Path $OutDir "mtls_server.key"
$SrvCsr  = Join-Path $OutDir "mtls_server.csr"
$SrvCert = Join-Path $OutDir "mtls_server.crt"
$SrvExt  = Join-Path $OutDir "mtls_server_ext.cnf"
$CliKey  = Join-Path $OutDir "mtls_client.key"
$CliCsr  = Join-Path $OutDir "mtls_client.csr"
$CliCert = Join-Path $OutDir "mtls_client.crt"
$CliExt  = Join-Path $OutDir "mtls_client_ext.cnf"
$Port    = 18443

function Invoke-OpenSslQuiet {
    param([string[]]$ArgsList)
    $prev = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    & openssl @ArgsList 2>&1 | Out-Null
    $rc = $LASTEXITCODE
    $ErrorActionPreference = $prev
    if ($rc -ne 0) { throw "openssl $($ArgsList[0]) failed with exit code $rc" }
}

Write-Host "=== 1. Create Mini CA + Server Cert + Client Cert ==="
Invoke-OpenSslQuiet @("req","-x509","-newkey","ed25519","-nodes","-keyout",$CaKey,"-out",$CaCert,"-days","30","-subj","/CN=CryptoLabs mTLS CA")

Invoke-OpenSslQuiet @("req","-newkey","ed25519","-nodes","-keyout",$SrvKey,"-out",$SrvCsr,"-subj","/CN=localhost")
[IO.File]::WriteAllText($SrvExt, "subjectAltName=DNS:localhost,IP:127.0.0.1`nextendedKeyUsage=serverAuth`nbasicConstraints=CA:FALSE`n")
Invoke-OpenSslQuiet @("x509","-req","-in",$SrvCsr,"-CA",$CaCert,"-CAkey",$CaKey,"-CAcreateserial","-out",$SrvCert,"-days","30","-extfile",$SrvExt)

Invoke-OpenSslQuiet @("req","-newkey","ed25519","-nodes","-keyout",$CliKey,"-out",$CliCsr,"-subj","/CN=alice-client")
[IO.File]::WriteAllText($CliExt, "extendedKeyUsage=clientAuth`nbasicConstraints=CA:FALSE`n")
Invoke-OpenSslQuiet @("x509","-req","-in",$CliCsr,"-CA",$CaCert,"-CAkey",$CaKey,"-CAcreateserial","-out",$CliCert,"-days","30","-extfile",$CliExt)
Write-Host "Generated CA, server cert (serverAuth), and client cert (clientAuth)."

Write-Host "`n=== 2. Start Local mTLS Server Requiring Client Certs (port $Port) ==="
$SrvProc = Start-Process -FilePath "openssl" -PassThru -WindowStyle Hidden `
    -ArgumentList @("s_server","-accept","$Port","-cert",$SrvCert,"-key",$SrvKey,"-CAfile",$CaCert,"-Verify","1","-quiet")

try {
    # Wait up to 3s for port to open
    $Ready = $false
    for ($i = 0; $i -lt 30; $i++) {
        $tcp = New-Object Net.Sockets.TcpClient
        try {
            $tcp.Connect("127.0.0.1", $Port)
            $tcp.Close()
            $Ready = $true
            break
        } catch {
            $tcp.Dispose()
            Start-Sleep -Milliseconds 100
        }
    }
    if (-not $Ready) { throw "mTLS server did not start on port $Port" }

    Write-Host "`n=== 3. Connect WITH Valid Client Cert (expect Verify return code: 0) ==="
    $ErrorActionPreference = "Continue"
    $OutWithCert = "Q" | openssl s_client -connect "127.0.0.1:$Port" -servername localhost -CAfile $CaCert -cert $CliCert -key $CliKey -brief 2>&1
    $RcWith = $LASTEXITCODE
    $ErrorActionPreference = "Stop"
    ($OutWithCert | Where-Object { $_ -match "Protocol|Ciphersuite|Verification|Peer signing|Verify return" }) | ForEach-Object { Write-Host "  $_" }
    Write-Host "Exit code WITH client cert    : $RcWith"

    Write-Host "`n=== 4. Connect WITHOUT Client Cert (expect FAILURE) ==="
    $ErrorActionPreference = "Continue"
    $OutNoCert = "Q" | openssl s_client -connect "127.0.0.1:$Port" -servername localhost -CAfile $CaCert -brief 2>&1
    $RcWithout = $LASTEXITCODE
    $ErrorActionPreference = "Stop"
    $ErrLine = $OutNoCert | Where-Object { $_ -match "alert|error|no peer certificate|Verification" } | Select-Object -First 3
    $ErrLine | ForEach-Object { Write-Host "  $_" }
    Write-Host "Exit code WITHOUT client cert : $RcWithout (rejected!)"
}
finally {
    if ($SrvProc -and -not $SrvProc.HasExited) {
        Stop-Process -Id $SrvProc.Id -Force -ErrorAction SilentlyContinue
    }
}
