import json
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest
import yaml

from briefing import breaking, collect, notify, outbox, publish, push, summarize

ECHTES_COLLECT = collect.collect

CFG = yaml.safe_load(open("config.yaml", encoding="utf-8"))
BASE = "https://example.test"
NOW = datetime(2027, 1, 4, 11, 2, tzinfo=ZoneInfo("Europe/Zurich"))
URL = "https://news.test/snb"
MELDUNG = {"headline": "SNB senkt den Leitzins", "push_text": "Der Leitzins sinkt.", "topic": "Zinsen",
           "title": "SNB senkt Leitzins", "summary": "Die SNB senkt.", "target_group": "beide",
           "why_it_matters": "Hypotheken prüfen.", "url": URL, "source": "SNB"}


@pytest.fixture
def site(tmp_path, monkeypatch):
    monkeypatch.setattr(outbox, "OUTBOX", tmp_path / "outbox.json")
    monkeypatch.setattr(collect, "collect", lambda *a: [
        collect.Article("SNB senkt Leitzins", URL, "SNB", "", "", ["vermoegen"])])
    return tmp_path / "site"


def answer(monkeypatch, items):
    calls = []
    monkeypatch.setattr(summarize, "ask", lambda *a: calls.append(a) or {"reason": "Test", "breaking": items})
    return calls


@pytest.mark.parametrize("hour,slot", [(6, None), (10, None), (11, 11), (14, 11), (15, 15), (18, 15), (19, None)])
def test_slot(hour, slot):
    assert breaking.current_slot(NOW.replace(hour=hour), [11, 15]) == slot


def test_breaking_wird_veroeffentlicht_und_nur_einmal_geprueft(site, monkeypatch):
    calls = answer(monkeypatch, [dict(MELDUNG)])
    for _ in range(2):
        breaking.check(site, CFG, NOW, BASE)
    assert len(calls) == 1
    [msg] = outbox.load()
    assert (msg["type"], msg["id"], msg["url"]) == ("breaking", "2027-01-04-11", f"{BASE}/breaking/2027-01-04-11.html")
    [item] = json.loads((site / "api/v1/index.json").read_text())["breaking"]
    assert item["id"] == "2027-01-04-11" and item["time"] == "11:02"
    breaking.check(site, CFG, NOW.replace(hour=15), BASE)
    assert "- SNB senkt Leitzins" in calls[1][2]  # die zweite Prüfung kennt die erste Meldung


@pytest.mark.parametrize("items", [[], [MELDUNG | {"url": "https://erfunden.test"}]])
def test_kein_push_ohne_gueltige_meldung(site, monkeypatch, items):
    answer(monkeypatch, items)
    breaking.check(site, CFG, NOW, BASE)
    assert outbox.load() == []


def test_push_wartet_bis_zur_zeit(monkeypatch):
    slept = []
    monkeypatch.setattr(push.time, "sleep", slept.append)
    push.wait_until((datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat())
    push.wait_until((datetime.now(timezone.utc) - timedelta(minutes=10)).isoformat())
    assert len(slept) == 1 and 590 < slept[0] <= 600


def test_ein_fehler_stoppt_die_naechste_nachricht_nicht(site, monkeypatch):
    sent = []
    def app(msg):
        if msg["type"] == "briefing":
            raise RuntimeError("kaputt")
        sent.append(msg)
    monkeypatch.setattr(notify, "app", app)
    for art in ("briefing", "breaking"):
        outbox.add({"type": art, "title": "T", "message": "M", "url": BASE})
    assert push.main() == 1 and len(sent) == 1


def test_fcm_nachricht():
    m = notify.fcm_message({"type": "breaking", "id": "2027-01-04-11", "title": "T", "message": "M"})["message"]
    assert m["topic"] == "breaking" and m["data"] == {"type": "breaking", "id": "2027-01-04-11"}


def test_mp3_laenge(tmp_path):
    f = tmp_path / "a.mp3"
    f.write_bytes(b"ID3\x00" + b"\xff\xf3\x64\xc4" + b"\x00" * (48000 // 8 * 60))  # 48 kbit/s, 60 s
    assert publish.mp3_seconds(f) == 60


def test_push_pruefung_verschickt_nichts(monkeypatch):
    calls = []
    monkeypatch.setattr(notify, "app", lambda msg, nur_pruefen: calls.append(nur_pruefen))
    for art in ("--check", "--test"):
        monkeypatch.setattr(push.sys, "argv", ["push", art])
        assert push.main() == 0
    assert calls == [True, False]


def test_push_pruefung_meldet_fehlendes_secret(monkeypatch):
    monkeypatch.delenv("FCM_SERVICE_ACCOUNT", raising=False)
    with pytest.raises(RuntimeError):
        notify.app(push.TEST, nur_pruefen=True)


def test_ausgefallene_feeds_gelten_nicht_als_keine_meldungen(site, monkeypatch):
    cfg = yaml.safe_load(open("config.yaml", encoding="utf-8"))
    versuche = []
    def kaputt(feed):
        versuche.append(feed["name"])
        raise RuntimeError("HTTP 503")
    monkeypatch.setattr(collect, "fetch_feed", kaputt)
    monkeypatch.setattr(collect, "PAUSE", 0)
    monkeypatch.setattr(collect, "collect", ECHTES_COLLECT)
    with pytest.raises(collect.FeedsAusgefallen):
        collect.collect(cfg, set())
    assert len(versuche) == 2 * len(collect.feed_list(cfg))
    now = datetime(2027, 1, 4, 15, 1, tzinfo=ZoneInfo("Europe/Zurich"))
    assert breaking.check(site, cfg, now, BASE) == 0
    assert not (site / "state" / "breaking.json").exists()
