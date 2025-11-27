"""
Configuration settings for Speech-to-Text Tool
"""

# Whisper model settings
# Available models: "tiny", "base", "small", "medium", "large"
# Smaller models are faster but less accurate
# Larger models are more accurate but slower and require more RAM
WHISPER_MODEL = "base"  # Good balance of speed and accuracy

# Audio settings
SAMPLE_RATE = 16000  # Whisper expects 16kHz audio
CHANNELS = 1  # Mono audio
CHUNK_SIZE = 1024

# Hotkey settings
# The hotkey to start/stop recording
RECORD_HOTKEY = "ctrl+shift+space"

# Auto-copy to clipboard after transcription
AUTO_COPY = True

# Auto-type the transcription (simulates keyboard input)
AUTO_TYPE = False

# Language settings
# Set to None for auto-detection, or specify like "en", "es", "fr", etc.
LANGUAGE = None

# UI Settings
WINDOW_WIDTH = 400
WINDOW_HEIGHT = 300
TRANSPARENCY = 0.95

# Notification sounds (set to False to disable)
PLAY_SOUNDS = True
