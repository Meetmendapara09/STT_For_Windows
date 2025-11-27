"""
Speech-to-Text Tool - Main GUI Application
A WhisperFlow-like tool for real-time speech-to-text conversion
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import pyperclip
import keyboard
from PIL import Image, ImageDraw, ImageTk
import pystray
from pystray import MenuItem as item
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from stt_engine import STTEngine
from config import (
    WHISPER_MODEL, RECORD_HOTKEY, AUTO_COPY, AUTO_TYPE,
    LANGUAGE, WINDOW_WIDTH, WINDOW_HEIGHT, TRANSPARENCY
)


class SpeechToTextApp:
    """Main GUI Application for Speech-to-Text"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🎤 Speech to Text")
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.attributes('-alpha', TRANSPARENCY)
        self.root.configure(bg='#1e1e1e')
        
        # Set window icon
        self._set_icon()
        
        # Initialize engine (use_whisper=False for Google API)
        self.engine = STTEngine(model_name=WHISPER_MODEL, language=LANGUAGE, use_whisper=False)
        self.engine.on_status_change = self.update_status
        self.engine.on_transcription = self.on_transcription
        
        # State
        self.is_recording = False
        self.tray_icon = None
        self.minimize_to_tray = True
        
        # Build UI
        self._build_ui()
        
        # Register global hotkey
        self._register_hotkey()
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Load model in background
        threading.Thread(target=self.engine.load_model, daemon=True).start()
    
    def _set_icon(self):
        """Set window icon"""
        try:
            # Create a simple microphone icon
            icon_size = 64
            icon = Image.new('RGBA', (icon_size, icon_size), (0, 0, 0, 0))
            draw = ImageDraw.Draw(icon)
            
            # Draw microphone shape
            draw.ellipse([20, 10, 44, 40], fill='#4CAF50')
            draw.rectangle([24, 35, 40, 50], fill='#4CAF50')
            draw.arc([16, 30, 48, 55], 0, 180, fill='#4CAF50', width=3)
            draw.line([32, 55, 32, 60], fill='#4CAF50', width=3)
            draw.line([22, 60, 42, 60], fill='#4CAF50', width=3)
            
            self.icon_image = ImageTk.PhotoImage(icon)
            self.root.iconphoto(True, self.icon_image)
        except Exception as e:
            print(f"Could not set icon: {e}")
    
    def _build_ui(self):
        """Build the user interface"""
        # Main container
        main_frame = tk.Frame(self.root, bg='#1e1e1e')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = tk.Label(
            main_frame,
            text="🎤 Speech to Text",
            font=('Segoe UI', 16, 'bold'),
            bg='#1e1e1e',
            fg='#ffffff'
        )
        title_label.pack(pady=(0, 10))
        
        # Status indicator
        self.status_frame = tk.Frame(main_frame, bg='#1e1e1e')
        self.status_frame.pack(fill=tk.X, pady=5)
        
        self.status_indicator = tk.Canvas(
            self.status_frame,
            width=16,
            height=16,
            bg='#1e1e1e',
            highlightthickness=0
        )
        self.status_indicator.pack(side=tk.LEFT, padx=(0, 5))
        self.status_indicator.create_oval(2, 2, 14, 14, fill='#666666', outline='')
        
        self.status_label = tk.Label(
            self.status_frame,
            text="Loading model...",
            font=('Segoe UI', 10),
            bg='#1e1e1e',
            fg='#888888'
        )
        self.status_label.pack(side=tk.LEFT)
        
        # Record button
        self.record_btn = tk.Button(
            main_frame,
            text="🎙️ Start Recording",
            font=('Segoe UI', 12, 'bold'),
            bg='#4CAF50',
            fg='white',
            activebackground='#45a049',
            activeforeground='white',
            relief=tk.FLAT,
            cursor='hand2',
            padx=20,
            pady=10,
            command=self.toggle_recording
        )
        self.record_btn.pack(pady=10)
        
        # Hotkey hint
        hotkey_label = tk.Label(
            main_frame,
            text=f"Hotkey: {RECORD_HOTKEY}",
            font=('Segoe UI', 9),
            bg='#1e1e1e',
            fg='#666666'
        )
        hotkey_label.pack()
        
        # Transcription area
        text_frame = tk.Frame(main_frame, bg='#1e1e1e')
        text_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        text_label = tk.Label(
            text_frame,
            text="Transcription:",
            font=('Segoe UI', 10),
            bg='#1e1e1e',
            fg='#cccccc',
            anchor='w'
        )
        text_label.pack(fill=tk.X)
        
        self.text_area = scrolledtext.ScrolledText(
            text_frame,
            wrap=tk.WORD,
            font=('Segoe UI', 11),
            bg='#2d2d2d',
            fg='#ffffff',
            insertbackground='white',
            relief=tk.FLAT,
            padx=10,
            pady=10
        )
        self.text_area.pack(fill=tk.BOTH, expand=True)
        
        # Button frame
        btn_frame = tk.Frame(main_frame, bg='#1e1e1e')
        btn_frame.pack(fill=tk.X, pady=(5, 0))
        
        # Copy button
        self.copy_btn = tk.Button(
            btn_frame,
            text="📋 Copy",
            font=('Segoe UI', 10),
            bg='#3d3d3d',
            fg='white',
            activebackground='#4d4d4d',
            relief=tk.FLAT,
            cursor='hand2',
            padx=15,
            pady=5,
            command=self.copy_text
        )
        self.copy_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        # Clear button
        self.clear_btn = tk.Button(
            btn_frame,
            text="🗑️ Clear",
            font=('Segoe UI', 10),
            bg='#3d3d3d',
            fg='white',
            activebackground='#4d4d4d',
            relief=tk.FLAT,
            cursor='hand2',
            padx=15,
            pady=5,
            command=self.clear_text
        )
        self.clear_btn.pack(side=tk.LEFT)
        
        # Settings frame
        settings_frame = tk.Frame(main_frame, bg='#1e1e1e')
        settings_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Auto-copy checkbox
        self.auto_copy_var = tk.BooleanVar(value=AUTO_COPY)
        auto_copy_cb = tk.Checkbutton(
            settings_frame,
            text="Auto-copy to clipboard",
            variable=self.auto_copy_var,
            font=('Segoe UI', 9),
            bg='#1e1e1e',
            fg='#cccccc',
            selectcolor='#2d2d2d',
            activebackground='#1e1e1e',
            activeforeground='#cccccc'
        )
        auto_copy_cb.pack(side=tk.LEFT)
    
    def _register_hotkey(self):
        """Register global hotkey"""
        try:
            keyboard.add_hotkey(RECORD_HOTKEY, self.toggle_recording)
            print(f"Hotkey registered: {RECORD_HOTKEY}")
        except Exception as e:
            print(f"Could not register hotkey: {e}")
            messagebox.showwarning(
                "Hotkey Warning",
                f"Could not register global hotkey ({RECORD_HOTKEY}).\n"
                "You can still use the button to record."
            )
    
    def update_status(self, status: str):
        """Update status label"""
        def update():
            self.status_label.config(text=status)
            
            # Update indicator color
            if "Recording" in status:
                color = '#f44336'  # Red
            elif "Processing" in status or "Transcribing" in status:
                color = '#ff9800'  # Orange
            elif "Ready" in status or "loaded" in status.lower():
                color = '#4CAF50'  # Green
            else:
                color = '#666666'  # Gray
            
            self.status_indicator.delete('all')
            self.status_indicator.create_oval(2, 2, 14, 14, fill=color, outline='')
        
        self.root.after(0, update)
    
    def toggle_recording(self):
        """Toggle recording on/off"""
        if self.is_recording:
            self.stop_recording()
        else:
            self.start_recording()
    
    def start_recording(self):
        """Start recording"""
        if self.is_recording:
            return
        
        self.is_recording = True
        
        # Update UI
        self.record_btn.config(
            text="⏹️ Stop Recording",
            bg='#f44336'
        )
        
        # Start recording in thread
        threading.Thread(target=self.engine.start_recording, daemon=True).start()
    
    def stop_recording(self):
        """Stop recording and transcribe"""
        if not self.is_recording:
            return
        
        self.is_recording = False
        
        # Update UI
        self.record_btn.config(
            text="🎙️ Start Recording",
            bg='#4CAF50'
        )
        
        # Stop and transcribe in thread
        def process():
            text = self.engine.stop_recording()
            if text:
                self.root.after(0, lambda: self.append_text(text))
        
        threading.Thread(target=process, daemon=True).start()
    
    def on_transcription(self, text: str):
        """Called when transcription is complete"""
        if self.auto_copy_var.get() and text:
            try:
                pyperclip.copy(text)
            except Exception as e:
                print(f"Could not copy to clipboard: {e}")
    
    def append_text(self, text: str):
        """Append text to the text area"""
        current_text = self.text_area.get("1.0", tk.END).strip()
        if current_text:
            self.text_area.insert(tk.END, "\n\n")
        self.text_area.insert(tk.END, text)
        self.text_area.see(tk.END)
        
        # Auto-copy if enabled
        if self.auto_copy_var.get():
            try:
                pyperclip.copy(text)
                self.update_status("Ready - Copied to clipboard!")
            except Exception as e:
                print(f"Could not copy to clipboard: {e}")
    
    def copy_text(self):
        """Copy all text to clipboard"""
        text = self.text_area.get("1.0", tk.END).strip()
        if text:
            try:
                pyperclip.copy(text)
                self.update_status("Copied to clipboard!")
            except Exception as e:
                messagebox.showerror("Error", f"Could not copy to clipboard: {e}")
    
    def clear_text(self):
        """Clear the text area"""
        self.text_area.delete("1.0", tk.END)
        self.update_status("Ready")
    
    def create_tray_icon(self):
        """Create system tray icon"""
        # Create icon image
        icon_size = 64
        icon = Image.new('RGBA', (icon_size, icon_size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(icon)
        
        # Draw microphone shape
        draw.ellipse([20, 10, 44, 40], fill='#4CAF50')
        draw.rectangle([24, 35, 40, 50], fill='#4CAF50')
        draw.arc([16, 30, 48, 55], 0, 180, fill='#4CAF50', width=3)
        draw.line([32, 55, 32, 60], fill='#4CAF50', width=3)
        draw.line([22, 60, 42, 60], fill='#4CAF50', width=3)
        
        # Create menu
        menu = (
            item('Show', self.show_window),
            item('Record', self.toggle_recording),
            item('Exit', self.quit_app)
        )
        
        self.tray_icon = pystray.Icon("stt", icon, "Speech to Text", menu)
        
        # Run in separate thread
        threading.Thread(target=self.tray_icon.run, daemon=True).start()
    
    def show_window(self, icon=None, item=None):
        """Show the main window"""
        self.root.after(0, self.root.deiconify)
    
    def hide_window(self):
        """Hide to system tray"""
        self.root.withdraw()
        if self.tray_icon is None:
            self.create_tray_icon()
    
    def on_close(self):
        """Handle window close"""
        if self.minimize_to_tray:
            self.hide_window()
        else:
            self.quit_app()
    
    def quit_app(self, icon=None, item=None):
        """Quit the application"""
        try:
            keyboard.unhook_all()
        except:
            pass
        
        if self.tray_icon:
            self.tray_icon.stop()
        
        self.root.quit()
        self.root.destroy()
    
    def run(self):
        """Run the application"""
        self.root.mainloop()


def main():
    """Main entry point"""
    print("Starting Speech-to-Text Tool...")
    print(f"Hotkey: {RECORD_HOTKEY}")
    print("Press the hotkey or click the button to start recording.")
    
    app = SpeechToTextApp()
    app.run()


if __name__ == "__main__":
    main()
