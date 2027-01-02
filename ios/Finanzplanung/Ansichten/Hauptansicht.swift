import SwiftUI

struct Hauptansicht: View {
    @Environment(Navigation.self) private var navigation
    @Environment(PushDienst.self) private var push
    @AppStorage("willkommenGesehen") private var willkommenGesehen = false

    var body: some View {
        @Bindable var navigation = navigation
        TabView(selection: $navigation.bereich) {
            NavigationStack(path: $navigation.pfad) { HeuteAnsicht().mitZielen() }
                .tabItem { Label("Heute", systemImage: "newspaper") }.tag(Bereich.heute)
            NavigationStack { ArchivAnsicht().mitZielen() }
                .tabItem { Label("Archiv", systemImage: "archivebox") }.tag(Bereich.archiv)
            NavigationStack { PodcastAnsicht() }
                .tabItem { Label("Podcast", systemImage: "headphones") }.tag(Bereich.podcast)
            NavigationStack { EinstellungenAnsicht() }
                .tabItem { Label("Einstellungen", systemImage: "gearshape") }.tag(Bereich.einstellungen)
        }
        .sheet(isPresented: Binding(get: { !willkommenGesehen }, set: { willkommenGesehen = !$0 })) {
            // Auf dem Mac erbt ein Sheet die Umgebung nicht, ohne diese Zeile stürzt die App dort ab.
            WillkommenAnsicht { willkommenGesehen = true }.environment(push)
        }
    }
}

private extension View {
    func mitZielen() -> some View {
        navigationDestination(for: Ziel.self) { ziel in
            switch ziel {
            case .briefing(let datum): BriefingAnsicht(datum: datum)
            case .breaking(let id): BreakingAnsicht(id: id)
            }
        }
    }
}

struct WillkommenAnsicht: View {
    @Environment(PushDienst.self) private var push
    let fertig: () -> Void

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 24) {
                Image("Motiv").resizable().scaledToFit().frame(width: 72, height: 72)
                    .accessibilityHidden(true)
                Seitentitel(marke: "Finanzminze", titel: "Die Themen für Ihr nächstes Kundengespräch")
                VStack(alignment: .leading, spacing: 16) {
                    punkt("Um 06:00", "Das Tagesbriefing mit den wichtigsten Meldungen zur Finanzplanung.")
                    punkt("Breaking News", "Um 11:00 und 15:00 wird geprüft, ob etwas Dringendes passiert ist. Nur dann melden wir uns.")
                    punkt("Als Podcast", "Das Briefing zum Anhören, auch unterwegs.")
                }
            }
            .padding(24).padding(.top, 24)
        }
        .safeAreaInset(edge: .bottom) {
            VStack(spacing: 4) {
                Button("Push einschalten") { Task { await push.erlauben(); fertig() } }
                    .buttonStyle(Hauptknopf())
                Button("Später", action: fertig).frame(minHeight: 44).foregroundStyle(Color.schriftGedaempft)
            }
            .padding(.horizontal, 24).padding(.vertical, 12).background(Color.grund)
        }
        .background(Color.grund)
        .interactiveDismissDisabled()
    }

    private func punkt(_ titel: String, _ text: String) -> some View {
        HStack(alignment: .firstTextBaseline, spacing: 12) {
            Text("✦").foregroundStyle(Color.akzentRand).accessibilityHidden(true)
            VStack(alignment: .leading, spacing: 2) {
                Text(titel).font(.headline).foregroundStyle(Color.schrift)
                Text(text).font(.callout).foregroundStyle(Color.schriftGedaempft)
            }
        }
    }
}
