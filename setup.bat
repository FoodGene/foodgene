@echo off
setlocal
cd /d "%~dp0"

py -3.11 --version >nul 2>&1
if errorlevel 1 (
    echo Python 3.11 is required. Install it and rerun this script.
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    py -3.11 -m venv .venv
    if errorlevel 1 exit /b 1
)

".venv\Scripts\python.exe" -m pip install -r backend\requirements.txt
if errorlevel 1 exit /b 1

call npm --prefix frontend ci
if errorlevel 1 exit /b 1

if not exist ".env" copy ".env.example" ".env" >nul
if not exist "frontend\.env" copy "frontend\.env.example" "frontend\.env" >nul

echo Setup complete.
echo Start both services with START.bat, or see README.md for manual commands.
