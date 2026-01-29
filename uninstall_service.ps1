# Run PowerShell as ADMIN

$installDir = "C:\Program Files\ExamClient"
$nssmPath = Join-Path $installDir "nssm.exe"

if (!(Test-Path $nssmPath)) { throw "nssm.exe not found at $nssmPath" }

& $nssmPath stop ExamClient
& $nssmPath remove ExamClient confirm
Write-Host "Service removed: ExamClient"
