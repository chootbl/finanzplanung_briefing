import SwiftUI

struct PodcastAnsicht: View {
    @Environment(NewsSpeicher.self) private var news
    @Environment(PodcastPlayer.self) private var player

    private var folgen: [Kurzbriefing] { news.verzeichnis?.briefings.filter { $0.audio != nil } ?? [] }

    var body: some View {
        VStack(alignment: .leading, spacing: 24) {
            Seitentitel(marke: "Podcast", titel: "Das Briefing zum Anhören")
            LazyVStack(spacing: 0) {
                ForEach(folgen) { folge in zeile(folge) }
            }
        }
        .seite()
        .refreshable { await news.laden() }
        .navigationTitle("Podcast").navigationBarTitleDisplayMode(.inline)
    }

    private func zeile(_ folge: Kurzbriefing) -> some View {
        let laeuft = player.folge == folge && player.laeuft
        return Button { player.umschalten(folge) } label: {
            HStack(spacing: 16) {
                Image(systemName: laeuft ? "pause.fill" : "play.fill")
                    .frame(width: 44, height: 44)
                    .foregroundStyle(Color.schrift)
                    .background(Color.mintKraeftig, in: .rect(cornerRadius: Mass.radius))
                VStack(alignment: .leading, spacing: 4) {
                    Text([Datum.text(folge.date), Datum.minuten(folge.audio?.seconds)].compactMap { $0 }.joined(separator: " · "))
                        .font(.footnote).foregroundStyle(Color.schriftGedaempft)
                    Text(folge.headline).font(.headline).foregroundStyle(Color.schrift)
                        .multilineTextAlignment(.leading)
                }
                Spacer(minLength: 0)
            }
            .padding(.vertical, 14).contentShape(.rect)
            .overlay(alignment: .bottom) { Color.linie.frame(height: 1) }
        }
        .buttonStyle(.plain)
        .accessibilityHint(laeuft ? "Hält die Folge an" : "Spielt die Folge ab")
    }
}

/// Steht über der Tableiste, solange eine Folge geladen ist.
struct PlayerLeiste: View {
    @Environment(PodcastPlayer.self) private var player

    var body: some View {
        if let folge = player.folge {
            VStack(spacing: 6) {
                HStack {
                    Text(player.fehler ? "Die Folge konnte nicht geladen werden" : folge.headline)
                        .font(.subheadline.weight(.semibold)).foregroundStyle(Color.schrift).lineLimit(1)
                    Spacer()
                    Button("Player schliessen", systemImage: "xmark") { player.schliessen() }
                        .labelStyle(.iconOnly).frame(width: 44, height: 32)
                        .foregroundStyle(Color.schriftGedaempft)
                }
                Slider(value: Binding(get: { player.position }, set: { player.gehe(zu: $0) }),
                       in: 0...max(player.dauer, 1))
                    .tint(Color.akzentRand)
                    .accessibilityLabel("Position")
                HStack {
                    Text(zeit(player.position)).accessibilityIdentifier("position")
                    Spacer()
                    taste("15 Sekunden zurück", "gobackward.15") { player.springen(-15) }
                    taste(player.laeuft ? "Anhalten" : "Abspielen",
                          player.laeuft ? "pause.fill" : "play.fill") { player.umschalten(folge) }
                    taste("30 Sekunden vor", "goforward.30") { player.springen(30) }
                    Spacer()
                    Button("\(player.tempo.formatted(.number.locale(Locale(identifier: "de_CH"))))×") { player.naechstesTempo() }
                        .accessibilityLabel("Tempo").frame(minWidth: 44, minHeight: 44)
                }
                .font(.footnote.monospacedDigit()).foregroundStyle(Color.schriftGedaempft)
            }
            .padding(.horizontal, 16).padding(.top, 8)
            .background(Color.flaeche, in: .rect(cornerRadius: Mass.radius))
            .overlay(RoundedRectangle(cornerRadius: Mass.radius).stroke(Color.linie))
            .padding(.horizontal, 12).padding(.bottom, 8)
        }
    }

    private func taste(_ name: String, _ symbol: String, aktion: @escaping () -> Void) -> some View {
        Button(name, systemImage: symbol, action: aktion)
            .labelStyle(.iconOnly).font(.title3).foregroundStyle(Color.schrift)
            .frame(width: 52, height: 44)
    }

    private func zeit(_ sekunden: Double) -> String {
        Duration.seconds(sekunden).formatted(.time(pattern: .minuteSecond))
    }
}
