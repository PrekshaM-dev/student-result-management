# EduCloud – Start Script (PowerShell)
Write-Host ""
Write-Host "  =====================================================" -ForegroundColor Cyan
Write-Host "   EduCloud - Student Result Management System" -ForegroundColor White
Write-Host "   Cloud Computing Mini Project" -ForegroundColor Gray
Write-Host "  =====================================================" -ForegroundColor Cyan
Write-Host ""

Set-Location $PSScriptRoot

# Check Python
try { $v = python --version 2>&1; Write-Host "  ✓ $v" -ForegroundColor Green }
catch { Write-Host "  ✗ Python not found. Install from python.org" -ForegroundColor Red; Read-Host; exit }

# Install deps
Write-Host "  Installing/verifying dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt --quiet --disable-pip-version-check
Write-Host "  ✓ Dependencies ready" -ForegroundColor Green

Write-Host ""
Write-Host "  Starting server on http://localhost:5000" -ForegroundColor Cyan
Write-Host "  Admin : admin@school.edu  /  Admin@123" -ForegroundColor White
Write-Host "  Press Ctrl+C to stop" -ForegroundColor Gray
Write-Host "  =====================================================" -ForegroundColor Cyan
Write-Host ""

# Open browser after 2 seconds
Start-Job { Start-Sleep 2; Start-Process "http://localhost:5000" } | Out-Null

python app.py
