import AnatomorfCore
import Foundation
import SwiftData

@Model
public final class SDPlayerProfile {
    @Attribute(.unique) public var key: String
    public var totalXP: Int
    public var bestStreak: Int
    public var completedSessionsCount: Int
    public var totalQuizSeconds: Double
    public var totalStudySeconds: Double
    public var lastActiveAt: Date

    public init(
        key: String = "default",
        totalXP: Int = 0,
        bestStreak: Int = 0,
        completedSessionsCount: Int = 0,
        totalQuizSeconds: Double = 0,
        totalStudySeconds: Double = 0,
        lastActiveAt: Date = Date()
    ) {
        self.key = key
        self.totalXP = totalXP
        self.bestStreak = bestStreak
        self.completedSessionsCount = completedSessionsCount
        self.totalQuizSeconds = totalQuizSeconds
        self.totalStudySeconds = totalStudySeconds
        self.lastActiveAt = lastActiveAt
    }

    public var snapshot: PlayerProfileSnapshot {
        PlayerProfileSnapshot(
            totalXP: totalXP,
            bestStreak: bestStreak,
            completedSessionsCount: completedSessionsCount,
            totalQuizSeconds: totalQuizSeconds,
            totalStudySeconds: totalStudySeconds,
            lastActiveAt: lastActiveAt
        )
    }
}

@Model
public final class SDStructureProgress {
    @Attribute(.unique) public var structureId: String
    public var encodedData: Data
    public var updatedAt: Date

    public init(structureId: String, encodedData: Data, updatedAt: Date = Date()) {
        self.structureId = structureId
        self.encodedData = encodedData
        self.updatedAt = updatedAt
    }
}

@Model
public final class SDQuizSessionRecord {
    @Attribute(.unique) public var sessionId: UUID
    public var completedAt: Date
    public var encodedResult: Data

    public init(sessionId: UUID, completedAt: Date, encodedResult: Data) {
        self.sessionId = sessionId
        self.completedAt = completedAt
        self.encodedResult = encodedResult
    }
}

@Model
public final class SDSavedQuiz {
    @Attribute(.unique) public var sessionId: UUID
    public var lastUpdatedAt: Date
    public var encodedSnapshot: Data

    public init(sessionId: UUID, lastUpdatedAt: Date, encodedSnapshot: Data) {
        self.sessionId = sessionId
        self.lastUpdatedAt = lastUpdatedAt
        self.encodedSnapshot = encodedSnapshot
    }
}

@Model
public final class SDAppSettings {
    @Attribute(.unique) public var key: String
    public var encodedSettings: Data

    public init(key: String = "default", encodedSettings: Data) {
        self.key = key
        self.encodedSettings = encodedSettings
    }
}

@MainActor
public final class AnatomorfPersistenceController {
    public let container: ModelContainer
    private let encoder = JSONEncoder()
    private let decoder = JSONDecoder()

    public init(inMemory: Bool = false) throws {
        let schema = Schema([
            SDPlayerProfile.self,
            SDStructureProgress.self,
            SDQuizSessionRecord.self,
            SDSavedQuiz.self,
            SDAppSettings.self
        ])
        let config = ModelConfiguration(schema: schema, isStoredInMemoryOnly: inMemory)
        self.container = try ModelContainer(for: schema, configurations: [config])
    }

    private var context: ModelContext { container.mainContext }

    public func loadProfile() -> PlayerProfileSnapshot {
        let desc = FetchDescriptor<SDPlayerProfile>()
        if let existing = try? context.fetch(desc).first {
            return existing.snapshot
        }
        let fresh = SDPlayerProfile()
        context.insert(fresh)
        try? context.save()
        return fresh.snapshot
    }

    public func saveProfile(_ snapshot: PlayerProfileSnapshot) {
        let desc = FetchDescriptor<SDPlayerProfile>()
        let record = (try? context.fetch(desc).first) ?? {
            let item = SDPlayerProfile()
            context.insert(item)
            return item
        }()
        record.totalXP = snapshot.totalXP
        record.bestStreak = snapshot.bestStreak
        record.completedSessionsCount = snapshot.completedSessionsCount
        record.totalQuizSeconds = snapshot.totalQuizSeconds
        record.totalStudySeconds = snapshot.totalStudySeconds
        record.lastActiveAt = snapshot.lastActiveAt
        try? context.save()
    }

    public func loadSettings() -> AppSettings {
        let desc = FetchDescriptor<SDAppSettings>()
        if let existing = try? context.fetch(desc).first,
           let decoded = try? decoder.decode(AppSettings.self, from: existing.encodedSettings) {
            return decoded
        }
        return AppSettings()
    }

    public func saveSettings(_ settings: AppSettings) {
        guard let data = try? encoder.encode(settings) else { return }
        let desc = FetchDescriptor<SDAppSettings>()
        if let existing = try? context.fetch(desc).first {
            existing.encodedSettings = data
        } else {
            context.insert(SDAppSettings(encodedSettings: data))
        }
        try? context.save()
    }

    public func loadAllStructureProgress() -> [String: StructureProgress] {
        let desc = FetchDescriptor<SDStructureProgress>()
        guard let rows = try? context.fetch(desc) else { return [:] }
        var map: [String: StructureProgress] = [:]
        for row in rows {
            if let decoded = try? decoder.decode(StructureProgress.self, from: row.encodedData) {
                map[row.structureId] = decoded
            }
        }
        return map
    }

    public func saveStructureProgress(_ progress: StructureProgress) {
        guard let data = try? encoder.encode(progress) else { return }
        let targetId = progress.structureId
        let desc = FetchDescriptor<SDStructureProgress>(predicate: #Predicate { $0.structureId == targetId })
        if let existing = try? context.fetch(desc).first {
            existing.encodedData = data
            existing.updatedAt = Date()
        } else {
            context.insert(SDStructureProgress(structureId: targetId, encodedData: data))
        }
        try? context.save()
    }

    public func loadRecentSessions(limit: Int = 40) -> [QuizSessionResult] {
        var desc = FetchDescriptor<SDQuizSessionRecord>(sortBy: [SortDescriptor(\.completedAt, order: .reverse)])
        desc.fetchLimit = limit
        guard let rows = try? context.fetch(desc) else { return [] }
        return rows.compactMap { try? decoder.decode(QuizSessionResult.self, from: $0.encodedResult) }
    }

    public func saveSessionResult(_ result: QuizSessionResult) {
        guard let data = try? encoder.encode(result) else { return }
        context.insert(SDQuizSessionRecord(sessionId: result.id, completedAt: result.completedAt, encodedResult: data))
        try? context.save()
    }

    public func loadUnfinishedQuizzes() -> [SavedQuizSnapshot] {
        let desc = FetchDescriptor<SDSavedQuiz>(sortBy: [SortDescriptor(\.lastUpdatedAt, order: .reverse)])
        guard let rows = try? context.fetch(desc) else { return [] }
        return rows.compactMap { try? decoder.decode(SavedQuizSnapshot.self, from: $0.encodedSnapshot) }
    }

    public func saveUnfinishedQuiz(_ snapshot: SavedQuizSnapshot) {
        guard let data = try? encoder.encode(snapshot) else { return }
        let targetId = snapshot.id
        let desc = FetchDescriptor<SDSavedQuiz>(predicate: #Predicate { $0.sessionId == targetId })
        if let existing = try? context.fetch(desc).first {
            existing.encodedSnapshot = data
            existing.lastUpdatedAt = snapshot.lastUpdatedAt
        } else {
            context.insert(SDSavedQuiz(sessionId: targetId, lastUpdatedAt: snapshot.lastUpdatedAt, encodedSnapshot: data))
        }
        try? context.save()
    }

    public func deleteUnfinishedQuiz(id: UUID) {
        let desc = FetchDescriptor<SDSavedQuiz>(predicate: #Predicate { $0.sessionId == id })
        if let rows = try? context.fetch(desc) {
            for row in rows { context.delete(row) }
            try? context.save()
        }
    }

    public func resetAllStatistics(keepBookmarks: Bool = false) {
        if let profiles = try? context.fetch(FetchDescriptor<SDPlayerProfile>()) {
            for p in profiles { context.delete(p) }
        }
        if let sessions = try? context.fetch(FetchDescriptor<SDQuizSessionRecord>()) {
            for s in sessions { context.delete(s) }
        }
        if let saved = try? context.fetch(FetchDescriptor<SDSavedQuiz>()) {
            for q in saved { context.delete(q) }
        }
        if let stats = try? context.fetch(FetchDescriptor<SDStructureProgress>()) {
            for st in stats {
                if keepBookmarks,
                   let decoded = try? decoder.decode(StructureProgress.self, from: st.encodedData),
                   decoded.isBookmarked,
                   let resetData = try? encoder.encode(StructureProgress(structureId: decoded.structureId, isBookmarked: true)) {
                    st.encodedData = resetData
                } else {
                    context.delete(st)
                }
            }
        }
        try? context.save()
    }
}
