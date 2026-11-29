import AudioToolbox
import Foundation
#if canImport(UIKit)
import UIKit
#endif

@MainActor
public final class FeedbackManager {
    public static let shared = FeedbackManager()
    private init() {}

    public func playCorrect(haptics: Bool, sound: Bool) {
        #if canImport(UIKit)
        if haptics {
            let gen = UINotificationFeedbackGenerator()
            gen.notificationOccurred(.success)
        }
        #endif
        if sound {
            AudioServicesPlaySystemSound(1057)
        }
    }

    public func playIncorrect(haptics: Bool, sound: Bool) {
        #if canImport(UIKit)
        if haptics {
            let gen = UINotificationFeedbackGenerator()
            gen.notificationOccurred(.error)
        }
        #endif
        if sound {
            AudioServicesPlaySystemSound(1053)
        }
    }

    public func playSelection(haptics: Bool) {
        #if canImport(UIKit)
        if haptics {
            let gen = UISelectionFeedbackGenerator()
            gen.selectionChanged()
        }
        #endif
    }

    public func playLevelUp(haptics: Bool, sound: Bool) {
        #if canImport(UIKit)
        if haptics {
            let gen = UIImpactFeedbackGenerator(style: .heavy)
            gen.impactOccurred()
        }
        #endif
        if sound {
            AudioServicesPlaySystemSound(1025)
        }
    }
}
