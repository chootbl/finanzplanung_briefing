import Foundation

/// Inhaltsverzeichnis der App: api/v1/index.json
struct Verzeichnis: Codable {
    var briefings: [Kurzbriefing]
    var breaking: [BreakingNews]
}

struct Kurzbriefing: Codable, Identifiable, Hashable {
    let date: String
    let headline: String
    let pushText: String
    let audio: Audio?
    var id: String { date }

    struct Audio: Codable, Hashable {
        let url: URL
        let seconds: Int?
    }
}

/// Ein ganzes Briefing: briefings/<Datum>.json
struct Briefing: Codable {
    let headline: String
    let items: [Meldung]
}

struct Meldung: Codable, Hashable {
    let topic: String
    let title: String
    let summary: String
    let targetGroup: String?
    let whyItMatters: String
    let url: String
    let source: String
}

struct BreakingNews: Codable, Identifiable, Hashable {
    let id: String
    let date: String
    let time: String
    let headline: String
    let topic: String
    let title: String
    let summary: String
    let targetGroup: String?
    let whyItMatters: String
    let url: String
    let source: String

    var meldung: Meldung {
        Meldung(topic: topic, title: title, summary: summary, targetGroup: targetGroup,
                whyItMatters: whyItMatters, url: url, source: source)
    }
}

enum Datum {
    private static func format(_ muster: String) -> DateFormatter {
        let f = DateFormatter()
        f.locale = Locale(identifier: "de_CH")
        f.timeZone = TimeZone(identifier: "Europe/Zurich")
        f.dateFormat = muster
        return f
    }
    private static let iso = format("yyyy-MM-dd")
    private static let lang = format("EEEE, d. MMMM yyyy")

    static var heute: String { iso.string(from: .now) }

    static func text(_ tag: String) -> String { tag == heute ? "Heute" : ausgeschrieben(tag) }

    static func ausgeschrieben(_ tag: String) -> String { iso.date(from: tag).map(lang.string) ?? tag }

    static func minuten(_ sekunden: Int?) -> String? {
        sekunden.map { "\(max(1, Int((Double($0) / 60).rounded()))) Min." }
    }
}
