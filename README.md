# 🎤 Speech-to-Text Tool

A WhisperFlow-like tool that converts your speech to text in real-time. Just press a hotkey, speak, and the text is automatically copied to your clipboard!

## Features

- 🎙️ **Real-time Speech-to-Text**: Press a hotkey and start speaking
- 📋 **Auto-copy to Clipboard**: Text is automatically copied when done
- 🌐 **Offline Mode**: Uses Whisper for offline transcription (no internet needed)
- 🔄 **Online Mode**: Simple version uses Google's free speech API
- 🎨 **Modern GUI**: Dark-themed, minimalist interface
- ⌨️ **Global Hotkey**: Works from any application (Ctrl+Shift+Space)
- 📁 **System Tray**: Minimize to system tray

## Installation

### Step 1: Install Python Dependencies

```bash
cd d:\Internal_Tools_For_Windows\SpeechToText

# Create virtual environment (recommended)
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Install PyAudio (Windows)

PyAudio requires special installation on Windows:

```bash
# Option 1: Use pipwin
pip install pipwin
pipwin install pyaudio

# Option 2: Download wheel from https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
# Then: pip install PyAudio-0.2.11-cp311-cp311-win_amd64.whl
```

### Step 3: Install FFmpeg (for Whisper)

Download FFmpeg from https://ffmpeg.org/download.html and add it to your PATH.

Or using Chocolatey:
```bash
choco install ffmpeg
```

## Usage

### Simple Version (Online - Google Speech API)

This version requires internet but works immediately without downloading any models:

```bash
python simple_stt.py
```

### Full Version (Offline - Whisper)

This version downloads Whisper models and works completely offline:

```bash
python main.py
```

## Controls

| Action | Control |
|--------|---------|
| Start/Stop Recording | `Ctrl+Shift+Space` or click button |
| Copy Text | Click "Copy" button |
| Clear Text | Click "Clear" button |
| Minimize to Tray | Close window (X) |
| Quit | Right-click tray icon → Exit |

## Configuration

Edit `config.py` to customize:

```python
# Whisper model (tiny, base, small, medium, large)
WHISPER_MODEL = "base"

# Recording hotkey
RECORD_HOTKEY = "ctrl+shift+space"

# Auto-copy transcription to clipboard
AUTO_COPY = True

# Language (None for auto-detect)
LANGUAGE = None
```

### Model Sizes

| Model | Size | RAM Required | Speed | Accuracy |
|-------|------|--------------|-------|----------|
| tiny | 75 MB | ~1 GB | Fastest | Basic |
| base | 142 MB | ~1 GB | Fast | Good |
| small | 466 MB | ~2 GB | Medium | Better |
| medium | 1.5 GB | ~5 GB | Slow | Great |
| large | 3 GB | ~10 GB | Slowest | Best |

## Troubleshooting

### "No module named 'pyaudio'"
Install PyAudio using pipwin:
```bash
pip install pipwin
pipwin install pyaudio
```

### "Could not find ffmpeg"
Install FFmpeg and add to PATH, or use Chocolatey: `choco install ffmpeg`

### "Microphone not detected"
- Check Windows privacy settings: Settings → Privacy → Microphone
- Make sure microphone is set as default recording device

### Hotkey not working
- Run the application as Administrator
- Check if another application is using the same hotkey

## File Structure

```
SpeechToText/
├── main.py          # Full GUI application with Whisper
├── simple_stt.py    # Simple version with Google API
├── stt_engine.py    # Core speech-to-text engine
├── config.py        # Configuration settings
├── requirements.txt # Python dependencies
└── README.md        # This file
```

## Credits

- [OpenAI Whisper](https://github.com/openai/whisper) - Speech recognition model
- [Faster Whisper](https://github.com/guillaumekln/faster-whisper) - Optimized Whisper implementation
- [SpeechRecognition](https://github.com/Uberi/speech_recognition) - Python speech recognition library

## License

MIT License - Feel free to modify and use as you wish!
