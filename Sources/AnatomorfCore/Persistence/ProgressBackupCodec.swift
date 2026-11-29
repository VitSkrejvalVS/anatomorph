import Foundation

public struct PlayerProfileSnapshot: Codable, Sendable, Hashable {
    public var totalXP: Int
    public var bestStreak: Int
    public var completedSessionsCount: Int
    public var totalQuizSeconds: Double
    public var totalStudySeconds: Double
    public var lastActiveAt: Date

    public init(
        totalXP: Int = 0,
        bestStreak: Int = 0,
        completedSessionsCount: Int = 0,
        totalQuizSeconds: Double = 0,
        totalStudySeconds: Double = 0,
        lastActiveAt: Date = Date()
    ) {
        self.totalXP = totalXP
        self.bestStreak = bestStreak
        self.completedSessionsCount = completedSessionsCount
        self.totalQuizSeconds = totalQuizSeconds
        self.totalStudySeconds = totalStudySeconds
        self.lastActiveAt = lastActiveAt
    }
}

public struct AnatomorfProgressBackup: Codable, Sendable, Hashable {
    public static let currentSchemaVersion = 1

    public let schemaVersion: Int
    public let exportedAt: Date
    public let appName: String
    public let profile: PlayerProfileSnapshot
    public let settings: AppSettings
    public let structureProgress: [StructureProgress]
    public let recentSessions: [QuizSessionResult]
    public let unfinishedQuizzes: [SavedQuizSnapshot]

    public init(
        schemaVersion: Int = AnatomorfProgressBackup.currentSchemaVersion,
        exportedAt: Date = Date(),
        appName: String = "Anatomorf",
        profile: PlayerProfileSnapshot,
        settings: AppSettings,
        structureProgress: [StructureProgress],
        recentSessions: [QuizSessionResult],
        unfinishedQuizzes: [SavedQuizSnapshot]
    ) {
        self.schemaVersion = schemaVersion
        self.exportedAt = exportedAt
        self.appName = appName
        self.profile = profile
        self.settings = settings
        self.structureProgress = structureProgress
        self.recentSessions = recentSessions
        self.unfinishedQuizzes = unfinishedQuizzes
    }
}

public enum BackupCodecError: Error, LocalizedError, Sendable {
    case unsupportedSchemaVersion(Int)
    case invalidData(String)

    public var errorDescription: String? {
        switch self {
        case .unsupportedSchemaVersion(let v):
            return "Nepodporovaná verze zálohy (\(v))."
        case .invalidData(let reason):
            return "Neplatný formát souboru zálohy: \(reason)"
        }
    }
}

public enum ProgressBackupCodec {
    public static func encode(_ backup: AnatomorfProgressBackup) throws -> Data {
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.prettyPrinted, .sortedKeys]
        encoder.dateEncodingStrategy = .iso8601
        return try encoder.encode(backup)
    }

    public static func decode(_ data: Data) throws -> AnatomorfProgressBackup {
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        do {
            let backup = try decoder.decode(AnatomorfProgressBackup.self, from: data)
            guard backup.schemaVersion <= AnatomorfProgressBackup.currentSchemaVersion else {
                throw BackupCodecError.unsupportedSchemaVersion(backup.schemaVersion)
            }
            return backup
        } catch let err as BackupCodecError {
            throw err
        } catch {
            throw BackupCodecError.invalidData(error.localizedDescription)
        }
    }
}
