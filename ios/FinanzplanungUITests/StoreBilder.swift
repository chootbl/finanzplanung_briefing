import XCTest

/// Nimmt die Bilder für den App Store auf, mit den echten Inhalten der Website (siehe ios/store/bilder.sh).
final class StoreBilder: XCTestCase {
    private let app = XCUIApplication()

    private func bild(_ name: String) {
        let anhang = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        anhang.name = name
        anhang.lifetime = .keepAlways
        add(anhang)
    }

    func testBilder() {
        continueAfterFailure = false
        app.launchArguments = ["-willkommenGesehen", "YES", "-darstellung", "dunkel"]
        app.launch()
        XCTAssertTrue(app.buttons["Zum Artikel"].firstMatch.waitForExistence(timeout: 30))
        bild("1-heute")
        app.swipeUp(velocity: .slow)
        sleep(2)
        bild("2-meldungen")

        app.tabBars.buttons["Podcast"].tap()
        let folge = app.buttons.matching(NSPredicate(format: "label CONTAINS 'Min.'")).firstMatch
        XCTAssertTrue(folge.waitForExistence(timeout: 10))
        folge.tap()
        let position = app.staticTexts["position"]
        XCTAssertTrue(position.waitForExistence(timeout: 10))
        let laeuft = expectation(for: NSPredicate(format: "label >= '0:05'"), evaluatedWith: position)
        wait(for: [laeuft], timeout: 40)
        bild("3-podcast")
        app.buttons["Player schliessen"].tap()

        app.tabBars.buttons["Archiv"].tap()
        XCTAssertTrue(app.staticTexts["Briefings"].waitForExistence(timeout: 10))
        bild("4-archiv")
    }
}
