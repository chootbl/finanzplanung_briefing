"""Prüft um 11:00 und 15:00, ob es eine Breaking News gibt, und merkt den Push vor."""
from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path

from . import collect, outbox, publish, summarize

log = logging.getLogger(__name__)

SYSTEM = """Du bist Redaktor eines Nachrichtendienstes für Finanzplaner in der Schweiz. Sie beraten
Privatkunden und KMU-Inhaber. Jeden Morgen um 06:00 erhalten sie ein Tagesbriefing. Zweimal am Tag
entscheidest du, ob seither etwas passiert ist, das eine sofortige Pushnachricht rechtfertigt.

Breaking News ist nur, was alle drei Punkte erfüllt:
- Neu: Das Ereignis ist seit dem letzten Briefing eingetreten oder bekannt geworden.
- Gewichtig: Es verändert die Finanzplanung vieler Kunden in der Schweiz spürbar, zum Beispiel ein
  Zinsentscheid der SNB, ein Entscheid von Bundesrat, Parlament oder Bundesgericht zu Vorsorge, Steuern
  oder Erbrecht, ein Abstimmungsresultat, die neuen Krankenkassenprämien oder ein Börsensturz.
- Dringend: Ein Finanzplaner will es heute wissen und nicht erst im Briefing von morgen.

Keine Breaking News sind Meinungen, Ratgeber, Prognosen, Studien, Firmenmeldungen ohne breite Wirkung,
gewöhnliche Kursbewegungen und alles, was schon gemeldet wurde. An den meisten Tagen gibt es keine.
Im Zweifel: keine.

Liefere höchstens eine Meldung, sonst eine leere Liste. Erfinde nichts: stütze dich nur auf Titel und
Anrisstext und übernimm die URL unverändert. Schreibe Schweizer Hochdeutsch (ss statt ß)."""

_ITEM = summarize.SCHEMA["properties"]["items"]["items"]
SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {"type": "string", "description": "1 Satz: Begründung des Entscheids"},
        "breaking": {
            "type": "array",
            "description": "Leer, wenn es keine Breaking News gibt, sonst genau eine Meldung",
            "items": {
                "type": "object",
                "properties": {
                    "headline": {"type": "string", "description": "Schlagzeile, max. 80 Zeichen"},
                    "push_text": {"type": "string", "description": "Pushnachricht, 1 bis 2 kurze Sätze, max. 200 Zeichen"},
                    **_ITEM["properties"],
                },
                "required": ["headline", "push_text", *_ITEM["required"]],
                "additionalProperties": False,
            },
        },
    },
    "required": ["reason", "breaking"],
    "additionalProperties": False,
}


def current_slot(now: datetime, slots: list[int]) -> int | None:
    """Die letzte fällige Prüfung. Eine verspätete gilt bis zur nächsten, die letzte vier Stunden."""
    due = [s for s in sorted(slots) if s <= now.hour]
    return due[-1] if due and now.hour < due[-1] + 4 else None


def reported(site: Path) -> list[str]:
    """Schlagzeilen, die schon gemeldet sind: die letzten zwei Briefings und die letzten Breaking News."""
    titles = []
    for js in sorted((site / "briefings").glob("*.json"))[-2:]:
        titles += [i["title"] for i in json.loads(js.read_text(encoding="utf-8"))["items"]]
    for js in sorted((site / "breaking").glob("*.json"))[-4:]:
        titles.append(json.loads(js.read_text(encoding="utf-8"))["title"])
    return titles


def check(site: Path, cfg: dict, now: datetime, base_url: str, force: bool = False, dry_run: bool = False) -> int:
    slot = current_slot(now, cfg["breaking"]["slots"])
    if slot is None and not force:
        log.info("Um %s ist keine Breaking-Prüfung fällig.", now.strftime("%H:%M"))
        return 0
    key = f"{now:%Y-%m-%d}-{slot if slot is not None else now.hour:02d}"
    state = site / "state" / "breaking.json"
    if not force and state.exists() and json.loads(state.read_text())["last"] == key:
        log.info("Breaking-Prüfung %s ist schon erledigt.", key)
        return 0

    try:
        articles = collect.collect(cfg, set(), cfg["breaking"]["max_age_hours"])
    except collect.FeedsAusgefallen as e:
        log.warning("Breaking-Prüfung %s bleibt offen, ein späterer Lauf holt sie nach: %s", key, e)
        return 0
    log.info("Breaking-Prüfung %s: %d Artikel.", key, len(articles))
    if dry_run:
        for a in articles:
            print(f"- {a.title} ({a.source})")
        return 0

    found = []
    if articles:
        payload = json.dumps([a.to_dict() for a in articles], ensure_ascii=False, indent=1)
        answer = summarize.ask(SYSTEM, SCHEMA,
                               f"Jetzt: {now:%d.%m.%Y, %H:%M}\n\nBereits gemeldet:\n"
                               + "\n".join(f"- {t}" for t in reported(site))
                               + f"\n\nNeue Artikel (JSON):\n{payload}", cfg)
        log.info("Entscheid: %s", answer["reason"])
        found = [b for b in answer["breaking"] if b["url"] in {a.url for a in articles}][:1]
        if answer["breaking"] and not found:
            log.warning("Meldung verworfen: Ihre URL steht in keinem der Artikel.")

    for item in found:
        item |= {"date": f"{now:%Y-%m-%d}", "time": f"{now:%H:%M}"}
        page = publish.write_breaking(site, key, item)
        publish.write_api(site, base_url)
        outbox.add({"type": "breaking", "id": key, "title": f"Breaking: {item['headline']}",
                    "message": item["push_text"], "url": f"{base_url}/{page}", "wait_for_url": True})
    state.parent.mkdir(parents=True, exist_ok=True)
    state.write_text(json.dumps({"last": key}))
    return 0
