import FirebaseCore
import FirebaseMessaging
import Observation
import UIKit
import UserNotifications

/// Push über Firebase Cloud Messaging. Die App abonniert die Themen «briefing» und «breaking»;
/// einen eigenen Server und Benutzerkonten braucht es nicht.
@MainActor @Observable
final class PushDienst: NSObject, MessagingDelegate {
    enum Thema: String, CaseIterable { case briefing, breaking }

    private(set) var status = UNAuthorizationStatus.notDetermined
    private var aus: Set<String> = Set(UserDefaults.standard.stringArray(forKey: "pushAus") ?? [])

    /// Ohne GoogleService-Info.plist (siehe ios/README.md) läuft die App, aber ohne Push.
    private var eingerichtet: Bool { FirebaseApp.app() != nil }

    func starten() {
        if Bundle.main.url(forResource: "GoogleService-Info", withExtension: "plist") != nil {
            FirebaseApp.configure()
            Messaging.messaging().delegate = self
        }
        Task { await statusLesen() }
    }

    func statusLesen() async {
        status = await UNUserNotificationCenter.current().notificationSettings().authorizationStatus
        if status == .authorized { UIApplication.shared.registerForRemoteNotifications() }
    }

    func erlauben() async {
        _ = try? await UNUserNotificationCenter.current().requestAuthorization(options: [.alert, .sound])
        await statusLesen()
    }

    func istAn(_ thema: Thema) -> Bool { !aus.contains(thema.rawValue) }

    func setzen(_ thema: Thema, an: Bool) {
        if an { aus.remove(thema.rawValue) } else { aus.insert(thema.rawValue) }
        UserDefaults.standard.set(Array(aus), forKey: "pushAus")
        abgleichen()
    }

    func geraeteTokenErhalten(_ token: Data) {
        guard eingerichtet else { return }
        Messaging.messaging().apnsToken = token
        abgleichen()
    }

    private func abgleichen() {
        guard eingerichtet, Messaging.messaging().apnsToken != nil else { return }
        for thema in Thema.allCases {
            if istAn(thema) {
                Messaging.messaging().subscribe(toTopic: thema.rawValue)
            } else {
                Messaging.messaging().unsubscribe(fromTopic: thema.rawValue)
            }
        }
    }

    nonisolated func messaging(_ messaging: Messaging, didReceiveRegistrationToken token: String?) {
        Task { @MainActor in abgleichen() }
    }
}
