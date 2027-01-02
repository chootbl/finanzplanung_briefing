import Observation

enum Bereich: Hashable { case heute, archiv, podcast, einstellungen }

enum Ziel: Hashable {
    case briefing(String)
    case breaking(String)
}

@MainActor @Observable
final class Navigation {
    var bereich = Bereich.heute
    var pfad: [Ziel] = []

    /// Öffnet, worauf eine Pushnachricht zeigt.
    func oeffnen(art: String?, id: String?) {
        bereich = .heute
        switch (art, id) {
        case ("breaking", let id?): pfad = [.breaking(id)]
        case ("briefing", let id?) where id != Datum.heute: pfad = [.briefing(id)]
        default: pfad = []
        }
    }
}
