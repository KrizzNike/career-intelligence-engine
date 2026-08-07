"""Small Ollama gateway with a deterministic offline fallback."""
from __future__ import annotations

import json
from dataclasses import dataclass
from urllib.error import URLError
from urllib.request import Request, urlopen

from src.config import get_env


@dataclass(frozen=True)
class Generation:
    text: str
    provider: str
    grounded: bool


def generate(prompt: str, fallback: str) -> Generation:
    """Call a local Ollama instance; return the verified fallback if unavailable."""
    host = get_env("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
    payload = json.dumps({"model": get_env("OLLAMA_MODEL", "llama3.1"), "prompt": prompt, "stream": False}).encode()
    request = Request(f"{host}/api/generate", data=payload, headers={"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=2) as response:  # nosec B310: local configurable endpoint
            body = json.loads(response.read().decode())
        answer = str(body.get("response", "")).strip()
        if answer:
            return Generation(answer, "ollama", True)
    except (URLError, TimeoutError, ValueError, OSError):
        pass
    return Generation(fallback, "deterministic", True)
