# 🎓 Local Voice Conversation AI Tutor

A fully offline, multi-persona voice AI tutoring system. Speak to Einstein, Curie, or Feynman and get spoken responses — everything runs locally on your machine, no cloud AI APIs.

---

## ✨ Features

- 🎙️ **Voice-to-voice conversation** — speak naturally, get spoken responses back
- 🧠 **Fully local and offline** — Whisper STT + Ollama LLM, no external AI APIs
- 👤 **Multi-persona system** — switch between Einstein, Curie, and Feynman mid-conversation by voice
- 🔇 **Voice activity detection** — automatically detects when you stop speaking, no button press needed
- ⚡ **Streaming responses** — LLM streams tokens sentence by sentence so first audio plays in ~2–3 seconds instead of waiting for the full response
- 🎓 **Socratic teaching style** — personas guide you to discover answers rather than just telling you

---

## 🏗️ Pipeline

Microphone
│
▼
[PyAudio + VAD]          Records audio, stops on 2s silence
│
▼
[OpenAI Whisper]         Speech-to-text, runs locally on CPU/CUDA
│
▼
[Ollama — LLaMA 3.1 8B]  Streams tokens as the persona
│
▼
[edge-tts]               Converts each sentence to speech as it arrives
│
▼
Speaker

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Speech-to-Text | OpenAI Whisper (`base.en`) |
| LLM | Ollama — LLaMA 3.1 8B (local) |
| Text-to-Speech | Microsoft edge-tts |
| Audio I/O | PyAudio + ffmpeg |
| GPU Acceleration | PyTorch (CUDA if available, CPU fallback) |

---

## 📋 Prerequisites

- Python 3.10+
- [Ollama](https://ollama.ai) installed and running
- [ffmpeg](https://ffmpeg.org/download.html) installed and in your PATH
- A working microphone

**Pull the LLM model before running:**
```bash
ollama pull llama3.1:8b
```

---

## 🚀 Installation

```bash
# 1. Clone the repo
git clone https://github.com/RdjFan44/voice-ai-tutor.git
cd voice-ai-tutor

# 2. Create and activate virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

> **CUDA (optional):** `torch` installs CPU-only by default. For GPU-accelerated Whisper:
> ```bash
> pip install torch --index-url https://download.pytorch.org/whl/cu121
> ```

---

## 🎮 Usage

```bash
python main.py
```

| Action | How |
|---|---|
| Speak to the tutor | Just talk — VAD detects your voice automatically |
| Send your message | Stay silent for 2 seconds |
| Switch persona | Say *"switch to Feynman"* / *"switch to Curie"* etc. |
| Exit | Say *"goodbye"* |

---

## 👤 Personas

| Persona | Voice | Teaching Style |
|---|---|---|
| **Albert Einstein** | `de-DE-ConradNeural` (German accent) | Warm, thought experiments, Socratic questions, "Wunderbar!" |
| **Marie Curie** | `en-US-JennyNeural` | Precise, shares personal struggles, treats problems like detective work |
| **Richard Feynman** | `en-US-GuyNeural` | Fast, irreverent, "if you can't explain it simply, you don't understand it yet" |

All personas use the Socratic method — they ask you questions to guide your thinking rather than just giving answers.

---

## 📁 Project Structure

voice-ai-tutor/
├── main.py          # Entry point — conversation loop and persona switching
├── config.py        # Persona definitions, model settings, audio config
├── stt.py           # Speech-to-text with voice activity detection (Whisper)
├── tts.py           # Text-to-speech with sentence-level streaming (edge-tts)
├── llm.py           # LLM chat and token streaming (Ollama)
└── requirements.txt

---

## ⚙️ Configuration

All tunable settings are in `config.py`:

```python
WHISPER_MODEL     = "base.en"       # tiny.en / base.en / small.en
OLLAMA_MODEL      = "llama3.1:8b"   # any model you have pulled
SILENCE_THRESHOLD = 600             # raise if VAD triggers too easily in noisy rooms
```

---

## 📄 License

MIT