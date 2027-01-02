import SwiftUI

struct EinstellungenAnsicht: View {
    @Environment(PushDienst.self) private var push
    @Environment(\.openURL) private var openURL
    @AppStorage("darstellung") private var darstellung = Darstellung.dunkel

    var body: some View {
        VStack(alignment: .leading, spacing: 32) {
            abschnitt("Push") {
                switch push.status {
                case .notDetermined:
                    Text("Erhalten Sie das Tagesbriefing um 06:00 und dringende Meldungen direkt auf Ihr iPhone.")
                        .font(.callout).foregroundStyle(Color.schriftGedaempft)
                    Button("Push einschalten") { Task { await push.erlauben() } }.buttonStyle(Hauptknopf())
                case .denied:
                    Text("Mitteilungen sind für diese App ausgeschaltet.")
                        .font(.callout).foregroundStyle(Color.schriftGedaempft)
                    Button("iPhone-Einstellungen öffnen") {
                        openURL(URL(string: UIApplication.openNotificationSettingsURLString)!)
                    }
                    .buttonStyle(Hauptknopf())
                default:
                    schalter(.briefing, "Tagesbriefing", "Jeden Morgen um 06:00")
                    schalter(.breaking, "Breaking News", "Prüfung um 11:00 und 15:00, Push nur bei dringenden Meldungen")
                }
            }
            abschnitt("Darstellung") {
                Picker("Darstellung", selection: $darstellung) {
                    ForEach(Darstellung.allCases) { Text($0.name).tag($0) }
                }
                .pickerStyle(.segmented)
            }
            abschnitt("Über") {
                Text("Finanzminze ist ein kostenloses Angebot von outoftheboxlab. Die Inhalte werden mit KI-Unterstützung aus öffentlichen Quellen zusammengefasst. Es wird keine Garantie für Richtigkeit und Vollständigkeit übernommen. Das Briefing ist keine Anlage-, Steuer- oder Rechtsberatung und ersetzt keine fachliche Prüfung.")
                    .font(.callout).foregroundStyle(Color.schriftGedaempft)
                VStack(alignment: .leading, spacing: 0) {
                    verweis("Datenschutz", NewsSpeicher.website.appending(path: "datenschutz.html"))
                    verweis("Hilfe und Kontakt", NewsSpeicher.website.appending(path: "hilfe.html"))
                    verweis("Impressum", URL(string: "https://outoftheboxlab.ch/impressum.html")!)
                }
                Link(destination: URL(string: "https://outoftheboxlab.ch")!) {
                    Image("Logo").resizable().scaledToFit().frame(width: 171)
                }
                .accessibilityLabel("outoftheboxlab, Website öffnen")
            }
        }
        .seite()
        .navigationTitle("Einstellungen").navigationBarTitleDisplayMode(.inline)
    }

    private func abschnitt(_ titel: String, @ViewBuilder inhalt: () -> some View) -> some View {
        VStack(alignment: .leading, spacing: 16) {
            Text(titel).font(.title2.weight(.semibold)).foregroundStyle(Color.schrift)
                .accessibilityAddTraits(.isHeader)
            inhalt()
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    private func verweis(_ titel: String, _ url: URL) -> some View {
        Link(destination: url) {
            HStack {
                Text(titel).font(.headline)
                Spacer()
                Image(systemName: "arrow.up.right").accessibilityHidden(true)
            }
            .frame(minHeight: 44).contentShape(.rect)
        }
        .foregroundStyle(Color.textAkzent)
        .overlay(alignment: .bottom) { Color.linie.frame(height: 1) }
    }

    private func schalter(_ thema: PushDienst.Thema, _ titel: String, _ text: String) -> some View {
        Toggle(isOn: Binding(get: { push.istAn(thema) }, set: { push.setzen(thema, an: $0) })) {
            VStack(alignment: .leading, spacing: 2) {
                Text(titel).font(.headline).foregroundStyle(Color.schrift)
                Text(text).font(.footnote).foregroundStyle(Color.schriftGedaempft)
            }
        }
        .tint(Color.akzentRand)
    }
}
