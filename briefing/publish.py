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

FONTS = Path(__file__).resolve().parent.parent / "assets" / "fonts"

# Design: outoftheboxlab (dunkles Thema, Outfit + Bitter, Akzent Moos, ✦ als Funke)
CSS = """@font-face{font-family:'Outfit';src:url({FONTDIR}Outfit-Regular.ttf);font-weight:400}
@font-face{font-family:'Outfit';src:url({FONTDIR}Outfit-SemiBold.ttf);font-weight:600}
@font-face{font-family:'Outfit';src:url({FONTDIR}Outfit-Bold.ttf);font-weight:700}
@font-face{font-family:'Bitter';src:url({FONTDIR}Bitter-Regular.ttf);font-weight:400}
:root{color-scheme:dark;--bg:#1C1D1F;--surface:#272829;--line:#3B3C3E;--line2:#4A4B4D;
--salbei:#C2C4B5;--moos:#9FA582;--creme:#E1E5CD;--muted:#8A8C86}
*{box-sizing:border-box}html{background:var(--bg)}
body{margin:0 auto;max-width:760px;padding:0 1.25rem 3rem;background:var(--bg);color:var(--salbei);
font:400 1.02rem/1.6 'Bitter',Georgia,serif}
.strip{display:flex;gap:6px;height:10px;margin:0 0 2.2rem}.strip i{flex:1;border-radius:0 0 4px 4px}
.strip i:nth-child(1){background:var(--moos)}.strip i:nth-child(2){background:var(--line2)}
.strip i:nth-child(3){background:var(--salbei)}.strip i:nth-child(4){background:var(--creme)}
.eyebrow,.meta{font-family:'Outfit',system-ui,sans-serif}
.eyebrow{color:var(--moos);text-transform:uppercase;letter-spacing:.28em;font-size:.72rem;font-weight:600;margin:0 0 .6rem}
h1,h2{font-family:'Outfit',system-ui,sans-serif;color:var(--creme);font-weight:700;line-height:1.2}
h1{font-size:2.1rem;margin:0 0 .5rem}h2{font-size:1.2rem;margin:0 0 .35rem}
.lead{color:var(--creme);font-size:1.1rem;margin:.2rem 0 .4rem}
.meta{color:var(--muted);font-size:.85rem;margin:.2rem 0 .8rem}
.card{background:var(--surface);border-radius:10px;padding:1.2rem 1.35rem;margin:1rem 0}
.card p{margin:.45rem 0}
.why{border-left:3px solid var(--moos);padding:.15rem 0 .15rem .8rem;color:var(--creme)}
.why::before{content:'✦ ';color:var(--moos)}
a{color:var(--moos);text-decoration:none;font-family:'Outfit',system-ui,sans-serif;font-weight:600}
a:hover{color:var(--creme)}
.back{font-size:.85rem}
audio{width:100%;margin:1rem 0 .5rem;border-radius:999px}
code{font:.85rem/1.4 ui-monospace,Menlo,monospace;background:var(--creme);color:var(--bg);
padding:.35rem .55rem;border-radius:6px;word-break:break-all;display:inline-block}
.list{list-style:none;padding:0;margin:0}.list li{margin:0}
.list a{display:block;background:var(--surface);border-radius:10px;padding:.85rem 1.1rem;margin:.55rem 0;
color:var(--creme);font-weight:400}.list a:hover{background:var(--line)}
.list .d{display:block;color:var(--moos);font-size:.72rem;letter-spacing:.2em;text-transform:uppercase;font-weight:600}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:1rem}.grid .card{margin:0}
.k{color:var(--moos);font:600 .72rem/1 'Outfit',system-ui,sans-serif;letter-spacing:.28em;text-transform:uppercase;margin:0 0 .6rem}
.card ul{list-style:none;padding:0;margin:.4rem 0}.card li{margin:.3rem 0;padding-left:1.3em;text-indent:-1.3em}
.card li::before{content:'✦';color:var(--moos);display:inline-block;width:1.3em;text-indent:0}
.card ul.two{columns:2 9.5rem;column-gap:1rem}.card ul.two li{break-inside:avoid;margin:0 0 .45rem}
b{color:var(--creme);font-weight:400}
.more{margin:.9rem 0 0 .2rem}
.top{margin:-1rem 0 1.6rem}.otbl{display:inline-block;line-height:0}.otbl img{height:auto}.flogo{margin-top:1.2rem}
.brand{display:flex;align-items:center;gap:.9rem}.brand img{width:3.1rem;height:3.1rem;flex:none}h2.sec{margin:2.4rem 0 .2rem}
footer{margin-top:2.5rem;padding-top:1rem;border-top:1px solid var(--line);color:var(--muted);
font:.8rem/1.5 'Outfit',system-ui,sans-serif;clear:both}footer b{color:var(--salbei);font-weight:600}
@media(max-width:560px){h1{font-size:1.7rem}.grid{grid-template-columns:1fr}}"""

FOOTER = ("<footer>Privates Projekt im Prototyp-Stadium. Die Inhalte werden mit KI-Unterstützung aus "
          "öffentlichen Quellen zusammengefasst. Es wird keine Garantie für Richtigkeit und Vollständigkeit "
          "übernommen. Das Briefing ist keine Anlage-, Steuer- oder Rechtsberatung und ersetzt keine fachliche "
          "Prüfung. <b>by Chris ✦</b><div class='flogo'>{LOGO}</div></footer>")

ZWECK = """<div class='card'><p class='k'>Zweck</p><h2>Worum es geht</h2>
<p>Das Tagesbriefing ist ein privates Projekt im Prototyp-Stadium. Es fasst jeden Morgen Nachrichten zusammen,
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


def _abo(feed: str) -> str:
    return ("<h2 class='sec'>Abonnieren</h2><div class='grid'>"
            "<div class='card'><p class='k'>Push</p><h2>Pushnachricht abonnieren</h2><ul>"
            "<li>Gratis-App <b>ntfy</b> aus dem App Store oder Google Play installieren</li>"
            "<li>In der App auf «+» tippen</li>"
            "<li>Den Themennamen eingeben und «Subscribe» tippen</li></ul>"
            "<p>Der Themenname wird nicht öffentlich angezeigt. Er kann bei Bedarf bei Chris angefordert werden.</p></div>"
            "<div class='card'><p class='k'>Podcast</p><h2>Podcast abonnieren</h2><ul>"
            "<li><b>iPhone:</b> Apple Podcasts › Mediathek › «…» › «Sendung per URL folgen»</li>"
            "<li><b>Android:</b> z.B. Pocket Casts oder AntennaPod › Podcast per Adresse hinzufügen</li></ul>"
            f"<code>{html.escape(feed)}</code></div></div>")


def _page(title: str, body: str, root: str = "") -> str:
    css = CSS.replace("{FONTDIR}", root + "fonts/")
    return (f'<!DOCTYPE html><html lang="de-CH"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="theme-color" content="#1C1D1F">'
            f'<link rel="icon" type="image/svg+xml" href="{root}icon/icon.svg">'
            f'<link rel="icon" type="image/png" sizes="32x32" href="{root}icon/favicon-32.png">'
            f'<link rel="apple-touch-icon" href="{root}icon/apple-touch-icon.png">'
            f'<title>{html.escape(title)}</title><style>{css}</style></head>'
            f'<body><div class="strip"><i></i><i></i><i></i><i></i></div>'
            f'<header class="top">{_logo(root, 170)}</header>{body}{FOOTER.replace("{LOGO}", _logo(root, 150))}</body></html>')


def _logo(root: str, width: int) -> str:
    return (f'<a class="otbl" href="https://outoftheboxlab.ch" title="outoftheboxlab.ch">'
            f'<img src="{root}icon/otbl_logo_horizontal_dark.svg" alt="outoftheboxlab" width="{width}"></a>')


def copy_fonts(site: Path) -> None:
    """Kopiert Schriften und Icons aus assets/ in die Website."""
    for src, dst in ((FONTS, "fonts"), (FONTS.parent / "icon", "icon")):
        (site / dst).mkdir(parents=True, exist_ok=True)
        for f in src.iterdir():
            if f.is_file():
                (site / dst / f.name).write_bytes(f.read_bytes())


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
        f"<itunes:image href='{base_url}/cover.png?v=4'/><image><url>{base_url}/cover.png?v=4</url><title>{escape(pc['title'])}</title><link>{base_url}/</link></image>"
        "<itunes:category text='Business'/><itunes:block>Yes</itunes:block>"
        + "".join(items) + "</channel></rss>")
    (site / "feed.xml").write_text(feed, encoding="utf-8")


NEUESTE = 7  # so viele Briefings stehen auf der Startseite, der Rest im Archiv


def _row(js: Path) -> str:
    data = json.loads(js.read_text(encoding="utf-8"))
    return (f"<li><a href='briefings/{js.stem}.html'><span class='d'>{datum(js.stem)}</span>"
            f"{html.escape(data['headline'])}</a></li>")


def write_index(site: Path, pc: dict, base_url: str) -> None:
    copy_fonts(site)
    alle = sorted((site / "briefings").glob("*.json"), reverse=True)
    neu, alt = alle[:NEUESTE], alle[NEUESTE:]
    archiv_link = ("<p class='more'><a href='archiv.html'>Archiv: ältere Briefings ✦</a></p>" if alt else "")
    body = ("<p class='eyebrow'>Vorsorge · Steuern · Nachfolge · Vermögen</p>"
            "<h1 class='brand'><img src='icon/icon.svg' alt=''>Tagesbriefing</h1>"
            "<p class='lead'>Themen, die für eine holistische und kundenzentrierte Finanzplanung relevant sind.</p>"
            "<p class='meta'>Für Berater und Finanzplaner von Privatkunden oder KMU-Inhabern</p>"
            + ZWECK
            + "<h2 class='sec'>Aktuelle Briefings</h2>"
            + f"<ul class='list'>{''.join(_row(js) for js in neu)}</ul>" + archiv_link
            + THEMEN + _abo(f"{base_url}/feed.xml"))
    (site / "index.html").write_text(_page(pc["title"], body), encoding="utf-8")

    archiv = ("<p class='back'><a href='index.html'>← Zur Startseite</a></p>"
              "<p class='eyebrow'>Tagesbriefing</p><h1>Archiv</h1>"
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
