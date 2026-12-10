"""Text-to-Speech: Edge-TTS (gratis) oder OpenAI."""
from __future__ import annotations

import asyncio
import os
from pathlib import Path


def synthesize(text: str, out: Path, cfg: dict) -> None:
    provider = os.environ.get("TTS_PROVIDER") or cfg["tts"]["provider"]
    if provider == "openai":
        _openai(text, out, cfg["tts"]["openai_voice"])
    else:
        _edge(text, out, cfg["tts"]["edge_voice"])


def _edge(text: str, out: Path, voice: str) -> None:
    import edge_tts
    asyncio.run(edge_tts.Communicate(text, voice, rate="+5%").save(str(out)))


def _openai(text: str, out: Path, voice: str) -> None:
    import requests  # nur für diesen Fall nötig
    r = requests.post(
        "https://api.openai.com/v1/audio/speech",
        headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
        json={"model": "gpt-4o-mini-tts", "voice": voice, "input": text,
              "instructions": "Ruhige, klare Nachrichtenstimme, Schweizer Hochdeutsch.",
              "response_format": "mp3"},
        timeout=300,
    )
    r.raise_for_status()
    out.write_bytes(r.content)
