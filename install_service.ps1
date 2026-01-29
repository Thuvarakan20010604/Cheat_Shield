# Run PowerShell as ADMIN
# Requires:
# C:\Program Files\ExamClient\ExamClient.exe
# C:\Program Files\ExamClient\nssm.exe

$installDir = "C:\Program Files\ExamClient"
$exePath = Join-Path $installDir "ExamClient.exe"
$nssmPath = Join-Path $installDir "nssm.exe"

if (!(Test-Path $exePath)) { throw "ExamClient.exe not found at $exePath" }
if (!(Test-Path $nssmPath)) { throw "nssm.exe not found at $nssmPath" }

& $nssmPath install ExamClient $exePath
& $nssmPath set ExamClient Start SERVICE_AUTO_START
& $nssmPath set ExamClient AppDirectory $installDir
& $nssmPath set ExamClient AppNoConsole 1
& $nssmPath set ExamClient AppRestartDelay 5000

& $nssmPath start ExamClient
Write-Host "Service installed and started: ExamClient"
