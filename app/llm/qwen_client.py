"""Ollama chat client for the configured Qwen model."""
import re
import requests
from config import (
    OLLAMA_BASE_URL, OLLAMA_MODEL, OLLAMA_TEMPERATURE, OLLAMA_NUM_CTX,
    OLLAMA_NUM_PREDICT, OLLAMA_REPEAT_PENALTY, OLLAMA_DISABLE_THINKING,
)


def chat(messages):
    response = requests.post(
        f"{OLLAMA_BASE_URL.rstrip('/')}/api/chat",
        json={
            "model": OLLAMA_MODEL,
            "messages": messages,
            "stream": False,
            "think": not OLLAMA_DISABLE_THINKING,
            "options": {
                "temperature": OLLAMA_TEMPERATURE,
                "num_ctx": OLLAMA_NUM_CTX,
                "num_predict": OLLAMA_NUM_PREDICT,
                "repeat_penalty": OLLAMA_REPEAT_PENALTY,
            },
        },
        timeout=300,
    )
    response.raise_for_status()
    content = response.json()["message"]["content"]
    content = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL | re.IGNORECASE).strip()
    return content
