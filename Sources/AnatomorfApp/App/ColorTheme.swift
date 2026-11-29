import AnatomorfCore
import SwiftUI

public extension Color {
    init(hex: String) {
        let cleaned = hex.trimmingCharacters(in: CharacterSet.alphanumerics.inverted)
        var int: UInt64 = 0
        Scanner(string: cleaned).scanHexInt64(&int)
        let r, g, b: Double
        if cleaned.count == 6 {
            r = Double((int >> 16) & 0xFF) / 255.0
            g = Double((int >> 8) & 0xFF) / 255.0
            b = Double(int & 0xFF) / 255.0
        } else {
            r = 0.5; g = 0.5; b = 0.5
        }
        self.init(red: r, green: g, blue: b)
    }
}

public extension AnatomicalModuleID {
    var accentColor: Color {
        Color(hex: accentHex)
    }
}

public extension MasteryLevel {
    var badgeColor: Color {
        switch self {
        case .unpracticed: return Color(hex: "#94A3B8")
        case .familiarizing: return Color(hex: "#E67E22")
        case .practicing: return Color(hex: "#D4AC0D")
        case .mastered: return Color(hex: "#0EA5E9")
        case .expert: return Color(hex: "#6366F1")
        }
    }
}

/// Normative design tokens from DESIGN.md — "The Clinical Lightbox Workbench".
public enum AnatomorfTheme {
    // Committed Surgical Cobalt-Slate Rail
    public static func railBackground(for scheme: ColorScheme) -> Color {
        scheme == .dark ? Color(hex: "#0C1621") : Color(hex: "#132232")
    }

    public static func railElevated(for scheme: ColorScheme) -> Color {
        scheme == .dark ? Color(hex: "#16273A") : Color(hex: "#1C3147")
    }

    public static let railInk = Color(hex: "#EAF0F6")
    public static let railMuted = Color(hex: "#93A7BC")
    public static let railRule = Color.white.opacity(0.10)

    // Primary Action Ink — Prussian Cobalt
    public static func primary(for scheme: ColorScheme) -> Color {
        scheme == .dark ? Color(hex: "#4A8FE2") : Color(hex: "#1754A0")
    }

    public static let prussianCobalt = Color(hex: "#1754A0")
    public static let prussianCobaltDeep = Color(hex: "#0E3C76")

    // Optical Lightbox & Alabaster Surfaces
    public static func alabasterGround(for scheme: ColorScheme) -> Color {
        scheme == .dark ? Color(hex: "#111923") : Color(hex: "#F3F5F7")
    }

    public static func lightboxSurface(for scheme: ColorScheme) -> Color {
        scheme == .dark ? Color(hex: "#16202C") : Color(hex: "#FFFFFF")
    }

    public static func subtleSurface(for scheme: ColorScheme) -> Color {
        scheme == .dark ? Color(hex: "#1D2A38") : Color(hex: "#EDF1F5")
    }

    public static func canvasBackground(for scheme: ColorScheme) -> Color {
        lightboxSurface(for: scheme)
    }

    public static func cardBackground(for scheme: ColorScheme) -> Color {
        lightboxSurface(for: scheme)
    }

    public static func inkPrimary(for scheme: ColorScheme) -> Color {
        scheme == .dark ? Color(hex: "#EDF2F7") : Color(hex: "#0F1D2B")
    }

    public static func inkSecondary(for scheme: ColorScheme) -> Color {
        scheme == .dark ? Color(hex: "#98ABC0") : Color(hex: "#4A5E73")
    }

    public static func hairlineRule(for scheme: ColorScheme) -> Color {
        scheme == .dark ? Color(hex: "#273748") : Color(hex: "#D4DCE4")
    }

    public static func subtleBorder(for scheme: ColorScheme) -> Color {
        hairlineRule(for: scheme)
    }

    // Functional Feedback Tokens
    public static let feedbackCorrect = Color(hex: "#1B7A4B")
    public static let feedbackIncorrect = Color(hex: "#C0292B")
    public static let feedbackHint = Color(hex: "#B4690E")

    // Typographic Triad Helpers
    public static func latinFont(size: CGFloat, weight: Font.Weight = .regular) -> Font {
        .system(size: size, weight: weight, design: .serif).italic()
    }

    public static func dataFont(size: CGFloat, weight: Font.Weight = .medium) -> Font {
        .system(size: size, weight: weight, design: .monospaced).monospacedDigit()
    }
}

public struct ClinicalPrimaryButtonStyle: ButtonStyle {
    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.isEnabled) private var isEnabled

    public init() {}

    public func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(.subheadline.weight(.semibold))
            .foregroundStyle(Color.white)
            .padding(.horizontal, 16)
            .padding(.vertical, 11)
            .background(
                configuration.isPressed
                    ? AnatomorfTheme.prussianCobaltDeep
                    : AnatomorfTheme.primary(for: colorScheme),
                in: RoundedRectangle(cornerRadius: 8)
            )
            .opacity(isEnabled ? 1.0 : 0.45)
            .animation(.easeOut(duration: 0.14), value: configuration.isPressed)
    }
}

public struct ClinicalSecondaryButtonStyle: ButtonStyle {
    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.isEnabled) private var isEnabled

    public init() {}

    public func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(.subheadline.weight(.semibold))
            .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
            .padding(.horizontal, 14)
            .padding(.vertical, 10)
            .background(
                configuration.isPressed
                    ? AnatomorfTheme.subtleSurface(for: colorScheme)
                    : AnatomorfTheme.lightboxSurface(for: colorScheme),
                in: RoundedRectangle(cornerRadius: 8)
            )
            .overlay(
                RoundedRectangle(cornerRadius: 8)
                    .stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1)
            )
            .opacity(isEnabled ? 1.0 : 0.45)
            .animation(.easeOut(duration: 0.14), value: configuration.isPressed)
    }
}
