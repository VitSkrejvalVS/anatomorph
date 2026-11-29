import AnatomorfResources
import Foundation
import XCTest
@testable import AnatomorfCore

final class QuizAndProgressionTests: XCTestCase {
    private var catalog: AnatomyCatalog!
    private var repository: IllustrationRepository!

    override func setUpWithError() throws {
        catalog = try AnatomyCatalogLoader.loadCatalog(from: AnatomorfResourcesBundle.bundle)
        repository = IllustrationRepository(bundle: AnatomorfResourcesBundle.bundle)
    }

    func testProgression100LevelsAnd10RanksExactMapping() {
        XCTAssertEqual(ProgressionEngine.rankInfo(forLevel: 1).fullTitleCs, "Začátečník I")
        XCTAssertEqual(ProgressionEngine.rankInfo(forLevel: 2).fullTitleCs, "Začátečník I")
        XCTAssertEqual(ProgressionEngine.rankInfo(forLevel: 3).fullTitleCs, "Začátečník II")
        XCTAssertEqual(ProgressionEngine.rankInfo(forLevel: 9).fullTitleCs, "Začátečník V")
        XCTAssertEqual(ProgressionEngine.rankInfo(forLevel: 10).fullTitleCs, "Začátečník V")
        XCTAssertEqual(ProgressionEngine.rankInfo(forLevel: 11).fullTitleCs, "Student anatomie I")
        XCTAssertEqual(ProgressionEngine.rankInfo(forLevel: 21).fullTitleCs, "Badatel I")
        XCTAssertEqual(ProgressionEngine.rankInfo(forLevel: 31).fullTitleCs, "Znalec anatomie I")
        XCTAssertEqual(ProgressionEngine.rankInfo(forLevel: 41).fullTitleCs, "Anatom I")
        XCTAssertEqual(ProgressionEngine.rankInfo(forLevel: 51).fullTitleCs, "Pokročilý anatom I")
        XCTAssertEqual(ProgressionEngine.rankInfo(forLevel: 61).fullTitleCs, "Specialista I")
        XCTAssertEqual(ProgressionEngine.rankInfo(forLevel: 71).fullTitleCs, "Expert anatomie I")
        XCTAssertEqual(ProgressionEngine.rankInfo(forLevel: 81).fullTitleCs, "Mistr anatomie I")
        XCTAssertEqual(ProgressionEngine.rankInfo(forLevel: 91).fullTitleCs, "Velmistr anatomie I")
        XCTAssertEqual(ProgressionEngine.rankInfo(forLevel: 100).fullTitleCs, "Velmistr anatomie V")

        // Verify strictly monotonic XP curve across all 100 levels
        for lvl in 1..<100 {
            let xp1 = ProgressionEngine.cumulativeXPRequired(forLevel: lvl)
            let xp2 = ProgressionEngine.cumulativeXPRequired(forLevel: lvl + 1)
            XCTAssertLessThan(xp1, xp2)
            XCTAssertEqual(ProgressionEngine.rankInfo(forTotalXP: xp1).level, lvl)
        }
        XCTAssertEqual(ProgressionEngine.rankInfo(forTotalXP: 999_999).level, 100)
    }

    func testXPRulesAndAntiExploit() {
        XCTAssertEqual(ProgressionEngine.xpForAnswer(difficulty: .easy, isFirstAttemptCorrect: true, isAssisted: false, priorAwardsForStructureInSession: 0), 10)
        XCTAssertEqual(ProgressionEngine.xpForAnswer(difficulty: .medium, isFirstAttemptCorrect: true, isAssisted: false, priorAwardsForStructureInSession: 0), 15)
        XCTAssertEqual(ProgressionEngine.xpForAnswer(difficulty: .hard, isFirstAttemptCorrect: true, isAssisted: false, priorAwardsForStructureInSession: 0), 25)
        // Assisted gets reduced XP
        XCTAssertEqual(ProgressionEngine.xpForAnswer(difficulty: .hard, isFirstAttemptCorrect: false, isAssisted: true, priorAwardsForStructureInSession: 0), 10)
        // Incorrect / skipped gets zero XP
        XCTAssertEqual(ProgressionEngine.xpForAnswer(difficulty: .hard, isFirstAttemptCorrect: false, isAssisted: false, priorAwardsForStructureInSession: 0), 0)
        // Anti-exploit: repeating the same structure in one session awards 0 XP after first award
        XCTAssertEqual(ProgressionEngine.xpForAnswer(difficulty: .hard, isFirstAttemptCorrect: true, isAssisted: false, priorAwardsForStructureInSession: 1), 0)
    }

    func testLatinOnlyTerminologyDoesNotLeakCzech() throws {
        let femur = try XCTUnwrap(catalog.structure(id: "femur"))
        let qLatin = QuizQuestion(structureId: "femur", primaryModule: .skeletal, requiredSide: nil, resolvedTerminology: .latin)
        let prompt = qLatin.promptDisplay(for: femur)
        XCTAssertEqual(prompt.primary, "Femur")
        XCTAssertNil(prompt.secondary)
        XCTAssertFalse(prompt.primary.contains("Stehenní"))

        let qBoth = QuizQuestion(structureId: "femur", primaryModule: .skeletal, requiredSide: .left, resolvedTerminology: .czechAndLatin)
        let bothPrompt = qBoth.promptDisplay(for: femur)
        XCTAssertTrue(bothPrompt.primary.contains("Stehenní kost"))
        XCTAssertTrue(bothPrompt.primary.contains("vlevo"))
        XCTAssertTrue(bothPrompt.secondary?.contains("sinister") ?? false)
    }

    func testBilateralAndSideSpecificEvaluation() throws {
        let femur = try XCTUnwrap(catalog.structure(id: "femur"))

        // Generic bilateral question accepts either left or right
        let genericQ = QuizQuestion(structureId: "femur", primaryModule: .skeletal, requiredSide: nil, resolvedTerminology: .czechAndLatin)
        XCTAssertTrue(AnswerEvaluator.isCorrect(selectedStructureId: "femur", selectedSide: .left, for: genericQ, targetStructure: femur))
        XCTAssertTrue(AnswerEvaluator.isCorrect(selectedStructureId: "femur", selectedSide: .right, for: genericQ, targetStructure: femur))
        XCTAssertFalse(AnswerEvaluator.isCorrect(selectedStructureId: "tibia", selectedSide: .left, for: genericQ, targetStructure: femur))

        // Side-specific question requires exact anatomical side
        let leftOnlyQ = QuizQuestion(structureId: "femur", primaryModule: .skeletal, requiredSide: .left, resolvedTerminology: .czechAndLatin)
        XCTAssertTrue(AnswerEvaluator.isCorrect(selectedStructureId: "femur", selectedSide: .left, for: leftOnlyQ, targetStructure: femur))
        XCTAssertFalse(AnswerEvaluator.isCorrect(selectedStructureId: "femur", selectedSide: .right, for: leftOnlyQ, targetStructure: femur))
    }

    func testAllModeCumulativeCompletionAndMistakeRecurrence() {
        let cfg = QuizConfiguration(
            modules: [.skeletal],
            regionFilter: .pelvis,
            difficultyFilter: .easy,
            mode: .all,
            terminology: .czechAndLatin,
            includeSideSpecificQuestions: false
        )
        let engine = QuizSessionEngine(configuration: cfg, catalog: catalog, progressByStructure: [:], seed: 42)
        let initialCount = engine.queue.count
        XCTAssertGreaterThan(initialCount, 0)

        // Answer first question WRONG -> must re-queue and NOT mark completed
        let firstQ = engine.currentQuestion!
        let recWrong = engine.submitAnswer(selectedStructureId: "nonexistent_wrong", selectedSide: .midline)
        XCTAssertEqual(recWrong?.outcome, .incorrect)
        XCTAssertEqual(recWrong?.xpEarned, 0)
        XCTAssertFalse(engine.completedStructureIds.contains(firstQ.structureId))
        XCTAssertGreaterThan(engine.queue.count, initialCount)
        engine.advanceToNextQuestion()

        // Answer remaining questions correctly until finished
        var safety = 0
        while !engine.isFinished && safety < 100 {
            safety += 1
            guard let q = engine.currentQuestion else { break }
            let rec = engine.submitAnswer(selectedStructureId: q.structureId, selectedSide: q.requiredSide ?? .left)
            XCTAssertEqual(rec?.outcome, .correct)
            engine.advanceToNextQuestion()
        }
        XCTAssertTrue(engine.isFinished)
        let result = engine.finishSession(playerXPBefore: 0)
        XCTAssertEqual(result.completionPercentage, 1.0, accuracy: 0.01)
        // First-attempt accuracy must reflect the initial mistake (strictly < 100%)
        XCTAssertLessThan(result.firstAttemptAccuracy, 1.0)
    }

    func testHintsRecordAssistedAndDoNotCountAsUnaidedCorrect() {
        let cfg = QuizConfiguration(modules: [.brain], difficultyFilter: .easy, mode: .tenQuestions)
        let engine = QuizSessionEngine(configuration: cfg, catalog: catalog, progressByStructure: [:], seed: 7)
        let hint1 = engine.requestHint(using: repository)
        XCTAssertEqual(hint1?.stage, 1)
        let q = engine.currentQuestion!
        let rec = engine.submitAnswer(selectedStructureId: q.structureId, selectedSide: .left)
        XCTAssertEqual(rec?.outcome, .assistedCorrect)
        XCTAssertGreaterThan(rec?.xpEarned ?? 0, 0)
        XCTAssertEqual(engine.firstAttemptAccuracy, 0.0, "Assisted answers must not count as unaided correct")
    }

    func testMasteryTransitionsAndAdaptiveMistakePractice() {
        let now = Date()
        let oldDate = now.addingTimeInterval(-15 * 86_400) // 15 days ago
        var p = StructureProgress(structureId: "femur")
        XCTAssertEqual(MasteryEvaluator.evaluate(p), .unpracticed)

        p.presentations = 1; p.incorrect = 1
        XCTAssertEqual(MasteryEvaluator.evaluate(p), .familiarizing)

        p.presentations = 2; p.firstAttemptCorrect = 1; p.streak = 1
        XCTAssertEqual(MasteryEvaluator.evaluate(p), .practicing)

        p.presentations = 4; p.firstAttemptCorrect = 3; p.incorrect = 1; p.streak = 2; p.lastPracticedAt = oldDate
        XCTAssertEqual(MasteryEvaluator.evaluate(p), .mastered)
        XCTAssertTrue(MasteryEvaluator.isOverdue(p, now: now))

        p.presentations = 7; p.firstAttemptCorrect = 6; p.incorrect = 0; p.streak = 5
        XCTAssertEqual(MasteryEvaluator.evaluate(p), .expert)

        // Adaptive practice prioritizes repeated mistakes over mastered non-overdue structures
        let femur = catalog.structure(id: "femur")!
        let tibia = catalog.structure(id: "tibia")!
        let masteredFresh = StructureProgress(structureId: "femur", presentations: 6, firstAttemptCorrect: 6, lastPracticedAt: now, streak: 6)
        let struggling = StructureProgress(structureId: "tibia", presentations: 4, firstAttemptCorrect: 1, incorrect: 3, lastPracticedAt: now, streak: 0)
        let sMastered = MasteryEvaluator.adaptivePriorityScore(for: femur, progress: masteredFresh, now: now)
        let sStruggling = MasteryEvaluator.adaptivePriorityScore(for: tibia, progress: struggling, now: now)
        XCTAssertGreaterThan(sStruggling, sMastered * 5.0)
    }

    func testDictionarySearchWithAndWithoutDiacritics() {
        let withDiacritics = DictionarySearchEngine.search(query: "stehenní kost", in: catalog.structures)
        let withoutDiacritics = DictionarySearchEngine.search(query: "stehenni kost", in: catalog.structures)
        XCTAssertEqual(withDiacritics.first?.id, "femur")
        XCTAssertEqual(withoutDiacritics.first?.id, "femur")

        let byLatin = DictionarySearchEngine.search(query: "corpus callosum", in: catalog.structures)
        XCTAssertEqual(byLatin.first?.id, "corpus_callosum")

        let byAlias = DictionarySearchEngine.search(query: "LAD", in: catalog.structures)
        XCTAssertTrue(byAlias.contains(where: { $0.id == "ramus_interventricularis_anterior" }))

        let byEnglish = DictionarySearchEngine.search(query: "gallbladder", in: catalog.structures)
        XCTAssertEqual(byEnglish.first?.id, "vesica_biliaris")
    }

    func testBackupCodecAndQuizSnapshotRoundTrip() throws {
        let cfg = QuizConfiguration(modules: [.organs], mode: .tenQuestions)
        let engine = QuizSessionEngine(configuration: cfg, catalog: catalog, progressByStructure: [:], seed: 99)
        let q = engine.currentQuestion!
        engine.submitAnswer(selectedStructureId: q.structureId, selectedSide: .midline)
        engine.advanceToNextQuestion()

        let snapshot = engine.makeSnapshot(activeIllustrationId: "organs_anterior_male", activeLayer: .external)
        let resumed = QuizSessionEngine(snapshot: snapshot, catalog: catalog, progressByStructure: [:])
        XCTAssertEqual(resumed.currentIndex, 1)
        XCTAssertEqual(resumed.records.count, 1)

        let backup = AnatomorfProgressBackup(
            profile: PlayerProfileSnapshot(totalXP: 1250, bestStreak: 9, completedSessionsCount: 4, totalQuizSeconds: 420, totalStudySeconds: 300),
            settings: AppSettings(terminology: .latin, appearance: .dark, hasCompletedOnboarding: true),
            structureProgress: [StructureProgress(structureId: "femur", presentations: 3, firstAttemptCorrect: 3, streak: 3, isBookmarked: true)],
            recentSessions: [],
            unfinishedQuizzes: [snapshot]
        )
        let encoded = try ProgressBackupCodec.encode(backup)
        let decoded = try ProgressBackupCodec.decode(encoded)
        XCTAssertEqual(decoded.profile.totalXP, 1250)
        XCTAssertEqual(decoded.settings.terminology, .latin)
        XCTAssertEqual(decoded.structureProgress.first?.isBookmarked, true)
        XCTAssertEqual(decoded.unfinishedQuizzes.count, 1)
    }
}
