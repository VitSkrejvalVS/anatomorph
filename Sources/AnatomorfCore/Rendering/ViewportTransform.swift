import CoreGraphics
import Foundation

/// Deterministic, rotation-safe coordinate transform between a screen viewport and an illustration canvas.
/// Storing `normalizedFocus` (0...1 in canvas space) and `zoomScale` guarantees that rotating between
/// portrait and landscape or resizing an iPad split view preserves both zoom level and anatomical focus.
public struct ViewportTransform: Sendable, Hashable {
    public var zoomScale: Double
    /// Focus point in normalized canvas coordinates (0.5, 0.5 = center of viewBox)
    public var normalizedFocus: Point2D
    public let minZoom: Double
    public let maxZoom: Double

    public init(
        zoomScale: Double = 1.0,
        normalizedFocus: Point2D = Point2D(x: 0.5, y: 0.5),
        minZoom: Double = 1.0,
        maxZoom: Double = 6.0
    ) {
        self.minZoom = minZoom
        self.maxZoom = maxZoom
        self.zoomScale = max(minZoom, min(maxZoom, zoomScale))
        self.normalizedFocus = normalizedFocus
    }

    public mutating func reset() {
        zoomScale = minZoom
        normalizedFocus = Point2D(x: 0.5, y: 0.5)
    }

    public func baseFitScale(viewBox: Rect2D, viewportSize: Size2D, padding: Double = 16) -> Double {
        let usableW = max(1, viewportSize.width - padding * 2)
        let usableH = max(1, viewportSize.height - padding * 2)
        guard viewBox.width > 0, viewBox.height > 0 else { return 1.0 }
        return min(usableW / viewBox.width, usableH / viewBox.height)
    }

    public func effectiveScale(viewBox: Rect2D, viewportSize: Size2D, padding: Double = 16) -> Double {
        baseFitScale(viewBox: viewBox, viewportSize: viewportSize, padding: padding) * zoomScale
    }

    public func canvasToView(
        _ canvasPoint: Point2D,
        viewBox: Rect2D,
        viewportSize: Size2D,
        padding: Double = 16
    ) -> Point2D {
        let scale = effectiveScale(viewBox: viewBox, viewportSize: viewportSize, padding: padding)
        let focusCanvas = Point2D(
            x: viewBox.minX + normalizedFocus.x * viewBox.width,
            y: viewBox.minY + normalizedFocus.y * viewBox.height
        )
        let vx = viewportSize.width * 0.5 + (canvasPoint.x - focusCanvas.x) * scale
        let vy = viewportSize.height * 0.5 + (canvasPoint.y - focusCanvas.y) * scale
        return Point2D(x: vx, y: vy)
    }

    public func viewToCanvas(
        _ viewPoint: Point2D,
        viewBox: Rect2D,
        viewportSize: Size2D,
        padding: Double = 16
    ) -> Point2D {
        let scale = max(1e-6, effectiveScale(viewBox: viewBox, viewportSize: viewportSize, padding: padding))
        let focusCanvas = Point2D(
            x: viewBox.minX + normalizedFocus.x * viewBox.width,
            y: viewBox.minY + normalizedFocus.y * viewBox.height
        )
        let cx = focusCanvas.x + (viewPoint.x - viewportSize.width * 0.5) / scale
        let cy = focusCanvas.y + (viewPoint.y - viewportSize.height * 0.5) / scale
        return Point2D(x: cx, y: cy)
    }

    public func cgAffineTransform(
        viewBox: Rect2D,
        viewportSize: Size2D,
        padding: Double = 16
    ) -> CGAffineTransform {
        let scale = effectiveScale(viewBox: viewBox, viewportSize: viewportSize, padding: padding)
        let focusCanvasX = viewBox.minX + normalizedFocus.x * viewBox.width
        let focusCanvasY = viewBox.minY + normalizedFocus.y * viewBox.height
        let tx = viewportSize.width * 0.5 - focusCanvasX * scale
        let ty = viewportSize.height * 0.5 - focusCanvasY * scale
        return CGAffineTransform(a: scale, b: 0, c: 0, d: scale, tx: tx, ty: ty)
    }

    public mutating func pan(
        byViewDelta delta: Size2D,
        viewBox: Rect2D,
        viewportSize: Size2D,
        padding: Double = 16
    ) {
        let scale = max(1e-6, effectiveScale(viewBox: viewBox, viewportSize: viewportSize, padding: padding))
        let dNormX = (-delta.width / scale) / max(1, viewBox.width)
        let dNormY = (-delta.height / scale) / max(1, viewBox.height)
        normalizedFocus = clampedFocus(
            Point2D(x: normalizedFocus.x + dNormX, y: normalizedFocus.y + dNormY),
            viewBox: viewBox,
            viewportSize: viewportSize,
            padding: padding
        )
    }

    public mutating func zoom(
        to newScale: Double,
        aroundViewPoint anchor: Point2D,
        viewBox: Rect2D,
        viewportSize: Size2D,
        padding: Double = 16
    ) {
        let clampedScale = max(minZoom, min(maxZoom, newScale))
        let canvasBefore = viewToCanvas(anchor, viewBox: viewBox, viewportSize: viewportSize, padding: padding)
        zoomScale = clampedScale
        let newEffScale = max(1e-6, effectiveScale(viewBox: viewBox, viewportSize: viewportSize, padding: padding))
        let focusCanvasX = canvasBefore.x - (anchor.x - viewportSize.width * 0.5) / newEffScale
        let focusCanvasY = canvasBefore.y - (anchor.y - viewportSize.height * 0.5) / newEffScale
        let rawNorm = Point2D(
            x: (focusCanvasX - viewBox.minX) / max(1, viewBox.width),
            y: (focusCanvasY - viewBox.minY) / max(1, viewBox.height)
        )
        normalizedFocus = clampedFocus(rawNorm, viewBox: viewBox, viewportSize: viewportSize, padding: padding)
    }

    public mutating func focus(on rect: Rect2D, viewBox: Rect2D, targetZoom: Double? = nil) {
        let normX = (rect.midX - viewBox.minX) / max(1, viewBox.width)
        let normY = (rect.midY - viewBox.minY) / max(1, viewBox.height)
        normalizedFocus = Point2D(x: max(0.05, min(0.95, normX)), y: max(0.05, min(0.95, normY)))
        if let targetZoom {
            zoomScale = max(minZoom, min(maxZoom, targetZoom))
        }
    }

    private func clampedFocus(
        _ candidate: Point2D,
        viewBox: Rect2D,
        viewportSize: Size2D,
        padding: Double
    ) -> Point2D {
        if zoomScale <= minZoom + 0.001 {
            return Point2D(x: 0.5, y: 0.5)
        }
        let margin = max(0.08, 0.5 / zoomScale)
        let minBound = min(0.5, margin * 0.5)
        let maxBound = max(0.5, 1.0 - minBound)
        return Point2D(
            x: max(minBound, min(maxBound, candidate.x)),
            y: max(minBound, min(maxBound, candidate.y))
        )
    }
}
