import requests
import os

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")


def generate_llm_response(prompt: str) -> str:
    """
    Send a prompt to Ollama and return generated text.
    """
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False
    }

    try:
        response = requests.post(f"{OLLAMA_URL}/api/generate", json=payload)
        response.raise_for_status()

        data = response.json()

        return data.get("response", "").strip()

    except Exception as e:
        return f"[Error contacting Ollama] {str(e)}"
