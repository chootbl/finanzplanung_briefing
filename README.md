# Finanzplanung Schweiz – tägliches Briefing

Jeden Morgen um 06:00 (Schweizer Zeit):

1. **Sammeln:** RSS-Feeds (NZZ, SRF, finews, Tages-Anzeiger, SNB) und Google-News-Suchen pro Thema. Filter nach Stichworten, Duplikate raus, nur die letzten 36 Stunden.
2. **Zusammenfassen:** Claude (`claude-sonnet-5-5`) wählt die 5 bis 8 wichtigsten Meldungen für die KMU-Finanzplanung und schreibt Pushtext, Artikelliste und ein Podcast-Skript (4–6 Min.).
3. **Vorlesen:** Edge-TTS (gratis, Stimme `de-DE-ConradNeural`) oder optional OpenAI TTS macht daraus ein MP3.
4. **Veröffentlichen:** Briefing-Seite, MP3 und Podcast-Feed auf GitHub Pages (Branch `gh-pages`, nur die letzten 14 Folgen).
5. **Push:** Nachricht über [ntfy](https://ntfy.sh) mit Links «Briefing lesen» und «Anhören».
