import CoreGraphics
import Foundation

public struct CompiledElement: @unchecked Sendable {
    public let element: IllustrationElement
    public let cgPath: CGPath
    public let exactBounds: Rect2D

    public init(element: IllustrationElement) {
        self.element = element
        let parsed = SVGPathParser.parse(element.svgPath, transform: element.transform)
        self.cgPath = parsed
        let box = parsed.boundingBoxOfPath
        if box.isNull || box.isInfinite || box.isEmpty {
            self.exactBounds = element.boundingBox
        } else {
            self.exactBounds = Rect2D(
                x: Double(box.origin.x),
                y: Double(box.origin.y),
                width: Double(box.size.width),
                height: Double(box.size.height)
            )
        }
    }
}

public struct CompiledContextPath: @unchecked Sendable {
    public let context: ContextPath
    public let cgPath: CGPath

    public init(context: ContextPath) {
        self.context = context
        self.cgPath = SVGPathParser.parse(context.svgPath)
    }
}

/// Precompiled vector illustration with spatial grid acceleration and cached `CGPath`s.
public final class CompiledIllustration: @unchecked Sendable {
    public let illustration: VectorIllustration
    public let contextPaths: [CompiledContextPath]
    public let elements: [CompiledElement]
    public let elementsById: [String: CompiledElement]
    public let elementsByStructureId: [String: [CompiledElement]]

    private let gridCols: Int = 8
    private let gridRows: Int = 12
    private let spatialBuckets: [[Int]]

    public init(illustration: VectorIllustration) {
        self.illustration = illustration
        self.contextPaths = illustration.contextPaths.map { CompiledContextPath(context: $0) }
        let sorted = illustration.elements.sorted { $0.zIndex < $1.zIndex }
        let compiled = sorted.map { CompiledElement(element: $0) }
        self.elements = compiled

        var byId: [String: CompiledElement] = [:]
        var byStruct: [String: [CompiledElement]] = [:]
        var buckets = Array(repeating: [Int](), count: gridCols * gridRows)
        let vb = illustration.viewBox

        for (idx, item) in compiled.enumerated() {
            byId[item.element.id] = item
            byStruct[item.element.structureId, default: []].append(item)

            // Expand bbox slightly for wide vessel/nerve strokes in spatial buckets
            let pad = max(item.element.hitWidth, 18.0)
            let box = item.exactBounds.expanded(by: pad)
            let c0 = max(0, min(gridCols - 1, Int(floor((box.minX - vb.minX) / max(1, vb.width) * Double(gridCols)))))
            let c1 = max(0, min(gridCols - 1, Int(floor((box.maxX - vb.minX) / max(1, vb.width) * Double(gridCols)))))
            let r0 = max(0, min(gridRows - 1, Int(floor((box.minY - vb.minY) / max(1, vb.height) * Double(gridRows)))))
            let r1 = max(0, min(gridRows - 1, Int(floor((box.maxY - vb.minY) / max(1, vb.height) * Double(gridRows)))))

            for r in r0...r1 {
                for c in c0...c1 {
                    buckets[r * gridCols + c].append(idx)
                }
            }
        }

        self.elementsById = byId
        self.elementsByStructureId = byStruct
        self.spatialBuckets = buckets
    }

    public func candidateIndices(near point: Point2D) -> [Int] {
        let vb = illustration.viewBox
        let col = max(0, min(gridCols - 1, Int(floor((point.x - vb.minX) / max(1, vb.width) * Double(gridCols)))))
        let row = max(0, min(gridRows - 1, Int(floor((point.y - vb.minY) / max(1, vb.height) * Double(gridRows)))))
        return spatialBuckets[row * gridCols + col]
    }
}

public struct HitCandidate: Sendable, Hashable {
    public let elementId: String
    public let structureId: String
    public let side: AnatomicalSide
    public let zIndex: Int
    public let isDirectFillHit: Bool
    public let distanceToAnchor: Double
    public let boundingArea: Double

    public init(
        elementId: String,
        structureId: String,
        side: AnatomicalSide,
        zIndex: Int,
        isDirectFillHit: Bool,
        distanceToAnchor: Double,
        boundingArea: Double
    ) {
        self.elementId = elementId
        self.structureId = structureId
        self.side = side
        self.zIndex = zIndex
        self.isDirectFillHit = isDirectFillHit
        self.distanceToAnchor = distanceToAnchor
        self.boundingArea = boundingArea
    }
}

public enum HitTestOutcome: Sendable, Equatable {
    case miss
    case hit(HitCandidate)
    case ambiguous([HitCandidate])
}

/// Fair, deterministic anatomical hit-testing engine.
/// Never receives or favors any quiz target ID.
public enum HitTestEngine {
    /// Performs hit detection in canvas coordinates with zoom-adjusted tolerance for narrow vessels/nerves.
    public static func hitTest(
        canvasPoint: Point2D,
        in compiled: CompiledIllustration,
        activeLayer: AnatomicalLayer,
        visibleLayers: Set<AnatomicalLayer>? = nil,
        zoomScale: Double = 1.0,
        ambiguityAreaThreshold: Double = 0.0
    ) -> HitTestOutcome {
        let allowedLayers = visibleLayers ?? Set([activeLayer])
        let cgPoint = CGPoint(x: canvasPoint.x, y: canvasPoint.y)
        let clampedZoom = max(0.5, zoomScale)

        let indices = compiled.candidateIndices(near: canvasPoint)
        var candidates: [HitCandidate] = []

        for idx in indices {
            let item = compiled.elements[idx]
            let el = item.element

            // Hidden structures never receive taps
            guard allowedLayers.contains(el.layer) else { continue }

            // Compute zoom-adjusted hit corridor width
            let baseLinearTolerance = max(el.hitWidth, el.kind.isLinearStroke ? 16.0 : 4.0)
            let zoomAdjustedWidth = max(el.strokeWidth + 4.0, baseLinearTolerance / sqrt(clampedZoom))
            let expandedBounds = item.exactBounds.expanded(by: zoomAdjustedWidth * 0.5 + 2.0)
            guard expandedBounds.contains(canvasPoint) else { continue }

            var isFillHit = false
            var isStrokeHit = false

            if !el.kind.isLinearStroke {
                let usesEO = el.fillRule == .evenOdd
                if item.cgPath.contains(cgPoint, using: usesEO ? .evenOdd : .winding) {
                    isFillHit = true
                }
            }

            if !isFillHit {
                let strokeW: CGFloat
                if el.kind.isLinearStroke {
                    strokeW = CGFloat(zoomAdjustedWidth)
                } else if el.kind == .nodeCluster {
                    strokeW = CGFloat(max(12.0 / sqrt(clampedZoom), el.hitWidth))
                } else {
                    // Small margin for tiny bones (carpals/tarsals/ossicles) at low zoom
                    strokeW = CGFloat(max(2.0, min(8.0, 6.0 / clampedZoom)))
                }
                let stroked = item.cgPath.copy(
                    strokingWithWidth: strokeW,
                    lineCap: .round,
                    lineJoin: .round,
                    miterLimit: 4
                )
                if stroked.contains(cgPoint) {
                    isStrokeHit = true
                }
            }

            if isFillHit || isStrokeHit {
                let dist = canvasPoint.distance(to: el.labelAnchor)
                candidates.append(
                    HitCandidate(
                        elementId: el.id,
                        structureId: el.structureId,
                        side: el.side,
                        zIndex: el.zIndex,
                        isDirectFillHit: isFillHit,
                        distanceToAnchor: dist,
                        boundingArea: max(1.0, item.exactBounds.area)
                    )
                )
            }
        }

        guard !candidates.isEmpty else { return .miss }

        // Deduplicate by (structureId, side), keeping the strongest hit per structure-side
        var bestPerKey: [String: HitCandidate] = [:]
        for c in candidates {
            let key = "\(c.structureId)::\(c.side.rawValue)"
            if let existing = bestPerKey[key] {
                if isBetter(c, than: existing) {
                    bestPerKey[key] = c
                }
            } else {
                bestPerKey[key] = c
            }
        }

        let ranked = bestPerKey.values.sorted { isBetter($0, than: $1) }
        guard let top = ranked.first else { return .miss }

        // Detect genuine ambiguity: e.g. two thin overlapping vessels/nerves at nearly the same z-order
        // and nearly equal proximity when zoomed out.
        if ranked.count >= 2 && clampedZoom < 1.8 {
            let second = ranked[1]
            let sameZBand = abs(top.zIndex - second.zIndex) <= 1
            let bothStrokeOnly = !top.isDirectFillHit && !second.isDirectFillHit
            let closeDistances = abs(top.distanceToAnchor - second.distanceToAnchor) < 10.0
            if sameZBand && bothStrokeOnly && closeDistances && top.structureId != second.structureId {
                return .ambiguous(Array(ranked.prefix(3)))
            }
            if ambiguityAreaThreshold > 0 && sameZBand && top.boundingArea < ambiguityAreaThreshold && second.boundingArea < ambiguityAreaThreshold && closeDistances {
                return .ambiguous(Array(ranked.prefix(3)))
            }
        }

        return .hit(top)
    }

    /// Convenience helper performing screen-coordinate hit detection using a `ViewportTransform`.
    public static func hitTest(
        viewPoint: Point2D,
        viewportSize: Size2D,
        transform: ViewportTransform,
        in compiled: CompiledIllustration,
        activeLayer: AnatomicalLayer,
        visibleLayers: Set<AnatomicalLayer>? = nil
    ) -> HitTestOutcome {
        let canvasPt = transform.viewToCanvas(
            viewPoint,
            viewBox: compiled.illustration.viewBox,
            viewportSize: viewportSize
        )
        return hitTest(
            canvasPoint: canvasPt,
            in: compiled,
            activeLayer: activeLayer,
            visibleLayers: visibleLayers,
            zoomScale: transform.zoomScale
        )
    }

    private static func isBetter(_ lhs: HitCandidate, than rhs: HitCandidate) -> Bool {
        // 1. Direct fill beats edge-tolerance stroke hit (unless stroke element is explicitly above in zIndex)
        if lhs.isDirectFillHit != rhs.isDirectFillHit {
            if abs(lhs.zIndex - rhs.zIndex) <= 2 {
                return lhs.isDirectFillHit
            }
        }
        // 2. Higher z-index (foreground layer) wins occlusion
        if lhs.zIndex != rhs.zIndex {
            return lhs.zIndex > rhs.zIndex
        }
        // 3. Smaller specific substructure wins over a large parent region at same zIndex
        if abs(lhs.boundingArea - rhs.boundingArea) > 250 {
            return lhs.boundingArea < rhs.boundingArea
        }
        // 4. Closer to anatomical anchor wins
        return lhs.distanceToAnchor < rhs.distanceToAnchor
    }
}
