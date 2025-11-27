@echo off
:: Run Speech-to-Text with System Tray as Administrator
:: Administrator privileges are REQUIRED for global hotkeys to work in all apps

echo ================================================
echo   Universal Speech-to-Text for Windows 11
echo ================================================
echo.

:: Check for admin privileges
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo Requesting Administrator privileges...
    echo This is REQUIRED for the tool to work in all applications.
    echo.
    powershell -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

echo Running with Administrator privileges...
echo.

:: Change to script directory
cd /d "%~dp0"

:: Activate virtual environment if it exists
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)

:: Run the tray STT tool
python tray_stt.py

pause
