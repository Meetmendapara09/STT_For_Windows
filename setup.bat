@echo off
echo ========================================
echo   Speech-to-Text Tool - Setup Script
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

echo Python found!
echo.

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install pipwin for PyAudio
echo Installing pipwin...
pip install pipwin

REM Install PyAudio
echo Installing PyAudio...
pipwin install pyaudio

REM Install other requirements
echo Installing other dependencies...
pip install SpeechRecognition
pip install numpy
pip install pyperclip
pip install keyboard
pip install Pillow
pip install pystray
pip install pynput
pip install sounddevice

REM Optional: Install Whisper (large download)
echo.
echo ========================================
echo Optional: Install Whisper for offline use?
echo This will download ~150MB for the base model.
echo ========================================
set /p INSTALL_WHISPER="Install Whisper? (y/n): "
if /i "%INSTALL_WHISPER%"=="y" (
    echo Installing faster-whisper...
    pip install faster-whisper
    echo Done!
)

echo.
echo ========================================
echo   Setup Complete!
echo ========================================
echo.
echo To run the simple version (online):
echo   python simple_stt.py
echo.
echo To run the full version (with GUI):
echo   python main.py
echo.
echo Hotkey: Ctrl+Shift+Space
echo.
pause
