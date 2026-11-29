import Foundation

public struct LocalizedText: Codable, Sendable, Hashable {
    public let cs: String
    public let la: String
    public let en: String

    public init(cs: String, la: String, en: String) {
        self.cs = cs
        self.la = la
        self.en = en
    }

    /// Scientific/Latin display name without duplicating Czech when identical.
    public var scientificSubtitle: String? {
        let trimmed = la.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty else { return nil }
        return trimmed
    }
}

public struct LocalizedAliases: Codable, Sendable, Hashable {
    public let cs: [String]
    public let la: [String]
    public let en: [String]

    public init(cs: [String] = [], la: [String] = [], en: [String] = []) {
        self.cs = cs
        self.la = la
        self.en = en
    }

    public var all: [String] { cs + la + en }
}

public struct LocalizedCzechText: Codable, Sendable, Hashable {
    public let cs: String

    public init(cs: String) {
        self.cs = cs
    }
}

public struct StructureRepresentation: Codable, Sendable, Hashable {
    public let illustrationId: String
    public let pathIds: [String]

    public init(illustrationId: String, pathIds: [String]) {
        self.illustrationId = illustrationId
        self.pathIds = pathIds
    }
}

public struct MuscleHead: Codable, Identifiable, Sendable, Hashable {
    public let nameCs: String
    public let nameLa: String
    public let originCs: String

    public var id: String { nameLa }

    public init(nameCs: String, nameLa: String, originCs: String) {
        self.nameCs = nameCs
        self.nameLa = nameLa
        self.originCs = originCs
    }
}

public struct BiologicalScaleInfo: Codable, Sendable, Hashable {
    public let category: BiologicalScaleCategory
    public let approximateSizeCs: String
    public let unit: String

    public init(category: BiologicalScaleCategory, approximateSizeCs: String, unit: String) {
        self.category = category
        self.approximateSizeCs = approximateSizeCs
        self.unit = unit
    }
}

public struct OrganismProfile: Codable, Sendable, Hashable {
    public let organismKindCs: String
    public let genus: String?
    public let family: String?
    public let morphologyCs: String?
    public let gramStainingCs: String?
    public let genomeTypeCs: String?
    public let envelopeCs: String?
    public let typicalHabitatCs: String?
    public let hostCs: String?
    public let transmissionCs: String?
    public let developmentalStagesCs: String?
    public let humanSignificanceCs: String
    public let associatedDiseasesCs: String?

    public init(
        organismKindCs: String,
        genus: String? = nil,
        family: String? = nil,
        morphologyCs: String? = nil,
        gramStainingCs: String? = nil,
        genomeTypeCs: String? = nil,
        envelopeCs: String? = nil,
        typicalHabitatCs: String? = nil,
        hostCs: String? = nil,
        transmissionCs: String? = nil,
        developmentalStagesCs: String? = nil,
        humanSignificanceCs: String,
        associatedDiseasesCs: String? = nil
    ) {
        self.organismKindCs = organismKindCs
        self.genus = genus
        self.family = family
        self.morphologyCs = morphologyCs
        self.gramStainingCs = gramStainingCs
        self.genomeTypeCs = genomeTypeCs
        self.envelopeCs = envelopeCs
        self.typicalHabitatCs = typicalHabitatCs
        self.hostCs = hostCs
        self.transmissionCs = transmissionCs
        self.developmentalStagesCs = developmentalStagesCs
        self.humanSignificanceCs = humanSignificanceCs
        self.associatedDiseasesCs = associatedDiseasesCs
    }

    public var searchableTerms: [String] {
        [organismKindCs, genus, family, morphologyCs, gramStainingCs, genomeTypeCs, envelopeCs]
            .compactMap { $0 }
    }
}

public struct ProcessStage: Codable, Identifiable, Sendable, Hashable {
    public let order: Int
    public let titleCs: String
    public let scientificTerm: String
    public let summaryCs: String
    public let illustrationId: String?

    public var id: Int { order }

    public init(order: Int, titleCs: String, scientificTerm: String, summaryCs: String, illustrationId: String? = nil) {
        self.order = order
        self.titleCs = titleCs
        self.scientificTerm = scientificTerm
        self.summaryCs = summaryCs
        self.illustrationId = illustrationId
    }
}

public struct BiologicalRelationship: Codable, Identifiable, Sendable, Hashable {
    public let type: BiologicalRelationType
    public let targetId: String

    public var id: String { "\(type.rawValue):\(targetId)" }

    public init(type: BiologicalRelationType, targetId: String) {
        self.type = type
        self.targetId = targetId
    }
}

public struct VirtualMicroscopeStep: Codable, Identifiable, Sendable, Hashable {
    public let itemId: String
    public let scaleCategory: BiologicalScaleCategory
    public let approximateSizeCs: String
    public let illustrationId: String?
    public let captionCs: String

    public var id: String { "\(itemId)_\(scaleCategory.rawValue)" }

    public init(
        itemId: String,
        scaleCategory: BiologicalScaleCategory,
        approximateSizeCs: String,
        illustrationId: String? = nil,
        captionCs: String
    ) {
        self.itemId = itemId
        self.scaleCategory = scaleCategory
        self.approximateSizeCs = approximateSizeCs
        self.illustrationId = illustrationId
        self.captionCs = captionCs
    }
}

public struct VirtualMicroscopeChain: Codable, Identifiable, Sendable, Hashable {
    public let id: String
    public let titleCs: String
    public let subtitleCs: String
    public let rootStructureId: String
    public let steps: [VirtualMicroscopeStep]
    public let relatedMicroorganismIds: [String]?

    public init(
        id: String,
        titleCs: String,
        subtitleCs: String,
        rootStructureId: String,
        steps: [VirtualMicroscopeStep],
        relatedMicroorganismIds: [String]? = nil
    ) {
        self.id = id
        self.titleCs = titleCs
        self.subtitleCs = subtitleCs
        self.rootStructureId = rootStructureId
        self.steps = steps
        self.relatedMicroorganismIds = relatedMicroorganismIds
    }
}

public struct AnatomicalStructure: Codable, Identifiable, Sendable, Hashable {
    public let id: String
    public let modules: [AnatomicalModuleID]
    public let regionIds: [AnatomicalRegionID]
    public let names: LocalizedText
    public let aliases: LocalizedAliases
    public let difficulty: AnatomicalDifficulty
    public let description: LocalizedCzechText
    public let function: LocalizedCzechText
    public let location: LocalizedCzechText
    public let laterality: AnatomicalLaterality
    public let acceptEitherSide: Bool
    public let parentStructureId: String?
    public let relatedStructureIds: [String]
    public let childStructureIds: [String]
    public let representations: [StructureRepresentation]
    public let referenceIds: [String]
    public let muscleHeads: [MuscleHead]?
    // Update 2.0 – Mikrosvět extensions (all optional for full backward compatibility)
    public let itemType: LearningItemType?
    public let scale: BiologicalScaleInfo?
    public let organismProfile: OrganismProfile?
    public let processStages: [ProcessStage]?
    public let functionPromptCs: String?
    public let recognitionPromptCs: String?
    public let supportedQuestionTypes: [QuizQuestionType]?
    public let relationships: [BiologicalRelationship]?
    public let reviewStatus: String?

    public init(
        id: String,
        modules: [AnatomicalModuleID],
        regionIds: [AnatomicalRegionID],
        names: LocalizedText,
        aliases: LocalizedAliases = LocalizedAliases(),
        difficulty: AnatomicalDifficulty,
        description: LocalizedCzechText,
        function: LocalizedCzechText,
        location: LocalizedCzechText,
        laterality: AnatomicalLaterality,
        acceptEitherSide: Bool,
        parentStructureId: String? = nil,
        relatedStructureIds: [String] = [],
        childStructureIds: [String] = [],
        representations: [StructureRepresentation],
        referenceIds: [String] = ["terminologia_anatomica"],
        muscleHeads: [MuscleHead]? = nil,
        itemType: LearningItemType? = nil,
        scale: BiologicalScaleInfo? = nil,
        organismProfile: OrganismProfile? = nil,
        processStages: [ProcessStage]? = nil,
        functionPromptCs: String? = nil,
        recognitionPromptCs: String? = nil,
        supportedQuestionTypes: [QuizQuestionType]? = nil,
        relationships: [BiologicalRelationship]? = nil,
        reviewStatus: String? = nil
    ) {
        self.id = id
        self.modules = modules
        self.regionIds = regionIds
        self.names = names
        self.aliases = aliases
        self.difficulty = difficulty
        self.description = description
        self.function = function
        self.location = location
        self.laterality = laterality
        self.acceptEitherSide = acceptEitherSide
        self.parentStructureId = parentStructureId
        self.relatedStructureIds = relatedStructureIds
        self.childStructureIds = childStructureIds
        self.representations = representations
        self.referenceIds = referenceIds
        self.muscleHeads = muscleHeads
        self.itemType = itemType
        self.scale = scale
        self.organismProfile = organismProfile
        self.processStages = processStages
        self.functionPromptCs = functionPromptCs
        self.recognitionPromptCs = recognitionPromptCs
        self.supportedQuestionTypes = supportedQuestionTypes
        self.relationships = relationships
        self.reviewStatus = reviewStatus
    }

    public var primaryModule: AnatomicalModuleID {
        modules.first ?? .skeletal
    }

    public var domain: EducationalDomain {
        primaryModule.domain
    }

    public var resolvedItemType: LearningItemType {
        itemType ?? .anatomicalStructure
    }

    public var hasVisualGeometry: Bool {
        !representations.isEmpty && representations.contains { !$0.pathIds.isEmpty }
    }

    public var resolvedSupportedQuestionTypes: [QuizQuestionType] {
        if let explicit = supportedQuestionTypes, !explicit.isEmpty {
            return explicit
        }
        var types: [QuizQuestionType] = []
        if hasVisualGeometry {
            types.append(.identifyStructure)
        }
        if let stages = processStages, stages.count >= 3 {
            types.append(.orderProcess)
        }
        if let fPrompt = functionPromptCs, !fPrompt.isEmpty {
            types.append(.matchFunction)
        }
        if let rPrompt = recognitionPromptCs, !rPrompt.isEmpty {
            types.append(.recognizeStructure)
        }
        return types.isEmpty ? (hasVisualGeometry ? [.identifyStructure] : [.recognizeStructure]) : types
    }

    public var isQuizEligible: Bool {
        hasVisualGeometry || (processStages?.count ?? 0) >= 3 || !(recognitionPromptCs?.isEmpty ?? true) || !(functionPromptCs?.isEmpty ?? true)
    }
}

public struct CatalogDocument: Codable, Sendable {
    public let version: String
    public let generatedAt: String
    public let references: [AnatomicalReference]
    public let structures: [AnatomicalStructure]
    public let microscopeChains: [VirtualMicroscopeChain]?

    public init(
        version: String,
        generatedAt: String,
        references: [AnatomicalReference],
        structures: [AnatomicalStructure],
        microscopeChains: [VirtualMicroscopeChain]? = nil
    ) {
        self.version = version
        self.generatedAt = generatedAt
        self.references = references
        self.structures = structures
        self.microscopeChains = microscopeChains
    }
}

public struct AnatomicalReference: Codable, Identifiable, Sendable, Hashable {
    public let id: String
    public let title: String
    public let authority: String
    public let url: String?

    public init(id: String, title: String, authority: String, url: String? = nil) {
        self.id = id
        self.title = title
        self.authority = authority
        self.url = url
    }
}
