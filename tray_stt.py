"""
Universal Speech-to-Text with System Tray Icon
Runs in the background and works in any Windows application
"""

import speech_recognition as sr
import keyboard
import threading
import time
import sys
import os
import numpy as np
import pyperclip
from PIL import Image, ImageDraw

try:
    import pystray
    from pystray import MenuItem as item
    HAS_PYSTRAY = True
except ImportError:
    HAS_PYSTRAY = False

try:
    import sounddevice as sd
    USE_SOUNDDEVICE = True
except ImportError:
    USE_SOUNDDEVICE = False


class TraySTT:
    """Speech-to-Text with System Tray integration"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.is_recording = False
        self.is_running = True
        self.sample_rate = 16000
        self.recording_data = []
        
        # Configuration
        self.hotkey = "ctrl+shift+space"
        self.language = "en-US"
        self.output_mode = 'type'  # 'type' or 'clipboard'
        
        # Tray icon
        self.icon = None
        self.icon_recording = self.create_icon(recording=True)
        self.icon_idle = self.create_icon(recording=False)
        
        print("Initializing Universal Speech-to-Text...")
        
        if USE_SOUNDDEVICE:
            try:
                default_input = sd.query_devices(kind='input')
                print(f"Microphone: {default_input['name']}")
            except:
                pass
        
        print(f"Hotkey: {self.hotkey}")
        print("Ready!")
    
    def create_icon(self, recording=False):
        """Create a microphone icon for the system tray"""
        size = 64
        image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        # Colors
        if recording:
            color = '#FF4444'  # Red when recording
        else:
            color = '#44AA44'  # Green when idle
        
        # Draw microphone
        # Mic head (oval)
        draw.ellipse([20, 8, 44, 38], fill=color)
        # Mic body
        draw.rectangle([24, 32, 40, 45], fill=color)
        # Stand arc
        draw.arc([14, 28, 50, 52], 0, 180, fill=color, width=3)
        # Stand base
        draw.line([32, 52, 32, 58], fill=color, width=3)
        draw.line([22, 58, 42, 58], fill=color, width=3)
        
        # Recording indicator dot
        if recording:
            draw.ellipse([48, 4, 60, 16], fill='#FF0000')
        
        return image
    
    def record_audio(self, max_duration=60):
        """Record audio"""
        self.recording_data = []
        self.is_recording = True
        
        # Update tray icon
        if self.icon:
            self.icon.icon = self.icon_recording
        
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
        finally:
            # Reset tray icon
            if self.icon:
                self.icon.icon = self.icon_idle
        
        if not self.recording_data:
            return None
        
        audio_data = np.concatenate(self.recording_data, axis=0)
        audio_bytes = audio_data.tobytes()
        return sr.AudioData(audio_bytes, self.sample_rate, 2)
    
    def transcribe(self, audio):
        """Transcribe audio to text"""
        if audio is None:
            return None
        
        try:
            return self.recognizer.recognize_google(audio, language=self.language)
        except sr.UnknownValueError:
            return None
        except sr.RequestError as e:
            print(f"API error: {e}")
            return None
    
    def type_text(self, text):
        """Type text at cursor position"""
        if not text:
            return
        
        time.sleep(0.15)  # Wait for hotkey to be released
        
        if self.output_mode == 'type':
            try:
                keyboard.write(text)
            except Exception as e:
                print(f"Typing error, using clipboard: {e}")
                self.paste_text(text)
        else:
            self.paste_text(text)
    
    def paste_text(self, text):
        """Paste text using clipboard"""
        try:
            pyperclip.copy(text)
            time.sleep(0.05)
            keyboard.press_and_release('ctrl+v')
        except Exception as e:
            print(f"Paste error: {e}")
    
    def toggle_recording(self):
        """Toggle recording on/off"""
        if self.is_recording:
            self.is_recording = False
        else:
            self.start_recording()
    
    def start_recording(self):
        """Start recording in a thread"""
        if self.is_recording:
            return
        
        def record_thread():
            print("🎤 Recording...")
            audio = self.record_audio(max_duration=60)
            
            if audio and len(self.recording_data) > 0:
                print("⏳ Processing...")
                text = self.transcribe(audio)
                
                if text:
                    print(f"✅ {text}")
                    self.type_text(text)
                else:
                    print("❌ Could not understand")
            
            self.is_recording = False
        
        threading.Thread(target=record_thread, daemon=True).start()
    
    def create_menu(self):
        """Create system tray menu"""
        return (
            item('🎤 Record', self.toggle_recording),
            item('──────────', None, enabled=False),
            item('Output Mode', pystray.Menu(
                item('Type directly', lambda: self.set_output_mode('type'), 
                     checked=lambda _: self.output_mode == 'type'),
                item('Clipboard + Paste', lambda: self.set_output_mode('clipboard'),
                     checked=lambda _: self.output_mode == 'clipboard'),
            )),
            item('──────────', None, enabled=False),
            item('Exit', self.quit),
        )
    
    def set_output_mode(self, mode):
        """Set the output mode"""
        self.output_mode = mode
        print(f"Output mode: {mode}")
    
    def quit(self, icon=None, item=None):
        """Quit the application"""
        self.is_running = False
        keyboard.unhook_all()
        if self.icon:
            self.icon.stop()
    
    def run_with_tray(self):
        """Run with system tray icon"""
        if not HAS_PYSTRAY:
            print("pystray not available, running without tray icon")
            self.run_console()
            return
        
        # Register hotkey
        keyboard.add_hotkey(self.hotkey, self.toggle_recording, suppress=False)
        
        # Create tray icon
        self.icon = pystray.Icon(
            "Speech-to-Text",
            self.icon_idle,
            "Speech-to-Text (Ctrl+Shift+Space)",
            menu=pystray.Menu(*self.create_menu())
        )
        
        print(f"\n✅ Running in system tray!")
        print(f"   Hotkey: {self.hotkey}")
        print(f"   Right-click tray icon for options")
        print(f"   Press hotkey in any app to dictate!\n")
        
        # Run tray icon (this blocks)
        self.icon.run()
    
    def run_console(self):
        """Run in console mode"""
        keyboard.add_hotkey(self.hotkey, self.toggle_recording, suppress=False)
        
        print(f"\n✅ Running! Press {self.hotkey} in any app to dictate.")
        print("   Press 'q' here to quit.\n")
        
        try:
            while self.is_running:
                if keyboard.is_pressed('q') and not self.is_recording:
                    time.sleep(0.2)
                    if keyboard.is_pressed('q'):
                        break
                time.sleep(0.1)
        except KeyboardInterrupt:
            pass
        
        keyboard.unhook_all()
        print("Goodbye!")
    
    def run(self):
        """Main run method"""
        self.run_with_tray()


def main():
    print("="*50)
    print("🎤 Universal Speech-to-Text")
    print("="*50)
    print("\nThis tool lets you dictate text in ANY application!")
    print("Works in: VS Code, Chrome, Word, Notepad, and more.\n")
    
    try:
        stt = TraySTT()
        stt.run()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        input("\nPress Enter to exit...")


if __name__ == "__main__":
    main()
