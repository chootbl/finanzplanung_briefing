import XCTest

/// Läuft gegen eine lokal ausgelieferte Website (siehe .github/workflows/tests.yml).
final class AblaufTests: XCTestCase {
    private let app = XCUIApplication()

    override func setUp() {
        continueAfterFailure = false
        app.launchArguments = ["-baseURL", "http://localhost:8000"]
    }

    private func starten(willkommen: Bool = false) {
        if !willkommen { app.launchArguments += ["-willkommenGesehen", "YES"] }
        app.launch()
    }

    private func bild(_ name: String) {
        let anhang = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        anhang.name = name
        anhang.lifetime = .keepAlways
        add(anhang)
    }

    func testLesenUndArchiv() {
        starten()
        XCTAssertTrue(app.buttons["Zum Artikel"].firstMatch.waitForExistence(timeout: 20))
        XCTAssertTrue(app.descendants(matching: .any)["marke"].firstMatch.exists)
        bild("1-heute")
        app.swipeUp()
        bild("2-meldungen")

        app.tabBars.buttons["Archiv"].tap()
        XCTAssertTrue(app.staticTexts["Briefings"].waitForExistence(timeout: 5))
        bild("3-archiv")
        app.buttons.matching(NSPredicate(format: "label CONTAINS 'Testmeldung'")).firstMatch.tap()
        XCTAssertTrue(app.navigationBars["Breaking News"].waitForExistence(timeout: 5))
        XCTAssertTrue(app.buttons["Zum Artikel"].waitForExistence(timeout: 5))
        bild("4-breaking")
    }

    func testHelleDarstellung() {
        app.launchArguments += ["-darstellung", "hell"]
        starten()
        XCTAssertTrue(app.buttons["Zum Artikel"].firstMatch.waitForExistence(timeout: 20))
        bild("8-hell")
    }

    func testPodcastSpielt() {
        starten()
        let knopf = app.buttons.matching(NSPredicate(format: "label BEGINSWITH 'Podcast anhören'")).firstMatch
        XCTAssertTrue(knopf.waitForExistence(timeout: 20))
        knopf.tap()
        let position = app.staticTexts["position"]
        XCTAssertTrue(position.waitForExistence(timeout: 5))
        let laeuft = expectation(for: NSPredicate(format: "label != '0:00'"), evaluatedWith: position)
        wait(for: [laeuft], timeout: 20)
        app.tabBars.buttons["Podcast"].tap()
        app.buttons["30 Sekunden vor"].tap()
        let gesprungen = expectation(for: NSPredicate(format: "label >= '0:30'"), evaluatedWith: position)
        wait(for: [gesprungen], timeout: 10)
        bild("5-podcast")
        app.buttons["Player schliessen"].tap()
        XCTAssertTrue(position.waitForNonExistence(timeout: 5))
    }

    /// Nebenher schickt der Workflow mit «simctl push» laufend dieselbe Breaking News.
    func testPushErlaubenUndAntippen() {
        starten(willkommen: true)
        let an = app.buttons["Push einschalten"]
        XCTAssertTrue(an.waitForExistence(timeout: 10))
        bild("0-willkommen")
        an.tap()
        let system = XCUIApplication(bundleIdentifier: "com.apple.springboard")
        // «Erlauben» steht je nach Systemsprache anders da, ist aber immer der letzte Knopf
        let frage = system.alerts.firstMatch
        XCTAssertTrue(frage.waitForExistence(timeout: 10))
        frage.buttons.element(boundBy: frage.buttons.count - 1).tap()

        app.tabBars.buttons["Einstellungen"].tap()
        XCTAssertTrue(app.switches.firstMatch.waitForExistence(timeout: 10))
        bild("6-einstellungen")
        app.swipeUp()
        XCTAssertTrue(app.descendants(matching: .any)["Datenschutz"].firstMatch.waitForExistence(timeout: 5))
        app.swipeUp()
        XCTAssertTrue(app.descendants(matching: .any)["fusszeile"].firstMatch.isHittable)
        bild("6b-ueber")

        XCUIDevice.shared.press(.home)
        let nachricht = system.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS 'Testmeldung'")).firstMatch
        XCTAssertTrue(nachricht.waitForExistence(timeout: 60), system.debugDescription)
        bild("7-push")
        // Die Mitteilung verschwindet nach wenigen Sekunden von selbst. Darum tippt der Test auf ihre
        // Position und wartet auf die nächste, falls sie gerade weg war.
        let offen = app.navigationBars["Breaking News"]
        for _ in 1...6 where !offen.exists {
            guard nachricht.waitForExistence(timeout: 15) else { continue }
            let rahmen = nachricht.frame
            system.coordinate(withNormalizedOffset: .zero)
                .withOffset(CGVector(dx: rahmen.midX, dy: rahmen.midY)).tap()
            _ = offen.waitForExistence(timeout: 10)
        }
        XCTAssertTrue(offen.exists)
        XCTAssertTrue(app.buttons["Zum Artikel"].waitForExistence(timeout: 10))
    }
}
