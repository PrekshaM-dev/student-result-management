@echo off
title EduCloud - Student Result Management System
color 1F
echo.
echo  =====================================================
echo   EduCloud - Student Result Management System
echo   Cloud Computing Mini Project
echo  =====================================================
echo.

cd /d "%~dp0"

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo  [ERROR] Python not found. Install Python 3.8+ from python.org
    pause
    exit /b 1
)

:: Install dependencies if needed
echo  [*] Checking dependencies...
pip install -r requirements.txt --quiet --disable-pip-version-check

echo.
echo  [*] Starting Flask server...
echo  [*] Open your browser at: http://localhost:5000
echo.
echo  Admin Login : admin@school.edu / Admin@123
echo  Student USNs: CS21001, CS21002, EC21001, ME21001, CS21003
echo.
echo  Press Ctrl+C to stop the server.
echo  =====================================================
echo.

python app.py
pause
