from config import PERSONAS, DEFAULT_PERSONA, OLLAMA_MODEL, OLLAMA_URL
from stt import SpeechToText
from llm import LLMChat
from tts import TextToSpeech


def detect_switch(user_text):
    """Returns a persona key if the user asked to switch, else None."""
    text_lower = user_text.lower()

    triggers = ["switch to", "change to", "talk to", "let's switch to"]
    if not any(t in text_lower for t in triggers):
        return None

    for key, p in PERSONAS.items():
        name_parts = p["name"].lower().split()
        if any(part in text_lower for part in name_parts):
            return key

    return None


def switch_persona(persona_key, llm, tts):
    """Resets LLM + TTS to the new persona, speaks an intro. Returns new persona dict."""
    persona = PERSONAS[persona_key]
    llm.reset(system_prompt=persona["system_prompt"])
    tts.set_persona(persona_key)

    intro = f"Hello! I am {persona['name']}. What shall we explore together?"
    print(f"\n[Switched to {persona['name']}]")
    print(f"{persona['name']}: {intro}")
    tts.speak(intro)

    return persona


def main():
    current_key = DEFAULT_PERSONA
    persona     = PERSONAS[current_key]

    print("=" * 50)
    print("  Voice AI Tutor — Multi-Persona Edition")
    print(f"  Starting persona : {persona['name']}")
    print(f"  Available        : {', '.join(p['name'] for p in PERSONAS.values())}")
    print("  Say 'switch to [name]' to change persona.")
    print("  Say 'goodbye' to exit.")
    print("=" * 50)

    stt = SpeechToText()
    llm = LLMChat(
        model=OLLAMA_MODEL,
        system_prompt=persona["system_prompt"],
        url=OLLAMA_URL,
    )
    tts = TextToSpeech()

    greeting = f"Hello! I am {persona['name']}. What would you like to explore today?"
    print(f"\n{persona['name']}: {greeting}")
    tts.speak(greeting)

    while True:
        audio_file = stt.record_audio()
        user_text  = stt.transcribe(audio_file)

        if not user_text:
            continue

        print(f"\nYou: {user_text}")

        if "goodbye" in user_text.lower():
            farewell = "Goodbye! It was a pleasure teaching you today."
            print(f"\n{persona['name']}: {farewell}")
            tts.speak(farewell)
            break

        new_key = detect_switch(user_text)
        if new_key and new_key != current_key:
            current_key = new_key
            persona = switch_persona(current_key, llm, tts)
            continue

        response = tts.speak_streamed(llm.chat_stream(user_text))
        print(f"\n{persona['name']}: {response}")


if __name__ == "__main__":
    main()