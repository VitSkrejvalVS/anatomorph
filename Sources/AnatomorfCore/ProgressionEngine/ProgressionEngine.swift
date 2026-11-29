import Foundation

public struct PlayerRankInfo: Sendable, Hashable {
    public let level: Int
    public let rankTitleCs: String
    public let gradeRoman: String
    public let fullTitleCs: String
    public let currentLevelMinXP: Int
    public let nextLevelXP: Int
    public let progressFraction: Double

    public init(
        level: Int,
        rankTitleCs: String,
        gradeRoman: String,
        currentLevelMinXP: Int,
        nextLevelXP: Int,
        progressFraction: Double
    ) {
        self.level = level
        self.rankTitleCs = rankTitleCs
        self.gradeRoman = gradeRoman
        self.fullTitleCs = "\(rankTitleCs) \(gradeRoman)"
        self.currentLevelMinXP = currentLevelMinXP
        self.nextLevelXP = nextLevelXP
        self.progressFraction = progressFraction
    }
}

/// Centralized XP configuration and 100-level / 10-rank progression curve.
public struct XPConfiguration: Sendable {
    public let easyCorrect: Int
    public let mediumCorrect: Int
    public let hardCorrect: Int
    public let assistedMultiplier: Double
    public let sessionCompletionBonus: Int
    public let accuracy80Bonus: Int
    public let accuracy90Bonus: Int
    public let accuracy100Bonus: Int
    public let newlyMasteredBonus: Int
    public let allModeCompletionBonus: Int
    public let streakMilestoneInterval: Int
    public let streakMilestoneBonus: Int
    /// Maximum times a single structure grants full XP within a single quiz session (anti-exploit)
    public let maxFullXPAwardsPerStructurePerSession: Int

    public static let standard = XPConfiguration(
        easyCorrect: 10,
        mediumCorrect: 15,
        hardCorrect: 25,
        assistedMultiplier: 0.4,
        sessionCompletionBonus: 20,
        accuracy80Bonus: 15,
        accuracy90Bonus: 30,
        accuracy100Bonus: 50,
        newlyMasteredBonus: 35,
        allModeCompletionBonus: 100,
        streakMilestoneInterval: 5,
        streakMilestoneBonus: 15,
        maxFullXPAwardsPerStructurePerSession: 1
    )

    public init(
        easyCorrect: Int,
        mediumCorrect: Int,
        hardCorrect: Int,
        assistedMultiplier: Double,
        sessionCompletionBonus: Int,
        accuracy80Bonus: Int,
        accuracy90Bonus: Int,
        accuracy100Bonus: Int,
        newlyMasteredBonus: Int,
        allModeCompletionBonus: Int,
        streakMilestoneInterval: Int,
        streakMilestoneBonus: Int,
        maxFullXPAwardsPerStructurePerSession: Int
    ) {
        self.easyCorrect = easyCorrect
        self.mediumCorrect = mediumCorrect
        self.hardCorrect = hardCorrect
        self.assistedMultiplier = assistedMultiplier
        self.sessionCompletionBonus = sessionCompletionBonus
        self.accuracy80Bonus = accuracy80Bonus
        self.accuracy90Bonus = accuracy90Bonus
        self.accuracy100Bonus = accuracy100Bonus
        self.newlyMasteredBonus = newlyMasteredBonus
        self.allModeCompletionBonus = allModeCompletionBonus
        self.streakMilestoneInterval = streakMilestoneInterval
        self.streakMilestoneBonus = streakMilestoneBonus
        self.maxFullXPAwardsPerStructurePerSession = maxFullXPAwardsPerStructurePerSession
    }

    public func baseXP(for difficulty: AnatomicalDifficulty) -> Int {
        switch difficulty {
        case .easy: return easyCorrect
        case .medium: return mediumCorrect
        case .hard: return hardCorrect
        }
    }
}

public enum ProgressionEngine {
    public static let maxLevel = 100

    public static let rankTitlesCs: [String] = [
        "Začátečník",          // 1–10
        "Student anatomie",    // 11–20
        "Badatel",             // 21–30
        "Znalec anatomie",     // 31–40
        "Anatom",              // 41–50
        "Pokročilý anatom",    // 51–60
        "Specialista",         // 61–70
        "Expert anatomie",     // 71–80
        "Mistr anatomie",      // 81–90
        "Velmistr anatomie"    // 91–100
    ]

    public static let romanGrades: [String] = ["I", "II", "III", "IV", "V"]

    /// Cumulative XP required to reach `level` (1...100). Level 1 requires 0 XP.
    public static func cumulativeXPRequired(forLevel level: Int) -> Int {
        let clamped = max(1, min(maxLevel, level))
        if clamped == 1 { return 0 }
        // Smooth quadratic curve: L2=100, L10=2100, L50=45000, L100=180000
        let n = clamped - 1
        return 80 * n + 18 * n * n
    }

    public static func rankInfo(forLevel level: Int, totalXP: Int? = nil) -> PlayerRankInfo {
        let clamped = max(1, min(maxLevel, level))
        let rankIndex = (clamped - 1) / 10
        let levelWithinRank = (clamped - 1) % 10
        let gradeIndex = levelWithinRank / 2 // 2 levels per Roman grade
        let rankTitle = rankTitlesCs[min(rankIndex, rankTitlesCs.count - 1)]
        let roman = romanGrades[min(gradeIndex, romanGrades.count - 1)]
        let minXP = cumulativeXPRequired(forLevel: clamped)
        let nextXP = clamped < maxLevel ? cumulativeXPRequired(forLevel: clamped + 1) : minXP

        let fraction: Double
        if let xp = totalXP, clamped < maxLevel, nextXP > minXP {
            fraction = max(0, min(1, Double(xp - minXP) / Double(nextXP - minXP)))
        } else if clamped == maxLevel {
            fraction = 1.0
        } else {
            fraction = 0.0
        }

        return PlayerRankInfo(
            level: clamped,
            rankTitleCs: rankTitle,
            gradeRoman: roman,
            currentLevelMinXP: minXP,
            nextLevelXP: nextXP,
            progressFraction: fraction
        )
    }

    public static func rankInfo(forTotalXP totalXP: Int) -> PlayerRankInfo {
        let safeXP = max(0, totalXP)
        var low = 1
        var high = maxLevel
        while low < high {
            let mid = (low + high + 1) / 2
            if cumulativeXPRequired(forLevel: mid) <= safeXP {
                low = mid
            } else {
                high = mid - 1
            }
        }
        return rankInfo(forLevel: low, totalXP: safeXP)
    }

    public static func xpForAnswer(
        difficulty: AnatomicalDifficulty,
        isFirstAttemptCorrect: Bool,
        isAssisted: Bool,
        priorAwardsForStructureInSession: Int,
        config: XPConfiguration = .standard
    ) -> Int {
        guard isFirstAttemptCorrect || isAssisted else { return 0 }
        guard priorAwardsForStructureInSession < config.maxFullXPAwardsPerStructurePerSession else {
            return 0
        }
        let base = config.baseXP(for: difficulty)
        if isAssisted {
            return max(1, Int((Double(base) * config.assistedMultiplier).rounded()))
        }
        return base
    }

    public static func sessionBonusXP(
        mode: QuizMode,
        totalAnswered: Int,
        firstAttemptAccuracy: Double,
        newlyMasteredCount: Int,
        completedAllEligible: Bool,
        bestSessionStreak: Int,
        config: XPConfiguration = .standard
    ) -> Int {
        guard totalAnswered >= 3 else { return 0 }
        var bonus = config.sessionCompletionBonus
        if firstAttemptAccuracy >= 1.0 && totalAnswered >= 5 {
            bonus += config.accuracy100Bonus
        } else if firstAttemptAccuracy >= 0.9 {
            bonus += config.accuracy90Bonus
        } else if firstAttemptAccuracy >= 0.8 {
            bonus += config.accuracy80Bonus
        }
        bonus += newlyMasteredCount * config.newlyMasteredBonus
        if mode == .all && completedAllEligible {
            bonus += config.allModeCompletionBonus
        }
        if config.streakMilestoneInterval > 0 {
            bonus += (bestSessionStreak / config.streakMilestoneInterval) * config.streakMilestoneBonus
        }
        return bonus
    }
}

public enum MasteryEvaluator {
    /// Deterministic mastery state requiring multiple unaided correct answers.
    public static func evaluate(_ progress: StructureProgress?) -> MasteryLevel {
        guard let p = progress, p.presentations > 0 else {
            return .unpracticed
        }
        let unaided = p.firstAttemptCorrect
        let accuracy = p.accuracy

        if unaided >= 6 && p.streak >= 4 && accuracy >= 0.88 {
            return .expert
        }
        if unaided >= 3 && p.streak >= 2 && accuracy >= 0.75 {
            return .mastered
        }
        if unaided >= 1 && (accuracy >= 0.45 || p.presentations >= 2) {
            return .practicing
        }
        return .familiarizing
    }

    /// Recommended review interval in days based on mastery state.
    public static func reviewIntervalDays(for mastery: MasteryLevel) -> Double {
        switch mastery {
        case .unpracticed: return 0
        case .familiarizing: return 1
        case .practicing: return 3
        case .mastered: return 10
        case .expert: return 21
        }
    }

    public static func isOverdue(_ progress: StructureProgress?, now: Date = Date()) -> Bool {
        guard let p = progress, let last = p.lastPracticedAt else { return false }
        let mastery = evaluate(p)
        let daysSince = now.timeIntervalSince(last) / 86_400.0
        return daysSince >= reviewIntervalDays(for: mastery)
    }

    /// Priority score for adaptive mistake practice (higher = more urgent to practice).
    public static func adaptivePriorityScore(
        for structure: AnatomicalStructure,
        progress: StructureProgress?,
        now: Date = Date()
    ) -> Double {
        guard let p = progress, p.presentations > 0 else {
            return 25.0 // Never practiced gets mild baseline priority if mistakes pool is small
        }
        let mastery = evaluate(p)
        var score = 0.0
        // Repeated mistakes dominate
        score += Double(p.incorrect) * 28.0
        // Hint-dependent items need unaided reinforcement
        score += Double(p.assisted) * 18.0
        // Skipped items need revisiting
        score += Double(p.skipped) * 15.0
        // Low accuracy boosts priority
        score += (1.0 - p.accuracy) * 60.0
        // Broken streak boosts priority
        if p.streak == 0 {
            score += 20.0
        }
        // Overdue review boosts priority without ever lowering XP
        if isOverdue(p, now: now) {
            let daysSince = now.timeIntervalSince(p.lastPracticedAt ?? now) / 86_400.0
            score += min(45.0, daysSince * 2.0)
        }
        // Mastered & expert items get low priority unless overdue
        if mastery == .mastered && !isOverdue(p, now: now) {
            score *= 0.2
        } else if mastery == .expert && !isOverdue(p, now: now) {
            score *= 0.1
        }
        return score
    }
}
