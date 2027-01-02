"""Pushnachrichten an die iOS-App (Firebase Cloud Messaging)."""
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


def app(msg: dict, nur_pruefen: bool = False) -> None:
    """Mit nur_pruefen kontrolliert Firebase Zugang und Nachricht, verschickt aber nichts."""
    raw = os.environ.get("FCM_SERVICE_ACCOUNT")
    if not raw:
        if nur_pruefen:
            raise RuntimeError("FCM_SERVICE_ACCOUNT fehlt.")
        log.warning("FCM_SERVICE_ACCOUNT fehlt, kein Push an die iOS-App.")
        return
    from google.auth.transport.requests import Request
    from google.oauth2 import service_account

    info = json.loads(raw)
    cred = service_account.Credentials.from_service_account_info(info, scopes=[FCM_SCOPE])
    cred.refresh(Request())
    r = requests.post(f"https://fcm.googleapis.com/v1/projects/{info['project_id']}/messages:send",
                      json={**fcm_message(msg), "validate_only": nur_pruefen}, headers={"Authorization": f"Bearer {cred.token}"}, timeout=30)
    if not r.ok:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
    if nur_pruefen:
        log.info("Push-Zugang in Ordnung, nichts verschickt.")
    else:
        log.info("Push an die App gesendet (Thema %s).", msg["type"])
