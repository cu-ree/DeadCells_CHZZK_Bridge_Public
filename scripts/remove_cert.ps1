# Run this script from an elevated PowerShell session.

Write-Host ""
Write-Host "=== Dead Cells CHZZK Bridge - Remove Certificate ===" -ForegroundColor Cyan
Write-Host ""

# Verify administrator privileges.
$isAdmin = ([Security.Principal.WindowsPrincipal] `
    [Security.Principal.WindowsIdentity]::GetCurrent()
).IsInRole(
    [Security.Principal.WindowsBuiltInRole]::Administrator
)

if (-not $isAdmin) {
    Write-Host "[ERROR] Administrator privileges are required." -ForegroundColor Red
    exit 1
}

# Find certificates created for the local bridge.
$certs = Get-ChildItem Cert:\LocalMachine\Root | Where-Object {
    $_.Subject -like "*irc.chat.twitch.tv*"
}

if (-not $certs) {
    Write-Host "[INFO] No matching certificate was found." -ForegroundColor Yellow
    Write-Host "It may already have been removed or was never installed." -ForegroundColor Gray
    exit 0
}

Write-Host "[INFO] Certificates selected for removal:" -ForegroundColor Yellow
Write-Host ""

foreach ($cert in $certs) {
    Write-Host "Subject    : $($cert.Subject)" -ForegroundColor Gray
    Write-Host "Thumbprint : $($cert.Thumbprint)" -ForegroundColor Gray
    Write-Host ""
}

$confirm = Read-Host "Remove the certificates listed above? (y/N)"

if ($confirm -notmatch "^[yY]$") {
    Write-Host "[INFO] Removal cancelled." -ForegroundColor Yellow
    exit 0
}

foreach ($cert in $certs) {
    try {
        Remove-Item "Cert:\LocalMachine\Root\$($cert.Thumbprint)" -Force
        Write-Host "[OK] Removed: $($cert.Thumbprint)" -ForegroundColor Green
    }
    catch {
        Write-Host "[ERROR] Removal failed: $($cert.Thumbprint)" -ForegroundColor Red
        Write-Host $_.Exception.Message -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "[DONE] Certificate removal finished." -ForegroundColor Cyan
Write-Host ""
Write-Host "[NEXT] Remove this line from the hosts file manually:" -ForegroundColor Yellow
Write-Host "127.0.0.1 irc.chat.twitch.tv"
Write-Host ""
