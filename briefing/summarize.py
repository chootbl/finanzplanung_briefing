"""Erstellt mit Claude das Briefing: Pushtext, Artikelliste und Podcast-Skript."""
from __future__ import annotations

import json
import logging

import anthropic

log = logging.getLogger(__name__)

SYSTEM = """Du bist Redaktor eines täglichen Briefings für einen Finanzplaner in der Schweiz.
Er berät Privatkunden und KMU-Inhaber holistisch und kundenzentriert: Er schaut nicht nur
auf einzelne Produkte, sondern auf die ganze Lebens- und Unternehmenssituation seiner Kunden
(Familie, Gesundheit, Wohnen, Arbeit, Betrieb, Vermögen, Vorsorge, Steuern, Nachlass, Nachfolge).

Aus den gelieferten Meldungen wählst du die 6 bis 8 relevantesten für diese Beratung aus:
- Etwa die Hälfte klassische Finanzplanungsthemen (Vorsorge, Steuern, Vermögen, Erb- und
  Güterrecht, Nachfolge, KMU-Finanzen).
- Die andere Hälfte Themen, die nur indirekt mit Finanzen zu tun haben, aber die Finanzplanung
  der Kunden verändern (z.B. Krankenkassenprämien, Pflege, Scheidung und Familie, Mieten und
  Hypotheken, Löhne und Arbeitsmarkt, Konjunktur, Zölle, Abstimmungen und Gesetzesvorlagen).
- Achte auf Vielfalt: höchstens zwei Meldungen zum gleichen Thema.
- Bevorzuge Neuerungen mit praktischer Wirkung (Gesetze, Abstimmungen, Zinsen, Prämien,
  Urteile, Fristen, Zahlen) vor Meinungsbeiträgen. Fasse Doppelmeldungen zusammen.

Übersetze jede Meldung in die Sicht der Kunden: Was ändert sich für einen Privatkunden oder
einen KMU-Inhaber, und welche Frage sollte der Finanzplaner im Kundengespräch stellen?
Erfinde nichts: stütze dich nur auf Titel und Anrisstext. Schreibe Schweizer Hochdeutsch
(ss statt ß)."""

SCHEMA = {
    "type": "object",
    "properties": {
        "headline": {"type": "string", "description": "Schlagzeile des Tages, max. 80 Zeichen"},
        "push_text": {"type": "string", "description": "Pushnachricht, 2 bis 3 kurze Sätze, max. 300 Zeichen"},
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "topic": {"type": "string"},
                    "title": {"type": "string"},
                    "summary": {"type": "string", "description": "2 bis 3 Sätze"},
                    "target_group": {"type": "string", "enum": ["Privatkunden", "KMU-Inhaber", "beide"]},
                    "why_it_matters": {"type": "string", "description": "1 bis 2 Sätze: Was bedeutet das für die Kunden und welche Frage gehört ins Kundengespräch?"},
                    "url": {"type": "string"},
                    "source": {"type": "string"},
                },
                "required": ["topic", "title", "summary", "target_group", "why_it_matters", "url", "source"],
                "additionalProperties": False,
            },
        },
        "podcast_script": {
            "type": "string",
            "description": "Sprechtext für einen Podcast von 4 bis 6 Minuten (600 bis 900 Wörter), "
                           "natürlich gesprochen, ohne Aufzählungszeichen, URLs oder Markdown. "
                           "Ohne Begrüssung und ohne Datum (ein festes Intro wird automatisch "
                           "vorangestellt): direkt mit dem ersten Thema beginnen. Bei jedem Thema sagen, "
                           "was es für Privatkunden oder KMU-Inhaber bedeutet. Kurzer Abschluss.",
        },
    },
    "required": ["headline", "push_text", "items", "podcast_script"],
    "additionalProperties": False,
}


def ask(system: str, schema: dict, content: str, cfg: dict) -> dict:
    """Fragt Claude und liefert die Antwort als JSON nach dem Schema."""
    client = anthropic.Anthropic()
    msg = client.beta.messages.create(
        model=cfg["llm"]["model"],
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={"effort": cfg["llm"].get("effort", "low"),
                       "format": {"type": "json_schema", "schema": schema}},
        system=system,
        messages=[{"role": "user", "content": content}],
    )
    if msg.stop_reason == "refusal":
        raise RuntimeError("Claude hat die Anfrage abgelehnt.")
    if msg.stop_reason == "max_tokens":
        raise RuntimeError("Antwort abgeschnitten (max_tokens).")
    text = "".join(b.text for b in msg.content if b.type == "text")
    log.info("Claude: %s Input-, %s Output-Tokens", msg.usage.input_tokens, msg.usage.output_tokens)
    return json.loads(text)


def summarize(articles: list[dict], date_str: str, cfg: dict) -> dict:
    payload = json.dumps(articles, ensure_ascii=False, indent=1)
    return ask(SYSTEM, SCHEMA,
               f"Datum: {date_str}\n\nMeldungen der letzten 36 Stunden (JSON):\n{payload}", cfg)
