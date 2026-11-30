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

    // Typographic Triad Helpers (Dynamic Type aware across standard & AX1-AX5 sizes)
    private static func textStyle(forPointSize size: CGFloat) -> Font.TextStyle {
        switch size {
        case ..<11.5: return .caption2
        case ..<13.5: return .caption
        case ..<15.0: return .footnote
        case ..<16.5: return .subheadline
        case ..<19.0: return .body
        case ..<23.0: return .title3
        case ..<28.0: return .title2
        default: return .largeTitle
        }
    }

    public static func latinFont(size: CGFloat, weight: Font.Weight = .regular) -> Font {
        .system(textStyle(forPointSize: size), design: .serif, weight: weight).italic()
    }

    public static func dataFont(size: CGFloat, weight: Font.Weight = .medium) -> Font {
        .system(textStyle(forPointSize: size), design: .monospaced, weight: weight).monospacedDigit()
    }
}

/// Wrapping horizontal flow layout for badges, metadata pills, and legends at large Dynamic Type sizes.
public struct ClinicalFlowLayout: Layout {
    public var horizontalSpacing: CGFloat
    public var verticalSpacing: CGFloat

    public init(horizontalSpacing: CGFloat = 6, verticalSpacing: CGFloat = 6) {
        self.horizontalSpacing = horizontalSpacing
        self.verticalSpacing = verticalSpacing
    }

    public func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        let maxWidth = proposal.width ?? .infinity
        var x: CGFloat = 0
        var y: CGFloat = 0
        var rowHeight: CGFloat = 0
        var usedWidth: CGFloat = 0

        for subview in subviews {
            let size = subview.sizeThatFits(ProposedViewSize(width: maxWidth.isFinite ? maxWidth : nil, height: nil))
            if x > 0 && x + size.width > maxWidth {
                x = 0
                y += rowHeight + verticalSpacing
                rowHeight = 0
            }
            usedWidth = max(usedWidth, x + size.width)
            rowHeight = max(rowHeight, size.height)
            x += size.width + horizontalSpacing
        }
        return CGSize(width: maxWidth.isFinite ? maxWidth : usedWidth, height: y + rowHeight)
    }

    public func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        let maxWidth = bounds.width
        var x = bounds.minX
        var y = bounds.minY
        var rowHeight: CGFloat = 0

        for subview in subviews {
            let size = subview.sizeThatFits(ProposedViewSize(width: maxWidth, height: nil))
            if x > bounds.minX && (x - bounds.minX) + size.width > maxWidth {
                x = bounds.minX
                y += rowHeight + verticalSpacing
                rowHeight = 0
            }
            subview.place(at: CGPoint(x: x, y: y), proposal: ProposedViewSize(width: min(size.width, maxWidth), height: size.height))
            rowHeight = max(rowHeight, size.height)
            x += size.width + horizontalSpacing
        }
    }
}

/// Renders horizontally at standard text sizes and switches to a leading-aligned VStack at Accessibility sizes (AX1-AX5).
public struct AdaptiveAxisStack<Content: View>: View {
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize
    public let horizontalAlignment: VerticalAlignment
    public let verticalAlignment: HorizontalAlignment
    public let spacing: CGFloat
    @ViewBuilder public let content: () -> Content

    public init(
        horizontalAlignment: VerticalAlignment = .center,
        verticalAlignment: HorizontalAlignment = .leading,
        spacing: CGFloat = 8,
        @ViewBuilder content: @escaping () -> Content
    ) {
        self.horizontalAlignment = horizontalAlignment
        self.verticalAlignment = verticalAlignment
        self.spacing = spacing
        self.content = content
    }

    public var body: some View {
        if dynamicTypeSize.isAccessibilitySize {
            VStack(alignment: verticalAlignment, spacing: spacing, content: content)
        } else {
            HStack(alignment: horizontalAlignment, spacing: spacing, content: content)
        }
    }
}

public struct ClinicalPrimaryButtonStyle: ButtonStyle {
    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.isEnabled) private var isEnabled

    public init() {}

    public func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(.subheadline.weight(.semibold))
            .multilineTextAlignment(.center)
            .fixedSize(horizontal: false, vertical: true)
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
            .multilineTextAlignment(.center)
            .fixedSize(horizontal: false, vertical: true)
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
