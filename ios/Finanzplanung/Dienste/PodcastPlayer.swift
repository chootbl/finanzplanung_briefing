import AVFoundation
import MediaPlayer
import Observation

/// Spielt die Podcast-Folgen, auch im Hintergrund und mit Steuerung auf dem Sperrbildschirm.
@MainActor @Observable
final class PodcastPlayer {
    private(set) var folge: Kurzbriefing?
    private(set) var laeuft = false
    private(set) var position = 0.0
    private(set) var dauer = 0.0
    private(set) var fehler = false
    private(set) var tempo: Float = 1

    @ObservationIgnored private let player = AVPlayer()
    @ObservationIgnored private var bereit = false
    @ObservationIgnored private var beobachter: NSKeyValueObservation?

    func umschalten(_ neu: Kurzbriefing) {
        if folge == neu, !fehler { laeuft ? pausieren() : fortsetzen() } else { starten(neu) }
    }

    func springen(_ sekunden: Double) { gehe(zu: position + sekunden) }

    func gehe(zu sekunden: Double) {
        position = min(max(0, sekunden), dauer)
        player.seek(to: CMTime(seconds: position, preferredTimescale: 600))
        sperrbildschirm()
    }

    func naechstesTempo() {
        tempo = switch tempo { case 1: 1.25; case 1.25: 1.5; default: 1 }
        player.defaultRate = tempo
        if laeuft { player.rate = tempo }
        sperrbildschirm()
    }

    func schliessen() {
        pausieren()
        player.replaceCurrentItem(with: nil)
        folge = nil
        MPNowPlayingInfoCenter.default().nowPlayingInfo = nil
    }

    private func starten(_ neu: Kurzbriefing) {
        guard let audio = neu.audio else { return }
        vorbereiten()
        folge = neu
        position = 0
        dauer = Double(audio.seconds ?? 0)
        fehler = false
        player.replaceCurrentItem(with: AVPlayerItem(url: audio.url))
        fortsetzen()
    }

    private func fortsetzen() {
        try? AVAudioSession.sharedInstance().setActive(true)
        if dauer > 0, position >= dauer - 1 { gehe(zu: 0) }
        player.play()
        laeuft = true
        sperrbildschirm()
    }

    private func pausieren() {
        player.pause()
        laeuft = false
        sperrbildschirm()
    }

    private func vorbereiten() {
        guard !bereit else { return }
        bereit = true
        try? AVAudioSession.sharedInstance().setCategory(.playback, mode: .spokenAudio)

        player.addPeriodicTimeObserver(forInterval: CMTime(value: 1, timescale: 2), queue: .main) { [weak self] zeit in
            MainActor.assumeIsolated { self?.fortschritt(zeit.seconds) }
        }
        // Folgt dem Player, z. B. wenn ein Anruf die Wiedergabe anhält
        beobachter = player.observe(\.timeControlStatus) { [weak self] _, _ in
            Task { @MainActor in
                guard let self, self.folge != nil else { return }
                self.laeuft = self.player.timeControlStatus != .paused
                self.sperrbildschirm()
            }
        }

        let zentrale = MPRemoteCommandCenter.shared()
        zentrale.skipForwardCommand.preferredIntervals = [30]
        zentrale.skipBackwardCommand.preferredIntervals = [15]
        befehl(zentrale.playCommand) { $0.fortsetzen() }
        befehl(zentrale.pauseCommand) { $0.pausieren() }
        befehl(zentrale.togglePlayPauseCommand) { $0.laeuft ? $0.pausieren() : $0.fortsetzen() }
        befehl(zentrale.skipForwardCommand) { $0.springen(30) }
        befehl(zentrale.skipBackwardCommand) { $0.springen(-15) }
        zentrale.changePlaybackPositionCommand.addTarget { [weak self] ereignis in
            guard let ziel = (ereignis as? MPChangePlaybackPositionCommandEvent)?.positionTime else { return .commandFailed }
            Task { @MainActor in self?.gehe(zu: ziel) }
            return .success
        }
    }

    private func befehl(_ befehl: MPRemoteCommand, _ aktion: @escaping @MainActor (PodcastPlayer) -> Void) {
        befehl.addTarget { [weak self] _ in
            Task { @MainActor in if let self, self.folge != nil { aktion(self) } }
            return .success
        }
    }

    private func fortschritt(_ sekunden: Double) {
        if player.currentItem?.status == .failed {
            fehler = true
            laeuft = false
            return
        }
        position = sekunden
        if let echt = player.currentItem?.duration.seconds, echt.isFinite, echt > 0, echt != dauer {
            dauer = echt
            sperrbildschirm()
        }
    }

    private func sperrbildschirm() {
        guard let folge else { return }
        MPNowPlayingInfoCenter.default().nowPlayingInfo = [
            MPMediaItemPropertyTitle: folge.headline,
            MPMediaItemPropertyArtist: "Tagesbriefing Finanzplanung",
            MPMediaItemPropertyPlaybackDuration: dauer,
            MPNowPlayingInfoPropertyElapsedPlaybackTime: position,
            MPNowPlayingInfoPropertyPlaybackRate: laeuft ? Double(tempo) : 0,
        ]
    }
}
