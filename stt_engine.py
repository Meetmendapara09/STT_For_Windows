"""
Speech-to-Text Engine
Handles audio recording and transcription using Google Speech API or Whisper
"""

import numpy as np
import threading
import queue
import time
import tempfile
import wave
import os
from typing import Callable, Optional
import speech_recognition as sr


class STTEngine:
    """Speech-to-Text Engine using Google Speech API (or optionally Whisper)"""
    
    def __init__(self, model_name: str = "base", language: Optional[str] = None, use_whisper: bool = False):
        self.model_name = model_name
        self.language = language
        self.use_whisper = use_whisper
        self.model = None
        self.is_recording = False
        self.audio_queue = queue.Queue()
        self.recorded_audio = []
        self.sample_rate = 16000
        self.on_status_change: Optional[Callable[[str], None]] = None
        self.on_transcription: Optional[Callable[[str], None]] = None
        
        # Initialize speech recognition
        self.recognizer = sr.Recognizer()
        
        # Try to import audio libraries
        try:
            import sounddevice as sd
            self.sd = sd
            self.audio_backend = "sounddevice"
        except ImportError:
            try:
                import pyaudio
                self.pyaudio = pyaudio
                self.audio_backend = "pyaudio"
            except ImportError:
                raise ImportError("Please install sounddevice or pyaudio for audio recording")
    
    def load_model(self):
        """Load the Whisper model (only if use_whisper is True)"""
        if not self.use_whisper:
            self._notify_status("Ready (using Google Speech API)")
            return
            
        if self.model is not None:
            return
        
        self._notify_status("Loading Whisper model...")
        
        try:
            import whisper
            self.model = whisper.load_model(self.model_name)
            self.model_type = "openai-whisper"
            self._notify_status("Model loaded (openai-whisper)")
        except ImportError:
            self._notify_status("Whisper not available, using Google API")
            self.use_whisper = False
    
    def _notify_status(self, status: str):
        """Notify status change"""
        if self.on_status_change:
            self.on_status_change(status)
    
    def _audio_callback(self, indata, frames, time_info, status):
        """Callback for audio recording"""
        if self.is_recording:
            self.audio_queue.put(indata.copy())
    
    def start_recording(self):
        """Start recording audio from microphone"""
        if self.is_recording:
            return
        
        self.is_recording = True
        self.recorded_audio = []
        self._notify_status("🎤 Recording...")
        
        if self.audio_backend == "sounddevice":
            self.stream = self.sd.InputStream(
                samplerate=self.sample_rate,
                channels=1,
                dtype='float32',
                callback=self._audio_callback
            )
            self.stream.start()
            
            # Start thread to collect audio
            self.record_thread = threading.Thread(target=self._collect_audio)
            self.record_thread.start()
        else:
            # PyAudio implementation
            self._start_pyaudio_recording()
    
    def _collect_audio(self):
        """Collect audio from queue"""
        while self.is_recording:
            try:
                audio_chunk = self.audio_queue.get(timeout=0.1)
                self.recorded_audio.append(audio_chunk)
            except queue.Empty:
                continue
    
    def _start_pyaudio_recording(self):
        """Start recording using PyAudio"""
        p = self.pyaudio.PyAudio()
        self.pa_instance = p
        
        self.pa_stream = p.open(
            format=self.pyaudio.paFloat32,
            channels=1,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=1024
        )
        
        def record_thread():
            while self.is_recording:
                try:
                    data = self.pa_stream.read(1024, exception_on_overflow=False)
                    audio_data = np.frombuffer(data, dtype=np.float32)
                    self.recorded_audio.append(audio_data.reshape(-1, 1))
                except Exception as e:
                    print(f"Recording error: {e}")
                    break
        
        self.record_thread = threading.Thread(target=record_thread)
        self.record_thread.start()
    
    def stop_recording(self) -> Optional[str]:
        """Stop recording and transcribe"""
        if not self.is_recording:
            return None
        
        self.is_recording = False
        self._notify_status("Processing...")
        
        # Wait for recording thread to finish
        if hasattr(self, 'record_thread'):
            self.record_thread.join(timeout=1.0)
        
        # Stop audio stream
        if self.audio_backend == "sounddevice":
            if hasattr(self, 'stream'):
                self.stream.stop()
                self.stream.close()
        else:
            if hasattr(self, 'pa_stream'):
                self.pa_stream.stop_stream()
                self.pa_stream.close()
            if hasattr(self, 'pa_instance'):
                self.pa_instance.terminate()
        
        # Combine all recorded audio
        if not self.recorded_audio:
            self._notify_status("No audio recorded")
            return None
        
        audio_data = np.concatenate(self.recorded_audio, axis=0)
        audio_data = audio_data.flatten()
        
        # Transcribe
        return self.transcribe(audio_data)
    
    def transcribe(self, audio_data: np.ndarray) -> str:
        """Transcribe audio data to text"""
        self._notify_status("Transcribing...")
        
        try:
            if self.use_whisper and self.model is not None:
                # Use Whisper for transcription
                result = self.model.transcribe(
                    audio_data,
                    language=self.language
                )
                text = result["text"].strip()
            else:
                # Use Google Speech API
                # Convert numpy array to AudioData
                audio_bytes = (audio_data * 32767).astype(np.int16).tobytes()
                audio = sr.AudioData(audio_bytes, self.sample_rate, 2)
                
                try:
                    text = self.recognizer.recognize_google(audio, language=self.language or "en-US")
                except sr.UnknownValueError:
                    text = ""
                    self._notify_status("Could not understand audio")
                except sr.RequestError as e:
                    text = ""
                    self._notify_status(f"API error: {e}")
            
            self._notify_status("Ready")
            
            if self.on_transcription and text:
                self.on_transcription(text)
            
            return text
            
        except Exception as e:
            error_msg = f"Transcription error: {str(e)}"
            self._notify_status(error_msg)
            return ""
    
    def transcribe_file(self, file_path: str) -> str:
        """Transcribe an audio file"""
        self._notify_status("Transcribing file...")
        
        try:
            if self.use_whisper and self.model is not None:
                result = self.model.transcribe(
                    file_path,
                    language=self.language
                )
                text = result["text"].strip()
            else:
                # Use Google Speech API with file
                with sr.AudioFile(file_path) as source:
                    audio = self.recognizer.record(source)
                text = self.recognizer.recognize_google(audio, language=self.language or "en-US")
            
            self._notify_status("Ready")
            return text
            
        except Exception as e:
            error_msg = f"Transcription error: {str(e)}"
            self._notify_status(error_msg)
            return ""


# Test the engine
if __name__ == "__main__":
    print("Testing STT Engine...")
    engine = STTEngine(model_name="base")
    engine.on_status_change = lambda s: print(f"Status: {s}")
    engine.on_transcription = lambda t: print(f"Transcription: {t}")
    
    print("\nPress Enter to start recording, then Enter again to stop...")
    input()
    engine.start_recording()
    input()
    text = engine.stop_recording()
    print(f"\nFinal transcription: {text}")
