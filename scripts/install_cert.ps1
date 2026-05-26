# install_cert.ps1
# 로컬 자체 서명 인증서를 Windows 신뢰 루트 저장소에 등록합니다.
# Dead Cells가 로컬 TLS 서버를 신뢰하도록 만드는 데 필요합니다.
#
# 실행 방법 (관리자 PowerShell):
#   Set-ExecutionPolicy Bypass -Scope Process -Force
#   .\scripts\install_cert.ps1

param(
    [string]$CertPath = ""
)

# 인증서 경로 자동 탐색 (스크립트 위치 기준 프로젝트 루트)
if (-not $CertPath) {
    $ProjectRoot = Split-Path $PSScriptRoot -Parent
    $CertPath = Join-Path $ProjectRoot "cert.pem"
}

Write-Host ""
Write-Host "=== Dead Cells Chzzk Bridge — 인증서 설치 ===" -ForegroundColor Cyan
Write-Host ""

# ── 관리자 권한 확인 ────────────────────────────────────────────────────────────
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
    [Security.Principal.WindowsBuiltInRole]"Administrator"
)
if (-not $isAdmin) {
    Write-Host "[ERROR] 관리자 권한이 필요합니다." -ForegroundColor Red
    Write-Host "        PowerShell을 '관리자로 실행' 후 다시 시도하세요." -ForegroundColor Yellow
    exit 1
}

# ── 인증서 파일 확인 ────────────────────────────────────────────────────────────
if (-not (Test-Path $CertPath)) {
    Write-Host "[ERROR] 인증서 파일을 찾을 수 없습니다: $CertPath" -ForegroundColor Red
    Write-Host "        먼저 'python scripts/make_cert.py' 를 실행하세요." -ForegroundColor Yellow
    exit 1
}

Write-Host "[INFO]  인증서 파일: $CertPath" -ForegroundColor Gray

# ── 이미 설치된 인증서 확인 ─────────────────────────────────────────────────────
$existing = Get-ChildItem Cert:\LocalMachine\Root |
    Where-Object { $_.Subject -like "*chzzk*" -or $_.Subject -like "*twitch*" -or $_.FriendlyName -like "*chzzk*" }

if ($existing) {
    Write-Host "[WARN]  관련 인증서가 이미 설치되어 있을 수 있습니다:" -ForegroundColor Yellow
    $existing | ForEach-Object { Write-Host "        Subject: $($_.Subject)" -ForegroundColor Gray }
    $yn = Read-Host "        계속 설치하시겠습니까? (y/N)"
    if ($yn -notmatch "^[yY]") {
        Write-Host "[INFO]  설치를 취소했습니다." -ForegroundColor Yellow
        exit 0
    }
}

# ── 인증서 설치 ──────────────────────────────────────────────────────────────────
try {
    $cert = Import-Certificate -FilePath $CertPath -CertStoreLocation Cert:\LocalMachine\Root
    Write-Host ""
    Write-Host "[OK]    인증서 설치 완료!" -ForegroundColor Green
    Write-Host "        Thumbprint : $($cert.Thumbprint)" -ForegroundColor Gray
    Write-Host "        Subject    : $($cert.Subject)" -ForegroundColor Gray
    Write-Host "        유효 기간  : $($cert.NotAfter)" -ForegroundColor Gray
    Write-Host ""
    Write-Host "[NEXT]  hosts 파일에 다음 항목이 등록되어 있는지 확인하세요:" -ForegroundColor Cyan
    Write-Host "        127.0.0.1  irc.chat.twitch.tv" -ForegroundColor White
    Write-Host "        (C:\Windows\System32\drivers\etc\hosts)" -ForegroundColor Gray
    Write-Host ""
}
catch {
    Write-Host ""
    Write-Host "[ERROR] 인증서 설치 실패: $_" -ForegroundColor Red
    exit 1
}
