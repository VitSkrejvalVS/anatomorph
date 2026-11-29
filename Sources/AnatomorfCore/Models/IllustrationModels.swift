import Foundation

public struct Rect2D: Codable, Sendable, Hashable {
    public let x: Double
    public let y: Double
    public let width: Double
    public let height: Double

    public init(x: Double, y: Double, width: Double, height: Double) {
        self.x = x
        self.y = y
        self.width = width
        self.height = height
    }

    public var minX: Double { x }
    public var minY: Double { y }
    public var maxX: Double { x + width }
    public var maxY: Double { y + height }
    public var midX: Double { x + width * 0.5 }
    public var midY: Double { y + height * 0.5 }
    public var area: Double { max(0, width) * max(0, height) }

    public func expanded(by margin: Double) -> Rect2D {
        Rect2D(x: x - margin, y: y - margin, width: width + margin * 2, height: height + margin * 2)
    }

    public func contains(_ point: Point2D) -> Bool {
        point.x >= minX && point.x <= maxX && point.y >= minY && point.y <= maxY
    }

    public func intersects(_ other: Rect2D) -> Bool {
        !(maxX < other.minX || minX > other.maxX || maxY < other.minY || minY > other.maxY)
    }
}

public struct Point2D: Codable, Sendable, Hashable {
    public let x: Double
    public let y: Double

    public init(x: Double, y: Double) {
        self.x = x
        self.y = y
    }

    public func distance(to other: Point2D) -> Double {
        hypot(x - other.x, y - other.y)
    }
}

public struct Size2D: Codable, Sendable, Hashable {
    public let width: Double
    public let height: Double

    public init(width: Double, height: Double) {
        self.width = width
        self.height = height
    }
}

public enum ElementGeometryKind: String, Codable, Sendable, Hashable {
    case filledRegion = "filled_region"
    case vesselStroke = "vessel_stroke"
    case nerveStroke = "nerve_stroke"
    case nodeCluster = "node_cluster"

    public var isLinearStroke: Bool {
        self == .vesselStroke || self == .nerveStroke
    }
}

public enum VectorFillRule: String, Codable, Sendable, Hashable {
    case nonZero = "non_zero"
    case evenOdd = "even_odd"
}

public struct ContextPath: Codable, Identifiable, Sendable, Hashable {
    public let id: String
    public let svgPath: String
    public let fillHex: String?
    public let strokeHex: String?
    public let strokeWidth: Double
    public let opacity: Double
    /// When true, renders delicate anatomical surface details (e.g. myocardial fibers, specular highlights)
    /// above interactive elements without intercepting hit detection.
    public let aboveElements: Bool?

    public init(
        id: String,
        svgPath: String,
        fillHex: String? = nil,
        strokeHex: String? = nil,
        strokeWidth: Double = 1.5,
        opacity: Double = 0.22,
        aboveElements: Bool? = nil
    ) {
        self.id = id
        self.svgPath = svgPath
        self.fillHex = fillHex
        self.strokeHex = strokeHex
        self.strokeWidth = strokeWidth
        self.opacity = opacity
        self.aboveElements = aboveElements
    }
}

public struct IllustrationElement: Codable, Identifiable, Sendable, Hashable {
    public let id: String
    public let structureId: String
    public let side: AnatomicalSide
    public let kind: ElementGeometryKind
    public let svgPath: String
    public let fillHex: String?
    public let strokeHex: String?
    public let strokeWidth: Double
    public let hitWidth: Double
    public let fillRule: VectorFillRule
    public let zIndex: Int
    public let layer: AnatomicalLayer
    public let labelAnchor: Point2D
    public let boundingBox: Rect2D
    public let transform: String?

    public init(
        id: String,
        structureId: String,
        side: AnatomicalSide = .midline,
        kind: ElementGeometryKind = .filledRegion,
        svgPath: String,
        fillHex: String? = nil,
        strokeHex: String? = nil,
        strokeWidth: Double = 1.5,
        hitWidth: Double = 0,
        fillRule: VectorFillRule = .nonZero,
        zIndex: Int = 0,
        layer: AnatomicalLayer = .superficial,
        labelAnchor: Point2D,
        boundingBox: Rect2D,
        transform: String? = nil
    ) {
        self.id = id
        self.structureId = structureId
        self.side = side
        self.kind = kind
        self.svgPath = svgPath
        self.fillHex = fillHex
        self.strokeHex = strokeHex
        self.strokeWidth = strokeWidth
        self.hitWidth = hitWidth
        self.fillRule = fillRule
        self.zIndex = zIndex
        self.layer = layer
        self.labelAnchor = labelAnchor
        self.boundingBox = boundingBox
        self.transform = transform
    }
}

public struct MicroscopyMetadata: Codable, Sendable, Hashable {
    /// Bundled raster microscopy filename inside `Resources/Microscopy/` (nil for purely vector conceptual diagrams).
    public let rasterImageName: String?
    /// Strictly true ONLY for verified genuine microscopy photographs (never true for educational diagrams).
    public let isGenuineMicroscopy: Bool
    /// Staining method or imaging modality (e.g., "Barvení H&E", "Gramovo barvení", "Elektronová mikroskopie").
    public let stainingMethodCs: String?
    /// Objective / nominal magnification label (e.g., "400×") when documented by source.
    public let magnificationLabel: String?
    /// Calibrated scale bar physical length in µm — ONLY populated when reliable calibration exists.
    public let scaleBarMicrometers: Double?
    /// Corresponding width of that calibrated scale bar in illustration viewBox units.
    public let scaleBarViewBoxWidth: Double?
    /// Concise provenance credit (e.g., "CDC PHIL / Public Domain" or "Schéma Anatomorf").
    public let sourceCredit: String?

    public init(
        rasterImageName: String? = nil,
        isGenuineMicroscopy: Bool = false,
        stainingMethodCs: String? = nil,
        magnificationLabel: String? = nil,
        scaleBarMicrometers: Double? = nil,
        scaleBarViewBoxWidth: Double? = nil,
        sourceCredit: String? = nil
    ) {
        self.rasterImageName = rasterImageName
        self.isGenuineMicroscopy = isGenuineMicroscopy
        self.stainingMethodCs = stainingMethodCs
        self.magnificationLabel = magnificationLabel
        self.scaleBarMicrometers = scaleBarMicrometers
        self.scaleBarViewBoxWidth = scaleBarViewBoxWidth
        self.sourceCredit = sourceCredit
    }
}

public struct VectorIllustration: Codable, Identifiable, Sendable, Hashable {
    public let id: String
    public let titleCs: String
    public let moduleId: AnatomicalModuleID
    public let perspective: AnatomicalPerspective
    public let availableLayers: [AnatomicalLayer]
    public let defaultLayer: AnatomicalLayer
    public let regionId: AnatomicalRegionID
    public let sexVariant: AnatomicalSexVariant
    public let viewBox: Rect2D
    public let contextPaths: [ContextPath]
    public let elements: [IllustrationElement]
    public let microscopy: MicroscopyMetadata?

    public init(
        id: String,
        titleCs: String,
        moduleId: AnatomicalModuleID,
        perspective: AnatomicalPerspective,
        availableLayers: [AnatomicalLayer],
        defaultLayer: AnatomicalLayer,
        regionId: AnatomicalRegionID,
        sexVariant: AnatomicalSexVariant = .neutral,
        viewBox: Rect2D,
        contextPaths: [ContextPath] = [],
        elements: [IllustrationElement],
        microscopy: MicroscopyMetadata? = nil
    ) {
        self.id = id
        self.titleCs = titleCs
        self.moduleId = moduleId
        self.perspective = perspective
        self.availableLayers = availableLayers
        self.defaultLayer = defaultLayer
        self.regionId = regionId
        self.sexVariant = sexVariant
        self.viewBox = viewBox
        self.contextPaths = contextPaths
        self.elements = elements
        self.microscopy = microscopy
    }
}

public struct AssetManifestEntry: Codable, Identifiable, Sendable, Hashable {
    public let id: String
    public let illustrationId: String
    public let title: String
    public let author: String
    public let sourceURL: String
    public let license: String
    public let modifications: String
    public let requiredAttribution: String
    public let moduleId: AnatomicalModuleID
    public let perspective: AnatomicalPerspective
    public let regionId: AnatomicalRegionID
    public let representedStructureIds: [String]
    public let reviewStatus: String

    public init(
        id: String,
        illustrationId: String,
        title: String,
        author: String,
        sourceURL: String,
        license: String,
        modifications: String,
        requiredAttribution: String,
        moduleId: AnatomicalModuleID,
        perspective: AnatomicalPerspective,
        regionId: AnatomicalRegionID,
        representedStructureIds: [String],
        reviewStatus: String
    ) {
        self.id = id
        self.illustrationId = illustrationId
        self.title = title
        self.author = author
        self.sourceURL = sourceURL
        self.license = license
        self.modifications = modifications
        self.requiredAttribution = requiredAttribution
        self.moduleId = moduleId
        self.perspective = perspective
        self.regionId = regionId
        self.representedStructureIds = representedStructureIds
        self.reviewStatus = reviewStatus
    }
}

public struct AssetManifestDocument: Codable, Sendable {
    public let version: String
    public let generatedAt: String
    public let entries: [AssetManifestEntry]

    public init(version: String, generatedAt: String, entries: [AssetManifestEntry]) {
        self.version = version
        self.generatedAt = generatedAt
        self.entries = entries
    }
}
