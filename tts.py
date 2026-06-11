import edge_tts
import subprocess
import wave
import pyaudio
import tempfile
import os

from config import PERSONAS, DEFAULT_PERSONA

FALLBACK_VOICE = "en-US-GuyNeural"


class TextToSpeech:
    def __init__(self, persona_key=DEFAULT_PERSONA):
        self._load_persona(persona_key)

    def _load_persona(self, persona_key):
        persona    = PERSONAS[persona_key]
        self.voice = persona["voice"]
        self.rate  = persona.get("rate",  "+0%")
        self.pitch = persona.get("pitch", "+0Hz")

    def set_persona(self, persona_key):
        self._load_persona(persona_key)

    def set_voice(self, voice, rate="+0%", pitch="+0Hz"):
        self.voice = voice
        self.rate  = rate
        self.pitch = pitch

    def _generate_mp3(self, text, mp3_file):
        try:
            communicate = edge_tts.Communicate(text, self.voice, rate=self.rate, pitch=self.pitch)
            communicate.save_sync(mp3_file)
        except Exception as e:
            print(f"[TTS] Voice '{self.voice}' failed ({type(e).__name__}). "
                  f"Falling back to {FALLBACK_VOICE}.")
            communicate = edge_tts.Communicate(text, FALLBACK_VOICE)
            communicate.save_sync(mp3_file)

    def _mp3_to_wav(self, mp3_file, wav_file):
        subprocess.run(
            ["ffmpeg", "-y", "-i", mp3_file,
             "-ar", "24000", "-ac", "1", "-f", "wav", wav_file],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    def generate_wav_bytes(self, text):
        """Generate TTS audio and return raw WAV bytes — used by the web server."""
        mp3_file = tempfile.mktemp(suffix=".mp3")
        wav_file = tempfile.mktemp(suffix=".wav")
        try:
            self._generate_mp3(text, mp3_file)
            self._mp3_to_wav(mp3_file, wav_file)
            with open(wav_file, "rb") as f:
                return f.read()
        finally:
            if os.path.exists(mp3_file): os.unlink(mp3_file)
            if os.path.exists(wav_file): os.unlink(wav_file)

    def speak(self, text):
        """Play audio through local speakers — used by terminal mode (main.py)."""
        mp3_file = tempfile.mktemp(suffix=".mp3")
        wav_file = tempfile.mktemp(suffix=".wav")
        try:
            self._generate_mp3(text, mp3_file)
            self._mp3_to_wav(mp3_file, wav_file)
            self._play_wav(wav_file)
        finally:
            if os.path.exists(mp3_file): os.unlink(mp3_file)
            if os.path.exists(wav_file): os.unlink(wav_file)

    def speak_streamed(self, token_stream):
        """Speak sentence-by-sentence as tokens arrive — terminal mode only."""
        buffer    = ""
        full_text = ""
        for token in token_stream:
            buffer    += token
            full_text += token
            while True:
                idx = -1
                for i, ch in enumerate(buffer):
                    if ch in ".!?" and i + 1 < len(buffer) and buffer[i + 1] == " ":
                        idx = i
                        break
                if idx == -1:
                    break
                sentence = buffer[:idx + 1].strip()
                buffer   = buffer[idx + 1:].lstrip()
                if len(sentence) > 4:
                    self.speak(sentence)
        remainder = buffer.strip()
        if len(remainder) > 4:
            self.speak(remainder)
        return full_text

    def _play_wav(self, wav_file):
        wf = wave.open(wav_file, "rb")
        p  = pyaudio.PyAudio()
        try:
            stream = p.open(
                format=p.get_format_from_width(wf.getsampwidth()),
                channels=wf.getnchannels(),
                rate=wf.getframerate(),
                output=True,
            )
            try:
                data = wf.readframes(1024)
                while data:
                    stream.write(data)
                    data = wf.readframes(1024)
            finally:
                stream.stop_stream()
                stream.close()
        finally:
            p.terminate()
            wf.close()