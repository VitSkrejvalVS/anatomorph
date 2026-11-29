import Foundation

/// Render backend capability descriptor preparing Anatomorf for future interactive 3D anatomy (v2.0+)
/// without requiring 3D rendering in version 1.0.
public enum AnatomyRenderMode: String, Codable, Sendable, Hashable {
    case vector2D = "vector_2d"
    case interactive3D = "interactive_3d"
}

public struct AnatomyCameraPerspective: Sendable, Hashable {
    public let perspective: AnatomicalPerspective
    public let layer: AnatomicalLayer
    public let sexVariant: AnatomicalSexVariant
    public let yawDegrees: Double
    public let pitchDegrees: Double

    public init(
        perspective: AnatomicalPerspective,
        layer: AnatomicalLayer = .superficial,
        sexVariant: AnatomicalSexVariant = .neutral,
        yawDegrees: Double = 0,
        pitchDegrees: Double = 0
    ) {
        self.perspective = perspective
        self.layer = layer
        self.sexVariant = sexVariant
        self.yawDegrees = yawDegrees
        self.pitchDegrees = pitchDegrees
    }
}

/// Shared contract for both the v1.0 2D vector engine and future 3D RealityKit/SceneKit scenes.
public protocol AnatomySceneProviding: Sendable {
    var renderMode: AnatomyRenderMode { get }
    var supportedPerspectives: [AnatomicalPerspective] { get }
    var supportedLayers: [AnatomicalLayer] { get }
    func containsStructure(_ structureId: String, in perspective: AnatomicalPerspective, layer: AnatomicalLayer) -> Bool
}

public struct Vector2DSceneDescriptor: AnatomySceneProviding {
    public let renderMode: AnatomyRenderMode = .vector2D
    public let illustrations: [VectorIllustration]

    public init(illustrations: [VectorIllustration]) {
        self.illustrations = illustrations
    }

    public var supportedPerspectives: [AnatomicalPerspective] {
        var seen: Set<AnatomicalPerspective> = []
        return illustrations.compactMap { ill in
            if seen.insert(ill.perspective).inserted { return ill.perspective }
            return nil
        }
    }

    public var supportedLayers: [AnatomicalLayer] {
        var seen: Set<AnatomicalLayer> = []
        var result: [AnatomicalLayer] = []
        for ill in illustrations {
            for layer in ill.availableLayers where seen.insert(layer).inserted {
                result.append(layer)
            }
        }
        return result
    }

    public func containsStructure(_ structureId: String, in perspective: AnatomicalPerspective, layer: AnatomicalLayer) -> Bool {
        illustrations.contains { ill in
            ill.perspective == perspective &&
            ill.elements.contains { $0.structureId == structureId && $0.layer == layer }
        }
    }
}

/// Manages available illustrations, perspective/layer/region selection, and finding the best view
/// for a given structure (used by Study Mode and "Zobrazit správnou odpověď" after submission).
public struct PerspectiveManager: Sendable {
    public let illustrations: [VectorIllustration]

    public init(illustrations: [VectorIllustration]) {
        self.illustrations = illustrations
    }

    public func illustrations(for module: AnatomicalModuleID, region: AnatomicalRegionID? = nil) -> [VectorIllustration] {
        let byModule = illustrations.filter { $0.moduleId == module }
        if let region, region != .wholeBody {
            let matchingRegion = byModule.filter { $0.regionId == region }
            if !matchingRegion.isEmpty {
                return matchingRegion
            }
        }
        return byModule
    }

    public func regions(for module: AnatomicalModuleID) -> [AnatomicalRegionID] {
        let byModule = illustrations.filter { $0.moduleId == module }
        var seen: Set<AnatomicalRegionID> = []
        var result: [AnatomicalRegionID] = []
        for ill in byModule where seen.insert(ill.regionId).inserted {
            result.append(ill.regionId)
        }
        return result
    }

    /// Finds the best illustration & layer displaying `structureId` (preferring preferredModule if provided).
    public func bestIllustration(
        for structureId: String,
        preferredModule: AnatomicalModuleID? = nil,
        preferredSex: AnatomicalSexVariant? = nil
    ) -> (illustration: VectorIllustration, layer: AnatomicalLayer)? {
        let candidates = illustrations.filter { ill in
            ill.elements.contains { $0.structureId == structureId }
        }
        guard !candidates.isEmpty else { return nil }

        let sorted = candidates.sorted { lhs, rhs in
            let lMod = lhs.moduleId == preferredModule ? 1 : 0
            let rMod = rhs.moduleId == preferredModule ? 1 : 0
            if lMod != rMod { return lMod > rMod }

            if let preferredSex {
                let lSex = lhs.sexVariant == preferredSex ? 1 : 0
                let rSex = rhs.sexVariant == preferredSex ? 1 : 0
                if lSex != rSex { return lSex > rSex }
            }

            // Prefer detailed regional view if structure has higher bounding area there
            let lArea = lhs.elements.filter { $0.structureId == structureId }.map { $0.boundingBox.area }.reduce(0, +)
            let rArea = rhs.elements.filter { $0.structureId == structureId }.map { $0.boundingBox.area }.reduce(0, +)
            return lArea > rArea
        }

        guard let best = sorted.first,
              let element = best.elements.first(where: { $0.structureId == structureId }) else {
            return nil
        }
        return (best, element.layer)
    }
}
