"""Schreibt die statische Website: Briefing-Seiten, Podcast-Feed und Index."""
from __future__ import annotations

import html
import json
from datetime import datetime
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape

GRUPPEN = {"beide": "Privatkunden und KMU-Inhaber"}
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
          "September", "Oktober", "November", "Dezember"]


def datum(iso: str) -> str:
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{d}. {MONATE[m - 1]} {y}"

ICONS = Path(__file__).resolve().parent.parent / "assets" / "icon"
SCHIRME = ICONS.parent / "app"  # Bilder der iPhone-App, aus dem UI-Test

# Design: outoftheboxlab (dunkel, Mint, Systemschrift, ✦ als Funke)
CSS = """:root{color-scheme:dark;--bg:#14171a;--surface:#1f2f2e;--line:#2b3134;--strong:#294342;
--text:#a3adaa;--accent:#7fc9c2;--on-accent:#10201f;--head:#eef1f0;
--sans:system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
*{box-sizing:border-box}html{background:var(--bg)}
body{margin:0 auto;max-width:760px;padding:0 1.25rem 3rem;background:var(--bg);color:var(--text);
font:400 1.02rem/1.6 var(--sans)}
.eyebrow,.meta{font-family:var(--sans)}
.eyebrow{color:var(--accent);text-transform:uppercase;letter-spacing:.1em;font-size:.72rem;font-weight:600;margin:0 0 .6rem}
h1,h2{font-family:var(--sans);color:var(--head);font-weight:600;line-height:1.2}
h1{font-size:2.1rem;margin:0 0 .5rem}h2{font-size:1.2rem;margin:0 0 .35rem}
.lead{color:var(--head);font-size:1.1rem;margin:.2rem 0 .4rem}
.meta{color:var(--text);font-size:.85rem;margin:.2rem 0 .8rem}
.card{background:var(--surface);border-radius:6.5px;padding:1.2rem 1.35rem;margin:1rem 0}
.card p{margin:.45rem 0}
.why{border-left:3px solid var(--accent);padding:.15rem 0 .15rem .8rem;color:var(--head)}
.why::before{content:'✦ ';color:var(--accent)}
a{color:var(--accent);text-decoration:none;font-family:var(--sans);font-weight:600}
a:hover{color:var(--head)}
.back{font-size:.85rem}
audio{width:100%;margin:1rem 0 .5rem;border-radius:999px}
code{font:.85rem/1.4 ui-monospace,Menlo,monospace;background:var(--bg);color:var(--head);
padding:.35rem .55rem;border-radius:6px;word-break:break-all;display:inline-block}
.list{list-style:none;padding:0;margin:0}.list li{margin:0}
.list a{display:block;background:var(--surface);border-radius:6.5px;padding:.85rem 1.1rem;margin:.55rem 0;
color:var(--head);font-weight:400}.list a:hover{background:var(--strong)}
.list .d{display:block;color:var(--accent);font-size:.72rem;letter-spacing:.1em;text-transform:uppercase;font-weight:600}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:1rem}.grid .card{margin:0}
.k{color:var(--accent);font:600 .72rem/1 var(--sans);letter-spacing:.1em;text-transform:uppercase;margin:0 0 .6rem}
.card ul{list-style:none;padding:0;margin:.4rem 0}.card li{margin:.3rem 0;padding-left:1.3em;text-indent:-1.3em}
.card li::before{content:'✦';color:var(--accent);display:inline-block;width:1.3em;text-indent:0}
.card ul.two{columns:2 9.5rem;column-gap:1rem}.card ul.two li{break-inside:avoid;margin:0 0 .45rem}
b{color:var(--head);font-weight:600}
.more{margin:.9rem 0 0 .2rem}
.top{display:flex;flex-wrap:wrap;gap:.2rem 1.5rem;align-items:center;justify-content:space-between;padding:1rem 0;margin:0 0 2rem;border-bottom:1px solid var(--line)}
.top nav,footer nav{display:flex;flex-wrap:wrap;gap:0 1.3rem}.top nav a,footer nav a{padding:.6rem 0;color:var(--head)}
.top nav a:hover,footer nav a:hover,.top nav [aria-current]{color:var(--accent)}
.top nav{margin-left:auto}.otbl{display:inline-flex;align-items:center;min-height:44px}
.zurueck{display:inline-flex;align-items:center;gap:.5rem;min-height:44px;padding:0 1rem;border:1px solid var(--accent);border-radius:6.5px;color:var(--head)}
.zurueck:hover{background:var(--accent);color:var(--on-accent)}
@media(max-width:640px){.top nav{order:3;width:100%;margin:0}}
.start{display:flex;flex-wrap:wrap;gap:.8rem;margin:1.5rem 0 2.2rem}
.btn,.store{display:inline-flex;align-items:center;min-height:48px;padding:0 1.25rem;border:1px solid var(--accent);border-radius:6.5px;font-weight:600}
.btn,a.store{background:var(--accent);color:var(--on-accent)}.btn:hover,a.store:hover{background:var(--head);color:var(--on-accent)}
span.store{border-style:dashed;color:var(--head)}
:focus-visible{outline:2px solid var(--accent);outline-offset:3px;border-radius:2px}
.otbl{line-height:0}.otbl img{height:auto}.flogo{margin-top:1.2rem}
.shots{display:flex;gap:1.1rem;overflow-x:auto;scroll-snap-type:x proximity;margin:1rem 0 0;padding-bottom:.6rem}
.shots figure{margin:0;flex:1 0 200px;scroll-snap-align:start}
.shots img{display:block;width:100%;height:auto;border:1px solid var(--line);border-radius:22px}
.shots figcaption{margin-top:.7rem;color:var(--head);font-size:.9rem;line-height:1.45}
.brand{display:flex;align-items:center;gap:.9rem}.brand img{width:3.1rem;height:3.1rem;flex:none}h2.sec{margin:2.4rem 0 .2rem}
footer{margin-top:2.5rem;padding-top:1rem;border-top:1px solid var(--line);color:var(--text);
font:.8rem/1.5 var(--sans);clear:both}footer nav{margin-top:.6rem}
@media(max-width:560px){h1{font-size:1.7rem}h1.brand{flex-wrap:wrap;gap:.6rem;font-size:1.6rem;overflow-wrap:anywhere}.grid{grid-template-columns:1fr}}"""

FOOTER = ("<footer>Finanzminze ist eine Lösung von outoftheboxlab. Die Inhalte werden mit "
          "KI-Unterstützung aus öffentlichen Quellen zusammengefasst. Es wird keine Garantie für Richtigkeit und "
          "Vollständigkeit übernommen. Das Briefing ist keine Anlage-, Steuer- oder Rechtsberatung und ersetzt "
          "keine fachliche Prüfung.<nav aria-label='Rechtliches'><a href='{ROOT}hilfe.html'>Hilfe</a>"
          "<a href='{ROOT}datenschutz.html'>Datenschutz</a>"
          "<a href='https://outoftheboxlab.ch/impressum.html'>Impressum</a></nav>"
          "<div class='flogo'>{LOGO}</div></footer>")

MAIL = "<a href='mailto:chris@outoftheboxlab.ch'>chris@outoftheboxlab.ch</a>"

# Sobald die App im App Store ist:
# STORE = "<a class='store' href='https://apps.apple.com/…'>Im App Store laden</a>"
STORE = "<span class='store'>Bald im App Store</span>"

ZWECK = """<div class='card'><p class='k'>Zweck</p><h2>Worum es geht</h2>
<p>Finanzminze fasst jeden Morgen Nachrichten zusammen,
die für eine holistische und kundenzentrierte Finanzplanung relevant sein können. Dazu gehören die klassischen
Finanzplanungsthemen, aber bewusst auch <b>indirekte Themen</b>: Ereignisse aus Familie, Gesundheit, Wohnen,
Arbeit, Wirtschaft und Politik, die sich auf Vorsorge, Steuern oder Vermögen der Kunden auswirken.</p>
<p>Ziel ist, dass Berater und Finanzplaner in wenigen Minuten einen <b>täglichen Überblick</b> erhalten und
erkennen, welche Themen sie im nächsten Kundengespräch aufgreifen können. Um ca. 06:00 erscheint dazu eine
<b>Pushnachricht</b> und ein <b>Podcast</b> von rund fünf Minuten. Jede Meldung wird kurz eingeordnet und
verlinkt die Originalquelle.</p></div>"""

THEMEN = """<h2 class='sec'>Themen</h2><div class='grid'>
<div class='card'><p class='k'>Kernthemen</p><h2>Finanzplanung</h2><ul class='two'><li>Vorsorge</li><li>Steuern</li>
<li>Vermögen &amp; Zinsen</li><li>Erb- &amp; Güterrecht</li><li>Nachfolge</li><li>KMU-Finanzen</li></ul></div>
<div class='card'><p class='k'>Indirekte Themen</p><h2>Was darauf wirkt</h2><ul class='two'><li>Familie</li>
<li>Gesundheit &amp; Pflege</li><li>Wohnen</li><li>Arbeit</li><li>Wirtschaft</li><li>Politik</li></ul></div></div>"""


APP = ("<h2 class='sec' id='app'>Ein Blick in die App</h2>"
       "<div class='shots' role='region' aria-labelledby='app' tabindex='0'>" + "".join(
           f"<figure><img src='app/{datei}.webp' width='600' height='1304' loading='lazy' alt='{alt}'>"
           f"<figcaption>{text}</figcaption></figure>" for datei, alt, text in (
               ("start", "Startbildschirm der App: Tagesbriefing um 06:00, Breaking News und Podcast.",
                "Push am Morgen und wenn etwas Dringendes passiert."),
               ("meldungen", "Zwei Meldungen zur AHV, je mit Einordnung und Frage für das Kundengespräch.",
                "Jede Meldung mit Einordnung, Frage fürs Gespräch und Quelle."),
               ("podcast", "Liste der Podcast-Folgen, die Folge von heute läuft.",
                "Das Briefing als Podcast, auch unterwegs."))) + "</div>")


def _abo(feed: str) -> str:
    return ("<h2 class='sec' id='abonnieren'>Abonnieren</h2><div class='grid'>"
            "<div class='card'><p class='k'>Push</p><h2>Push in der iOS-App</h2>"
            "<p>Das Tagesbriefing um 06:00 und Breaking News kommen als Push über die eigene "
            "iPhone-App <b>Finanzminze</b>. Sie ist in Vorbereitung und wird gratis sein.</p></div>"
            "<div class='card'><p class='k'>Podcast</p><h2>Podcast abonnieren</h2><ul>"
            "<li><b>iPhone:</b> Apple Podcasts › Mediathek › «…» › «Sendung per URL folgen»</li>"
            "<li><b>Android:</b> z.B. Pocket Casts oder AntennaPod › Podcast per Adresse hinzufügen</li></ul>"
            f"<code>{html.escape(feed)}</code></div></div>")


def _page(title: str, body: str, root: str = "", current: str = "") -> str:
    nav = "".join(f'<a href="{root}{f}"{" aria-current=page" if f == current else ""}>{n}</a>'
                  for f, n in (("index.html", "Briefing"), ("hilfe.html", "Hilfe"), ("datenschutz.html", "Datenschutz")))
    return (f'<!DOCTYPE html><html lang="de-CH"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="theme-color" content="#14171a">'
            f'<link rel="icon" type="image/svg+xml" href="{root}icon/icon.svg">'
            f'<link rel="icon" type="image/png" sizes="32x32" href="{root}icon/favicon-32.png">'
            f'<link rel="apple-touch-icon" href="{root}icon/apple-touch-icon.png">'
            f'<title>{html.escape(title)}</title><style>{CSS}</style></head>'
            f'<body>'
            f'<header class="top">{_logo(root, 170)}<nav aria-label="Hauptnavigation">{nav}</nav>'
            f'<a class="zurueck" href="https://outoftheboxlab.ch"><span aria-hidden="true">←</span>Zurück</a></header>'
            f'<main>{body}</main>{FOOTER.replace("{LOGO}", _logo(root, 150)).replace("{ROOT}", root)}</body></html>')


def _logo(root: str, width: int) -> str:
    return (f'<a class="otbl" href="https://outoftheboxlab.ch" title="outoftheboxlab.ch">'
            f'<img src="{root}icon/otbl_logo_horizontal_dark.svg" alt="outoftheboxlab" width="{width}"></a>')


def copy_icons(site: Path) -> None:
    """Kopiert die Icons aus assets/ in die Website."""
    (site / "icon").mkdir(parents=True, exist_ok=True)
    for f in ICONS.iterdir():
        if f.is_file():
            (site / "icon" / f.name).write_bytes(f.read_bytes())


def write_briefing(site: Path, date: str, data: dict, labels: dict, audio_rel: str | None) -> str:
    e = html.escape
    parts = [f"<p class='back'><a href='../index.html'>← Alle Briefings</a></p>",
             f"<p class='eyebrow'>Tagesbriefing · {e(datum(date))}</p><h1>{e(data['headline'])}</h1>"]
    if audio_rel:
        parts.append(f"<audio controls src='../{e(audio_rel)}'></audio>")
    for it in data["items"]:
        grp = it.get("target_group")
        parts.append(
            "<section class='card'>"
            f"<p class='eyebrow'>{e(labels.get(it['topic'], it['topic']))}</p>"
            f"<h2>{e(it['title'])}</h2>"
            f"<p class='meta'>{'Für ' + e(GRUPPEN.get(grp, grp)) + ' · ' if grp else ''}{e(it['source'])}</p>"
            f"<p>{e(it['summary'])}</p><p class='why'>{e(it['why_it_matters'])}</p>"
            f"<p><a href='{e(it['url'])}'>Zum Artikel ✦</a></p></section>")
    rel = f"briefings/{date}.html"
    (site / "briefings").mkdir(parents=True, exist_ok=True)
    (site / rel).write_text(_page(data["headline"], "".join(parts), "../"), encoding="utf-8")
    (site / "briefings" / f"{date}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return rel


def write_breaking(site: Path, key: str, item: dict) -> str:
    """Schreibt eine Breaking-News-Meldung als Seite und als JSON (für die App)."""
    e = html.escape
    grp = item["target_group"]
    body = (f"<p class='back'><a href='../index.html'>← Alle Briefings</a></p>"
            f"<p class='eyebrow'>Breaking News · {e(datum(item['date']))}, {e(item['time'])}</p>"
            f"<h1>{e(item['headline'])}</h1><section class='card'>"
            f"<p class='eyebrow'>{e(item['topic'])}</p><h2>{e(item['title'])}</h2>"
            f"<p class='meta'>Für {e(GRUPPEN.get(grp, grp))} · {e(item['source'])}</p>"
            f"<p>{e(item['summary'])}</p><p class='why'>{e(item['why_it_matters'])}</p>"
            f"<p><a href='{e(item['url'])}'>Zum Artikel ✦</a></p></section>")
    (site / "breaking").mkdir(parents=True, exist_ok=True)
    rel = f"breaking/{key}.html"
    (site / rel).write_text(_page(item["headline"], body, "../"), encoding="utf-8")
    (site / "breaking" / f"{key}.json").write_text(json.dumps(item, ensure_ascii=False, indent=1), encoding="utf-8")
    return rel


def mp3_seconds(path: Path) -> int | None:
    """Länge eines MP3 mit fester Bitrate, aus dem ersten Frame-Header geschätzt."""
    raten = {3: (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320),   # MPEG 1
             2: (0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160)}       # MPEG 2
    head = path.open("rb").read(8192)
    for i in range(len(head) - 3):
        version, layer, rate = (head[i + 1] >> 3) & 3, (head[i + 1] >> 1) & 3, head[i + 2] >> 4
        if head[i] == 0xFF and head[i + 1] >> 5 == 7 and version in raten and layer == 1 and 0 < rate < 15:
            return round(path.stat().st_size * 8 / (raten[version][rate] * 1000))
    return None


def write_api(site: Path, base_url: str) -> None:
    """Schreibt api/v1/index.json: das Inhaltsverzeichnis für die iOS-App.

    Ein ganzes Briefing holt die App unter briefings/<Datum>.json."""
    briefings = []
    for js in sorted((site / "briefings").glob("*.json"), reverse=True):
        data = json.loads(js.read_text(encoding="utf-8"))
        mp3 = site / "episodes" / f"{js.stem}.mp3"
        audio = ({"url": f"{base_url}/episodes/{js.stem}.mp3", "seconds": mp3_seconds(mp3)}
                 if mp3.exists() else None)
        briefings.append({"date": js.stem, "headline": data["headline"],
                          "push_text": data["push_text"], "audio": audio})
    breaking = [json.loads(js.read_text(encoding="utf-8")) | {"id": js.stem}
                for js in sorted((site / "breaking").glob("*.json"), reverse=True)][:30]
    out = site / "api" / "v1"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.json").write_text(json.dumps({"briefings": briefings, "breaking": breaking},
                                               ensure_ascii=False), encoding="utf-8")


def prune(site: Path, keep: int) -> None:
    eps = sorted((site / "episodes").glob("*.mp3"))
    for old in eps[:-keep] if keep else []:
        old.unlink()


def episodes(site: Path) -> list[dict]:
    out = []
    for js in sorted((site / "briefings").glob("*.json"), reverse=True):
        date = js.stem
        mp3 = site / "episodes" / f"{date}.mp3"
        if not mp3.exists():
            continue
        data = json.loads(js.read_text(encoding="utf-8"))
        out.append({"date": date, "data": data, "mp3": mp3})
    return out


def write_feed(site: Path, base_url: str, pc: dict) -> None:
    items = []
    for ep in episodes(site):
        d = datetime.fromisoformat(ep["date"] + "T06:00:00+01:00")
        url = f"{base_url}/episodes/{ep['date']}.mp3"
        desc = ep["data"]["push_text"] + "\n\n" + "\n".join(
            f"• {i['title']} – {i['url']}" for i in ep["data"]["items"])
        items.append(
            f"<item><title>{escape(ep['date'] + ': ' + ep['data']['headline'])}</title>"
            f"<description>{escape(desc)}</description>"
            f"<link>{base_url}/briefings/{ep['date']}.html</link>"
            f"<guid isPermaLink='false'>finanz-briefing-{ep['date']}</guid>"
            f"<pubDate>{format_datetime(d)}</pubDate>"
            f"<enclosure url='{escape(url)}' length='{ep['mp3'].stat().st_size}' type='audio/mpeg'/>"
            f"<itunes:explicit>false</itunes:explicit></item>")
    feed = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd">'
        f"<channel><title>{escape(pc['title'])}</title><link>{base_url}/</link>"
        f"<description>{escape(pc['description'])}</description><language>{pc['language']}</language>"
        f"<itunes:author>{escape(pc['author'])}</itunes:author><itunes:explicit>false</itunes:explicit>"
        f"<itunes:image href='{base_url}/cover.png?v=5'/><image><url>{base_url}/cover.png?v=5</url><title>{escape(pc['title'])}</title><link>{base_url}/</link></image>"
        "<itunes:category text='Business'/><itunes:block>Yes</itunes:block>"
        + "".join(items) + "</channel></rss>")
    (site / "feed.xml").write_text(feed, encoding="utf-8")


NEUESTE = 7  # so viele Briefings stehen auf der Startseite, der Rest im Archiv


def _row(js: Path) -> str:
    data = json.loads(js.read_text(encoding="utf-8"))
    return (f"<li><a href='briefings/{js.stem}.html'><span class='d'>{datum(js.stem)}</span>"
            f"{html.escape(data['headline'])}</a></li>")


HILFE = f"""<p class='eyebrow'>Finanzminze</p><h1>Hilfe</h1>
<p>Finden Sie hier keine Antwort, schreiben Sie an {MAIL}.</p>
<div class='card'><h2>Wann erscheint das Briefing?</h2><p>Jeden Morgen ab etwa 06:00. Manchmal startet die
Erstellung verspätet, dann folgt das Briefing im Lauf des Morgens. Gibt es keine neuen Meldungen zu den Themen, entfällt es.</p></div>
<div class='card'><h2>Wie erhalte ich die Pushnachricht?</h2><p>Über die iPhone-App Finanzminze. Sie ist in
Vorbereitung und wird gratis sein. Beim ersten Start tippen Sie auf «Push einschalten».</p></div>
<div class='card'><h2>Wann kommen Breaking News?</h2><p>Um 11:00 und 15:00 wird geprüft, ob etwas Dringendes passiert ist.
Nur dann erhalten Sie eine zusätzliche Pushnachricht.</p></div>
<div class='card'><h2>Es kommt keine Pushnachricht an.</h2><p>Prüfen Sie in der App unter Einstellungen, ob Push
eingeschaltet ist. Das Briefing finden Sie in jedem Fall auf der <a href='index.html'>Startseite</a>.</p></div>
<div class='card'><h2>Wie abonniere ich den Podcast?</h2><p>Kopieren Sie die Adresse unter
<a href='index.html#abonnieren'>Abonnieren</a>. In Apple Podcasts wählen Sie Mediathek › «…» › «Sendung per URL folgen».
Auf Android geht es zum Beispiel mit Pocket Casts oder AntennaPod.</p></div>
<div class='card'><h2>Warum fehlen ältere Folgen?</h2><p>Der Podcast enthält die neuesten Folgen. Ältere Briefings
können Sie im Archiv weiterhin lesen.</p></div>
<div class='card'><h2>Woher stammen die Inhalte?</h2><p>Aus öffentlichen Schweizer Medien und von Behörden. Eine KI
wählt die Meldungen aus und fasst sie zusammen. Dabei sind Fehler möglich. Prüfen Sie wichtige Angaben in der
verlinkten Quelle, bevor Sie sie im Kundengespräch verwenden.</p></div>
<div class='card'><h2>Sie haben einen Fehler gefunden?</h2><p>Schreiben Sie an {MAIL} und nennen Sie Datum und Titel der Meldung.</p></div>"""

DATENSCHUTZ = f"""<p class='eyebrow'>Finanzminze</p><h1>Datenschutz</h1>
<p class='meta'>Stand: 2. Januar 2027. Gilt für finanzplanung.outoftheboxlab.ch, den Podcast und die iPhone-App.</p>
<div class='card'><h2>Kurz gesagt</h2><p>Sie lesen und hören das Briefing ohne Konto. Die Website setzt keine Cookies
und verwendet keine Analyse- oder Werbedienste.</p></div>
<h2 class='sec'>Wer verantwortlich ist</h2><p>outoftheboxlab<br>{MAIL}</p>
<h2 class='sec'>Besuch der Website und Podcast</h2><p>Website und Podcast liegen bei GitHub Pages, einem Dienst der
GitHub, Inc. in den USA. Beim Aufruf einer Seite oder einer Podcast-Folge verarbeitet GitHub technische Angaben, darunter
Ihre IP-Adresse, um den Dienst sicher zu betreiben. Dabei können Daten in die USA gelangen. Es gilt die
<a href='https://docs.github.com/site-policy/privacy-policies/github-privacy-statement'>Datenschutzerklärung von GitHub</a>.
Nutzen Sie eine Podcast-App, gelten zusätzlich deren Bestimmungen.</p>
<h2 class='sec'>iPhone-App und Pushnachricht</h2><p>Die App lädt Briefings und Podcast von dieser Website, ein Konto
braucht es nicht. Die Pushnachricht ist freiwillig und läuft über Firebase Cloud Messaging von Google und den
Mitteilungsdienst von Apple. Dafür verarbeitet Google eine Kennung der App-Installation und die abonnierten Themen
(Tagesbriefing, Breaking News), dazu technische Angaben wie Gerätemodell, Sprache, Zeitzone und App-Version. Wir sehen
nicht, wer ein Thema abonniert hat. Beide Themen können Sie jederzeit in der App unter Einstellungen ausschalten, dann
erhalten Sie keine Pushnachrichten mehr. Google bewahrt die Kennung auf, bis ihre Löschung ausgelöst wird, und entfernt
sie danach innert 180 Tagen aus seinen Systemen. Es gelten die
<a href='https://firebase.google.com/support/privacy'>Datenschutzhinweise von Firebase</a>.</p>
<h2 class='sec'>Wenn Sie uns schreiben</h2><p>Schreiben Sie uns eine E-Mail, verwenden wir Ihre Angaben nur, um Ihnen zu antworten.</p>
<h2 class='sec'>Einsatz von KI</h2><p>Die KI verarbeitet für das Briefing nur öffentlich zugängliche Meldungen, keine
Angaben über Leserinnen und Leser.</p>
<h2 class='sec'>Links zu Quellen</h2><p>Öffnen Sie einen verlinkten Artikel, gilt die Datenschutzerklärung der jeweiligen Website.</p>
<h2 class='sec'>Ihre Rechte</h2><p>Sie können Auskunft über Ihre Daten verlangen sowie deren Berichtigung oder Löschung.
Eine formlose E-Mail an {MAIL} genügt.</p>"""


def write_info(site: Path) -> None:
    """Hilfe und Datenschutz. Ändert sich der Umgang mit Daten, muss DATENSCHUTZ mit."""
    for name, titel, text in (("hilfe.html", "Hilfe", HILFE), ("datenschutz.html", "Datenschutz", DATENSCHUTZ)):
        (site / name).write_text(_page(f"{titel} – Finanzminze", text, current=name), encoding="utf-8")


def write_index(site: Path, pc: dict, base_url: str) -> None:
    copy_icons(site)
    (site / "app").mkdir(exist_ok=True)
    for f in SCHIRME.glob("*.webp"):
        (site / "app" / f.name).write_bytes(f.read_bytes())
    write_info(site)
    alle = sorted((site / "briefings").glob("*.json"), reverse=True)
    neu, alt = alle[:NEUESTE], alle[NEUESTE:]
    archiv_link = ("<p class='more'><a href='archiv.html'>Archiv: ältere Briefings ✦</a></p>" if alt else "")
    lesen = f"<a class='btn' href='briefings/{neu[0].stem}.html'>Neuestes Briefing lesen</a>" if neu else ""
    body = ("<p class='eyebrow'>Vorsorge · Steuern · Nachfolge · Vermögen</p>"
            "<h1 class='brand'><img src='icon/icon.svg' alt=''>Finanzminze</h1>"
            "<p class='lead'>In fünf Minuten wissen, was Ihre Kundschaft heute beschäftigt.</p>"
            "<p>Jeden Morgen die wichtigsten Meldungen für eine ganzheitliche Finanzplanung in der Schweiz, kurz "
            "eingeordnet und mit Quelle. Für Beraterinnen und Berater von Privatkunden und KMU.</p>"
            f"<div class='start'>{lesen}{STORE}</div>"
            + APP + ZWECK
            + "<h2 class='sec'>Aktuelle Briefings</h2>"
            + f"<ul class='list'>{''.join(_row(js) for js in neu)}</ul>" + archiv_link
            + THEMEN + _abo(f"{base_url}/feed.xml"))
    (site / "index.html").write_text(_page("Finanzminze – outoftheboxlab", body, current="index.html"), encoding="utf-8")

    archiv = ("<p class='back'><a href='index.html'>← Zur Startseite</a></p>"
              "<p class='eyebrow'>Finanzminze</p><h1>Archiv</h1>"
              + (f"<ul class='list'>{''.join(_row(js) for js in alt)}</ul>" if alt
                 else "<p>Noch keine älteren Briefings.</p>"))
    (site / "archiv.html").write_text(_page("Archiv – " + pc["title"], archiv), encoding="utf-8")
    (site / ".nojekyll").write_text("")


def rebuild_all(site: Path, labels: dict, pc: dict, base_url: str) -> None:
    """Rendert alle bestehenden Briefing-Seiten neu (z. B. nach einer Design-Änderung)."""
    for js in sorted((site / "briefings").glob("*.json")):
        data = json.loads(js.read_text(encoding="utf-8"))
        audio = f"episodes/{js.stem}.mp3"
        write_briefing(site, js.stem, data, labels, audio if (site / audio).exists() else None)
    for js in sorted((site / "breaking").glob("*.json")):
        write_breaking(site, js.stem, json.loads(js.read_text(encoding="utf-8")))
    write_index(site, pc, base_url)
    write_api(site, base_url)
    if base_url:
        write_feed(site, base_url, pc)
