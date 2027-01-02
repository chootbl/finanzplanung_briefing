import SwiftUI
import UserNotifications

@main
struct FinanzplanungApp: App {
    @UIApplicationDelegateAdaptor(AppDelegate.self) private var delegate
    @Environment(\.scenePhase) private var phase
    @AppStorage("darstellung") private var darstellung = Darstellung.dunkel

    var body: some Scene {
        WindowGroup {
            Hauptansicht()
                .environment(delegate.news)
                .environment(delegate.push)
                .environment(delegate.navigation)
                .environment(delegate.player)
                .tint(.textAkzent)
                .preferredColorScheme(darstellung.schema)
        }
        .onChange(of: phase, initial: true) { _, neu in
            guard neu == .active else { return }
            // Getrennt, weil iOS die Frage nach dem Push-Status manchmal erst spät oder gar nicht beantwortet
            Task { await delegate.news.laden() }
            Task { await delegate.push.statusLesen() }
        }
    }
}

final class AppDelegate: NSObject, UIApplicationDelegate, UNUserNotificationCenterDelegate {
    let news = NewsSpeicher()
    let push = PushDienst()
    let navigation = Navigation()
    let player = PodcastPlayer()

    func application(_ application: UIApplication,
                     didFinishLaunchingWithOptions options: [UIApplication.LaunchOptionsKey: Any]? = nil) -> Bool {
        UNUserNotificationCenter.current().delegate = self
        push.starten()
        return true
    }

    func application(_ application: UIApplication,
                     didRegisterForRemoteNotificationsWithDeviceToken token: Data) {
        push.geraeteTokenErhalten(token)
    }

    func application(_ application: UIApplication,
                     didFailToRegisterForRemoteNotificationsWithError error: Error) {
        print("Push-Registrierung fehlgeschlagen: \(error.localizedDescription)")
    }

    // Nachricht trifft ein, während die App offen ist
    func userNotificationCenter(_ center: UNUserNotificationCenter,
                                willPresent notification: UNNotification,
                                withCompletionHandler fertig: @escaping (UNNotificationPresentationOptions) -> Void) {
        fertig([.banner, .list, .sound])
        Task { await news.laden() }
    }

    // Tipp auf eine Nachricht
    func userNotificationCenter(_ center: UNUserNotificationCenter,
                                didReceive response: UNNotificationResponse,
                                withCompletionHandler fertig: @escaping () -> Void) {
        let info = response.notification.request.content.userInfo
        navigation.oeffnen(art: info["type"] as? String, id: info["id"] as? String)
        Task { await news.laden() }
        fertig()
    }
}
