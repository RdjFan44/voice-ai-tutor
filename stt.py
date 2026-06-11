import whisper
import torch
import numpy as np
import pyaudio
import wave
import tempfile
import os
import time

from config import WHISPER_MODEL, SAMPLE_RATE, CHANNELS, CHUNK, SILENCE_THRESHOLD

# Whisper hallucinates these strings on near-silence — filter them out
WHISPER_HALLUCINATIONS = {
    "", "you", "you.", "thank you", "thank you.", "thanks", "thanks.",
    "bye", "goodbye", ".", "..", "...", " ", "you're welcome", "welcome"
}


class SpeechToText:
    def __init__(self, model_name=WHISPER_MODEL):
        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Loading Whisper model '{model_name}' on {device}...")
        self.model = whisper.load_model(model_name, device=device)
        print("Whisper model loaded successfully.")

    def record_audio(self):
        # Let TTS speaker output fully dissipate before opening mic
        time.sleep(0.5)

        p = pyaudio.PyAudio()
        stream = p.open(
            format=pyaudio.paInt16,
            channels=CHANNELS,
            rate=SAMPLE_RATE,
            input=True,
            frames_per_buffer=CHUNK,
        )

        print("\nListening... (waiting for you to speak)")

        frames           = []
        pre_roll         = []   # small buffer kept before speech starts (captures word beginnings)
        PRE_ROLL_SIZE    = 8

        speech_started   = False
        silence_count    = 0
        speech_confirm   = []   # must see sustained speech before we start recording

        # Need ~200ms of continuous sound to confirm speech has started (avoids mic pops)
        SPEECH_START_FRAMES = int(SAMPLE_RATE / CHUNK * 0.2)
        # Need ~2s of continuous silence to consider the user done speaking
        SILENCE_END_FRAMES  = int(SAMPLE_RATE / CHUNK * 2.0)

        try:
            while True:
                data       = stream.read(CHUNK, exception_on_overflow=False)
                audio_data = np.frombuffer(data, dtype=np.int16)
                amplitude  = np.abs(audio_data).mean()

                if not speech_started:
                    # Keep a rolling pre-roll so we don't clip the start of words
                    pre_roll.append(data)
                    if len(pre_roll) > PRE_ROLL_SIZE:
                        pre_roll.pop(0)

                    if amplitude > SILENCE_THRESHOLD:
                        speech_confirm.append(data)
                        if len(speech_confirm) >= SPEECH_START_FRAMES:
                            # Real speech confirmed — start recording
                            speech_started = True
                            frames         = pre_roll.copy() + speech_confirm
                            silence_count  = 0
                            print("(Recording...)")
                    else:
                        # Reset — was just a noise spike, not real speech
                        speech_confirm = []

                else:
                    frames.append(data)
                    if amplitude < SILENCE_THRESHOLD:
                        silence_count += 1
                        if silence_count >= SILENCE_END_FRAMES:
                            break   # user stopped speaking
                    else:
                        silence_count = 0  # still talking, reset silence counter

        except KeyboardInterrupt:
            pass
        finally:
            stream.stop_stream()
            stream.close()
            p.terminate()

        # If speech never started or clip is too short, discard
        if not speech_started or len(frames) < int(SAMPLE_RATE / CHUNK * 0.5):
            return None

        fd, temp_path = tempfile.mkstemp(suffix=".wav")
        os.close(fd)

        wf = wave.open(temp_path, "wb")
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(b"".join(frames))
        wf.close()

        return temp_path

    def transcribe(self, audio_file):
        if audio_file is None:
            return ""

        result = self.model.transcribe(audio_file, language="en")
        os.unlink(audio_file)
        text = result["text"].strip()

        # Filter Whisper hallucinations
        if text.lower().rstrip(".!?, ") in WHISPER_HALLUCINATIONS or len(text) < 3:
            print("(No speech detected, listening again...)")
            return ""

        return text