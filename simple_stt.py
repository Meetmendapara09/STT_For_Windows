"""
Simple Speech-to-Text Tool - Minimal Version
Works with Google Speech Recognition (no model download required)
Uses sounddevice instead of pyaudio for better Python 3.14 compatibility
"""

import speech_recognition as sr
import pyperclip
import keyboard
import threading
import time
import sys
import io
import wave
import numpy as np

try:
    import sounddevice as sd
    USE_SOUNDDEVICE = True
except ImportError:
    USE_SOUNDDEVICE = False


class SimpleSTT:
    """Simple Speech-to-Text using Google's free API"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.is_recording = False
        self.hotkey = "ctrl+shift+space"
        self.sample_rate = 16000
        self.recording_data = []
        
        if USE_SOUNDDEVICE:
            print("Using sounddevice for audio capture...")
        else:
            self.microphone = sr.Microphone()
            print("Calibrating microphone for ambient noise...")
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
        
        print("Ready!")
    
    def record_with_sounddevice(self, duration=10):
        """Record audio using sounddevice"""
        print("\n🎤 Listening... (speak now, press hotkey again to stop)")
        
        self.recording_data = []
        self.is_recording = True
        
        def callback(indata, frames, time_info, status):
            if self.is_recording:
                self.recording_data.append(indata.copy())
        
        with sd.InputStream(samplerate=self.sample_rate, channels=1, 
                           dtype='int16', callback=callback):
            start_time = time.time()
            while self.is_recording and (time.time() - start_time) < duration:
                time.sleep(0.1)
        
        if not self.recording_data:
            return None
        
        # Combine all audio chunks
        audio_data = np.concatenate(self.recording_data, axis=0)
        
        # Convert to AudioData for speech_recognition
        audio_bytes = audio_data.tobytes()
        audio = sr.AudioData(audio_bytes, self.sample_rate, 2)
        
        return audio
    
    def listen_and_transcribe(self):
        """Listen to microphone and transcribe"""
        
        try:
            if USE_SOUNDDEVICE:
                audio = self.record_with_sounddevice(duration=30)
                if audio is None:
                    print("❌ No audio recorded")
                    return None
            else:
                print("\n🎤 Listening... (speak now)")
                with self.microphone as source:
                    audio = self.recognizer.listen(
                        source,
                        timeout=10,
                        phrase_time_limit=30
                    )
            
            print("Processing...")
            
            # Transcribe using Google's free API
            text = self.recognizer.recognize_google(audio)
            
            print(f"\n📝 Transcription: {text}")
            
            # Copy to clipboard
            try:
                pyperclip.copy(text)
                print("✅ Copied to clipboard!")
            except:
                pass
            
            return text
            
        except sr.WaitTimeoutError:
            print("❌ No speech detected (timeout)")
            return None
        except sr.UnknownValueError:
            print("❌ Could not understand audio")
            return None
        except sr.RequestError as e:
            print(f"❌ API error: {e}")
            return None
        except Exception as e:
            print(f"❌ Error: {e}")
            return None
    
    def stop_recording(self):
        """Stop the current recording"""
        self.is_recording = False
    
    def toggle_recording(self):
        """Toggle recording"""
        if self.is_recording:
            self.stop_recording()
            return
        
        def record():
            self.listen_and_transcribe()
            self.is_recording = False
            print(f"\nPress {self.hotkey} to record again, or 'q' to quit")
        
        threading.Thread(target=record, daemon=True).start()
    
    def run(self):
        """Run the simple STT tool"""
        print("\n" + "="*50)
        print("🎤 Simple Speech-to-Text Tool")
        print("="*50)
        print(f"\nHotkey: {self.hotkey}")
        print("Press the hotkey to start recording.")
        print("Press the hotkey again to stop recording.")
        print("Press 'q' to quit.\n")
        
        # Register hotkey
        keyboard.add_hotkey(self.hotkey, self.toggle_recording)
        
        # Wait for quit
        try:
            while True:
                if keyboard.is_pressed('q'):
                    break
                time.sleep(0.1)
        except KeyboardInterrupt:
            pass
        
        print("\nGoodbye!")
        keyboard.unhook_all()


def main():
    """Main entry point"""
    try:
        stt = SimpleSTT()
        stt.run()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        print("\nMake sure you have installed the required packages:")
        print("pip install SpeechRecognition sounddevice numpy pyperclip keyboard")
        sys.exit(1)


if __name__ == "__main__":
    main()
