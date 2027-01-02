"""Merkt Pushnachrichten vor, bis die Website veröffentlicht ist (briefing.push sendet sie)."""
from __future__ import annotations

import json
from pathlib import Path

OUTBOX = Path("outbox.json")


def load() -> list[dict]:
    return json.loads(OUTBOX.read_text(encoding="utf-8")) if OUTBOX.exists() else []


def add(msg: dict) -> None:
    OUTBOX.write_text(json.dumps(load() + [msg], ensure_ascii=False, indent=1), encoding="utf-8")
