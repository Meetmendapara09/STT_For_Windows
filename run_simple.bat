@echo off
echo Starting Simple Speech-to-Text (Online)...
cd /d "%~dp0"

REM Check if venv exists
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo Virtual environment not found.
    echo Please run setup.bat first.
    pause
    exit /b 1
)

REM Run the simple version
python simple_stt.py
pause
