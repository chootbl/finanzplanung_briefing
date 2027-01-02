import SwiftUI

// Farben, Schriftgrade und Radius aus dem Designsystem outoftheboxlab (Mint, Stand 31.12.2026).

extension Color {
    private init(hell: UInt32, dunkel: UInt32) {
        func farbe(_ hex: UInt32) -> UIColor {
            UIColor(red: CGFloat(hex >> 16 & 0xFF) / 255, green: CGFloat(hex >> 8 & 0xFF) / 255,
                    blue: CGFloat(hex & 0xFF) / 255, alpha: 1)
        }
        self.init(uiColor: UIColor { $0.userInterfaceStyle == .dark ? farbe(dunkel) : farbe(hell) })
    }

    static let grund = Color(hell: 0xFBFAF8, dunkel: 0x14171A)
    static let flaeche = Color(hell: 0xFFFFFF, dunkel: 0x1C2023)
    static let linie = Color(hell: 0xE4E2DD, dunkel: 0x2B3134)
    static let schrift = Color(hell: 0x1D2422, dunkel: 0xEEF1F0)
    static let schriftGedaempft = Color(hell: 0x55605C, dunkel: 0xA3ADAA)
    static let akzent = Color(hell: 0x7FC9C2, dunkel: 0x7FC9C2)
    static let akzentRand = Color(hell: 0x3C8F87, dunkel: 0x7FC9C2)
    static let aufAkzent = Color(hell: 0x10201F, dunkel: 0x10201F)
    static let textAkzent = Color(hell: 0x1D2422, dunkel: 0x7FC9C2)
    static let mintFlaeche = Color(hell: 0xDDF0ED, dunkel: 0x1F2F2E)
    static let mintKraeftig = Color(hell: 0xC3E4DF, dunkel: 0x294342)
}

enum Mass {
    static let radius: CGFloat = 6.5
    static let karte: CGFloat = 20
    static let seite: CGFloat = 20
}

enum Darstellung: String, CaseIterable, Identifiable {
    case dunkel, hell, system
    var id: Self { self }
    var name: String {
        switch self {
        case .dunkel: "Dunkel"
        case .hell: "Hell"
        case .system: "Wie iPhone"
        }
    }
    var schema: ColorScheme? {
        switch self {
        case .dunkel: .dark
        case .hell: .light
        case .system: nil
        }
    }
}

/// Kapitelmarke in Grossbuchstaben über einer Headline.
struct Kapitelmarke: View {
    let text: String
    init(_ text: String) { self.text = text }
    var body: some View {
        Text(text).font(.caption.weight(.semibold)).tracking(1.2).textCase(.uppercase)
            .foregroundStyle(Color.textAkzent)
    }
}

struct Seitentitel: View {
    let marke: String
    let titel: String
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Kapitelmarke(marke)
            Text(titel).font(.title.weight(.semibold)).foregroundStyle(Color.schrift)
                .accessibilityAddTraits(.isHeader)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }
}

/// Die eine Hauptaktion einer Ansicht.
struct Hauptknopf: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(.headline).foregroundStyle(Color.aufAkzent)
            .frame(maxWidth: .infinity, minHeight: 50).padding(.horizontal, 16)
            .background(Color.akzent, in: .rect(cornerRadius: Mass.radius))
            .overlay(RoundedRectangle(cornerRadius: Mass.radius).stroke(Color.akzentRand))
            .opacity(configuration.isPressed ? 0.8 : 1)
    }
}

extension View {
    func karte(_ farbe: Color = .mintFlaeche) -> some View {
        frame(maxWidth: .infinity, alignment: .leading)
            .padding(Mass.karte)
            .background(farbe, in: .rect(cornerRadius: Mass.radius))
    }

    /// Titel der vier Hauptseiten: statt des Textes steht oben das Logo von Finanzminze.
    func markenkopf(_ titel: String) -> some View {
        navigationTitle(titel).navigationBarTitleDisplayMode(.inline)
            .toolbar { ToolbarItem(placement: .principal) { Marke() } }
    }

    /// Scrollbare Seite auf dem Seitengrund, mit Fusszeile und Platz für den Player.
    func seite() -> some View {
        modifier(Seite())
    }
}

private struct Seite: ViewModifier {
    func body(content: Content) -> some View {
        ScrollView {
            VStack(spacing: 40) {
                content
                Fusszeile()
            }
            .padding(.horizontal, Mass.seite).padding(.vertical, 16)
        }
        .background(Color.grund)
        .safeAreaInset(edge: .bottom, spacing: 0) { PlayerLeiste() }
    }
}

/// Logo von Finanzminze: das Motiv des App-Symbols mit dem Namen.
private struct Marke: View {
    var body: some View {
        HStack(spacing: 8) {
            Image("Motiv").resizable().scaledToFit().frame(width: 28, height: 28)
            Text("Finanzminze").font(.headline).foregroundStyle(Color.schrift)
        }
        .accessibilityElement(children: .ignore)
        .accessibilityLabel("Finanzminze")
        .accessibilityIdentifier("marke")
    }
}

private struct Fusszeile: View {
    private let jahr = String(Calendar(identifier: .gregorian).component(.year, from: .now))

    var body: some View {
        Link(destination: URL(string: "https://www.outoftheboxlab.ch")!) {
            VStack(spacing: 4) {
                Image("Logo").resizable().scaledToFit().frame(width: 150)
                Text("© \(jahr) outoftheboxlab").font(.footnote).foregroundStyle(Color.schriftGedaempft)
            }
            .frame(maxWidth: .infinity).padding(.top, 20).contentShape(.rect)
        }
        .overlay(alignment: .top) { Color.linie.frame(height: 1) }
        .accessibilityLabel("Copyright \(jahr) outoftheboxlab, Website öffnen")
        .accessibilityIdentifier("fusszeile")
    }
}
