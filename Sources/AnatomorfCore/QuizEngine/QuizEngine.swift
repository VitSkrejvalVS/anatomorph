import Foundation

public struct QuizQuestion: Codable, Identifiable, Sendable, Hashable {
    public let id: UUID
    public let structureId: String
    public let primaryModule: AnatomicalModuleID
    /// Nil for unpaired or acceptEitherSide generic questions; `.left` or `.right` for side-specific questions.
    public let requiredSide: AnatomicalSide?
    /// Resolved terminology for this specific question (resolves `.mixed` into `.czech` or `.latin`).
    public let resolvedTerminology: TerminologyMode
    /// Question mechanism (Update 2.0: identifyStructure, recognizeStructure, orderProcess, matchFunction).
    public let questionType: QuizQuestionType
    /// Non-leaking prompt text for function-matching or recognition questions.
    public let promptOverrideCs: String?
    /// Randomized plausible structure IDs (4 options) for recognition / non-spatial function matching.
    public let multipleChoiceOptionIds: [String]?
    /// Shuffled indices into `structure.processStages` for process-ordering questions.
    public let shuffledStageIndices: [Int]?
    /// True when the answer is entered by tapping directly on an interactive illustration.
    public let usesSpatialIllustrationAnswer: Bool

    public init(
        id: UUID = UUID(),
        structureId: String,
        primaryModule: AnatomicalModuleID,
        requiredSide: AnatomicalSide? = nil,
        resolvedTerminology: TerminologyMode,
        questionType: QuizQuestionType = .identifyStructure,
        promptOverrideCs: String? = nil,
        multipleChoiceOptionIds: [String]? = nil,
        shuffledStageIndices: [Int]? = nil,
        usesSpatialIllustrationAnswer: Bool = true
    ) {
        self.id = id
        self.structureId = structureId
        self.primaryModule = primaryModule
        self.requiredSide = requiredSide
        self.resolvedTerminology = resolvedTerminology
        self.questionType = questionType
        self.promptOverrideCs = promptOverrideCs
        self.multipleChoiceOptionIds = multipleChoiceOptionIds
        self.shuffledStageIndices = shuffledStageIndices
        self.usesSpatialIllustrationAnswer = usesSpatialIllustrationAnswer
    }

    private enum CodingKeys: String, CodingKey {
        case id, structureId, primaryModule, requiredSide, resolvedTerminology,
             questionType, promptOverrideCs, multipleChoiceOptionIds, shuffledStageIndices,
             usesSpatialIllustrationAnswer
    }

    public init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        self.id = try c.decode(UUID.self, forKey: .id)
        self.structureId = try c.decode(String.self, forKey: .structureId)
        self.primaryModule = try c.decode(AnatomicalModuleID.self, forKey: .primaryModule)
        self.requiredSide = try c.decodeIfPresent(AnatomicalSide.self, forKey: .requiredSide)
        self.resolvedTerminology = try c.decode(TerminologyMode.self, forKey: .resolvedTerminology)
        self.questionType = try c.decodeIfPresent(QuizQuestionType.self, forKey: .questionType) ?? .identifyStructure
        self.promptOverrideCs = try c.decodeIfPresent(String.self, forKey: .promptOverrideCs)
        self.multipleChoiceOptionIds = try c.decodeIfPresent([String].self, forKey: .multipleChoiceOptionIds)
        self.shuffledStageIndices = try c.decodeIfPresent([Int].self, forKey: .shuffledStageIndices)
        self.usesSpatialIllustrationAnswer = try c.decodeIfPresent(Bool.self, forKey: .usesSpatialIllustrationAnswer) ?? true
    }

    /// Prompt text strictly adhering to terminology rules (never leaks Czech in Latin-only mode
    /// and never leaks the structure's name in `matchFunction` or `recognizeStructure` modes before submission).
    public func promptDisplay(for structure: AnatomicalStructure) -> (primary: String, secondary: String?) {
        switch questionType {
        case .matchFunction:
            let fnPrompt = promptOverrideCs ?? structure.functionPromptCs ?? structure.function.cs
            return (fnPrompt, nil)
        case .recognizeStructure:
            let recPrompt = promptOverrideCs ?? structure.recognitionPromptCs ?? "Která struktura nebo organismus je zobrazen?"
            return (recPrompt, nil)
        case .orderProcess:
            return ("Seřaď fáze procesu: \(structure.names.cs)", structure.names.la)
        case .identifyStructure:
            let sideSuffixCs: String
            let sideSuffixLa: String
            let sideSuffixEn: String
            switch requiredSide {
            case .left:
                sideSuffixCs = " (vlevo)"
                sideSuffixLa = " (sinister)"
                sideSuffixEn = " (Left)"
            case .right:
                sideSuffixCs = " (vpravo)"
                sideSuffixLa = " (dexter)"
                sideSuffixEn = " (Right)"
            case .midline, .none:
                sideSuffixCs = ""
                sideSuffixLa = ""
                sideSuffixEn = ""
            }

            switch resolvedTerminology {
            case .czech:
                return (structure.names.cs + sideSuffixCs, nil)
            case .latin:
                return (structure.names.la + sideSuffixLa, nil)
            case .czechAndLatin, .mixed:
                let sec = structure.names.la.caseInsensitiveCompare(structure.names.cs) == .orderedSame
                    ? nil
                    : (structure.names.la + sideSuffixLa)
                return (structure.names.cs + sideSuffixCs, sec)
            case .english:
                return (structure.names.en + sideSuffixEn, nil)
            }
        }
    }
}

public enum AnswerOutcome: String, Codable, Sendable, Hashable {
    case correct
    case assistedCorrect = "assisted_correct"
    case incorrect
    case skipped
}

public struct QuizAnswerRecord: Codable, Identifiable, Sendable, Hashable {
    public let id: UUID
    public let question: QuizQuestion
    public let selectedStructureId: String?
    public let selectedSide: AnatomicalSide?
    public let outcome: AnswerOutcome
    public let hintsUsed: Int
    public let responseTimeSeconds: Double
    public let xpEarned: Int
    public let timestamp: Date
    public let interactionMode: InputInteractionMode
    /// True if this was the user's first attempt at this structure during the session (important in "Všechny" mode)
    public let isFirstAttemptForStructure: Bool

    public init(
        id: UUID = UUID(),
        question: QuizQuestion,
        selectedStructureId: String?,
        selectedSide: AnatomicalSide?,
        outcome: AnswerOutcome,
        hintsUsed: Int,
        responseTimeSeconds: Double,
        xpEarned: Int,
        timestamp: Date = Date(),
        interactionMode: InputInteractionMode = .visualIllustration,
        isFirstAttemptForStructure: Bool = true
    ) {
        self.id = id
        self.question = question
        self.selectedStructureId = selectedStructureId
        self.selectedSide = selectedSide
        self.outcome = outcome
        self.hintsUsed = hintsUsed
        self.responseTimeSeconds = responseTimeSeconds
        self.xpEarned = xpEarned
        self.timestamp = timestamp
        self.interactionMode = interactionMode
        self.isFirstAttemptForStructure = isFirstAttemptForStructure
    }
}

public struct QuizHint: Sendable, Hashable {
    public let stage: Int
    public let messageCs: String
    public let suggestedIllustrationId: String?
    public let suggestedPerspective: AnatomicalPerspective?
    public let suggestedLayer: AnatomicalLayer?
    public let highlightRegion: AnatomicalRegionID?

    public init(
        stage: Int,
        messageCs: String,
        suggestedIllustrationId: String? = nil,
        suggestedPerspective: AnatomicalPerspective? = nil,
        suggestedLayer: AnatomicalLayer? = nil,
        highlightRegion: AnatomicalRegionID? = nil
    ) {
        self.stage = stage
        self.messageCs = messageCs
        self.suggestedIllustrationId = suggestedIllustrationId
        self.suggestedPerspective = suggestedPerspective
        self.suggestedLayer = suggestedLayer
        self.highlightRegion = highlightRegion
    }
}

public struct QuizSessionResult: Codable, Identifiable, Sendable, Hashable {
    public let id: UUID
    public let configuration: QuizConfiguration
    public let startedAt: Date
    public let completedAt: Date
    public let totalQuestions: Int
    public let firstAttemptCorrectCount: Int
    public let incorrectCount: Int
    public let assistedCount: Int
    public let skippedCount: Int
    public let completionPercentage: Double
    public let totalDurationSeconds: Double
    public let averageResponseSeconds: Double
    public let answerXP: Int
    public let bonusXP: Int
    public let totalXPEarned: Int
    public let levelBefore: Int
    public let levelAfter: Int
    public let newlyMasteredStructureIds: [String]
    public let records: [QuizAnswerRecord]

    public var firstAttemptAccuracy: Double {
        let denom = max(1, firstAttemptCorrectCount + incorrectCount + assistedCount + skippedCount)
        return Double(firstAttemptCorrectCount) / Double(denom)
    }

    public var uniqueMistakeStructureIds: [String] {
        var seen: Set<String> = []
        var result: [String] = []
        for r in records where r.outcome == .incorrect || r.outcome == .skipped {
            if seen.insert(r.question.structureId).inserted {
                result.append(r.question.structureId)
            }
        }
        return result
    }
}

/// Serializable state allowing unfinished quizzes to be paused, saved to disk, and resumed later.
public struct SavedQuizSnapshot: Codable, Identifiable, Sendable, Hashable {
    public let id: UUID
    public let configuration: QuizConfiguration
    public let startedAt: Date
    public let lastUpdatedAt: Date
    public let elapsedSeconds: Double
    public let queue: [QuizQuestion]
    public let currentIndex: Int
    public let completedStructureIds: [String]
    public let attemptedStructureIds: [String]
    public let xpAwardedCounts: [String: Int]
    public let records: [QuizAnswerRecord]
    public let currentStreak: Int
    public let bestStreak: Int
    public let activeIllustrationId: String?
    public let activeLayer: AnatomicalLayer?

    public var progressFraction: Double {
        let total = max(1, queue.count)
        return min(1.0, Double(min(currentIndex, total)) / Double(total))
    }
}

public enum AnswerEvaluator {
    /// Evaluates whether tapping `(selectedStructureId, selectedSide)` satisfies `question` for `targetStructure`.
    public static func isCorrect(
        selectedStructureId: String,
        selectedSide: AnatomicalSide,
        for question: QuizQuestion,
        targetStructure: AnatomicalStructure
    ) -> Bool {
        guard selectedStructureId == question.structureId else {
            return false
        }
        if let requiredSide = question.requiredSide, requiredSide != .midline {
            return selectedSide == requiredSide
        }
        if targetStructure.laterality == .bilateral && targetStructure.acceptEitherSide {
            return true
        }
        if targetStructure.laterality == .leftOnly {
            return selectedSide == .left || selectedSide == .midline
        }
        if targetStructure.laterality == .rightOnly {
            return selectedSide == .right || selectedSide == .midline
        }
        return true
    }
}

public enum QuizQuestionGenerator {
    public static func eligibleStructures(
        for configuration: QuizConfiguration,
        catalog: AnatomyCatalog,
        progressByStructure: [String: StructureProgress],
        now: Date = Date()
    ) -> [AnatomicalStructure] {
        if let customIds = configuration.customStructureIds, !customIds.isEmpty {
            let set = Set(customIds)
            return catalog.structures.filter { set.contains($0.id) && $0.isQuizEligible }
        }

        var pool = catalog.structures(
            in: configuration.modules,
            region: configuration.regionFilter,
            difficulty: configuration.difficultyFilter,
            onlyQuizEligible: true
        )

        let allowedTypes = Set(configuration.questionTypes)
        if !allowedTypes.isEmpty {
            let typedPool = pool.filter { s in
                !Set(s.resolvedSupportedQuestionTypes).isDisjoint(with: allowedTypes)
            }
            if !typedPool.isEmpty {
                pool = typedPool
            }
        }

        if configuration.mode == .customBookmarks {
            let bookmarked = pool.filter { progressByStructure[$0.id]?.isBookmarked == true }
            return bookmarked
        }

        if configuration.mode == .mistakePractice {
            let sorted = pool.sorted { lhs, rhs in
                let s1 = MasteryEvaluator.adaptivePriorityScore(for: lhs, progress: progressByStructure[lhs.id], now: now)
                let s2 = MasteryEvaluator.adaptivePriorityScore(for: rhs, progress: progressByStructure[rhs.id], now: now)
                return s1 > s2
            }
            // Include struggling/overdue structures + ~15% retention of mastered items
            let struggling = sorted.filter { s in
                let p = progressByStructure[s.id]
                let m = MasteryEvaluator.evaluate(p)
                return (p?.incorrect ?? 0) > 0 || (p?.assisted ?? 0) > 0 || (p?.skipped ?? 0) > 0 || m == .familiarizing || m == .practicing || MasteryEvaluator.isOverdue(p, now: now)
            }
            if !struggling.isEmpty {
                let mastered = sorted.filter { s in
                    let m = MasteryEvaluator.evaluate(progressByStructure[s.id])
                    return (m == .mastered || m == .expert) && !MasteryEvaluator.isOverdue(progressByStructure[s.id], now: now)
                }
                let retentionCount = max(0, min(mastered.count, Int(ceil(Double(struggling.count) * 0.15))))
                pool = struggling + Array(mastered.prefix(retentionCount))
            } else {
                pool = sorted
            }
        }

        return pool
    }

    public static func generateQueue(
        for configuration: QuizConfiguration,
        catalog: AnatomyCatalog,
        progressByStructure: [String: StructureProgress],
        seed: UInt64? = nil,
        now: Date = Date()
    ) -> [QuizQuestion] {
        var rng = SeededGenerator(seed: seed ?? UInt64.random(in: 1...UInt64.max))
        let pool = eligibleStructures(
            for: configuration,
            catalog: catalog,
            progressByStructure: progressByStructure,
            now: now
        )
        guard !pool.isEmpty else { return [] }

        let orderedPool: [AnatomicalStructure]
        if configuration.mode == .mistakePractice {
            // Keep high-priority items near the front with gentle local shuffling
            let topSlice = Array(pool.prefix(12)).shuffled(using: &rng)
            let restSlice = Array(pool.dropFirst(12)).shuffled(using: &rng)
            orderedPool = topSlice + restSlice
        } else {
            orderedPool = pool.shuffled(using: &rng)
        }

        let targetCount: Int
        switch configuration.mode {
        case .tenQuestions:
            targetCount = min(10, orderedPool.count)
        case .twentyQuestions:
            targetCount = min(20, orderedPool.count)
        case .all, .customBookmarks:
            targetCount = orderedPool.count
        case .mistakePractice:
            targetCount = min(20, orderedPool.count)
        case .endless:
            targetCount = min(25, orderedPool.count)
        }

        let selected = Array(orderedPool.prefix(targetCount))
        return selected.map { structure in
            makeQuestion(for: structure, configuration: configuration, catalog: catalog, using: &rng)
        }
    }

    public static func makeQuestion<R: RandomNumberGenerator>(
        for structure: AnatomicalStructure,
        configuration: QuizConfiguration,
        catalog: AnatomyCatalog? = nil,
        using rng: inout R
    ) -> QuizQuestion {
        let resolvedTerm: TerminologyMode
        if configuration.terminology == .mixed {
            resolvedTerm = Bool.random(using: &rng) ? .czech : .latin
        } else {
            resolvedTerm = configuration.terminology
        }

        let primaryMod = configuration.modules.first(where: { structure.modules.contains($0) }) ?? structure.primaryModule

        // Choose question type from intersection of configuration.questionTypes & structure.resolvedSupportedQuestionTypes
        let allowed = configuration.questionTypes.filter { structure.resolvedSupportedQuestionTypes.contains($0) }
        let chosenType: QuizQuestionType
        if allowed.isEmpty {
            chosenType = structure.hasVisualGeometry ? .identifyStructure : .recognizeStructure
        } else if allowed.count == 1 {
            chosenType = allowed[0]
        } else {
            // Bias slightly toward visual identification when available so tap-to-identify remains primary
            if allowed.contains(.identifyStructure) && Double.random(in: 0..<1, using: &rng) < 0.48 {
                chosenType = .identifyStructure
            } else {
                chosenType = allowed.randomElement(using: &rng) ?? .identifyStructure
            }
        }

        let requiredSide: AnatomicalSide?
        if chosenType == .identifyStructure && configuration.includeSideSpecificQuestions && structure.laterality == .bilateral {
            if Bool.random(using: &rng) {
                requiredSide = Bool.random(using: &rng) ? .left : .right
            } else {
                requiredSide = nil
            }
        } else {
            requiredSide = nil
        }

        var promptOverride: String? = nil
        var mcqOptions: [String]? = nil
        var shuffledStages: [Int]? = nil
        var usesSpatial = (chosenType == .identifyStructure)

        switch chosenType {
        case .identifyStructure:
            usesSpatial = true
        case .matchFunction:
            promptOverride = structure.functionPromptCs ?? structure.function.cs
            // Use spatial tap when structure has visual geometry and user isn't strictly on non-spatial item
            if structure.hasVisualGeometry {
                usesSpatial = true
            } else {
                usesSpatial = false
                mcqOptions = plausibleDistractorOptionIds(for: structure, primaryModule: primaryMod, catalog: catalog, using: &rng)
            }
        case .recognizeStructure:
            promptOverride = structure.recognitionPromptCs ?? "Kterou biologickou strukturu nebo organismus vidíš?"
            usesSpatial = false
            mcqOptions = plausibleDistractorOptionIds(for: structure, primaryModule: primaryMod, catalog: catalog, using: &rng)
        case .orderProcess:
            usesSpatial = false
            let stageCount = structure.processStages?.count ?? 0
            if stageCount >= 2 {
                var indices = Array(0..<stageCount)
                let sorted = indices
                for _ in 0..<8 {
                    indices.shuffle(using: &rng)
                    if indices != sorted { break }
                }
                if indices == sorted && stageCount >= 2 {
                    indices.swapAt(0, stageCount - 1)
                }
                shuffledStages = indices
            }
        }

        return QuizQuestion(
            structureId: structure.id,
            primaryModule: primaryMod,
            requiredSide: requiredSide,
            resolvedTerminology: resolvedTerm,
            questionType: chosenType,
            promptOverrideCs: promptOverride,
            multipleChoiceOptionIds: mcqOptions,
            shuffledStageIndices: shuffledStages,
            usesSpatialIllustrationAnswer: usesSpatial
        )
    }

    private static func plausibleDistractorOptionIds<R: RandomNumberGenerator>(
        for target: AnatomicalStructure,
        primaryModule: AnatomicalModuleID,
        catalog: AnatomyCatalog?,
        using rng: inout R
    ) -> [String] {
        guard let catalog else { return [target.id] }
        let sameMod = (catalog.structuresByModule[primaryModule] ?? []).filter { $0.id != target.id }
        let sameType = sameMod.filter { $0.resolvedItemType == target.resolvedItemType }
        let otherInMod = sameMod.filter { $0.resolvedItemType != target.resolvedItemType }
        let sameDomain = catalog.structures(in: primaryModule.domain).filter { $0.id != target.id && !$0.modules.contains(primaryModule) }

        var chosen: [String] = []
        for pool in [sameType, otherInMod, sameDomain] {
            var shuffled = pool.shuffled(using: &rng)
            while chosen.count < 3, let next = shuffled.popLast() {
                if !chosen.contains(next.id) {
                    chosen.append(next.id)
                }
            }
            if chosen.count >= 3 { break }
        }
        var options = [target.id] + chosen
        options.shuffle(using: &rng)
        return options
    }
}

public struct SeededGenerator: RandomNumberGenerator {
    private var state: UInt64

    public init(seed: UInt64) {
        self.state = seed == 0 ? 0x9E3779B97F4A7C15 : seed
    }

    public mutating func next() -> UInt64 {
        state = state &* 6364136223846793005 &+ 1442695040888963407
        return state
    }
}

/// Pure, testable quiz session state machine supporting all 6 quiz modes,
/// cumulative "Všechny" mode, hints, perspective switching without state loss, and pause/resume.
public final class QuizSessionEngine {
    public let sessionId: UUID
    public let configuration: QuizConfiguration
    public let catalog: AnatomyCatalog
    public let xpConfig: XPConfiguration
    public let startedAt: Date

    public private(set) var queue: [QuizQuestion]
    public private(set) var currentIndex: Int = 0
    public private(set) var completedStructureIds: Set<String> = []
    /// Subset of completed items whose questions were spatial illustration taps (used for persistent map highlights in "Všechny" mode).
    public private(set) var completedSpatialStructureIds: Set<String> = []
    public private(set) var attemptedStructureIds: Set<String> = []
    public private(set) var xpAwardedCounts: [String: Int] = [:]
    public private(set) var records: [QuizAnswerRecord] = []
    public private(set) var currentStreak: Int = 0
    public private(set) var bestStreak: Int = 0
    public private(set) var hintsUsedOnCurrentQuestion: Int = 0
    public private(set) var currentQuestionSubmittedRecord: QuizAnswerRecord?
    public private(set) var isFinished: Bool = false

    private var eligiblePool: [AnatomicalStructure]
    private var questionStartedAt: Date
    private var accumulatedElapsedSeconds: Double = 0
    private var rng: SeededGenerator

    public init(
        configuration: QuizConfiguration,
        catalog: AnatomyCatalog,
        progressByStructure: [String: StructureProgress],
        xpConfig: XPConfiguration = .standard,
        seed: UInt64? = nil,
        now: Date = Date()
    ) {
        self.sessionId = UUID()
        self.configuration = configuration
        self.catalog = catalog
        self.xpConfig = xpConfig
        self.startedAt = now
        self.questionStartedAt = now
        self.rng = SeededGenerator(seed: seed ?? UInt64.random(in: 1...UInt64.max))
        self.eligiblePool = QuizQuestionGenerator.eligibleStructures(
            for: configuration,
            catalog: catalog,
            progressByStructure: progressByStructure,
            now: now
        )
        self.queue = QuizQuestionGenerator.generateQueue(
            for: configuration,
            catalog: catalog,
            progressByStructure: progressByStructure,
            seed: seed,
            now: now
        )
        self.isFinished = self.queue.isEmpty
    }

    public init(
        snapshot: SavedQuizSnapshot,
        catalog: AnatomyCatalog,
        progressByStructure: [String: StructureProgress],
        xpConfig: XPConfiguration = .standard,
        now: Date = Date()
    ) {
        self.sessionId = snapshot.id
        self.configuration = snapshot.configuration
        self.catalog = catalog
        self.xpConfig = xpConfig
        self.startedAt = snapshot.startedAt
        self.questionStartedAt = now
        self.accumulatedElapsedSeconds = snapshot.elapsedSeconds
        self.rng = SeededGenerator(seed: UInt64.random(in: 1...UInt64.max))
        self.eligiblePool = QuizQuestionGenerator.eligibleStructures(
            for: snapshot.configuration,
            catalog: catalog,
            progressByStructure: progressByStructure,
            now: now
        )
        self.queue = snapshot.queue
        self.currentIndex = snapshot.currentIndex
        self.completedStructureIds = Set(snapshot.completedStructureIds)
        self.attemptedStructureIds = Set(snapshot.attemptedStructureIds)
        self.xpAwardedCounts = snapshot.xpAwardedCounts
        self.records = snapshot.records
        self.currentStreak = snapshot.currentStreak
        self.bestStreak = snapshot.bestStreak
        self.isFinished = snapshot.currentIndex >= snapshot.queue.count
    }

    public var currentQuestion: QuizQuestion? {
        guard !isFinished, currentIndex < queue.count else { return nil }
        return queue[currentIndex]
    }

    public var currentStructure: AnatomicalStructure? {
        guard let q = currentQuestion else { return nil }
        return catalog.structure(id: q.structureId)
    }

    public var totalQuestionDisplayCount: Int? {
        switch configuration.mode {
        case .endless:
            return nil
        case .all:
            return eligiblePool.count
        default:
            return queue.count
        }
    }

    public var currentQuestionDisplayNumber: Int {
        switch configuration.mode {
        case .all:
            return min(eligiblePool.count, completedStructureIds.count + (currentQuestionSubmittedRecord?.outcome == .correct || currentQuestionSubmittedRecord?.outcome == .assistedCorrect ? 0 : 1))
        default:
            return min(queue.count, currentIndex + 1)
        }
    }

    public var firstAttemptAccuracy: Double {
        let firstAttempts = records.filter(\.isFirstAttemptForStructure)
        guard !firstAttempts.isEmpty else { return 0 }
        let correct = firstAttempts.filter { $0.outcome == .correct }.count
        return Double(correct) / Double(firstAttempts.count)
    }

    public func requestHint(using repository: IllustrationRepository) -> QuizHint? {
        guard let structure = currentStructure, currentQuestionSubmittedRecord == nil else { return nil }
        hintsUsedOnCurrentQuestion += 1
        let stage = min(3, hintsUsedOnCurrentQuestion)
        let bestMeta = repository.bestMetadata(for: structure.id, preferredModule: currentQuestion?.primaryModule)

        switch stage {
        case 1:
            let viewText = bestMeta.map { "\($0.perspective.czechName) (\($0.titleCs))" } ?? "odpovídající pohled"
            return QuizHint(
                stage: 1,
                messageCs: "Zkus pohled: \(viewText).",
                suggestedIllustrationId: bestMeta?.id,
                suggestedPerspective: bestMeta?.perspective,
                suggestedLayer: bestMeta?.defaultLayer,
                highlightRegion: structure.regionIds.first
            )
        case 2:
            let regionName = structure.regionIds.first?.czechName ?? "tělo"
            return QuizHint(
                stage: 2,
                messageCs: "Oblast: \(regionName). \(structure.location.cs)",
                suggestedIllustrationId: bestMeta?.id,
                suggestedPerspective: bestMeta?.perspective,
                suggestedLayer: bestMeta?.defaultLayer,
                highlightRegion: structure.regionIds.first
            )
        default:
            let relatedNames = catalog.relatedStructures(for: structure).prefix(2).map(\.names.cs).joined(separator: ", ")
            let suffix = relatedNames.isEmpty ? structure.function.cs : "Nachází se v blízkosti: \(relatedNames)."
            return QuizHint(
                stage: 3,
                messageCs: "\(structure.location.cs) \(suffix)",
                suggestedIllustrationId: bestMeta?.id,
                suggestedPerspective: bestMeta?.perspective,
                suggestedLayer: bestMeta?.defaultLayer,
                highlightRegion: structure.regionIds.first
            )
        }
    }

    @discardableResult
    public func submitAnswer(
        selectedStructureId: String,
        selectedSide: AnatomicalSide,
        interactionMode: InputInteractionMode? = nil,
        now: Date = Date()
    ) -> QuizAnswerRecord? {
        guard let question = currentQuestion,
              let target = catalog.structure(id: question.structureId),
              currentQuestionSubmittedRecord == nil else {
            return nil
        }

        let responseTime = max(0.2, now.timeIntervalSince(questionStartedAt))
        let isFirstAttempt = !attemptedStructureIds.contains(question.structureId)
        attemptedStructureIds.insert(question.structureId)

        let matched = AnswerEvaluator.isCorrect(
            selectedStructureId: selectedStructureId,
            selectedSide: selectedSide,
            for: question,
            targetStructure: target
        )

        let outcome: AnswerOutcome
        if matched {
            outcome = hintsUsedOnCurrentQuestion > 0 ? .assistedCorrect : .correct
        } else {
            outcome = .incorrect
        }

        let priorAwards = xpAwardedCounts[question.structureId, default: 0]
        let xp: Int
        if outcome == .correct {
            xp = ProgressionEngine.xpForAnswer(
                difficulty: target.difficulty,
                isFirstAttemptCorrect: true,
                isAssisted: false,
                priorAwardsForStructureInSession: priorAwards,
                config: xpConfig
            )
            currentStreak += 1
            bestStreak = max(bestStreak, currentStreak)
            if xp > 0 { xpAwardedCounts[question.structureId, default: 0] += 1 }
            completedStructureIds.insert(question.structureId)
            if question.usesSpatialIllustrationAnswer {
                completedSpatialStructureIds.insert(question.structureId)
            }
        } else if outcome == .assistedCorrect {
            xp = ProgressionEngine.xpForAnswer(
                difficulty: target.difficulty,
                isFirstAttemptCorrect: false,
                isAssisted: true,
                priorAwardsForStructureInSession: priorAwards,
                config: xpConfig
            )
            currentStreak = 0
            if xp > 0 { xpAwardedCounts[question.structureId, default: 0] += 1 }
            completedStructureIds.insert(question.structureId)
            if question.usesSpatialIllustrationAnswer {
                completedSpatialStructureIds.insert(question.structureId)
            }
        } else {
            xp = 0
            currentStreak = 0
            // In "Všechny" mode, incorrect structures remain incomplete and recur later
            if configuration.mode == .all {
                let reinsertOffset = min(queue.count, currentIndex + Int.random(in: 3...6, using: &rng))
                let retryQuestion = QuizQuestionGenerator.makeQuestion(
                    for: target,
                    configuration: configuration,
                    catalog: catalog,
                    using: &rng
                )
                queue.insert(retryQuestion, at: reinsertOffset)
            }
        }

        let record = QuizAnswerRecord(
            question: question,
            selectedStructureId: selectedStructureId,
            selectedSide: selectedSide,
            outcome: outcome,
            hintsUsed: hintsUsedOnCurrentQuestion,
            responseTimeSeconds: responseTime,
            xpEarned: xp,
            timestamp: now,
            interactionMode: interactionMode ?? configuration.interactionMode,
            isFirstAttemptForStructure: isFirstAttempt
        )
        records.append(record)
        currentQuestionSubmittedRecord = record
        return record
    }

    /// Evaluates a 4-option multiple-choice answer (`recognizeStructure` or non-spatial `matchFunction`).
    @discardableResult
    public func submitMultipleChoiceAnswer(
        selectedStructureId: String,
        now: Date = Date()
    ) -> QuizAnswerRecord? {
        submitAnswer(
            selectedStructureId: selectedStructureId,
            selectedSide: .midline,
            interactionMode: .accessibleList,
            now: now
        )
    }

    /// Evaluates a biological process ordering submission against `[0, 1, ..., n-1]`.
    @discardableResult
    public func submitProcessOrderAnswer(
        submittedStageOrder: [Int],
        now: Date = Date()
    ) -> QuizAnswerRecord? {
        guard let question = currentQuestion,
              let target = catalog.structure(id: question.structureId),
              let stages = target.processStages,
              !stages.isEmpty,
              currentQuestionSubmittedRecord == nil else {
            return nil
        }

        let expected = Array(0..<stages.count)
        let matched = (submittedStageOrder == expected)
        let responseTime = max(0.2, now.timeIntervalSince(questionStartedAt))
        let isFirstAttempt = !attemptedStructureIds.contains(question.structureId)
        attemptedStructureIds.insert(question.structureId)

        let outcome: AnswerOutcome = matched
            ? (hintsUsedOnCurrentQuestion > 0 ? .assistedCorrect : .correct)
            : .incorrect

        let priorAwards = xpAwardedCounts[question.structureId, default: 0]
        let xp: Int
        if outcome == .correct {
            xp = ProgressionEngine.xpForAnswer(
                difficulty: target.difficulty,
                isFirstAttemptCorrect: true,
                isAssisted: false,
                priorAwardsForStructureInSession: priorAwards,
                config: xpConfig
            )
            currentStreak += 1
            bestStreak = max(bestStreak, currentStreak)
            if xp > 0 { xpAwardedCounts[question.structureId, default: 0] += 1 }
            completedStructureIds.insert(question.structureId)
        } else if outcome == .assistedCorrect {
            xp = ProgressionEngine.xpForAnswer(
                difficulty: target.difficulty,
                isFirstAttemptCorrect: false,
                isAssisted: true,
                priorAwardsForStructureInSession: priorAwards,
                config: xpConfig
            )
            currentStreak = 0
            if xp > 0 { xpAwardedCounts[question.structureId, default: 0] += 1 }
            completedStructureIds.insert(question.structureId)
        } else {
            xp = 0
            currentStreak = 0
            if configuration.mode == .all {
                let reinsertOffset = min(queue.count, currentIndex + Int.random(in: 3...6, using: &rng))
                let retryQuestion = QuizQuestionGenerator.makeQuestion(
                    for: target,
                    configuration: configuration,
                    catalog: catalog,
                    using: &rng
                )
                queue.insert(retryQuestion, at: reinsertOffset)
            }
        }

        let record = QuizAnswerRecord(
            question: question,
            selectedStructureId: matched ? target.id : nil,
            selectedSide: nil,
            outcome: outcome,
            hintsUsed: hintsUsedOnCurrentQuestion,
            responseTimeSeconds: responseTime,
            xpEarned: xp,
            timestamp: now,
            interactionMode: .accessibleList,
            isFirstAttemptForStructure: isFirstAttempt
        )
        records.append(record)
        currentQuestionSubmittedRecord = record
        return record
    }

    @discardableResult
    public func skipCurrentQuestion(now: Date = Date()) -> QuizAnswerRecord? {
        guard let question = currentQuestion,
              let target = catalog.structure(id: question.structureId),
              currentQuestionSubmittedRecord == nil else {
            return nil
        }
        let responseTime = max(0.2, now.timeIntervalSince(questionStartedAt))
        let isFirstAttempt = !attemptedStructureIds.contains(question.structureId)
        attemptedStructureIds.insert(question.structureId)
        currentStreak = 0

        if configuration.mode == .all {
            let reinsertOffset = min(queue.count, currentIndex + Int.random(in: 3...6, using: &rng))
            let retryQuestion = QuizQuestionGenerator.makeQuestion(
                for: target,
                configuration: configuration,
                catalog: catalog,
                using: &rng
            )
            queue.insert(retryQuestion, at: reinsertOffset)
        }

        let record = QuizAnswerRecord(
            question: question,
            selectedStructureId: nil,
            selectedSide: nil,
            outcome: .skipped,
            hintsUsed: hintsUsedOnCurrentQuestion,
            responseTimeSeconds: responseTime,
            xpEarned: 0,
            timestamp: now,
            interactionMode: configuration.interactionMode,
            isFirstAttemptForStructure: isFirstAttempt
        )
        records.append(record)
        currentQuestionSubmittedRecord = record
        return record
    }

    public func advanceToNextQuestion(now: Date = Date()) {
        guard currentQuestionSubmittedRecord != nil else { return }
        currentQuestionSubmittedRecord = nil
        hintsUsedOnCurrentQuestion = 0
        currentIndex += 1
        questionStartedAt = now

        if configuration.mode == .endless {
            if currentIndex >= queue.count - 3, !eligiblePool.isEmpty {
                // Append fresh batch avoiding immediate repeats
                let recentIds = Set(queue.suffix(min(5, max(1, eligiblePool.count - 1))).map(\.structureId))
                var candidates = eligiblePool.filter { !recentIds.contains($0.id) }
                if candidates.isEmpty { candidates = eligiblePool }
                candidates.shuffle(using: &rng)
                for s in candidates.prefix(10) {
                    queue.append(QuizQuestionGenerator.makeQuestion(for: s, configuration: configuration, catalog: catalog, using: &rng))
                }
            }
            return
        }

        if currentIndex >= queue.count {
            isFinished = true
        }
    }

    public func finishSession(
        playerXPBefore: Int,
        newlyMasteredStructureIds: [String] = [],
        now: Date = Date()
    ) -> QuizSessionResult {
        isFinished = true
        let duration = max(1.0, accumulatedElapsedSeconds + now.timeIntervalSince(startedAt))
        let firstAttempts = records.filter(\.isFirstAttemptForStructure)
        let firstCorrect = firstAttempts.filter { $0.outcome == .correct }.count
        let incorrect = firstAttempts.filter { $0.outcome == .incorrect }.count
        let assisted = firstAttempts.filter { $0.outcome == .assistedCorrect }.count
        let skipped = firstAttempts.filter { $0.outcome == .skipped }.count

        let answerXP = records.reduce(0) { $0 + $1.xpEarned }
        let completedAll = configuration.mode == .all && !eligiblePool.isEmpty && completedStructureIds.count >= eligiblePool.count
        let bonusXP = ProgressionEngine.sessionBonusXP(
            mode: configuration.mode,
            totalAnswered: records.count,
            firstAttemptAccuracy: firstAttemptAccuracy,
            newlyMasteredCount: newlyMasteredStructureIds.count,
            completedAllEligible: completedAll,
            bestSessionStreak: bestStreak,
            config: xpConfig
        )
        let totalXP = answerXP + bonusXP
        let levelBefore = ProgressionEngine.rankInfo(forTotalXP: playerXPBefore).level
        let levelAfter = ProgressionEngine.rankInfo(forTotalXP: playerXPBefore + totalXP).level

        let completionPct: Double
        if configuration.mode == .all {
            completionPct = eligiblePool.isEmpty ? 0 : Double(completedStructureIds.count) / Double(eligiblePool.count)
        } else if configuration.mode == .endless {
            completionPct = records.isEmpty ? 0 : 1.0
        } else {
            completionPct = queue.isEmpty ? 0 : min(1.0, Double(records.count) / Double(queue.count))
        }

        let avgTime = records.isEmpty ? 0 : records.reduce(0.0) { $0 + $1.responseTimeSeconds } / Double(records.count)

        return QuizSessionResult(
            id: sessionId,
            configuration: configuration,
            startedAt: startedAt,
            completedAt: now,
            totalQuestions: firstAttempts.count,
            firstAttemptCorrectCount: firstCorrect,
            incorrectCount: incorrect,
            assistedCount: assisted,
            skippedCount: skipped,
            completionPercentage: completionPct,
            totalDurationSeconds: duration,
            averageResponseSeconds: avgTime,
            answerXP: answerXP,
            bonusXP: bonusXP,
            totalXPEarned: totalXP,
            levelBefore: levelBefore,
            levelAfter: levelAfter,
            newlyMasteredStructureIds: newlyMasteredStructureIds,
            records: records
        )
    }

    public func makeSnapshot(
        activeIllustrationId: String?,
        activeLayer: AnatomicalLayer?,
        now: Date = Date()
    ) -> SavedQuizSnapshot {
        SavedQuizSnapshot(
            id: sessionId,
            configuration: configuration,
            startedAt: startedAt,
            lastUpdatedAt: now,
            elapsedSeconds: accumulatedElapsedSeconds + now.timeIntervalSince(startedAt),
            queue: queue,
            currentIndex: currentIndex,
            completedStructureIds: Array(completedStructureIds),
            attemptedStructureIds: Array(attemptedStructureIds),
            xpAwardedCounts: xpAwardedCounts,
            records: records,
            currentStreak: currentStreak,
            bestStreak: bestStreak,
            activeIllustrationId: activeIllustrationId,
            activeLayer: activeLayer
        )
    }

    /// Generates accessible multiple-choice options (target + distractors from visible/eligible structures).
    public func accessibleChoiceOptions(
        visibleStructureIds: Set<String>,
        maxOptions: Int = 6
    ) -> [AnatomicalStructure] {
        guard let target = currentStructure else { return [] }
        var distractors = eligiblePool.filter { $0.id != target.id && visibleStructureIds.contains($0.id) }
        if distractors.count < maxOptions - 1 {
            let extra = eligiblePool.filter { $0.id != target.id && !visibleStructureIds.contains($0.id) }
            distractors.append(contentsOf: extra)
        }
        var localRng = SeededGenerator(seed: UInt64(abs(target.id.hashValue)))
        distractors.shuffle(using: &localRng)
        var options = [target] + Array(distractors.prefix(max(1, maxOptions - 1)))
        options.sort { $0.names.cs.localizedCaseInsensitiveCompare($1.names.cs) == .orderedAscending }
        return options
    }
}
