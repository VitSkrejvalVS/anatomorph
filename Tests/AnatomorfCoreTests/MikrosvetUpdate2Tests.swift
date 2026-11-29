import AnatomorfResources
import XCTest
@testable import AnatomorfCore

final class MikrosvetUpdate2Tests: XCTestCase {
    private func loadCatalog() throws -> AnatomyCatalog {
        try AnatomyCatalogLoader.loadCatalog(from: AnatomorfResourcesBundle.bundle)
    }

    func testAll16ModulesMeetTargetsAndMicroscopeChainsAreValid() throws {
        let catalog = try loadCatalog()
        let repo = IllustrationRepository(bundle: AnatomorfResourcesBundle.bundle, maxCachedPlates: 6)

        let anatomyItems = catalog.structures(in: .anatomy)
        let microItems = catalog.structures(in: .microbiology)

        XCTAssertGreaterThanOrEqual(anatomyItems.count, 470)
        XCTAssertGreaterThanOrEqual(microItems.count, 325)
        XCTAssertEqual(anatomyItems.count + microItems.count, catalog.structures.count)
        XCTAssertGreaterThanOrEqual(repo.allMetadata.count, 70)

        for mod in AnatomicalModuleID.allCases {
            let list = catalog.structuresByModule[mod] ?? []
            XCTAssertGreaterThanOrEqual(
                list.count,
                mod.targetStructureCount,
                "Module \(mod.rawValue) has \(list.count) < target \(mod.targetStructureCount)"
            )
            XCTAssertTrue(list.allSatisfy(\.isQuizEligible), "All items in \(mod.rawValue) must be quiz-eligible")
        }

        // Virtual Microscope chains (>= 10 required, 12 authored)
        XCTAssertGreaterThanOrEqual(catalog.microscopeChains.count, 10)
        for chain in catalog.microscopeChains {
            XCTAssertNotNil(catalog.structure(id: chain.rootStructureId), "Invalid root \(chain.rootStructureId) in \(chain.id)")
            XCTAssertGreaterThanOrEqual(chain.steps.count, 3, "Chain \(chain.id) needs at least 3 scale steps")
            for step in chain.steps {
                XCTAssertNotNil(catalog.structure(id: step.itemId), "Invalid step item \(step.itemId) in \(chain.id)")
                if let plateId = step.illustrationId {
                    XCTAssertNotNil(repo.metadata(id: plateId), "Invalid plate \(plateId) in \(chain.id)")
                }
            }
            for relatedId in chain.relatedMicroorganismIds ?? [] {
                XCTAssertNotNil(catalog.structure(id: relatedId), "Invalid related microorganism \(relatedId) in \(chain.id)")
            }
        }

        // Verify schematic vector plates never masquerade as genuine microscopy photographs
        for meta in repo.allMetadata where meta.moduleId.domain == .microbiology {
            let compiled = try repo.loadCompiled(id: meta.id)
            if let microscopy = compiled.illustration.microscopy {
                XCTAssertFalse(
                    microscopy.isGenuineMicroscopy,
                    "Schematic vector plate \(meta.id) must not claim isGenuineMicroscopy == true"
                )
            }
        }
    }

    func testRecognizeStructureGeneratesFourPlausibleOptionsWithoutNameLeak() throws {
        let catalog = try loadCatalog()
        let config = QuizConfiguration(
            modules: [.bacteriology],
            difficultyFilter: .all,
            mode: .tenQuestions,
            terminology: .czechAndLatin,
            questionTypes: [.recognizeStructure]
        )
        let engine = QuizSessionEngine(configuration: config, catalog: catalog, progressByStructure: [:], seed: 42)
        let q = try XCTUnwrap(engine.currentQuestion)
        let target = try XCTUnwrap(engine.currentStructure)

        XCTAssertEqual(q.questionType, .recognizeStructure)
        XCTAssertFalse(q.usesSpatialIllustrationAnswer)

        let options = try XCTUnwrap(q.multipleChoiceOptionIds)
        XCTAssertEqual(options.count, 4)
        XCTAssertEqual(Set(options).count, 4, "All 4 options must be distinct")
        XCTAssertTrue(options.contains(target.id), "Options must include the target")

        let prompt = q.promptDisplay(for: target)
        XCTAssertFalse(
            prompt.primary.localizedCaseInsensitiveContains(target.names.cs),
            "Recognition prompt must not leak target name"
        )

        let record = try XCTUnwrap(engine.submitMultipleChoiceAnswer(selectedStructureId: target.id))
        XCTAssertEqual(record.outcome, .correct)
        XCTAssertGreaterThan(record.xpEarned, 0)
    }

    func testOrderProcessShufflesStagesAndValidatesExactSequence() throws {
        let catalog = try loadCatalog()
        let config = QuizConfiguration(
            modules: [.molecularBiology],
            difficultyFilter: .all,
            mode: .tenQuestions,
            terminology: .czechAndLatin,
            questionTypes: [.orderProcess]
        )
        let engine = QuizSessionEngine(configuration: config, catalog: catalog, progressByStructure: [:], seed: 7)
        let q = try XCTUnwrap(engine.currentQuestion)
        let target = try XCTUnwrap(engine.currentStructure)
        let stages = try XCTUnwrap(target.processStages)

        XCTAssertEqual(q.questionType, .orderProcess)
        XCTAssertGreaterThanOrEqual(stages.count, 3)

        let shuffled = try XCTUnwrap(q.shuffledStageIndices)
        XCTAssertEqual(shuffled.sorted(), Array(0..<stages.count))
        XCTAssertNotEqual(shuffled, Array(0..<stages.count), "Initial process stage order must be shuffled")

        // Verify wrong order is rejected
        let wrongEngine = QuizSessionEngine(configuration: config, catalog: catalog, progressByStructure: [:], seed: 7)
        let wrongRec = try XCTUnwrap(wrongEngine.submitProcessOrderAnswer(submittedStageOrder: shuffled))
        XCTAssertEqual(wrongRec.outcome, .incorrect)
        XCTAssertEqual(wrongRec.xpEarned, 0)

        // Verify exact order succeeds
        let okRec = try XCTUnwrap(engine.submitProcessOrderAnswer(submittedStageOrder: Array(0..<stages.count)))
        XCTAssertEqual(okRec.outcome, .correct)
        XCTAssertGreaterThan(okRec.xpEarned, 0)
    }

    func testMatchFunctionPromptNeverLeaksTargetName() throws {
        let catalog = try loadCatalog()
        let config = QuizConfiguration(
            modules: [.cellBiology],
            difficultyFilter: .all,
            mode: .tenQuestions,
            terminology: .czechAndLatin,
            questionTypes: [.matchFunction]
        )
        let engine = QuizSessionEngine(configuration: config, catalog: catalog, progressByStructure: [:], seed: 99)
        let q = try XCTUnwrap(engine.currentQuestion)
        let target = try XCTUnwrap(engine.currentStructure)

        XCTAssertEqual(q.questionType, .matchFunction)
        let prompt = q.promptDisplay(for: target)
        XCTAssertFalse(prompt.primary.isEmpty)
        XCTAssertFalse(
            prompt.primary.localizedCaseInsensitiveContains(target.names.cs),
            "Function-matching prompt must not reveal Czech target name: \(prompt.primary)"
        )
    }

    func testAllModeSeparatesSpatialAndNonSpatialCompletions() throws {
        let catalog = try loadCatalog()
        let config = QuizConfiguration(
            modules: [.cellBiology],
            difficultyFilter: .all,
            mode: .all,
            terminology: .czechAndLatin,
            questionTypes: [.recognizeStructure]
        )
        let engine = QuizSessionEngine(configuration: config, catalog: catalog, progressByStructure: [:], seed: 11)
        let target = try XCTUnwrap(engine.currentStructure)
        let rec = try XCTUnwrap(engine.submitMultipleChoiceAnswer(selectedStructureId: target.id))
        XCTAssertEqual(rec.outcome, .correct)
        XCTAssertTrue(engine.completedStructureIds.contains(target.id))
        XCTAssertFalse(
            engine.completedSpatialStructureIds.contains(target.id),
            "Non-spatial multiple-choice completion must not pollute spatial map highlight set"
        )
    }

    func testBackwardCompatibleV1JsonDecodingPreservesUserData() throws {
        // Simulate v1.0 StructureProgress JSON without questionTypeCorrect / questionTypeTotal
        let v1ProgressJSON = """
        {
          "structureId": "femur",
          "presentations": 5,
          "firstAttemptCorrect": 4,
          "incorrect": 0,
          "assisted": 1,
          "skipped": 0,
          "totalResponseTimeSeconds": 12.5,
          "streak": 4,
          "bestStreak": 4,
          "isBookmarked": true,
          "terminologyCorrect": {},
          "terminologyTotal": {},
          "accessibleCorrect": 0,
          "accessibleTotal": 0
        }
        """.data(using: .utf8)!
        let decodedProgress = try JSONDecoder().decode(StructureProgress.self, from: v1ProgressJSON)
        XCTAssertEqual(decodedProgress.structureId, "femur")
        XCTAssertEqual(decodedProgress.firstAttemptCorrect, 4)
        XCTAssertTrue(decodedProgress.isBookmarked)
        XCTAssertTrue(decodedProgress.questionTypeCorrect.isEmpty)
        XCTAssertTrue(decodedProgress.questionTypeTotal.isEmpty)

        // Simulate v1.0 QuizConfiguration JSON without questionTypes
        let v1ConfigJSON = """
        {
          "modules": ["skeletal"],
          "difficultyFilter": "all",
          "mode": "ten_questions",
          "terminology": "czech_and_latin",
          "includeSideSpecificQuestions": false,
          "interactionMode": "visual_illustration"
        }
        """.data(using: .utf8)!
        let decodedConfig = try JSONDecoder().decode(QuizConfiguration.self, from: v1ConfigJSON)
        XCTAssertEqual(decodedConfig.modules, [.skeletal])
        XCTAssertEqual(decodedConfig.questionTypes, [.identifyStructure])

        // Simulate v1.0 QuizQuestion JSON without Update 2.0 fields
        let v1QuestionJSON = """
        {
          "id": "11111111-1111-1111-1111-111111111111",
          "structureId": "femur",
          "primaryModule": "skeletal",
          "resolvedTerminology": "czech_and_latin"
        }
        """.data(using: .utf8)!
        let decodedQuestion = try JSONDecoder().decode(QuizQuestion.self, from: v1QuestionJSON)
        XCTAssertEqual(decodedQuestion.questionType, .identifyStructure)
        XCTAssertTrue(decodedQuestion.usesSpatialIllustrationAnswer)
    }

    func testDictionaryFiltersDomainItemTypeAndTaxonomy() throws {
        let catalog = try loadCatalog()

        let microOrganisms = DictionarySearchEngine.search(
            query: "",
            in: catalog.structures,
            domainFilter: .microbiology,
            itemTypeFilter: .organism
        )
        XCTAssertGreaterThanOrEqual(microOrganisms.count, 50)
        XCTAssertTrue(microOrganisms.allSatisfy { $0.domain == .microbiology && $0.resolvedItemType == .organism })

        let staph = DictionarySearchEngine.search(
            query: "Staphylococcus",
            in: catalog.structures,
            domainFilter: .microbiology
        )
        XCTAssertTrue(staph.contains { $0.id == "bact_staph_aureus" })

        let processes = DictionarySearchEngine.search(
            query: "",
            in: catalog.structures,
            domainFilter: .microbiology,
            itemTypeFilter: .biologicalProcess
        )
        XCTAssertGreaterThanOrEqual(processes.count, 10)
    }

    func testStatisticsComputesDomainBreakdownAndQuestionTypeAccuracy() throws {
        let catalog = try loadCatalog()
        let q1 = QuizQuestion(
            structureId: "femur",
            primaryModule: .skeletal,
            resolvedTerminology: .czechAndLatin,
            questionType: .identifyStructure
        )
        let q2 = QuizQuestion(
            structureId: "bact_staph_aureus",
            primaryModule: .bacteriology,
            resolvedTerminology: .czechAndLatin,
            questionType: .recognizeStructure,
            usesSpatialIllustrationAnswer: false
        )
        let r1 = QuizAnswerRecord(
            question: q1,
            selectedStructureId: "femur",
            selectedSide: .midline,
            outcome: .correct,
            hintsUsed: 0,
            responseTimeSeconds: 2.0,
            xpEarned: 15
        )
        let r2 = QuizAnswerRecord(
            question: q2,
            selectedStructureId: "bact_e_coli",
            selectedSide: .midline,
            outcome: .incorrect,
            hintsUsed: 0,
            responseTimeSeconds: 4.0,
            xpEarned: 0
        )

        var map: [String: StructureProgress] = [:]
        map["femur"] = StatisticsAggregator.applying(record: r1, to: nil)
        map["bact_staph_aureus"] = StatisticsAggregator.applying(record: r2, to: nil)

        let stats = StatisticsAggregator.compute(
            catalog: catalog,
            progressByStructure: map,
            totalXP: 15,
            bestStreak: 1,
            completedSessionsCount: 1,
            totalQuizSeconds: 6,
            totalStudySeconds: 0
        )

        XCTAssertEqual(stats.domainStatistics.count, 2)
        let anatStat = try XCTUnwrap(stats.domainStatistics.first(where: { $0.domain == .anatomy }))
        let microStat = try XCTUnwrap(stats.domainStatistics.first(where: { $0.domain == .microbiology }))
        XCTAssertEqual(anatStat.practicedCount, 1)
        XCTAssertEqual(anatStat.firstAttemptAccuracy, 1.0, accuracy: 0.001)
        XCTAssertEqual(microStat.practicedCount, 1)
        XCTAssertEqual(microStat.firstAttemptAccuracy, 0.0, accuracy: 0.001)

        XCTAssertEqual(stats.questionTypeAccuracy[.identifyStructure] ?? -1, 1.0, accuracy: 0.001)
        XCTAssertEqual(stats.questionTypeAccuracy[.recognizeStructure] ?? -1, 0.0, accuracy: 0.001)
    }
}
