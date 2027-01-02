# Finanzplanung Schweiz – tägliches Briefing

Jeden Morgen um 06:00 (Schweizer Zeit):

1. **Sammeln:** RSS-Feeds (NZZ, SRF, finews, Tages-Anzeiger, SNB) und Google-News-Suchen pro Thema. Filter nach Stichworten, Duplikate raus, nur die letzten 36 Stunden.
2. **Zusammenfassen:** Claude (`claude-sonnet-5-5`) wählt die 5 bis 8 wichtigsten Meldungen für die KMU-Finanzplanung und schreibt Pushtext, Artikelliste und ein Podcast-Skript (4–6 Min.).
3. **Vorlesen:** Edge-TTS (gratis, Stimme `de-DE-ConradNeural`) oder optional OpenAI TTS macht daraus ein MP3.
4. **Veröffentlichen:** Briefing-Seite, MP3 und Podcast-Feed auf GitHub Pages (Branch `gh-pages`, nur die letzten 14 Folgen).
5. **Push:** Sobald die Seite online ist, geht der Push an die [iOS-App](ios/README.md) (Firebase) und an [ntfy](https://ntfy.sh), aber nie vor 06:00.

Um 11:00 und 15:00 prüft Claude, ob seit dem Morgen etwas Dringendes passiert ist. Nur dann gibt es eine Seite unter `breaking/` und einen Push. Die Kriterien stehen in `briefing/breaking.py`, die Zeiten in `config.yaml`.

## Auslöser

GitHub startet geplante Läufe oft Stunden zu spät. Pünktlich wird es nur mit einem externen Zeitdienst, der den Workflow per `POST https://api.github.com/repos/chootbl/finanzplanung_briefing/actions/workflows/daily.yml/dispatches` startet (Zeitzone Europe/Zurich):

| Zeit | Inhalt der Anfrage |
| --- | --- |
| 05:45 | `{"ref":"main","inputs":{"mode":"run"}}` |
| 11:00 | `{"ref":"main","inputs":{"mode":"breaking"}}` |
| 15:00 | `{"ref":"main","inputs":{"mode":"breaking"}}` |

Ein Lauf vor 05:30 beendet sich sofort. Die Zeitpläne im Workflow sind nur Ersatz, falls der Zeitdienst ausfällt.
