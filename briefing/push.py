"""Sendet die vorgemerkten Pushnachrichten: python -m briefing.push

Läuft nach dem Veröffentlichen, damit ein Tipp auf die Nachricht nie ins Leere führt."""
from __future__ import annotations

import logging
import sys
import time
from datetime import datetime

import requests

from . import notify, outbox

log = logging.getLogger("push")


def wait_for_url(url: str, timeout: int = 300) -> None:
    """Wartet, bis GitHub Pages die neue Seite ausliefert."""
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        try:
            if requests.head(url, params={"t": time.time_ns()}, timeout=10).ok:
                return
        except requests.RequestException as e:
            log.info("Seite noch nicht erreichbar: %s", e)
        time.sleep(5)
    log.warning("%s ist nach %d s nicht online, sende trotzdem.", url, timeout)


def wait_until(iso: str) -> None:
    when = datetime.fromisoformat(iso)
    seconds = (when - datetime.now(when.tzinfo)).total_seconds()
    if seconds > 0:
        log.info("Warte %.0f s bis %s.", seconds, when.strftime("%H:%M"))
        time.sleep(seconds)


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    failed = False
    for msg in outbox.load():
        if msg.get("wait_for_url"):
            wait_for_url(msg["url"])
        if msg.get("not_before"):
            wait_until(msg["not_before"])
        for send in (notify.app, notify.ntfy):
            try:
                send(msg)
            except Exception as e:  # fällt ein Weg aus, soll der andere trotzdem senden
                log.error("Push über %s fehlgeschlagen: %s", send.__name__, e)
                failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
