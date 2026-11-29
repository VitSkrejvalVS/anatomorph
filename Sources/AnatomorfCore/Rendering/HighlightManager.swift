import Foundation

public enum ElementVisualState: Sendable, Hashable {
    case normal
    case muted
    case selectedStudy
    case quizCorrect
    case quizIncorrect
    case quizHint
    /// Cumulative highlight for "Všechny" mode. `outlineOnly` prevents obscuring overlapping child targets.
    case cumulativeCompleted(outlineOnly: Bool)
    case knowledgeOverlay(MasteryLevel)
}

public struct ElementHighlightStyle: Sendable, Hashable {
    public let fillHex: String?
    public let fillOpacity: Double
    public let strokeHex: String
    public let strokeWidthMultiplier: Double
    public let dashedStroke: Bool
    public let badgeSymbol: String?

    public init(
        fillHex: String?,
        fillOpacity: Double,
        strokeHex: String,
        strokeWidthMultiplier: Double = 1.0,
        dashedStroke: Bool = false,
        badgeSymbol: String? = nil
    ) {
        self.fillHex = fillHex
        self.fillOpacity = fillOpacity
        self.strokeHex = strokeHex
        self.strokeWidthMultiplier = strokeWidthMultiplier
        self.dashedStroke = dashedStroke
        self.badgeSymbol = badgeSymbol
    }
}

public enum HighlightManager {
    public static func style(
        for state: ElementVisualState,
        element: IllustrationElement,
        isDarkMode: Bool
    ) -> ElementHighlightStyle {
        switch state {
        case .normal:
            return ElementHighlightStyle(
                fillHex: element.fillHex,
                fillOpacity: element.kind.isLinearStroke ? 0.0 : 0.92,
                strokeHex: element.strokeHex ?? (isDarkMode ? "#E5E5EA" : "#2C2C2E"),
                strokeWidthMultiplier: 1.0
            )
        case .muted:
            return ElementHighlightStyle(
                fillHex: element.fillHex,
                fillOpacity: element.kind.isLinearStroke ? 0.0 : 0.25,
                strokeHex: isDarkMode ? "#52525B" : "#B0B0B8",
                strokeWidthMultiplier: 0.8
            )
        case .selectedStudy:
            return ElementHighlightStyle(
                fillHex: "#0A84FF",
                fillOpacity: element.kind.isLinearStroke ? 0.0 : 0.45,
                strokeHex: isDarkMode ? "#64D2FF" : "#0055CC",
                strokeWidthMultiplier: 2.2
            )
        case .quizCorrect:
            return ElementHighlightStyle(
                fillHex: "#2E9E5B",
                fillOpacity: element.kind.isLinearStroke ? 0.0 : 0.78,
                strokeHex: isDarkMode ? "#5EE28F" : "#146C38",
                strokeWidthMultiplier: 2.6,
                dashedStroke: false,
                badgeSymbol: "checkmark.circle.fill"
            )
        case .quizIncorrect:
            return ElementHighlightStyle(
                fillHex: "#D9383A",
                fillOpacity: element.kind.isLinearStroke ? 0.0 : 0.78,
                strokeHex: isDarkMode ? "#FF6961" : "#9E1B1E",
                strokeWidthMultiplier: 2.6,
                dashedStroke: true,
                badgeSymbol: "xmark.circle.fill"
            )
        case .quizHint:
            return ElementHighlightStyle(
                fillHex: "#F59E0B",
                fillOpacity: element.kind.isLinearStroke ? 0.0 : 0.55,
                strokeHex: isDarkMode ? "#FCD34D" : "#B45309",
                strokeWidthMultiplier: 2.4,
                dashedStroke: true,
                badgeSymbol: "lightbulb.fill"
            )
        case .cumulativeCompleted(let outlineOnly):
            return ElementHighlightStyle(
                fillHex: "#2E9E5B",
                fillOpacity: outlineOnly || element.kind.isLinearStroke ? 0.0 : 0.34,
                strokeHex: isDarkMode ? "#4ADE80" : "#1E7D46",
                strokeWidthMultiplier: outlineOnly ? 2.2 : 1.7,
                dashedStroke: false,
                badgeSymbol: nil
            )
        case .knowledgeOverlay(let mastery):
            // Distinct cool-to-violet knowledge spectrum, deliberately separate from quiz red/green
            let (hex, op): (String, Double) = {
                switch mastery {
                case .unpracticed: return ("#94A3B8", 0.32)
                case .familiarizing: return ("#F97316", 0.52)
                case .practicing: return ("#EAB308", 0.55)
                case .mastered: return ("#0EA5E9", 0.62)
                case .expert: return ("#6366F1", 0.72)
                }
            }()
            return ElementHighlightStyle(
                fillHex: hex,
                fillOpacity: element.kind.isLinearStroke ? 0.0 : op,
                strokeHex: hex,
                strokeWidthMultiplier: 1.5
            )
        }
    }
}
