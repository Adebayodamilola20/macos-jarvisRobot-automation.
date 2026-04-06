import time
import subprocess
import threading
import os
try:
    import pygame
    import sounddevice as sd
    import numpy as np
except ImportError:
    print("Please install requirements: pip install sounddevice numpy pygame")
    exit(1)

# --- CONFIGURATION ---
THRESHOLD = 50       # Amplitude threshold for a clap (tweak based on your mic sensitivity, start around 15-50)
CLAP_INTERVAL = 1.5  # Max seconds between claps
MIN_DELAY = 0.2      # Min seconds between claps (prevents long noises from counting as two claps)

class JarvisSystem:
    def __init__(self):
        self.last_clap_time = 0
        self.sequence_running = False
        # Initialize pygame explicitly on the main thread to prevent macOS crashes
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
        except Exception as e:
            print(f"Warning: pygame init failed: {e}")

    def trigger_sequence(self):
        print("Jarvis Sequence Triggered! Initiating startup...")
        
        # --- AUDIO (JARVIS VOICE & MUSIC) ---
        print("Initiating asynchronous audio...")
        # Uses Popen so it plays in the background while the windows are opening!
        subprocess.Popen(["say", "-v", "Daniel", "Good day Mr Stephen, how can I help you today?"])
        
        # Uses Pygame to play mp3 silently, stop after 15 seconds, and elegantly fade out
        if os.path.exists("iron_man.mp3"):
            print("Playing Iron Man music intro with fade out...")
            try:
                # .play() is natively non-blocking!
                pygame.mixer.music.load("iron_man.mp3")
                pygame.mixer.music.play()
                
                # Use a small background thread purely for the fadeout timer
                def handle_fadeout():
                    time.sleep(13)
                    if pygame.mixer.get_init():
                        pygame.mixer.music.fadeout(2000)
                threading.Thread(target=handle_fadeout).start()
            except pygame.error as e:
                print(f"Pygame error (corrupt MP3?): {e}")
        else:
            print("Note: 'iron_man.mp3' not found in this folder. Download the mp3 and place it here to hear the music!")
        # ------------------------------------
        
        print("Executing AppleScript for window management...")
        applescript = """
        -- 1. Grab dynamic screen size
        tell application "Finder"
            set screenResolution to bounds of window of desktop
            set screenWidth to item 3 of screenResolution
            set screenHeight to item 4 of screenResolution
        end tell
        
        set halfWidth to (screenWidth / 2) as integer

        -- Ensure apps are launched without aggressively grabbing all windows yet
        tell application "System Events"
            if not (exists process "Cursor") then tell application "Cursor" to launch
            if not (exists process "Antigravity") then tell application "Antigravity" to launch
        end tell
        delay 1 -- let apps register if they were fully closed

        -- 2. Position Cursor (and minimize other windows if >1 open)
        tell application "System Events"
            try
                if exists process "Cursor" then
                    tell process "Cursor"
                        set frontmost to true
                        delay 0.2
                        set allWindows to (windows whose subrole is "AXStandardWindow")
                        set winCount to count of allWindows
                        if winCount > 0 then
                            set mainWin to item 1 of allWindows
                            set bounds of mainWin to {0, 0, halfWidth, screenHeight}
                            if winCount > 1 then
                                repeat with i from 2 to winCount
                                    try
                                        set value of attribute "AXMinimized" of (item i of allWindows) to true
                                    end try
                                end repeat
                            end if
                        end if
                        
                        -- Open Terminal inside Cursor and run htop
                        -- Open Terminal inside Cursor via Macs native Menu Bar (Never fails)
                        delay 0.5
                        try
                            click menu item "New Terminal" of menu "Terminal" of menu bar 1
                        end try
                        delay 1.5    -- Wait for the terminal prompt to finish loading
                        keystroke "htop"
                        delay 0.3
                        key code 36  -- Enter key
                    end tell
                end if
            end try
        end tell

        -- 3. Position Antigravity (and minimize other windows if >1 open)
        tell application "System Events"
            try
                if exists process "Antigravity" then
                    tell process "Antigravity"
                        set frontmost to true
                        delay 0.2
                        set allWindows to (windows whose subrole is "AXStandardWindow")
                        set winCount to count of allWindows
                        if winCount > 0 then
                            set mainWin to item 1 of allWindows
                            set bounds of mainWin to {halfWidth, 0, screenWidth, screenHeight}
                            if winCount > 1 then
                                repeat with i from 2 to winCount
                                    try
                                        set value of attribute "AXMinimized" of (item i of allWindows) to true
                                    end try
                                end repeat
                            end if
                        end if
                    end tell
                end if
            end try
        end tell
        """
        
        subprocess.run(["osascript", "-e", applescript])
        print("Jarvis systems online.")
        
        # Wait a bit before allowing another trigger
        time.sleep(3)
        self.sequence_running = False

    def audio_callback(self, indata, frames, time_info, status):
        """Called for each block of incoming audio."""
        if self.sequence_running:
            return  # Ignore audio while sequence is executing

        # Calculate RMS-like amplitude
        volume_norm = np.linalg.norm(indata) * 10
        
        if volume_norm > THRESHOLD:
            current_time = time.time()
            time_diff = current_time - self.last_clap_time
            
            if MIN_DELAY < time_diff <= CLAP_INTERVAL:
                print(f"[{volume_norm:.1f}] Second clap detected! Time delta: {time_diff:.2f}s")
                self.sequence_running = True
                self.last_clap_time = 0
                
                # Run the sequence in a separate thread so we don't block the audio stream
                threading.Thread(target=self.trigger_sequence).start()
                
            elif time_diff > CLAP_INTERVAL:
                print(f"[{volume_norm:.1f}] First clap detected! Waiting for second...")
                self.last_clap_time = current_time

    def start_listening(self):
        print("Jarvis System online. Listening for double-clap...")
        # Open audio stream (uses default microphone)
        with sd.InputStream(callback=self.audio_callback, channels=1, samplerate=44100):
            while True:
                sd.sleep(1000)

if __name__ == "__main__":
    jarvis = JarvisSystem()
    try:
        jarvis.start_listening()
    except KeyboardInterrupt:
        print("\nShutting down Jarvis System.")
