"""Pushnachricht über ntfy.sh (App für iOS/Android, gratis)."""
from __future__ import annotations

import json
import logging
import os
import urllib.request

log = logging.getLogger(__name__)


def push(title: str, message: str, click_url: str, audio_url: str | None) -> None:
    topic = os.environ.get("NTFY_TOPIC")
    if not topic:
        log.warning("NTFY_TOPIC fehlt, keine Pushnachricht gesendet.")
        return
    server = os.environ.get("NTFY_SERVER", "https://ntfy.sh").rstrip("/")
    actions = [{"action": "view", "label": "Briefing lesen", "url": click_url}]
    if audio_url:
        actions.append({"action": "view", "label": "Anhören", "url": audio_url})
    body = {"topic": topic, "title": title, "message": message, "click": click_url,
            "actions": actions, "tags": ["chart_with_upwards_trend"]}
    headers = {"Content-Type": "application/json"}
    if os.environ.get("NTFY_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['NTFY_TOKEN']}"
    req = urllib.request.Request(server, data=json.dumps(body).encode(), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        log.info("Push gesendet (HTTP %s)", r.status)
