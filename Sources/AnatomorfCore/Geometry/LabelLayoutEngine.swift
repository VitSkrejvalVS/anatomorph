import Foundation

public struct PlacedLabel: Identifiable, Sendable, Hashable {
    public let id: String
    public let structureId: String
    public let primaryText: String
    public let secondaryText: String?
    public let anchorViewPoint: Point2D
    public let labelCenterViewPoint: Point2D
    public let boundingBox: Rect2D

    public init(
        id: String,
        structureId: String,
        primaryText: String,
        secondaryText: String?,
        anchorViewPoint: Point2D,
        labelCenterViewPoint: Point2D,
        boundingBox: Rect2D
    ) {
        self.id = id
        self.structureId = structureId
        self.primaryText = primaryText
        self.secondaryText = secondaryText
        self.anchorViewPoint = anchorViewPoint
        self.labelCenterViewPoint = labelCenterViewPoint
        self.boundingBox = boundingBox
    }
}

/// Computes non-overlapping anatomical callout labels with zoom-dependent priority and leader lines.
public enum LabelLayoutEngine {
    public static func layoutLabels(
        for compiled: CompiledIllustration,
        structuresById: [String: AnatomicalStructure],
        activeLayer: AnatomicalLayer,
        displayMode: LabelDisplayMode,
        transform: ViewportTransform,
        viewportSize: Size2D,
        selectedStructureId: String? = nil
    ) -> [PlacedLabel] {
        guard displayMode != .none, viewportSize.width > 60, viewportSize.height > 60 else { return [] }

        // Deduplicate paired structures so one clean label appears per structure on screen (prefer visible anchor)
        var representativeByStructure: [String: CompiledElement] = [:]
        for item in compiled.elements where item.element.layer == activeLayer {
            if let existing = representativeByStructure[item.element.structureId] {
                if item.exactBounds.area > existing.exactBounds.area {
                    representativeByStructure[item.element.structureId] = item
                }
            } else {
                representativeByStructure[item.element.structureId] = item
            }
        }

        // Priority order: selected structure > easy > medium > hard, then larger area
        let sortedItems = representativeByStructure.values.sorted { lhs, rhs in
            if lhs.element.structureId == selectedStructureId { return true }
            if rhs.element.structureId == selectedStructureId { return false }
            let d1 = structuresById[lhs.element.structureId]?.difficulty ?? .hard
            let d2 = structuresById[rhs.element.structureId]?.difficulty ?? .hard
            if d1 != d2 { return d1 < d2 }
            return lhs.exactBounds.area > rhs.exactBounds.area
        }

        // Zoom-dependent maximum density
        let maxLabels: Int
        if transform.zoomScale < 1.35 {
            maxLabels = 12
        } else if transform.zoomScale < 2.2 {
            maxLabels = 24
        } else {
            maxLabels = 45
        }

        let viewportRect = Rect2D(x: 8, y: 8, width: viewportSize.width - 16, height: viewportSize.height - 16)
        var occupiedRects: [Rect2D] = []
        var placed: [PlacedLabel] = []

        for item in sortedItems {
            guard placed.count < maxLabels else { break }
            guard let structure = structuresById[item.element.structureId] else { continue }

            // Gate hard structures until zoomed in (unless selected)
            if structure.difficulty == .hard && transform.zoomScale < 1.5 && structure.id != selectedStructureId {
                continue
            }

            let anchor = transform.canvasToView(
                item.element.labelAnchor,
                viewBox: compiled.illustration.viewBox,
                viewportSize: viewportSize
            )
            guard viewportRect.contains(anchor) else { continue }

            let (primary, secondary): (String, String?) = {
                switch displayMode {
                case .none: return ("", nil)
                case .czech: return (structure.names.cs, nil)
                case .latin: return (structure.names.la, nil)
                case .czechAndLatin: return (structure.names.cs, structure.names.la)
                }
            }()

            let charCount = max(primary.count, secondary?.count ?? 0)
            let estW = min(176.0, max(64.0, Double(charCount) * 6.8 + 18.0))
            let estH = secondary == nil ? 22.0 : 34.0

            // Candidate offsets radially around anchor
            let sideSign = anchor.x < viewportSize.width * 0.5 ? -1.0 : 1.0
            let offsets: [(Double, Double)] = [
                (sideSign * (estW * 0.5 + 26), -8),
                (sideSign * (estW * 0.5 + 26), 18),
                (sideSign * (estW * 0.5 + 26), -30),
                (-sideSign * (estW * 0.5 + 26), -8),
                (0, -estH - 18),
                (0, estH + 18)
            ]

            for (dx, dy) in offsets {
                let cx = anchor.x + dx
                let cy = anchor.y + dy
                let rect = Rect2D(x: cx - estW * 0.5, y: cy - estH * 0.5, width: estW, height: estH)
                guard rect.minX >= 6 && rect.maxX <= viewportSize.width - 6 &&
                      rect.minY >= 6 && rect.maxY <= viewportSize.height - 6 else { continue }
                let padded = rect.expanded(by: 4)
                if !occupiedRects.contains(where: { $0.intersects(padded) }) {
                    occupiedRects.append(padded)
                    placed.append(
                        PlacedLabel(
                            id: item.element.id,
                            structureId: structure.id,
                            primaryText: primary,
                            secondaryText: secondary,
                            anchorViewPoint: anchor,
                            labelCenterViewPoint: Point2D(x: cx, y: cy),
                            boundingBox: rect
                        )
                    )
                    break
                }
            }
        }

        return placed
    }
}
