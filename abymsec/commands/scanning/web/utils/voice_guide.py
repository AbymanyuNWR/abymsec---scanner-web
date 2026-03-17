"""
# === VOICE ASSISTANT & AUDIO GUIDE v5.0 ===
# Purpose: Audio-based error guidance and status updates for zero-tech users.
"""

import sys
from typing import Optional

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

class VoiceGuide:
    """
    Handles text-to-speech for critical errors and scan completion.
    """

    def __init__(self):
        self.engine: Optional[pyttsx3.Engine] = None
        self._init_engine()

    def _init_engine(self):
        if pyttsx3:
            try:
                self.engine = pyttsx3.init()
                self.engine.setProperty('rate', 150)
            except:
                self.engine = None

    def speak(self, text: str, sync: bool = False):
        """Speaks the given text if the engine is available."""
        if self.engine:
            self.engine.say(text)
            if sync:
                self.engine.runAndWait()

voice_guide = VoiceGuide()
