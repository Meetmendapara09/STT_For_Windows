@echo off
echo Starting Speech-to-Text Tool...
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

REM Run the application
python main.py
pause
