# Finanzminze für iOS

Native App (SwiftUI, ab iOS 17) im Design von outoftheboxlab. Sie liest die Daten der Website
(`api/v1/index.json` und `briefings/<Datum>.json`), spielt den Podcast und empfängt Push.

Die App heisst Finanzminze. Projekt, Bundle-ID und Webadresse behalten den früheren Namen `finanzplanung`,
weil die Bundle-ID bei Apple und Firebase registriert ist.

Öffnen: `ios/Finanzplanung.xcodeproj` in Xcode 26 oder neuer. Im Simulator läuft die App ohne weitere
Einrichtung, aber ohne echten Push.

## Push einrichten (einmalig)

Push läuft über Firebase Cloud Messaging (gratis). Die App abonniert die Themen `briefing` und
`breaking`, der GitHub-Workflow sendet an diese Themen. Ein eigener Server ist nicht nötig.

1. **Apple Developer Program** (kostenpflichtig, Push geht nur damit): unter
   [Identifiers](https://developer.apple.com/account/resources/identifiers/list) die App-ID
   `ch.outoftheboxlab.finanzplanung` mit «Push Notifications» anlegen und unter
   [Keys](https://developer.apple.com/account/resources/authkeys/list) einen APNs-Schlüssel (.p8) erstellen.
2. **Firebase:** in der [Konsole](https://console.firebase.google.com) ein Projekt (ohne Analytics) und darin
   eine iOS-App mit derselben Bundle-ID anlegen. `GoogleService-Info.plist` herunterladen und nach
   `ios/Finanzplanung/` legen. Die Datei bleibt lokal (`.gitignore`).
3. In Firebase unter Projekteinstellungen › Cloud Messaging den APNs-Schlüssel hochladen.
4. In Firebase unter Projekteinstellungen › Dienstkonten einen privaten Schlüssel erzeugen und den ganzen
   JSON-Inhalt als GitHub-Secret `FCM_SERVICE_ACCOUNT` speichern
   ([Settings › Secrets › Actions](https://github.com/chootbl/finanzplanung_briefing/settings/secrets/actions)).
5. In Xcode unter Signing & Capabilities das eigene Team wählen und die App auf dem iPhone starten.

## Tests

`.github/workflows/tests.yml` baut die App und steuert sie im Simulator: lesen, Archiv, Podcast, Push
erlauben und antippen. Die Bilder davon liegen beim Lauf als Artefakt «bilder».

## App Store

`ios/store/bilder.sh <Zielordner>` nimmt die Bilder für den App Store im Simulator auf (6,9 und 6,3 Zoll)
und setzt sie auf Mint mit Titel. Vor jedem Upload `CURRENT_PROJECT_VERSION` erhöhen.
