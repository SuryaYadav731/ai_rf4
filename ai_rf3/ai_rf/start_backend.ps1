# PowerShell startup script for AI_RF backend

$CondaPath = "C:\Users\Admin\radioconda\Scripts\conda.exe"

if (-Not (Test-Path $CondaPath)) {
    Write-Host "Conda executable not found at $CondaPath" -ForegroundColor Red
    Write-Host "Please ensure Radioconda is installed." -ForegroundColor Yellow
    Exit
}

Write-Host "Activating ai_rf environment..." -ForegroundColor Green
& $CondaPath run -n ai_rf python backend\startup.py
