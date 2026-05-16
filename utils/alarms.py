import pygame
import pyttsx3
import threading
from utils.config import ALARM_SOUND_PATH
import os

class AlarmSystem:
    def __init__(self):
        # Initialize Pygame mixer for playing the alarm sound
        try:
            pygame.mixer.init()
        except:
            pass # Handle environments where audio might not be available
            
        self.is_playing = False
        self.is_voice_playing = False
        
        # Load sound if exists
        self.sound = None
        if os.path.exists(ALARM_SOUND_PATH):
            try:
                self.sound = pygame.mixer.Sound(ALARM_SOUND_PATH)
            except:
                pass

    def play_alarm(self):
        if not self.is_playing:
            self.is_playing = True
            threading.Thread(target=self._play_sound_thread, daemon=True).start()

    def _play_sound_thread(self):
        if self.sound:
            self.sound.play(loops=-1) # Loop indefinitely until stopped
        else:
            # Fallback to TTS if no sound file
            self.play_voice_warning("Wake up!")

    def play_voice_warning(self, message="Wake up! You are feeling drowsy."):
        if not self.is_voice_playing:
            self.is_voice_playing = True
            threading.Thread(target=self._play_tts_thread, args=(message,), daemon=True).start()
        
    def _play_tts_thread(self, message):
        try:
            engine = pyttsx3.init()
            engine.setProperty('rate', 150)
            engine.say(message)
            engine.runAndWait()
        except Exception as e:
            print(f"TTS Error: {e}")
        finally:
            self.is_voice_playing = False

    def stop_alarm(self):
        if self.is_playing:
            if self.sound:
                self.sound.stop()
            self.is_playing = False
