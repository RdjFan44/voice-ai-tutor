import urllib.request
import json

from config import OLLAMA_MODEL, OLLAMA_URL


class LLMChat:
    def __init__(self, model=OLLAMA_MODEL, system_prompt="", url=OLLAMA_URL):
        self.model    = model
        self.url      = url
        self.messages = [{"role": "system", "content": system_prompt}]

    def chat(self, user_message):
        self.messages.append({"role": "user", "content": user_message})

        payload = json.dumps({
            "model": self.model,
            "messages": self.messages,
            "stream": False,
        }).encode("utf-8")

        req = urllib.request.Request(
            self.url,
            data=payload,
            headers={"Content-Type": "application/json"},
        )

        try:
            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode("utf-8"))
        except Exception as e:
            print(f"Error communicating with Ollama: {e}")
            return "I seem to be having trouble thinking right now. Could you repeat that?"

        assistant_message = result["message"]["content"]
        self.messages.append({"role": "assistant", "content": assistant_message})
        return assistant_message

    def chat_stream(self, user_message):
        """Yields tokens as they arrive from Ollama. Saves full reply to history when done."""
        self.messages.append({"role": "user", "content": user_message})

        payload = json.dumps({
            "model": self.model,
            "messages": self.messages,
            "stream": True,
        }).encode("utf-8")

        req = urllib.request.Request(
            self.url,
            data=payload,
            headers={"Content-Type": "application/json"},
        )

        full_response = ""
        try:
            with urllib.request.urlopen(req) as response:
                for line in response:
                    if not line.strip():
                        continue
                    chunk = json.loads(line.decode("utf-8"))
                    token = chunk.get("message", {}).get("content", "")
                    if token:
                        full_response += token
                        yield token
                    if chunk.get("done"):
                        break
        except Exception as e:
            print(f"Streaming error: {e}")
            yield "I seem to be having trouble thinking right now."

        self.messages.append({"role": "assistant", "content": full_response})

    def reset(self, system_prompt=None):
        if system_prompt:
            self.messages = [{"role": "system", "content": system_prompt}]
        else:
            self.messages = [self.messages[0]]