import Foundation

public enum TerminologyMode: String, Codable, CaseIterable, Identifiable, Sendable, Hashable {
    case czech
    case latin
    case czechAndLatin = "czech_and_latin"
    case mixed
    case english

    public var id: String { rawValue }

    public var czechName: String {
        switch self {
        case .czech: return "České názvosloví"
        case .latin: return "Latinské názvosloví"
        case .czechAndLatin: return "České a latinské názvosloví"
        case .mixed: return "Náhodná kombinace (ČJ/LA)"
        case .english: return "Anglické názvosloví"
        }
    }
}

public enum LabelDisplayMode: String, Codable, CaseIterable, Identifiable, Sendable, Hashable {
    case none
    case czech
    case latin
    case czechAndLatin = "czech_and_latin"

    public var id: String { rawValue }

    public var czechName: String {
        switch self {
        case .none: return "Bez popisků"
        case .czech: return "České názvy"
        case .latin: return "Latinské názvy"
        case .czechAndLatin: return "České a latinské názvy"
        }
    }
}

public enum QuizMode: String, Codable, CaseIterable, Identifiable, Sendable, Hashable {
    case tenQuestions = "ten_questions"
    case twentyQuestions = "twenty_questions"
    case all
    case endless
    case mistakePractice = "mistake_practice"
    case customBookmarks = "custom_bookmarks"

    public var id: String { rawValue }

    public var czechName: String {
        switch self {
        case .tenQuestions: return "10 otázek"
        case .twentyQuestions: return "20 otázek"
        case .all: return "Všechny"
        case .endless: return "Neomezeně"
        case .mistakePractice: return "Procvičování chyb"
        case .customBookmarks: return "Vlastní výběr"
        }
    }

    public var subtitleCs: String {
        switch self {
        case .tenQuestions: return "Rychlý kvíz s 10 jedinečnými strukturami"
        case .twentyQuestions: return "Standardní prověrka 20 struktur"
        case .all: return "Všechny struktury s postupným zvýrazňováním"
        case .endless: return "Nepřetržité procvičování bez limitu"
        case .mistakePractice: return "Cílené opakování chyb a slabších míst"
        case .customBookmarks: return "Procvičování uložených záložek"
        }
    }

    public var targetQuestionCount: Int? {
        switch self {
        case .tenQuestions: return 10
        case .twentyQuestions: return 20
        case .all, .endless, .mistakePractice, .customBookmarks: return nil
        }
    }
}

public enum InputInteractionMode: String, Codable, CaseIterable, Identifiable, Sendable, Hashable {
    case visualIllustration = "visual_illustration"
    case accessibleList = "accessible_list"

    public var id: String { rawValue }

    public var czechName: String {
        switch self {
        case .visualIllustration: return "Interaktivní ilustrace"
        case .accessibleList: return "Přístupný seznam"
        }
    }
}

public struct QuizConfiguration: Codable, Sendable, Hashable {
    public let modules: [AnatomicalModuleID]
    public let regionFilter: AnatomicalRegionID?
    public let difficultyFilter: DifficultyFilter
    public let mode: QuizMode
    public let terminology: TerminologyMode
    public let includeSideSpecificQuestions: Bool
    public let interactionMode: InputInteractionMode
    public let customStructureIds: [String]?
    /// Question types enabled for this quiz (backward-compatible default: module-appropriate types).
    public let questionTypes: [QuizQuestionType]

    public init(
        modules: [AnatomicalModuleID],
        regionFilter: AnatomicalRegionID? = nil,
        difficultyFilter: DifficultyFilter = .all,
        mode: QuizMode = .tenQuestions,
        terminology: TerminologyMode = .czechAndLatin,
        includeSideSpecificQuestions: Bool? = nil,
        interactionMode: InputInteractionMode = .visualIllustration,
        customStructureIds: [String]? = nil,
        questionTypes: [QuizQuestionType]? = nil
    ) {
        let resolvedModules = modules.isEmpty ? AnatomicalModuleID.anatomyModules : modules
        self.modules = resolvedModules
        self.regionFilter = regionFilter
        self.difficultyFilter = difficultyFilter
        self.mode = mode
        self.terminology = terminology
        self.includeSideSpecificQuestions = includeSideSpecificQuestions ?? (difficultyFilter == .hard)
        self.interactionMode = interactionMode
        self.customStructureIds = customStructureIds
        if let explicit = questionTypes, !explicit.isEmpty {
            self.questionTypes = explicit
        } else {
            let hasMicro = resolvedModules.contains(where: { $0.domain == .microbiology })
            self.questionTypes = hasMicro ? QuizQuestionType.allCases : [.identifyStructure]
        }
    }

    private enum CodingKeys: String, CodingKey {
        case modules, regionFilter, difficultyFilter, mode, terminology,
             includeSideSpecificQuestions, interactionMode, customStructureIds, questionTypes
    }

    public init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        self.modules = try c.decode([AnatomicalModuleID].self, forKey: .modules)
        self.regionFilter = try c.decodeIfPresent(AnatomicalRegionID.self, forKey: .regionFilter)
        self.difficultyFilter = try c.decode(DifficultyFilter.self, forKey: .difficultyFilter)
        self.mode = try c.decode(QuizMode.self, forKey: .mode)
        self.terminology = try c.decode(TerminologyMode.self, forKey: .terminology)
        self.includeSideSpecificQuestions = try c.decode(Bool.self, forKey: .includeSideSpecificQuestions)
        self.interactionMode = try c.decode(InputInteractionMode.self, forKey: .interactionMode)
        self.customStructureIds = try c.decodeIfPresent([String].self, forKey: .customStructureIds)
        self.questionTypes = try c.decodeIfPresent([QuizQuestionType].self, forKey: .questionTypes) ?? [.identifyStructure]
    }

    public var displayTitleCs: String {
        let modSet = Set(modules)
        if modSet == Set(AnatomicalModuleID.allCases) {
            return "Anatomie i Mikrosvět"
        }
        if modSet == Set(AnatomicalModuleID.anatomyModules) {
            return "Všechny soustavy (Anatomie)"
        }
        if modSet == Set(AnatomicalModuleID.mikrosvetModules) {
            return "Celý Mikrosvět"
        }
        if modules.count == 1, let first = modules.first {
            return first.czechName
        }
        return "\(modules.count) moduly"
    }
}

public enum MasteryLevel: String, Codable, CaseIterable, Identifiable, Sendable, Hashable, Comparable {
    case unpracticed
    case familiarizing
    case practicing
    case mastered
    case expert

    public var id: String { rawValue }

    public var czechName: String {
        switch self {
        case .unpracticed: return "Neprocvičeno"
        case .familiarizing: return "Seznamování"
        case .practicing: return "Procvičování"
        case .mastered: return "Zvládnuto"
        case .expert: return "Výborně zvládnuto"
        }
    }

    public var order: Int {
        switch self {
        case .unpracticed: return 0
        case .familiarizing: return 1
        case .practicing: return 2
        case .mastered: return 3
        case .expert: return 4
        }
    }

    public static func < (lhs: MasteryLevel, rhs: MasteryLevel) -> Bool {
        lhs.order < rhs.order
    }
}

public struct StructureProgress: Codable, Identifiable, Sendable, Hashable {
    public var id: String { structureId }
    public let structureId: String
    public var presentations: Int
    public var firstAttemptCorrect: Int
    public var incorrect: Int
    public var assisted: Int
    public var skipped: Int
    public var totalResponseTimeSeconds: Double
    public var lastPracticedAt: Date?
    public var streak: Int
    public var bestStreak: Int
    public var isBookmarked: Bool
    public var terminologyCorrect: [String: Int]
    public var terminologyTotal: [String: Int]
    public var accessibleCorrect: Int
    public var accessibleTotal: Int
    /// Independent knowledge tracking per question type (identification vs recognition vs function vs ordering).
    public var questionTypeCorrect: [String: Int]
    public var questionTypeTotal: [String: Int]

    public init(
        structureId: String,
        presentations: Int = 0,
        firstAttemptCorrect: Int = 0,
        incorrect: Int = 0,
        assisted: Int = 0,
        skipped: Int = 0,
        totalResponseTimeSeconds: Double = 0,
        lastPracticedAt: Date? = nil,
        streak: Int = 0,
        bestStreak: Int = 0,
        isBookmarked: Bool = false,
        terminologyCorrect: [String: Int] = [:],
        terminologyTotal: [String: Int] = [:],
        accessibleCorrect: Int = 0,
        accessibleTotal: Int = 0,
        questionTypeCorrect: [String: Int] = [:],
        questionTypeTotal: [String: Int] = [:]
    ) {
        self.structureId = structureId
        self.presentations = presentations
        self.firstAttemptCorrect = firstAttemptCorrect
        self.incorrect = incorrect
        self.assisted = assisted
        self.skipped = skipped
        self.totalResponseTimeSeconds = totalResponseTimeSeconds
        self.lastPracticedAt = lastPracticedAt
        self.streak = streak
        self.bestStreak = bestStreak
        self.isBookmarked = isBookmarked
        self.terminologyCorrect = terminologyCorrect
        self.terminologyTotal = terminologyTotal
        self.accessibleCorrect = accessibleCorrect
        self.accessibleTotal = accessibleTotal
        self.questionTypeCorrect = questionTypeCorrect
        self.questionTypeTotal = questionTypeTotal
    }

    private enum CodingKeys: String, CodingKey {
        case structureId, presentations, firstAttemptCorrect, incorrect, assisted, skipped,
             totalResponseTimeSeconds, lastPracticedAt, streak, bestStreak, isBookmarked,
             terminologyCorrect, terminologyTotal, accessibleCorrect, accessibleTotal,
             questionTypeCorrect, questionTypeTotal
    }

    public init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        self.structureId = try c.decode(String.self, forKey: .structureId)
        self.presentations = try c.decode(Int.self, forKey: .presentations)
        self.firstAttemptCorrect = try c.decode(Int.self, forKey: .firstAttemptCorrect)
        self.incorrect = try c.decode(Int.self, forKey: .incorrect)
        self.assisted = try c.decode(Int.self, forKey: .assisted)
        self.skipped = try c.decode(Int.self, forKey: .skipped)
        self.totalResponseTimeSeconds = try c.decode(Double.self, forKey: .totalResponseTimeSeconds)
        self.lastPracticedAt = try c.decodeIfPresent(Date.self, forKey: .lastPracticedAt)
        self.streak = try c.decode(Int.self, forKey: .streak)
        self.bestStreak = try c.decode(Int.self, forKey: .bestStreak)
        self.isBookmarked = try c.decode(Bool.self, forKey: .isBookmarked)
        self.terminologyCorrect = try c.decodeIfPresent([String: Int].self, forKey: .terminologyCorrect) ?? [:]
        self.terminologyTotal = try c.decodeIfPresent([String: Int].self, forKey: .terminologyTotal) ?? [:]
        self.accessibleCorrect = try c.decodeIfPresent(Int.self, forKey: .accessibleCorrect) ?? 0
        self.accessibleTotal = try c.decodeIfPresent(Int.self, forKey: .accessibleTotal) ?? 0
        self.questionTypeCorrect = try c.decodeIfPresent([String: Int].self, forKey: .questionTypeCorrect) ?? [:]
        self.questionTypeTotal = try c.decodeIfPresent([String: Int].self, forKey: .questionTypeTotal) ?? [:]
    }

    public var accuracy: Double {
        let attempts = firstAttemptCorrect + incorrect + assisted + skipped
        guard attempts > 0 else { return 0 }
        return Double(firstAttemptCorrect) / Double(attempts)
    }

    public var averageResponseTimeSeconds: Double {
        guard presentations > 0 else { return 0 }
        return totalResponseTimeSeconds / Double(presentations)
    }
}

public struct AppSettings: Codable, Sendable, Hashable {
    public var terminology: TerminologyMode
    public var appearance: AppAppearance
    public var soundEffectsEnabled: Bool
    public var hapticsEnabled: Bool
    public var autoAdvanceEnabled: Bool
    public var transitionDelaySeconds: Double
    public var atlasLabelMode: LabelDisplayMode
    public var defaultDifficulty: DifficultyFilter
    public var defaultQuizMode: QuizMode
    public var hasCompletedOnboarding: Bool

    public init(
        terminology: TerminologyMode = .czechAndLatin,
        appearance: AppAppearance = .system,
        soundEffectsEnabled: Bool = true,
        hapticsEnabled: Bool = true,
        autoAdvanceEnabled: Bool = true,
        transitionDelaySeconds: Double = 1.2,
        atlasLabelMode: LabelDisplayMode = .czechAndLatin,
        defaultDifficulty: DifficultyFilter = .all,
        defaultQuizMode: QuizMode = .tenQuestions,
        hasCompletedOnboarding: Bool = false
    ) {
        self.terminology = terminology
        self.appearance = appearance
        self.soundEffectsEnabled = soundEffectsEnabled
        self.hapticsEnabled = hapticsEnabled
        self.autoAdvanceEnabled = autoAdvanceEnabled
        self.transitionDelaySeconds = transitionDelaySeconds
        self.atlasLabelMode = atlasLabelMode
        self.defaultDifficulty = defaultDifficulty
        self.defaultQuizMode = defaultQuizMode
        self.hasCompletedOnboarding = hasCompletedOnboarding
    }
}

public enum AppAppearance: String, Codable, CaseIterable, Identifiable, Sendable, Hashable {
    case system
    case light
    case dark

    public var id: String { rawValue }

    public var czechName: String {
        switch self {
        case .system: return "Podle systému"
        case .light: return "Světlý"
        case .dark: return "Tmavý"
        }
    }
}
