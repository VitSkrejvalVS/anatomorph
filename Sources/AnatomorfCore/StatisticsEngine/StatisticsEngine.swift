import Foundation

public struct ModuleStatistics: Identifiable, Sendable, Hashable {
    public var id: AnatomicalModuleID { moduleId }
    public let moduleId: AnatomicalModuleID
    public let availableCount: Int
    public let practicedCount: Int
    public let masteredCount: Int
    public let expertCount: Int
    public let firstAttemptAccuracy: Double
    public let totalAnswered: Int

    public var masteryFraction: Double {
        guard availableCount > 0 else { return 0 }
        return Double(masteredCount + expertCount) / Double(availableCount)
    }

    public var practicedFraction: Double {
        guard availableCount > 0 else { return 0 }
        return Double(practicedCount) / Double(availableCount)
    }
}

public struct DomainStatistics: Identifiable, Sendable, Hashable {
    public var id: EducationalDomain { domain }
    public let domain: EducationalDomain
    public let availableCount: Int
    public let practicedCount: Int
    public let masteredCount: Int
    public let firstAttemptAccuracy: Double
    public let totalAnswered: Int

    public var masteryFraction: Double {
        guard availableCount > 0 else { return 0 }
        return Double(masteredCount) / Double(availableCount)
    }
}

public struct OverallStatistics: Sendable, Hashable {
    public let totalXP: Int
    public let rankInfo: PlayerRankInfo
    public let totalAnswered: Int
    public let firstAttemptAccuracy: Double
    public let totalStudySeconds: Double
    public let totalQuizSeconds: Double
    public let completedSessionsCount: Int
    public let bestStreak: Int
    public let totalCatalogStructures: Int
    public let practicedStructuresCount: Int
    public let masteredStructuresCount: Int
    public let bookmarkedCount: Int
    public let masteryDistribution: [MasteryLevel: Int]
    public let terminologyAccuracy: [TerminologyMode: Double]
    public let questionTypeAccuracy: [QuizQuestionType: Double]
    public let domainStatistics: [DomainStatistics]
    public let moduleStatistics: [ModuleStatistics]
}

public enum StatisticsAggregator {
    public static func compute(
        catalog: AnatomyCatalog,
        progressByStructure: [String: StructureProgress],
        totalXP: Int,
        bestStreak: Int,
        completedSessionsCount: Int,
        totalQuizSeconds: Double,
        totalStudySeconds: Double
    ) -> OverallStatistics {
        var totalFirstCorrect = 0
        var totalAttempts = 0
        var practicedCount = 0
        var masteredCount = 0
        var bookmarkedCount = 0
        var masteryDist: [MasteryLevel: Int] = [:]
        for lvl in MasteryLevel.allCases { masteryDist[lvl] = 0 }

        var termCorrect: [TerminologyMode: Int] = [:]
        var termTotal: [TerminologyMode: Int] = [:]
        var qTypeCorrect: [QuizQuestionType: Int] = [:]
        var qTypeTotal: [QuizQuestionType: Int] = [:]

        for structure in catalog.structures {
            let p = progressByStructure[structure.id]
            let mastery = MasteryEvaluator.evaluate(p)
            masteryDist[mastery, default: 0] += 1

            if let p {
                if p.isBookmarked { bookmarkedCount += 1 }
                if p.presentations > 0 { practicedCount += 1 }
                if mastery == .mastered || mastery == .expert { masteredCount += 1 }
                totalFirstCorrect += p.firstAttemptCorrect
                totalAttempts += p.firstAttemptCorrect + p.incorrect + p.assisted + p.skipped

                for mode in TerminologyMode.allCases {
                    termCorrect[mode, default: 0] += p.terminologyCorrect[mode.rawValue, default: 0]
                    termTotal[mode, default: 0] += p.terminologyTotal[mode.rawValue, default: 0]
                }
                for qType in QuizQuestionType.allCases {
                    qTypeCorrect[qType, default: 0] += p.questionTypeCorrect[qType.rawValue, default: 0]
                    qTypeTotal[qType, default: 0] += p.questionTypeTotal[qType.rawValue, default: 0]
                }
            }
        }

        var termAcc: [TerminologyMode: Double] = [:]
        for mode in TerminologyMode.allCases {
            let t = termTotal[mode, default: 0]
            if t > 0 {
                termAcc[mode] = Double(termCorrect[mode, default: 0]) / Double(t)
            }
        }

        var qTypeAcc: [QuizQuestionType: Double] = [:]
        for qType in QuizQuestionType.allCases {
            let t = qTypeTotal[qType, default: 0]
            if t > 0 {
                qTypeAcc[qType] = Double(qTypeCorrect[qType, default: 0]) / Double(t)
            }
        }

        let domainStats: [DomainStatistics] = EducationalDomain.allCases.map { dom in
            let list = catalog.structures(in: dom)
            var dPracticed = 0
            var dMastered = 0
            var dFirstCorrect = 0
            var dAttempts = 0
            for s in list {
                let p = progressByStructure[s.id]
                let m = MasteryEvaluator.evaluate(p)
                if let p, p.presentations > 0 {
                    dPracticed += 1
                    dFirstCorrect += p.firstAttemptCorrect
                    dAttempts += p.firstAttemptCorrect + p.incorrect + p.assisted + p.skipped
                }
                if m == .mastered || m == .expert { dMastered += 1 }
            }
            return DomainStatistics(
                domain: dom,
                availableCount: list.count,
                practicedCount: dPracticed,
                masteredCount: dMastered,
                firstAttemptAccuracy: dAttempts > 0 ? Double(dFirstCorrect) / Double(dAttempts) : 0,
                totalAnswered: dAttempts
            )
        }

        let moduleStats: [ModuleStatistics] = AnatomicalModuleID.allCases.map { mod in
            let list = catalog.structuresByModule[mod] ?? []
            var modPracticed = 0
            var modMastered = 0
            var modExpert = 0
            var modFirstCorrect = 0
            var modAttempts = 0

            for s in list {
                let p = progressByStructure[s.id]
                let m = MasteryEvaluator.evaluate(p)
                if let p, p.presentations > 0 {
                    modPracticed += 1
                    modFirstCorrect += p.firstAttemptCorrect
                    modAttempts += p.firstAttemptCorrect + p.incorrect + p.assisted + p.skipped
                }
                if m == .mastered { modMastered += 1 }
                if m == .expert { modExpert += 1 }
            }

            return ModuleStatistics(
                moduleId: mod,
                availableCount: list.count,
                practicedCount: modPracticed,
                masteredCount: modMastered,
                expertCount: modExpert,
                firstAttemptAccuracy: modAttempts > 0 ? Double(modFirstCorrect) / Double(modAttempts) : 0,
                totalAnswered: modAttempts
            )
        }

        return OverallStatistics(
            totalXP: totalXP,
            rankInfo: ProgressionEngine.rankInfo(forTotalXP: totalXP),
            totalAnswered: totalAttempts,
            firstAttemptAccuracy: totalAttempts > 0 ? Double(totalFirstCorrect) / Double(totalAttempts) : 0,
            totalStudySeconds: totalStudySeconds,
            totalQuizSeconds: totalQuizSeconds,
            completedSessionsCount: completedSessionsCount,
            bestStreak: bestStreak,
            totalCatalogStructures: catalog.structures.count,
            practicedStructuresCount: practicedCount,
            masteredStructuresCount: masteredCount,
            bookmarkedCount: bookmarkedCount,
            masteryDistribution: masteryDist,
            terminologyAccuracy: termAcc,
            questionTypeAccuracy: qTypeAcc,
            domainStatistics: domainStats,
            moduleStatistics: moduleStats
        )
    }

    /// Immutably applies a `QuizAnswerRecord` to a `StructureProgress` value.
    public static func applying(
        record: QuizAnswerRecord,
        to existing: StructureProgress?
    ) -> StructureProgress {
        var next = existing ?? StructureProgress(structureId: record.question.structureId)
        next.presentations += 1
        next.totalResponseTimeSeconds += record.responseTimeSeconds
        next.lastPracticedAt = record.timestamp

        let termKey = record.question.resolvedTerminology.rawValue
        next.terminologyTotal[termKey, default: 0] += 1

        let qTypeKey = record.question.questionType.rawValue
        next.questionTypeTotal[qTypeKey, default: 0] += 1

        if record.interactionMode == .accessibleList {
            next.accessibleTotal += 1
        }

        switch record.outcome {
        case .correct:
            next.firstAttemptCorrect += 1
            next.streak += 1
            next.bestStreak = max(next.bestStreak, next.streak)
            next.terminologyCorrect[termKey, default: 0] += 1
            next.questionTypeCorrect[qTypeKey, default: 0] += 1
            if record.interactionMode == .accessibleList {
                next.accessibleCorrect += 1
            }
        case .assistedCorrect:
            next.assisted += 1
            next.streak = 0
        case .incorrect:
            next.incorrect += 1
            next.streak = 0
        case .skipped:
            next.skipped += 1
            next.streak = 0
        }

        return next
    }
}
