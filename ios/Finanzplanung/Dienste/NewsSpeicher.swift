import Foundation
import Observation

/// Lädt Briefings und Breaking News von der Website und merkt sie sich für unterwegs.
@MainActor @Observable
final class NewsSpeicher {
    private(set) var verzeichnis: Verzeichnis?
    private(set) var briefings: [String: Briefing] = [:]
    private(set) var fehler: String?
    private(set) var laedt = false
    private(set) var briefingFehler: Set<String> = []

    nonisolated static let website: URL = {
        #if DEBUG
        if let test = UserDefaults.standard.string(forKey: "baseURL"), let url = URL(string: test) { return url }
        #endif
        return URL(string: "https://finanzplanung.outoftheboxlab.ch")!
    }()

    var neuestes: Kurzbriefing? { verzeichnis?.briefings.first }
    var breakingHeute: [BreakingNews] { verzeichnis?.breaking.filter { $0.date == Datum.heute } ?? [] }

    func laden() async {
        laedt = true
        defer { laedt = false }
        if verzeichnis == nil { verzeichnis = gemerkt("api/v1/index.json") }
        do {
            verzeichnis = try await holen("api/v1/index.json")
            fehler = nil
        } catch is CancellationError {
        } catch let e as URLError where e.code == .cancelled {
        } catch {
            fehler = "Die Briefings konnten nicht geladen werden. Bitte prüfen Sie die Internetverbindung."
        }
        if let neuestes { await briefingLaden(neuestes.date) }
    }

    func briefingLaden(_ datum: String) async {
        guard briefings[datum] == nil else { return }
        let pfad = "briefings/\(datum).json"
        if let alt: Briefing = gemerkt(pfad) {
            briefings[datum] = alt
        } else if let neu: Briefing = try? await holen(pfad) {
            briefings[datum] = neu
            briefingFehler.remove(datum)
        } else if !Task.isCancelled {
            briefingFehler.insert(datum)
        }
    }

    private static let decoder: JSONDecoder = {
        let d = JSONDecoder()
        d.keyDecodingStrategy = .convertFromSnakeCase
        return d
    }()

    private func holen<T: Decodable>(_ pfad: String) async throws -> T {
        let anfrage = URLRequest(url: Self.website.appending(path: pfad),
                                 cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 20)
        let (daten, antwort) = try await URLSession.shared.data(for: anfrage)
        guard (antwort as? HTTPURLResponse)?.statusCode == 200 else { throw URLError(.badServerResponse) }
        let wert = try Self.decoder.decode(T.self, from: daten)
        try? daten.write(to: datei(pfad), options: .atomic)
        return wert
    }

    private func gemerkt<T: Decodable>(_ pfad: String) -> T? {
        (try? Data(contentsOf: datei(pfad))).flatMap { try? Self.decoder.decode(T.self, from: $0) }
    }

    private func datei(_ pfad: String) -> URL {
        URL.cachesDirectory.appending(path: pfad.replacingOccurrences(of: "/", with: "-"))
    }
}
