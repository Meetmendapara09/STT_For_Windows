"""
Universal Speech-to-Text Tool for Windows 11
Works in ANY application - VS Code, browsers, Word, Notepad, etc.
Press hotkey, speak, and text is typed automatically at your cursor position!
"""

import speech_recognition as sr
import keyboard
import threading
import time
import sys
import numpy as np
import pyperclip

try:
    import sounddevice as sd
    USE_SOUNDDEVICE = True
except ImportError:
    USE_SOUNDDEVICE = False
    print("Warning: sounddevice not found, some features may not work")


class UniversalSTT:
    """Universal Speech-to-Text that types directly into any application"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.is_recording = False
        self.sample_rate = 16000
        self.recording_data = []
        
        # Hotkey configuration
        self.push_to_talk_key = "ctrl+shift+space"  # Hold or press to record
        self.cancel_key = "escape"  # Cancel current recording
        
        # Output mode: 'type' = simulate keyboard, 'clipboard' = copy only
        self.output_mode = 'type'  # Change to 'clipboard' if typing doesn't work in some apps
        
        # Typing speed (delay between characters in seconds, 0 = instant)
        self.typing_delay = 0.0
        
        # Language for recognition (None = auto-detect)
        self.language = "en-US"  # Change to your preferred language
        
        print("Initializing microphone...")
        if USE_SOUNDDEVICE:
            # Test microphone access
            try:
                devices = sd.query_devices()
                default_input = sd.query_devices(kind='input')
                print(f"Using microphone: {default_input['name']}")
            except Exception as e:
                print(f"Warning: Could not query audio devices: {e}")
        
        print("Ready!")
    
    def record_audio(self, max_duration=60):
        """Record audio using sounddevice"""
        self.recording_data = []
        self.is_recording = True
        
        def callback(indata, frames, time_info, status):
            if self.is_recording:
                self.recording_data.append(indata.copy())
        
        try:
            with sd.InputStream(samplerate=self.sample_rate, channels=1, 
                               dtype='int16', callback=callback):
                start_time = time.time()
                while self.is_recording and (time.time() - start_time) < max_duration:
                    time.sleep(0.05)
        except Exception as e:
            print(f"Recording error: {e}")
            return None
        
        if not self.recording_data:
            return None
        
        # Combine all audio chunks
        audio_data = np.concatenate(self.recording_data, axis=0)
        
        # Convert to AudioData for speech_recognition
        audio_bytes = audio_data.tobytes()
        audio = sr.AudioData(audio_bytes, self.sample_rate, 2)
        
        return audio
    
    def transcribe(self, audio):
        """Transcribe audio to text using Google Speech API"""
        if audio is None:
            return None
        
        try:
            text = self.recognizer.recognize_google(audio, language=self.language)
            return text
        except sr.UnknownValueError:
            return None
        except sr.RequestError as e:
            print(f"API error: {e}")
            return None
    
    def type_text(self, text):
        """Type text at the current cursor position in any application"""
        if not text:
            return
        
        if self.output_mode == 'type':
            # Method 1: Use keyboard library to type (works in most apps)
            try:
                # Small delay to ensure the target window is focused
                time.sleep(0.1)
                
                # Type the text character by character or all at once
                if self.typing_delay > 0:
                    for char in text:
                        keyboard.write(char)
                        time.sleep(self.typing_delay)
                else:
                    keyboard.write(text)
                    
            except Exception as e:
                print(f"Typing error: {e}")
                # Fallback to clipboard method
                self.clipboard_paste(text)
        else:
            self.clipboard_paste(text)
    
    def clipboard_paste(self, text):
        """Copy text to clipboard and paste it"""
        try:
            # Save current clipboard content
            try:
                old_clipboard = pyperclip.paste()
            except:
                old_clipboard = ""
            
            # Copy new text
            pyperclip.copy(text)
            
            # Simulate Ctrl+V to paste
            time.sleep(0.05)
            keyboard.press_and_release('ctrl+v')
            
            # Optionally restore old clipboard after a delay
            # time.sleep(0.5)
            # pyperclip.copy(old_clipboard)
            
        except Exception as e:
            print(f"Clipboard error: {e}")
    
    def show_notification(self, message, duration=1):
        """Show a simple console notification"""
        print(message)
    
    def start_recording(self):
        """Start recording audio"""
        if self.is_recording:
            return
        
        self.show_notification("🎤 Recording... (press hotkey again to stop)")
        
        def record_thread():
            audio = self.record_audio(max_duration=60)
            
            if audio and len(self.recording_data) > 0:
                self.show_notification("⏳ Processing...")
                text = self.transcribe(audio)
                
                if text:
                    self.show_notification(f"✅ Transcribed: {text[:50]}...")
                    self.type_text(text)
                else:
                    self.show_notification("❌ Could not understand audio")
            else:
                self.show_notification("❌ No audio recorded")
            
            self.is_recording = False
            self.show_notification(f"\n🎤 Ready - Press {self.push_to_talk_key} to record")
        
        threading.Thread(target=record_thread, daemon=True).start()
    
    def stop_recording(self):
        """Stop recording"""
        self.is_recording = False
    
    def toggle_recording(self):
        """Toggle recording on/off"""
        if self.is_recording:
            self.stop_recording()
        else:
            self.start_recording()
    
    def cancel_recording(self):
        """Cancel current recording without transcribing"""
        if self.is_recording:
            self.recording_data = []  # Clear recorded data
            self.is_recording = False
            self.show_notification("❌ Recording cancelled")
    
    def run(self):
        """Run the universal STT tool"""
        print("\n" + "="*60)
        print("🎤 Universal Speech-to-Text for Windows 11")
        print("="*60)
        print(f"""
HOW TO USE:
1. Click in any text field (VS Code, browser, Word, etc.)
2. Press {self.push_to_talk_key} to start recording
3. Speak clearly
4. Press {self.push_to_talk_key} again to stop and transcribe
5. Text will be typed automatically at your cursor!

HOTKEYS:
  {self.push_to_talk_key}  - Start/Stop recording
  {self.cancel_key}           - Cancel recording
  q                    - Quit this tool

OUTPUT MODE: {self.output_mode}
  'type' = Types directly into any app
  'clipboard' = Copies to clipboard and pastes

LANGUAGE: {self.language}
""")
        print("="*60)
        print("🎤 Ready - Press the hotkey in any application to start!\n")
        
        # Register hotkeys
        keyboard.add_hotkey(self.push_to_talk_key, self.toggle_recording, suppress=False)
        keyboard.add_hotkey(self.cancel_key, self.cancel_recording, suppress=False)
        
        # Keep running
        try:
            while True:
                if keyboard.is_pressed('q') and not self.is_recording:
                    # Only quit if 'q' is pressed when not recording
                    # Check if it's just 'q' and not part of typing
                    time.sleep(0.1)
                    if keyboard.is_pressed('q'):
                        break
                time.sleep(0.1)
        except KeyboardInterrupt:
            pass
        
        print("\n👋 Goodbye!")
        keyboard.unhook_all()


def main():
    """Main entry point"""
    print("Starting Universal Speech-to-Text Tool...")
    print("This tool requires Administrator privileges for global hotkeys.\n")
    
    try:
        stt = UniversalSTT()
        stt.run()
    except PermissionError:
        print("\n❌ ERROR: Please run this tool as Administrator!")
        print("Right-click on the terminal/script and select 'Run as Administrator'")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        print("\nMake sure you have installed the required packages:")
        print("pip install SpeechRecognition sounddevice numpy pyperclip keyboard")
        sys.exit(1)


if __name__ == "__main__":
    main()
