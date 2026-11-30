import AnatomorfCore
import AnatomorfResources
import Foundation
import Observation
import SwiftUI
#if canImport(UIKit)
import UIKit
#endif

public enum MainTab: String, CaseIterable, Identifiable, Hashable {
    case home
    case atlas
    case microscope
    case statistics
    case settings

    public var id: String { rawValue }

    public var titleCs: String {
        switch self {
        case .home: return "Přehled"
        case .atlas: return "Atlas"
        case .microscope: return "Mikroskop"
        case .statistics: return "Statistiky"
        case .settings: return "Nastavení"
        }
    }

    public var sfSymbol: String {
        switch self {
        case .home: return "house.fill"
        case .atlas: return "book.pages.fill"
        case .microscope: return "scope"
        case .statistics: return "chart.bar.fill"
        case .settings: return "gearshape.fill"
        }
    }
}

@MainActor
@Observable
public final class AnatomorfStore {
    public let catalog: AnatomyCatalog
    public let illustrationRepository: IllustrationRepository
    public let assetManifest: AssetManifestDocument
    private let persistence: AnatomorfPersistenceController

    public var selectedTab: MainTab = .home
    public var activeDomain: EducationalDomain = .anatomy
    public var isSidebarVisible: Bool = true
    public var activeMicroscopeChainId: String? = "chain_heart"
    public var activeMicroscopeStepIndex: Int = 0
    public var profile: PlayerProfileSnapshot
    public var settings: AppSettings
    public var progressByStructure: [String: StructureProgress]
    public var recentSessions: [QuizSessionResult]
    public var unfinishedQuizzes: [SavedQuizSnapshot]

    public var studyState: StudySessionState
    public var activeQuizEngine: QuizSessionEngine?
    public var activeQuizIllustrationId: String = "skeleton_anterior"
    public var activeQuizLayer: AnatomicalLayer = .superficial
    public var latestQuizResult: QuizSessionResult?
    public var showOnboarding: Bool = false

    private var studySessionBeganAt: Date?

    public init(inMemory: Bool = false) {
        let bundle = AnatomorfResourcesBundle.bundle
        do {
            self.catalog = try AnatomyCatalogLoader.loadCatalog(from: bundle)
        } catch {
            self.catalog = AnatomyCatalog(document: CatalogDocument(version: "0", generatedAt: "", references: [], structures: []))
        }
        self.illustrationRepository = IllustrationRepository(bundle: bundle, maxCachedPlates: 6)
        self.assetManifest = (try? AnatomyCatalogLoader.loadAssetManifest(from: bundle))
            ?? AssetManifestDocument(version: "1.0", generatedAt: "", entries: [])

        let persistenceCtrl: AnatomorfPersistenceController
        do {
            persistenceCtrl = try AnatomorfPersistenceController(inMemory: inMemory)
        } catch {
            persistenceCtrl = try! AnatomorfPersistenceController(inMemory: true)
        }
        self.persistence = persistenceCtrl

        let loadedSettings = persistenceCtrl.loadSettings()
        self.settings = loadedSettings
        self.profile = persistenceCtrl.loadProfile()
        self.progressByStructure = persistenceCtrl.loadAllStructureProgress()
        self.recentSessions = persistenceCtrl.loadRecentSessions()
        self.unfinishedQuizzes = persistenceCtrl.loadUnfinishedQuizzes()
        self.showOnboarding = !loadedSettings.hasCompletedOnboarding

        self.studyState = StudySessionState(
            activeModule: .skeletal,
            activeRegion: .wholeBody,
            activeIllustrationId: "skeleton_anterior",
            activeLayer: .superficial,
            sexVariant: .neutral,
            selectedStructureId: "femur",
            labelDisplayMode: loadedSettings.atlasLabelMode
        )
    }

    public var overallStatistics: OverallStatistics {
        StatisticsAggregator.compute(
            catalog: catalog,
            progressByStructure: progressByStructure,
            totalXP: profile.totalXP,
            bestStreak: profile.bestStreak,
            completedSessionsCount: profile.completedSessionsCount,
            totalQuizSeconds: profile.totalQuizSeconds,
            totalStudySeconds: profile.totalStudySeconds
        )
    }

    public var bookmarkedStructureIds: Set<String> {
        Set(progressByStructure.values.filter(\.isBookmarked).map(\.structureId))
    }

    public var mistakeStructureIds: [String] {
        progressByStructure.values
            .filter { $0.incorrect > 0 || $0.assisted > 0 || $0.skipped > 0 }
            .sorted { $0.incorrect > $1.incorrect }
            .map(\.structureId)
    }

    // MARK: - Settings & Onboarding

    public func updateSettings(_ mutate: (inout AppSettings) -> Void) {
        var copy = settings
        mutate(&copy)
        settings = copy
        studyState.labelDisplayMode = copy.atlasLabelMode
        persistence.saveSettings(copy)
    }

    public func completeOnboarding() {
        updateSettings { $0.hasCompletedOnboarding = true }
        showOnboarding = false
    }

    // MARK: - Bookmarks & Study Navigation

    public func toggleBookmark(for structureId: String) {
        var next = progressByStructure[structureId] ?? StructureProgress(structureId: structureId)
        next.isBookmarked.toggle()
        progressByStructure[structureId] = next
        persistence.saveStructureProgress(next)
        FeedbackManager.shared.playSelection(haptics: settings.hapticsEnabled)
    }

    public func isBookmarked(_ structureId: String) -> Bool {
        progressByStructure[structureId]?.isBookmarked == true
    }

    public func selectDomain(_ domain: EducationalDomain) {
        guard activeDomain != domain else { return }
        activeDomain = domain
        if studyState.activeModule.domain != domain {
            let defaultModule: AnatomicalModuleID = (domain == .anatomy) ? .skeletal : .cellBiology
            openModuleInAtlas(defaultModule, switchToAtlas: false)
        }
    }

    public func openInMicroscope(structureId: String) {
        let matchingChains = catalog.microscopeChains(for: structureId)
        if let chain = matchingChains.first {
            activeMicroscopeChainId = chain.id
            if let idx = chain.steps.firstIndex(where: { $0.itemId == structureId }) {
                activeMicroscopeStepIndex = idx
            } else {
                activeMicroscopeStepIndex = 0
            }
        }
        selectedTab = .microscope
    }

    public func rasterImage(for illustration: VectorIllustration) -> Image? {
        guard let imageName = illustration.microscopy?.rasterImageName,
              let url = illustrationRepository.microscopyImageURL(named: imageName) else {
            return nil
        }
        #if canImport(UIKit)
        if let uiImage = UIImage(contentsOfFile: url.path) {
            return Image(uiImage: uiImage)
        }
        #endif
        return nil
    }

    public func openInAtlas(structureId: String) {
        if let s = catalog.structure(id: structureId) {
            activeDomain = s.domain
        }
        StudyNavigationCoordinator.focusStructure(
            structureId,
            in: &studyState,
            catalog: catalog,
            repository: illustrationRepository
        )
        selectedTab = .atlas
    }

    public func openModuleInAtlas(_ module: AnatomicalModuleID, region: AnatomicalRegionID = .wholeBody, switchToAtlas: Bool = true) {
        activeDomain = module.domain
        studyState.activeModule = module
        studyState.activeRegion = region
        let filterRegion: AnatomicalRegionID? = (region == .wholeBody || module.domain == .microbiology) ? nil : region
        let plates = illustrationRepository.metadata(for: module, region: filterRegion)
        let preferred = plates.first(where: { $0.regionId == .wholeBody && $0.perspective == .anterior })
            ?? plates.first(where: { $0.perspective == .anterior || $0.perspective == .crossSection })
            ?? plates.first
        if let first = preferred {
            studyState.activeIllustrationId = first.id
            studyState.activeLayer = first.defaultLayer
            studyState.sexVariant = first.sexVariant
            let defaultPick: String? = {
                if module == .skeletal && first.structureIds.contains("femur") { return "femur" }
                if module == .joints && first.structureIds.contains("articulatio_genus") { return "articulatio_genus" }
                if module == .organs && first.structureIds.contains("cor") { return "cor" }
                if module == .arteries && first.structureIds.contains("aorta") { return "aorta" }
                if module == .brain && first.structureIds.contains("lobus_frontalis") { return "lobus_frontalis" }
                if module == .cellBiology && first.structureIds.contains("cell_mitochondrion") { return "cell_mitochondrion" }
                if module == .bacteriology && first.structureIds.contains("bact_peptidoglycan") { return "bact_peptidoglycan" }
                if module == .virology && first.structureIds.contains("vir_capsid") { return "vir_capsid" }
                return first.structureIds.first
            }()
            studyState.selectedStructureId = defaultPick
        } else {
            studyState.selectedStructureId = catalog.structuresByModule[module]?.first?.id
        }
        studyState.viewportTransform.reset()
        if switchToAtlas {
            selectedTab = .atlas
        }
    }

    public func beginStudyTracking() {
        studySessionBeganAt = Date()
    }

    public func endStudyTracking() {
        guard let start = studySessionBeganAt else { return }
        studySessionBeganAt = nil
        let delta = max(0, min(3600, Date().timeIntervalSince(start)))
        guard delta >= 2 else { return }
        var nextProfile = profile
        nextProfile.totalStudySeconds += delta
        nextProfile.lastActiveAt = Date()
        profile = nextProfile
        persistence.saveProfile(nextProfile)
    }

    // MARK: - Quiz Lifecycle

    @discardableResult
    public func startQuiz(configuration: QuizConfiguration) -> Bool {
        let engine = QuizSessionEngine(
            configuration: configuration,
            catalog: catalog,
            progressByStructure: progressByStructure
        )
        guard !engine.isFinished else { return false }
        activeQuizEngine = engine
        latestQuizResult = nil

        // Open on an appropriate default overview for the first question's module
        // (without automatically spoiling the exact answer perspective on spatial questions).
        let initialModule = engine.currentQuestion?.primaryModule ?? configuration.modules.first ?? .skeletal
        let initialRegion = initialModule.domain == .anatomy ? configuration.regionFilter : nil
        let initialPlates = illustrationRepository.metadata(for: initialModule, region: initialRegion)
        if let preferred = initialPlates.first(where: { $0.perspective == .anterior || $0.perspective == .crossSection }) ?? initialPlates.first {
            activeQuizIllustrationId = preferred.id
            activeQuizLayer = preferred.defaultLayer
        }
        return true
    }

    public func resumeQuiz(_ snapshot: SavedQuizSnapshot) {
        let engine = QuizSessionEngine(
            snapshot: snapshot,
            catalog: catalog,
            progressByStructure: progressByStructure
        )
        activeQuizEngine = engine
        latestQuizResult = nil
        if let savedPlate = snapshot.activeIllustrationId {
            activeQuizIllustrationId = savedPlate
        }
        if let savedLayer = snapshot.activeLayer {
            activeQuizLayer = savedLayer
        }
    }

    public func pauseAndSaveActiveQuiz() {
        guard let engine = activeQuizEngine, !engine.isFinished else {
            activeQuizEngine = nil
            return
        }
        let snapshot = engine.makeSnapshot(
            activeIllustrationId: activeQuizIllustrationId,
            activeLayer: activeQuizLayer
        )
        persistence.saveUnfinishedQuiz(snapshot)
        unfinishedQuizzes = persistence.loadUnfinishedQuizzes()
        activeQuizEngine = nil
    }

    public func discardUnfinishedQuiz(id: UUID) {
        persistence.deleteUnfinishedQuiz(id: id)
        unfinishedQuizzes = persistence.loadUnfinishedQuizzes()
    }

    public func finalizeActiveQuiz() {
        guard let engine = activeQuizEngine else { return }

        // Apply all records to structure progress and detect newly mastered structures
        var newlyMastered: [String] = []
        var updatedMap = progressByStructure

        for rec in engine.records {
            let sid = rec.question.structureId
            let beforeMastery = MasteryEvaluator.evaluate(updatedMap[sid])
            let afterProgress = StatisticsAggregator.applying(record: rec, to: updatedMap[sid])
            let afterMastery = MasteryEvaluator.evaluate(afterProgress)
            updatedMap[sid] = afterProgress
            persistence.saveStructureProgress(afterProgress)

            if beforeMastery < .mastered && afterMastery >= .mastered && !newlyMastered.contains(sid) {
                newlyMastered.append(sid)
            }
        }
        progressByStructure = updatedMap

        let result = engine.finishSession(
            playerXPBefore: profile.totalXP,
            newlyMasteredStructureIds: newlyMastered
        )

        var nextProfile = profile
        nextProfile.totalXP += result.totalXPEarned
        nextProfile.bestStreak = max(nextProfile.bestStreak, engine.bestStreak)
        nextProfile.completedSessionsCount += 1
        nextProfile.totalQuizSeconds += result.totalDurationSeconds
        nextProfile.lastActiveAt = Date()
        profile = nextProfile
        persistence.saveProfile(nextProfile)

        persistence.saveSessionResult(result)
        persistence.deleteUnfinishedQuiz(id: engine.sessionId)
        recentSessions = persistence.loadRecentSessions()
        unfinishedQuizzes = persistence.loadUnfinishedQuizzes()

        if result.levelAfter > result.levelBefore {
            FeedbackManager.shared.playLevelUp(haptics: settings.hapticsEnabled, sound: settings.soundEffectsEnabled)
        }

        latestQuizResult = result
        activeQuizEngine = nil
    }

    // MARK: - Backup & Reset

    public func exportBackupData() throws -> Data {
        let backup = AnatomorfProgressBackup(
            profile: profile,
            settings: settings,
            structureProgress: Array(progressByStructure.values),
            recentSessions: recentSessions,
            unfinishedQuizzes: unfinishedQuizzes
        )
        return try ProgressBackupCodec.encode(backup)
    }

    public func importBackupData(_ data: Data) throws {
        let backup = try ProgressBackupCodec.decode(data)
        persistence.resetAllStatistics(keepBookmarks: false)
        profile = backup.profile
        settings = backup.settings
        persistence.saveProfile(backup.profile)
        persistence.saveSettings(backup.settings)

        var map: [String: StructureProgress] = [:]
        for item in backup.structureProgress {
            map[item.structureId] = item
            persistence.saveStructureProgress(item)
        }
        progressByStructure = map

        for session in backup.recentSessions {
            persistence.saveSessionResult(session)
        }
        for saved in backup.unfinishedQuizzes {
            persistence.saveUnfinishedQuiz(saved)
        }
        recentSessions = persistence.loadRecentSessions()
        unfinishedQuizzes = persistence.loadUnfinishedQuizzes()
    }

    public func resetAllStatistics() {
        persistence.resetAllStatistics(keepBookmarks: false)
        profile = PlayerProfileSnapshot()
        progressByStructure = [:]
        recentSessions = []
        unfinishedQuizzes = []
        persistence.saveProfile(profile)
    }
}
