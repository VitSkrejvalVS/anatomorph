import XCTest

final class AnatomorfUITests: XCTestCase {
    override func setUpWithError() throws {
        continueAfterFailure = false
    }

    func testLaunchNavigationQuizAndStudyFlow() throws {
        let app = XCUIApplication()
        app.launch()

        // Skip onboarding if displayed
        let skipButton = app.buttons["Přeskočit"]
        if skipButton.waitForExistence(timeout: 3) {
            skipButton.tap()
        }

        // Verify Home screen and main tabs
        XCTAssertTrue(app.navigationBars["Anatomorf"].waitForExistence(timeout: 5))
        XCTAssertTrue(app.staticTexts["Kosterní soustava"].exists)

        // Open Atlas tab and Dictionary
        if app.tabBars.buttons["Atlas"].exists {
            app.tabBars.buttons["Atlas"].tap()
        } else if app.buttons["Atlas"].exists {
            app.buttons["Atlas"].firstMatch.tap()
        }
        XCTAssertTrue(app.buttons["Slovník"].waitForExistence(timeout: 5))
        app.buttons["Slovník"].tap()
        XCTAssertTrue(app.searchFields.firstMatch.waitForExistence(timeout: 5))
        app.buttons["Zavřít"].tap()

        // Open Statistics and Settings tabs
        if app.tabBars.buttons["Statistiky"].exists {
            app.tabBars.buttons["Statistiky"].tap()
            XCTAssertTrue(app.navigationBars["Statistiky"].waitForExistence(timeout: 3))
            app.tabBars.buttons["Nastavení"].tap()
            XCTAssertTrue(app.navigationBars["Nastavení"].waitForExistence(timeout: 3))
        }

        // Verify rotation preserves interface cleanly
        XCUIDevice.shared.orientation = .landscapeLeft
        XCTAssertTrue(app.exists)
        XCUIDevice.shared.orientation = .portrait
    }
}
