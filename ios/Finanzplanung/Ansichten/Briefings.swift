import SafariServices
import SwiftUI

struct HeuteAnsicht: View {
    @Environment(NewsSpeicher.self) private var news

    var body: some View {
        VStack(alignment: .leading, spacing: 24) {
            if let kurz = news.neuestes {
                ForEach(news.breakingHeute) { BreakingKarte(news: $0) }
                BriefingInhalt(kurz: kurz)
            } else {
                Platzhalter()
            }
        }
        .seite()
        .refreshable { await news.laden() }
        .navigationTitle("Heute").navigationBarTitleDisplayMode(.inline)
    }
}

struct BriefingAnsicht: View {
    @Environment(NewsSpeicher.self) private var news
    let datum: String

    var body: some View {
        VStack {
            if let kurz = news.verzeichnis?.briefings.first(where: { $0.date == datum }) {
                BriefingInhalt(kurz: kurz)
            } else {
                Platzhalter()
            }
        }
        .seite()
        .navigationTitle("Briefing").navigationBarTitleDisplayMode(.inline)
    }
}

private struct BriefingInhalt: View {
    @Environment(NewsSpeicher.self) private var news
    let kurz: Kurzbriefing

    var body: some View {
        VStack(alignment: .leading, spacing: 24) {
            Seitentitel(marke: Datum.ausgeschrieben(kurz.date), titel: kurz.headline)
            Text(kurz.pushText).font(.callout).foregroundStyle(Color.schriftGedaempft)
            if kurz.audio != nil { AnhoerenKnopf(folge: kurz) }
            if let briefing = news.briefings[kurz.date] {
                ForEach(briefing.items, id: \.self) { MeldungKarte(meldung: $0) }
                Text("Mit KI-Unterstützung aus öffentlichen Quellen zusammengefasst, ohne Gewähr. Keine Anlage-, Steuer- oder Rechtsberatung.")
                    .font(.footnote).foregroundStyle(Color.schriftGedaempft)
            } else if news.briefingFehler.contains(kurz.date) {
                Ladefehler(text: "Die Meldungen zu diesem Briefing konnten nicht geladen werden.") {
                    await news.briefingLaden(kurz.date)
                }
            } else {
                ProgressView().frame(maxWidth: .infinity)
            }
        }
        .task(id: kurz.date) { await news.briefingLaden(kurz.date) }
    }
}

struct AnhoerenKnopf: View {
    @Environment(PodcastPlayer.self) private var player
    let folge: Kurzbriefing

    var body: some View {
        let laeuft = player.folge == folge && player.laeuft
        Button { player.umschalten(folge) } label: {
            Label(laeuft ? "Pause" : ["Podcast anhören", Datum.minuten(folge.audio?.seconds)].compactMap { $0 }.joined(separator: " · "),
                  systemImage: laeuft ? "pause.fill" : "play.fill")
        }
        .buttonStyle(Hauptknopf())
    }
}

struct MeldungKarte: View {
    @State private var artikel: URL?
    let meldung: Meldung

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Kapitelmarke(meldung.topic)
            Text(meldung.title).font(.title3.weight(.semibold)).foregroundStyle(Color.schrift)
                .accessibilityAddTraits(.isHeader)
            Text(untertitel).font(.footnote).foregroundStyle(Color.schriftGedaempft)
            Text(meldung.summary).font(.callout).foregroundStyle(Color.schriftGedaempft)
            HStack(alignment: .firstTextBaseline, spacing: 10) {
                Text("✦").foregroundStyle(Color.akzentRand).accessibilityHidden(true)
                Text(meldung.whyItMatters).font(.callout).foregroundStyle(Color.schrift)
            }
            if let url = URL(string: meldung.url), url.scheme?.hasPrefix("http") == true {
                Button { artikel = url } label: {
                    Label("Zum Artikel", systemImage: "arrow.up.right").font(.headline)
                        .labelStyle(.titleAndIcon).frame(minHeight: 44)
                }
                .foregroundStyle(Color.textAkzent)
            }
        }
        .karte()
        .sheet(item: $artikel) { Artikel(url: $0).ignoresSafeArea() }
    }

    private var untertitel: String {
        let gruppe = meldung.targetGroup.map { $0 == "beide" ? "Privatkunden und KMU-Inhaber" : $0 }
        return [gruppe.map { "Für \($0)" }, meldung.source].compactMap { $0 }.joined(separator: " · ")
    }
}

extension URL: @retroactive Identifiable {
    public var id: String { absoluteString }
}

private struct Artikel: UIViewControllerRepresentable {
    let url: URL
    func makeUIViewController(context: Context) -> SFSafariViewController { SFSafariViewController(url: url) }
    func updateUIViewController(_ controller: SFSafariViewController, context: Context) {}
}

struct BreakingKarte: View {
    let news: BreakingNews
    var body: some View {
        NavigationLink(value: Ziel.breaking(news.id)) {
            VStack(alignment: .leading, spacing: 8) {
                Kapitelmarke("Breaking News · \(news.time)")
                Text(news.headline).font(.headline).foregroundStyle(Color.schrift)
                    .multilineTextAlignment(.leading)
            }
            .karte(.mintKraeftig)
            .overlay(RoundedRectangle(cornerRadius: Mass.radius).stroke(Color.akzentRand))
        }
        .buttonStyle(.plain)
    }
}

struct BreakingAnsicht: View {
    @Environment(NewsSpeicher.self) private var news
    let id: String

    var body: some View {
        VStack(alignment: .leading, spacing: 24) {
            if let eintrag = news.verzeichnis?.breaking.first(where: { $0.id == id }) {
                Seitentitel(marke: "\(Datum.text(eintrag.date)), \(eintrag.time)", titel: eintrag.headline)
                MeldungKarte(meldung: eintrag.meldung)
            } else {
                Platzhalter()
            }
        }
        .seite()
        .navigationTitle("Breaking News").navigationBarTitleDisplayMode(.inline)
    }
}

struct ArchivAnsicht: View {
    @Environment(NewsSpeicher.self) private var news

    var body: some View {
        VStack(alignment: .leading, spacing: 32) {
            if let breaking = news.verzeichnis?.breaking, !breaking.isEmpty {
                abschnitt("Breaking News") {
                    ForEach(breaking) { zeile("\(Datum.text($0.date)), \($0.time)", $0.headline, .breaking($0.id)) }
                }
            }
            abschnitt("Briefings") {
                ForEach(news.verzeichnis?.briefings ?? []) { zeile(Datum.text($0.date), $0.headline, .briefing($0.date)) }
            }
        }
        .seite()
        .refreshable { await news.laden() }
        .navigationTitle("Archiv").navigationBarTitleDisplayMode(.inline)
    }

    private func abschnitt(_ titel: String, @ViewBuilder inhalt: () -> some View) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(titel).font(.title2.weight(.semibold)).foregroundStyle(Color.schrift)
                .accessibilityAddTraits(.isHeader)
            LazyVStack(spacing: 0, content: inhalt)
        }
    }

    private func zeile(_ datum: String, _ titel: String, _ ziel: Ziel) -> some View {
        NavigationLink(value: ziel) {
            VStack(alignment: .leading, spacing: 4) {
                Text(datum).font(.footnote).foregroundStyle(Color.schriftGedaempft)
                Text(titel).font(.headline).foregroundStyle(Color.schrift).multilineTextAlignment(.leading)
            }
            .frame(maxWidth: .infinity, alignment: .leading).padding(.vertical, 14)
            .contentShape(.rect)
            .overlay(alignment: .bottom) { Color.linie.frame(height: 1) }
        }
        .buttonStyle(.plain)
    }
}

/// Steht da, solange ein Inhalt fehlt: erst der Ladekreis, dann der Grund.
private struct Platzhalter: View {
    @Environment(NewsSpeicher.self) private var news
    var body: some View {
        if news.laedt || (news.verzeichnis == nil && news.fehler == nil) {
            ProgressView().frame(maxWidth: .infinity).padding(.top, 120)
        } else {
            Ladefehler(text: news.fehler ?? "Dieser Beitrag ist nicht verfügbar.")
        }
    }
}

struct Ladefehler: View {
    @Environment(NewsSpeicher.self) private var news
    let text: String
    var erneut: (() async -> Void)?

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            Text(text).font(.callout).foregroundStyle(Color.schrift)
            Button("Erneut versuchen") { Task { await (erneut ?? news.laden)() } }.buttonStyle(Hauptknopf())
        }
        .karte()
    }
}
