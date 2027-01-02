"""Einstiegspunkt: python -m briefing.run [--site site] [--dry-run] [--check-feeds] [--force] [--breaking] [--rebuild]"""
from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

from . import breaking, collect, outbox, publish, summarize, tts

log = logging.getLogger("briefing")
TZ = ZoneInfo("Europe/Zurich")
TAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
          "September", "Oktober", "November", "Dezember"]


INTRO = ("Herzlich willkommen zur Finanzminze, dem täglichen Briefing zur holistischen und kundenzentrierten "
         "Finanzplanung für Privatkunden und KMU-Inhaber. "
         "Heute ist der {datum}. Dieser Podcast wurde von Chris mit KI-Unterstützung erstellt. "
         "Es wird keine Garantie zur Korrektheit des Inhaltes übernommen.")


def datum_de(d: datetime) -> str:
    return f"{TAGE[d.weekday()]}, {d.day}. {MONATE[d.month - 1]} {d.year}"


def push_time(now: datetime) -> str:
    """Der Push geht nie vor 06:00 raus, auch wenn das Briefing früher fertig ist."""
    return now.replace(hour=6, minute=0, second=0, microsecond=0).isoformat()


def load_seen(site: Path) -> dict:
    f = site / "state" / "seen.json"
    return json.loads(f.read_text()) if f.exists() else {}


def save_seen(site: Path, seen: dict, today: str) -> None:
    # Einträge älter als 30 Tage vergessen
    cutoff = sorted({d for d in seen.values()} | {today})[-30:][0]
    seen = {k: d for k, d in seen.items() if d >= cutoff}
    (site / "state").mkdir(parents=True, exist_ok=True)
    (site / "state" / "seen.json").write_text(json.dumps(seen))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--site", default="site", help="Ordner der Website (gh-pages)")
    ap.add_argument("--dry-run", action="store_true", help="nur sammeln, kein LLM/TTS/Push")
    ap.add_argument("--check-feeds", action="store_true")
    ap.add_argument("--force", action="store_true", help="auch laufen, wenn heute schon erledigt")
    ap.add_argument("--breaking", action="store_true", help="nur auf Breaking News prüfen (11:00 und 15:00)")
    ap.add_argument("--rebuild", action="store_true", help="nur Website und App-Daten neu schreiben")
    ap.add_argument("--no-audio", action="store_true")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    if args.check_feeds:
        return 0 if collect.check_feeds(cfg) else 1

    site = Path(args.site)
    site.mkdir(parents=True, exist_ok=True)
    now = datetime.now(TZ)
    today = now.strftime("%Y-%m-%d")

    labels = {k: t["label"] for k, t in cfg["topics"].items()}
    base_url = os.environ.get("SITE_URL", "").rstrip("/")
    publish.rebuild_all(site, labels, cfg["podcast"], base_url)
    if args.rebuild:
        return 0
    if args.breaking:
        return breaking.check(site, cfg, now, base_url, force=args.force, dry_run=args.dry_run)

    if not args.force and (site / "briefings" / f"{today}.json").exists():
        log.info("Briefing für %s existiert bereits, nichts zu tun.", today)
        return 0
    if not args.force and (now.hour, now.minute) < (5, 30):  # der Push wartet ab 05:30 bis 06:00
        log.info("Lauf vor 05:30 Schweizer Zeit (%s), übersprungen.", now.strftime("%H:%M"))
        return 0

    seen = load_seen(site)
    try:
        articles = collect.collect(cfg, set(seen))
    except collect.FeedsAusgefallen as e:  # als Fehler beenden, damit es auffällt; spätere Läufe versuchen es erneut
        log.error("Kein Briefing: %s", e)
        return 1
    log.info("%d neue, relevante Artikel gefunden.", len(articles))
    if args.dry_run:
        for a in articles:
            print(f"- [{','.join(a.topics)}] {a.title} ({a.source})")
        return 0
    if not articles:
        outbox.add({"type": "briefing", "title": "Tagesbriefing",
                    "message": "Heute gibt es keine neuen Meldungen zu Ihren Themen.",
                    "url": base_url, "not_before": push_time(now)})
        return 0

    data = summarize.summarize([a.to_dict() for a in articles], datum_de(now), cfg)

    intro = INTRO.format(datum=f"{now.day}. {MONATE[now.month - 1]} {now.year}")
    data["podcast_script"] = intro + "\n\n" + data["podcast_script"]

    audio_rel = None
    if not args.no_audio:
        (site / "episodes").mkdir(exist_ok=True)
        audio_rel = f"episodes/{today}.mp3"
        try:
            tts.synthesize(data["podcast_script"], site / audio_rel, cfg)
        except Exception as e:
            log.error("TTS fehlgeschlagen, Briefing ohne Audio: %s", e)
            audio_rel = None

    page = publish.write_briefing(site, today, data, labels, audio_rel)
    publish.prune(site, cfg["podcast"]["keep_episodes"])
    publish.write_feed(site, base_url, cfg["podcast"])
    publish.write_index(site, cfg["podcast"], base_url)

    for a in articles:
        seen[a.key()] = today
    save_seen(site, seen, today)

    publish.write_api(site, base_url)
    outbox.add({"type": "briefing", "id": today, "title": data["headline"], "message": data["push_text"],
                "url": f"{base_url}/{page}",
                "wait_for_url": True, "not_before": push_time(now)})
    log.info("Fertig: %s/%s", base_url, page)
    return 0


if __name__ == "__main__":
    sys.exit(main())
