"""
voice/speaker.py — Text-to-speech with Kokoro via OpenRouter (terminal playback).
"""

import os
import tempfile
import uuid

import sounddevice as sd
import soundfile as sf

from snackstack.config import TTS_MODEL, openai_client
from snackstack.logger import setup_logger

logger = setup_logger("snackstack.speaker")

VOICE_OPTIONS = {
    "alloy":   "Neutral, professional",
    "echo":    "Male, clear and steady",
    "fable":   "British accent, expressive",
    "onyx":    "Deep male, authoritative",
    "nova":    "Female, warm and friendly",
    "shimmer": "Female, soft and gentle",
}

# Friendly name -> Kokoro voice ID
VOICE_IDS = {
    "alloy":   "af_alloy",
    "echo":    "am_echo",
    "fable":   "bm_fable",
    "onyx":    "am_onyx",
    "nova":    "af_nova",
    "shimmer": "af_heart",  # Kokoro has no "shimmer"; this is a substitute
}


class VoiceSpeaker:
    """Convert text to speech and play it back."""

    def __init__(self, voice: str = "nova", speed: float = 1.0):
        self.voice = voice if voice in VOICE_OPTIONS else "nova"
        self.speed = speed
        self._out_dir = tempfile.gettempdir()

    def synthesise(self, text: str) -> str:
        """Generate an MP3 file and return its path."""
        out_path = os.path.join(self._out_dir, f"tts_{uuid.uuid4().hex[:8]}.mp3")
        try:
            resp = openai_client.audio.speech.create(
                model=TTS_MODEL,
                voice=VOICE_IDS[self.voice],
                input=text,
                speed=self.speed,
                response_format="mp3",  # OpenRouter defaults to raw PCM
            )
            resp.stream_to_file(out_path)
            logger.info("TTS saved → %s", out_path)
            return out_path
        except Exception:
            logger.exception("TTS synthesis failed")
            return ""

    def play(self, audio_file: str) -> None:
        """Play an audio file through the default output device."""
        try:
            data, sr = sf.read(audio_file)
            sd.play(data, sr)
            sd.wait()
        except Exception:
            logger.exception("Audio playback failed")

    def speak(self, text: str, play: bool = True) -> str:
        """Synthesise text and optionally play it. Returns the file path."""
        logger.info("Agent says: %s", text[:120])
        path = self.synthesise(text)
        if play and path:
            self.play(path)
        return path