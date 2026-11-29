import Foundation

public enum CatalogLoadError: Error, LocalizedError, Sendable {
    case resourceNotFound(String)
    case decodingFailed(String, String)

    public var errorDescription: String? {
        switch self {
        case .resourceNotFound(let name):
            return "Soubor katalogu nebyl nalezen: \(name)"
        case .decodingFailed(let name, let detail):
            return "Chyba při načítání souboru \(name): \(detail)"
        }
    }
}

public struct AnatomyCatalog: Sendable {
    public let version: String
    public let references: [AnatomicalReference]
    public let structures: [AnatomicalStructure]
    public let structuresById: [String: AnatomicalStructure]
    public let structuresByModule: [AnatomicalModuleID: [AnatomicalStructure]]
    public let microscopeChains: [VirtualMicroscopeChain]

    public init(document: CatalogDocument) {
        self.version = document.version
        self.references = document.references
        self.structures = document.structures
        self.microscopeChains = document.microscopeChains ?? []
        var byId: [String: AnatomicalStructure] = [:]
        var byMod: [AnatomicalModuleID: [AnatomicalStructure]] = [:]
        for mod in AnatomicalModuleID.allCases { byMod[mod] = [] }
        for s in document.structures {
            byId[s.id] = s
            for mod in s.modules {
                byMod[mod, default: []].append(s)
            }
        }
        self.structuresById = byId
        self.structuresByModule = byMod
    }

    public func structure(id: String) -> AnatomicalStructure? {
        structuresById[id]
    }

    public func structures(in domain: EducationalDomain) -> [AnatomicalStructure] {
        structures.filter { $0.domain == domain }
    }

    public func microscopeChains(for structureId: String) -> [VirtualMicroscopeChain] {
        microscopeChains.filter { chain in
            chain.rootStructureId == structureId ||
            chain.steps.contains(where: { $0.itemId == structureId }) ||
            (chain.relatedMicroorganismIds?.contains(structureId) ?? false)
        }
    }

    public func structures(
        in modules: [AnatomicalModuleID],
        region: AnatomicalRegionID? = nil,
        difficulty: DifficultyFilter = .all,
        onlyQuizEligible: Bool = true
    ) -> [AnatomicalStructure] {
        let moduleSet = Set(modules)
        return structures.filter { s in
            if onlyQuizEligible && !s.isQuizEligible { return false }
            guard s.modules.contains(where: { moduleSet.contains($0) }) else { return false }
            if let region, region != .wholeBody, !s.regionIds.contains(region) { return false }
            if !difficulty.matches(s.difficulty) { return false }
            return true
        }
    }

    public func relatedStructures(for structure: AnatomicalStructure) -> [AnatomicalStructure] {
        structure.relatedStructureIds.compactMap { structuresById[$0] }
    }

    public func childStructures(for structure: AnatomicalStructure) -> [AnatomicalStructure] {
        structure.childStructureIds.compactMap { structuresById[$0] }
    }
}

/// Lazy, memory-aware illustration repository with bounded LRU cache so we never load all 8 systems at once.
public final class IllustrationRepository: @unchecked Sendable {
    private let bundle: Bundle
    private let lock = NSLock()
    private let maxCachedPlates: Int
    private var compiledCache: [String: CompiledIllustration] = [:]
    private var accessOrder: [String] = []
    private var metadataIndex: [String: IllustrationIndexItem] = [:]

    public struct IllustrationIndexItem: Codable, Identifiable, Sendable, Hashable {
        public let id: String
        public let titleCs: String
        public let moduleId: AnatomicalModuleID
        public let perspective: AnatomicalPerspective
        public let availableLayers: [AnatomicalLayer]
        public let defaultLayer: AnatomicalLayer
        public let regionId: AnatomicalRegionID
        public let sexVariant: AnatomicalSexVariant
        public let relativePath: String
        public let structureIds: [String]
    }

    public struct IllustrationIndexDocument: Codable, Sendable {
        public let version: String
        public let illustrations: [IllustrationIndexItem]
    }

    public init(bundle: Bundle, maxCachedPlates: Int = 6) {
        self.bundle = bundle
        self.maxCachedPlates = max(2, maxCachedPlates)
        loadIndex()
    }

    public var allMetadata: [IllustrationIndexItem] {
        lock.lock()
        defer { lock.unlock() }
        return Array(metadataIndex.values).sorted { $0.id < $1.id }
    }

    public func metadata(for module: AnatomicalModuleID, region: AnatomicalRegionID? = nil) -> [IllustrationIndexItem] {
        lock.lock()
        defer { lock.unlock() }
        let items = metadataIndex.values.filter { $0.moduleId == module }
        if let region, region != .wholeBody {
            let filtered = items.filter { $0.regionId == region }
            if !filtered.isEmpty {
                return filtered.sorted { $0.id < $1.id }
            }
        }
        return items.sorted { $0.id < $1.id }
    }

    public func metadata(id: String) -> IllustrationIndexItem? {
        lock.lock()
        defer { lock.unlock() }
        return metadataIndex[id]
    }

    public func bestMetadata(
        for structureId: String,
        preferredModule: AnatomicalModuleID? = nil,
        preferredSex: AnatomicalSexVariant? = nil
    ) -> IllustrationIndexItem? {
        lock.lock()
        let matches = metadataIndex.values.filter { $0.structureIds.contains(structureId) }
        lock.unlock()
        guard !matches.isEmpty else { return nil }
        return matches.sorted { lhs, rhs in
            let lMod = lhs.moduleId == preferredModule ? 1 : 0
            let rMod = rhs.moduleId == preferredModule ? 1 : 0
            if lMod != rMod { return lMod > rMod }
            if let preferredSex {
                let lSex = lhs.sexVariant == preferredSex ? 1 : 0
                let rSex = rhs.sexVariant == preferredSex ? 1 : 0
                if lSex != rSex { return lSex > rSex }
            }
            // Prefer dedicated regional detail view (smaller structure count = higher magnification)
            if lhs.regionId != rhs.regionId {
                if lhs.regionId != .wholeBody && rhs.regionId == .wholeBody { return true }
                if lhs.regionId == .wholeBody && rhs.regionId != .wholeBody { return false }
            }
            return lhs.structureIds.count < rhs.structureIds.count
        }.first
    }

    public func loadCompiled(id: String) throws -> CompiledIllustration {
        lock.lock()
        if let cached = compiledCache[id] {
            touchLocked(id)
            lock.unlock()
            return cached
        }
        let meta = metadataIndex[id]
        lock.unlock()

        let url = try resolveIllustrationURL(id: id, meta: meta)
        let data = try Data(contentsOf: url)
        let illustration = try JSONDecoder().decode(VectorIllustration.self, from: data)
        let compiled = CompiledIllustration(illustration: illustration)

        lock.lock()
        compiledCache[id] = compiled
        touchLocked(id)
        evictIfNeededLocked()
        lock.unlock()
        return compiled
    }

    public func clearCache() {
        lock.lock()
        compiledCache.removeAll()
        accessOrder.removeAll()
        lock.unlock()
    }

    public var cachedCount: Int {
        lock.lock()
        defer { lock.unlock() }
        return compiledCache.count
    }

    private func touchLocked(_ id: String) {
        accessOrder.removeAll { $0 == id }
        accessOrder.append(id)
    }

    private func evictIfNeededLocked() {
        while compiledCache.count > maxCachedPlates, let oldest = accessOrder.first {
            accessOrder.removeFirst()
            compiledCache.removeValue(forKey: oldest)
        }
    }

    private func loadIndex() {
        let candidates: [URL?] = [
            bundle.url(forResource: "index", withExtension: "json", subdirectory: "Illustrations"),
            bundle.url(forResource: "index", withExtension: "json")
        ]
        for candidate in candidates {
            if let url = candidate,
               let data = try? Data(contentsOf: url),
               let doc = try? JSONDecoder().decode(IllustrationIndexDocument.self, from: data) {
                lock.lock()
                for item in doc.illustrations {
                    metadataIndex[item.id] = item
                }
                lock.unlock()
                return
            }
        }
    }

    private func resolveIllustrationURL(id: String, meta: IllustrationIndexItem?) throws -> URL {
        if let rel = meta?.relativePath {
            let comps = rel.split(separator: "/").map(String.init)
            if let fileName = comps.last {
                let base = fileName.replacingOccurrences(of: ".json", with: "")
                let sub = comps.dropLast().joined(separator: "/")
                if let url = bundle.url(forResource: base, withExtension: "json", subdirectory: "Illustrations/\(sub)") {
                    return url
                }
                if let url = bundle.url(forResource: base, withExtension: "json", subdirectory: sub) {
                    return url
                }
            }
        }
        let folders = [
            "Skeleton", "Organs", "Arteries", "Brain", "Muscles", "Nerves", "Veins", "Lymphatic",
            "CellBiology", "Bacteriology", "Virology", "Mycology", "Parasitology", "Immunology", "Histology", "MolecularBiology"
        ]
        for folder in folders {
            if let url = bundle.url(forResource: id, withExtension: "json", subdirectory: "Illustrations/\(folder)") {
                return url
            }
        }
        if let url = bundle.url(forResource: id, withExtension: "json") {
            return url
        }
        throw CatalogLoadError.resourceNotFound("\(id).json")
    }

    public func microscopyImageURL(named fileName: String) -> URL? {
        let base = (fileName as NSString).deletingPathExtension
        let ext = (fileName as NSString).pathExtension
        if let url = bundle.url(forResource: base, withExtension: ext.isEmpty ? "jpg" : ext, subdirectory: "Microscopy") {
            return url
        }
        return bundle.url(forResource: base, withExtension: ext.isEmpty ? "jpg" : ext)
    }
}

public enum AnatomyCatalogLoader {
    public static func loadCatalog(from bundle: Bundle) throws -> AnatomyCatalog {
        let url = bundle.url(forResource: "anatomy_catalog", withExtension: "json", subdirectory: "AnatomyCatalog")
            ?? bundle.url(forResource: "anatomy_catalog", withExtension: "json")
        guard let url else {
            throw CatalogLoadError.resourceNotFound("anatomy_catalog.json")
        }
        do {
            let data = try Data(contentsOf: url)
            let doc = try JSONDecoder().decode(CatalogDocument.self, from: data)
            return AnatomyCatalog(document: doc)
        } catch {
            throw CatalogLoadError.decodingFailed("anatomy_catalog.json", error.localizedDescription)
        }
    }

    public static func loadAssetManifest(from bundle: Bundle) throws -> AssetManifestDocument {
        let url = bundle.url(forResource: "asset_manifest", withExtension: "json", subdirectory: "AssetManifest")
            ?? bundle.url(forResource: "asset_manifest", withExtension: "json")
        guard let url else {
            throw CatalogLoadError.resourceNotFound("asset_manifest.json")
        }
        do {
            let data = try Data(contentsOf: url)
            return try JSONDecoder().decode(AssetManifestDocument.self, from: data)
        } catch {
            throw CatalogLoadError.decodingFailed("asset_manifest.json", error.localizedDescription)
        }
    }
}

/// Fast Czech/Latin/English anatomical dictionary search supporting partial matches,
/// abbreviations, aliases, and Czech text with or without diacritics.
public enum DictionarySearchEngine {
    public static func normalize(_ text: String) -> String {
        text
            .folding(options: [.diacriticInsensitive, .caseInsensitive], locale: Locale(identifier: "cs_CZ"))
            .trimmingCharacters(in: .whitespacesAndNewlines)
    }

    public static func search(
        query: String,
        in structures: [AnatomicalStructure],
        domainFilter: EducationalDomain? = nil,
        moduleFilter: AnatomicalModuleID? = nil,
        regionFilter: AnatomicalRegionID? = nil,
        itemTypeFilter: LearningItemType? = nil,
        difficultyFilter: DifficultyFilter = .all,
        onlyBookmarkedIds: Set<String>? = nil
    ) -> [AnatomicalStructure] {
        let normalizedQuery = normalize(query)
        let tokens = normalizedQuery.split(separator: " ").map(String.init)

        var scored: [(AnatomicalStructure, Int)] = []

        for s in structures {
            if let domainFilter, !s.modules.contains(where: { $0.domain == domainFilter }) { continue }
            if let moduleFilter, !s.modules.contains(moduleFilter) { continue }
            if let regionFilter, regionFilter != .wholeBody, !s.regionIds.contains(regionFilter) { continue }
            if let itemTypeFilter, s.resolvedItemType != itemTypeFilter { continue }
            if !difficultyFilter.matches(s.difficulty) { continue }
            if let onlyBookmarkedIds, !onlyBookmarkedIds.contains(s.id) { continue }

            if tokens.isEmpty {
                scored.append((s, 0))
                continue
            }

            let cs = normalize(s.names.cs)
            let la = normalize(s.names.la)
            let en = normalize(s.names.en)
            let aliases = s.aliases.all.map(normalize)
            let taxonomy = (s.organismProfile?.searchableTerms ?? []).map(normalize)
            let searchableFields = [cs, la, en] + aliases + taxonomy
            let combined = searchableFields.joined(separator: " ")

            guard tokens.allSatisfy({ combined.contains($0) }) else { continue }

            var score = 10
            if cs == normalizedQuery || la == normalizedQuery || en == normalizedQuery {
                score = 100
            } else if cs.hasPrefix(normalizedQuery) || la.hasPrefix(normalizedQuery) || en.hasPrefix(normalizedQuery) {
                score = 80
            } else if aliases.contains(where: { $0 == normalizedQuery }) {
                score = 75
            } else if aliases.contains(where: { $0.hasPrefix(normalizedQuery) }) {
                score = 60
            } else if cs.contains(normalizedQuery) || la.contains(normalizedQuery) {
                score = 40
            }
            scored.append((s, score))
        }

        return scored
            .sorted { lhs, rhs in
                if lhs.1 != rhs.1 { return lhs.1 > rhs.1 }
                return lhs.0.names.cs.localizedCaseInsensitiveCompare(rhs.0.names.cs) == .orderedAscending
            }
            .map(\.0)
    }
}
