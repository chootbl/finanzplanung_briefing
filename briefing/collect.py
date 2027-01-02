"""Sammelt Artikel aus RSS-Feeds, filtert nach Stichworten und entfernt Duplikate."""
from __future__ import annotations

import hashlib
import html
import logging
import re
import time
import urllib.parse
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, timezone

import feedparser

log = logging.getLogger(__name__)
USER_AGENT = "Mozilla/5.0 (compatible; finanz-briefing/1.0)"


@dataclass
class Article:
    title: str
    url: str
    source: str
    published: str
    summary: str
    topics: list[str]

    def key(self) -> str:
        return hashlib.sha1(normalize_title(self.title).encode()).hexdigest()[:16]

    def to_dict(self) -> dict:
        return asdict(self)


def normalize_title(title: str) -> str:
    # Google News hängt " - Quelle" an; für Duplikate ignorieren
    t = re.sub(r"\s+-\s+[^-]{2,40}$", "", title)
    return re.sub(r"[^a-z0-9äöüéèà]+", " ", t.lower()).strip()


def clean(text: str, limit: int = 600) -> str:
    text = re.sub(r"<[^>]+>", " ", html.unescape(text or ""))
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


def google_news_url(query: str) -> str:
    q = urllib.parse.quote(f"{query} when:2d")
    return f"https://news.google.com/rss/search?q={q}&hl=de-CH&gl=CH&ceid=CH:de"


def feed_list(cfg: dict) -> list[dict]:
    feeds = [dict(f) for f in cfg.get("feeds", [])]
    if cfg.get("google_news", True):
        for key, t in cfg["topics"].items():
            feeds.append({"name": f"Google News: {t['label']}", "url": google_news_url(t["news_query"]),
                          "filter": False, "topic": key})
    return feeds


def match_topics(text: str, topics: dict) -> list[str]:
    low = text.lower()
    hits = []
    for key, t in topics.items():
        for kw in t["keywords"]:
            if re.search(r"(?<![a-zäöü])" + re.escape(kw.lower()), low):
                hits.append(key)
                break
    return hits


def entry_time(entry) -> datetime | None:
    for attr in ("published_parsed", "updated_parsed"):
        st = entry.get(attr)
        if st:
            return datetime.fromtimestamp(time.mktime(st), tz=timezone.utc)
    return None


def fetch_feed(feed: dict):
    parsed = feedparser.parse(feed["url"], agent=USER_AGENT)
    status = getattr(parsed, "status", None)
    if parsed.bozo and not parsed.entries:
        raise RuntimeError(f"kein gültiger Feed (HTTP {status}): {parsed.get('bozo_exception')}")
    return parsed


def collect(cfg: dict, seen: set[str], max_age_hours: float | None = None) -> list[Article]:
    topics = cfg["topics"]
    cutoff = datetime.now(timezone.utc) - timedelta(hours=max_age_hours or cfg["collect"]["max_age_hours"])
    found: dict[str, Article] = {}
    for feed in feed_list(cfg):
        try:
            parsed = fetch_feed(feed)
        except Exception as e:  # ein kaputter Feed soll den Lauf nicht stoppen
            log.warning("Feed %s fehlgeschlagen: %s", feed["name"], e)
            continue
        n = 0
        for e in parsed.entries:
            title = clean(e.get("title", ""), 300)
            url = e.get("link", "")
            if not title or not url:
                continue
            ts = entry_time(e)
            if ts and ts < cutoff:
                continue
            summary = clean(e.get("summary", ""))
            matched = match_topics(f"{title} {summary}", topics)
            if feed.get("topic"):
                matched = sorted(set(matched) | {feed["topic"]})
            if feed.get("filter", True) and not matched:
                continue
            source = feed["name"]
            src = e.get("source")
            if src and src.get("title"):
                source = src["title"]
            art = Article(title, url, source, ts.isoformat() if ts else "", summary, matched)
            k = art.key()
            if k in seen:
                continue
            if k in found:
                found[k].topics = sorted(set(found[k].topics) | set(matched))
                continue
            found[k] = art
            n += 1
        log.info("%-45s %3d neue Treffer", feed["name"][:45], n)
    arts = sorted(found.values(), key=lambda a: a.published, reverse=True)
    return arts[: cfg["collect"]["max_items_for_llm"]]


def check_feeds(cfg: dict) -> bool:
    ok = True
    for feed in feed_list(cfg):
        try:
            parsed = fetch_feed(feed)
            print(f"OK    {len(parsed.entries):3d} Einträge  {feed['name']}")
        except Exception as e:
            ok = False
            print(f"FEHLER             {feed['name']}: {e}")
    return ok
