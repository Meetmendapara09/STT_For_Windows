@echo off
:: Run Universal Speech-to-Text as Administrator
:: This is required for global hotkeys to work in all applications

echo Starting Universal Speech-to-Text Tool...
echo.

:: Check for admin privileges
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo Requesting Administrator privileges...
    powershell -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

:: Change to script directory
cd /d "%~dp0"

:: Activate virtual environment if it exists
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)

:: Run the universal STT tool
python universal_stt.py

pause
