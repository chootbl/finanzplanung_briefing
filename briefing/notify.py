"""Pushnachrichten: an die iOS-App (Firebase Cloud Messaging) und an ntfy.sh."""
from __future__ import annotations

import json
import logging
import os

import requests

log = logging.getLogger(__name__)
FCM_SCOPE = "https://www.googleapis.com/auth/firebase.messaging"


def fcm_message(msg: dict) -> dict:
    """Baut die Nachricht an alle Geräte, die das Thema «briefing» oder «breaking» abonniert haben."""
    data = {"type": msg["type"]}
    if msg.get("id"):
        data["id"] = msg["id"]
    return {"message": {
        "topic": msg["type"],
        "notification": {"title": msg["title"], "body": msg["message"]},
        "data": data,
        "apns": {"headers": {"apns-priority": "10"},
                 "payload": {"aps": {"sound": "default", "thread-id": msg["type"]}}},
    }}


def app(msg: dict) -> None:
    raw = os.environ.get("FCM_SERVICE_ACCOUNT")
    if not raw:
        log.warning("FCM_SERVICE_ACCOUNT fehlt, kein Push an die iOS-App.")
        return
    from google.auth.transport.requests import Request
    from google.oauth2 import service_account

    info = json.loads(raw)
    cred = service_account.Credentials.from_service_account_info(info, scopes=[FCM_SCOPE])
    cred.refresh(Request())
    r = requests.post(f"https://fcm.googleapis.com/v1/projects/{info['project_id']}/messages:send",
                      json=fcm_message(msg), headers={"Authorization": f"Bearer {cred.token}"}, timeout=30)
    if not r.ok:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
    log.info("Push an die App gesendet (Thema %s).", msg["type"])


def ntfy(msg: dict) -> None:
    topic = os.environ.get("NTFY_TOPIC")
    if not topic:
        log.warning("NTFY_TOPIC fehlt, keine Pushnachricht über ntfy gesendet.")
        return
    actions = [{"action": "view", "label": "Lesen", "url": msg["url"]}]
    if msg.get("audio"):
        actions.append({"action": "view", "label": "Anhören", "url": msg["audio"]})
    body = {"topic": topic, "title": msg["title"], "message": msg["message"], "click": msg["url"],
            "actions": actions, "tags": ["chart_with_upwards_trend"]}
    headers = {}
    if os.environ.get("NTFY_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['NTFY_TOKEN']}"
    r = requests.post(os.environ.get("NTFY_SERVER", "https://ntfy.sh").rstrip("/"),
                      json=body, headers=headers, timeout=30)
    r.raise_for_status()
    log.info("Push über ntfy gesendet.")
