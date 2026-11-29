import CoreGraphics
import XCTest
@testable import AnatomorfCore

final class RendererAndHitTestTests: XCTestCase {
    func testSVGPathParserCompoundHoleEvenOdd() {
        // Outer square 0..100, inner hole 25..75
        let d = "M 0 0 L 100 0 L 100 100 L 0 100 Z M 25 25 L 75 25 L 75 75 L 25 75 Z"
        let path = SVGPathParser.parse(d)

        XCTAssertTrue(path.contains(CGPoint(x: 10, y: 10), using: .evenOdd))
        XCTAssertFalse(path.contains(CGPoint(x: 50, y: 50), using: .evenOdd), "Center hole must not hit under evenOdd")
        XCTAssertFalse(path.contains(CGPoint(x: 150, y: 50), using: .evenOdd))
    }

    func testSVGPathParserCurvesArcsAndTransforms() {
        let curved = SVGPathParser.parse("M 10 10 C 30 0 70 0 90 10 Q 95 50 90 90 L 10 90 Z", transform: "translate(100, 50)")
        XCTAssertTrue(curved.contains(CGPoint(x: 150, y: 100)))
        XCTAssertFalse(curved.contains(CGPoint(x: 50, y: 50)))

        let arcPath = SVGPathParser.parse("M 0 50 A 50 50 0 1 0 100 50 A 50 50 0 1 0 0 50 Z")
        XCTAssertTrue(arcPath.contains(CGPoint(x: 50, y: 50)))
    }

    func testViewportTransformZoomPanAndRotationPreservation() {
        let viewBox = Rect2D(x: 0, y: 0, width: 400, height: 800)
        let portrait = Size2D(width: 390, height: 700)
        let landscape = Size2D(width: 844, height: 360)

        var transform = ViewportTransform()
        let focusCanvas = Point2D(x: 160, y: 260)
        let focusInPortrait = transform.canvasToView(focusCanvas, viewBox: viewBox, viewportSize: portrait)

        transform.zoom(to: 2.5, aroundViewPoint: focusInPortrait, viewBox: viewBox, viewportSize: portrait)
        XCTAssertEqual(transform.zoomScale, 2.5, accuracy: 0.001)

        // Round-trip canvas <-> view accuracy
        let ptScreen = transform.canvasToView(focusCanvas, viewBox: viewBox, viewportSize: portrait)
        let ptBack = transform.viewToCanvas(ptScreen, viewBox: viewBox, viewportSize: portrait)
        XCTAssertEqual(ptBack.x, focusCanvas.x, accuracy: 0.01)
        XCTAssertEqual(ptBack.y, focusCanvas.y, accuracy: 0.01)

        // Rotating portrait -> landscape preserves zoom and normalized anatomical focus
        let focusBeforeRotate = transform.normalizedFocus
        let ptLandscape = transform.canvasToView(focusCanvas, viewBox: viewBox, viewportSize: landscape)
        let ptLandscapeBack = transform.viewToCanvas(ptLandscape, viewBox: viewBox, viewportSize: landscape)
        XCTAssertEqual(transform.normalizedFocus, focusBeforeRotate)
        XCTAssertEqual(ptLandscapeBack.x, focusCanvas.x, accuracy: 0.01)
        XCTAssertEqual(ptLandscapeBack.y, focusCanvas.y, accuracy: 0.01)
    }

    func testHitDetectionHiddenLayerDoesNotReceiveTaps() {
        let superficial = IllustrationElement(
            id: "sup_1",
            structureId: "m_pectoralis_major",
            side: .right,
            kind: .filledRegion,
            svgPath: "M 50 50 L 150 50 L 150 150 L 50 150 Z",
            zIndex: 20,
            layer: .superficial,
            labelAnchor: Point2D(x: 100, y: 100),
            boundingBox: Rect2D(x: 50, y: 50, width: 100, height: 100)
        )
        let deep = IllustrationElement(
            id: "deep_1",
            structureId: "m_pectoralis_minor",
            side: .right,
            kind: .filledRegion,
            svgPath: "M 60 60 L 140 60 L 140 140 L 60 140 Z",
            zIndex: 10,
            layer: .deep,
            labelAnchor: Point2D(x: 100, y: 100),
            boundingBox: Rect2D(x: 60, y: 60, width: 80, height: 80)
        )
        let plate = VectorIllustration(
            id: "test_layers",
            titleCs: "Test",
            moduleId: .muscles,
            perspective: .anterior,
            availableLayers: [.superficial, .deep],
            defaultLayer: .superficial,
            regionId: .thorax,
            viewBox: Rect2D(x: 0, y: 0, width: 300, height: 300),
            elements: [superficial, deep]
        )
        let compiled = CompiledIllustration(illustration: plate)

        let hitSup = HitTestEngine.hitTest(canvasPoint: Point2D(x: 100, y: 100), in: compiled, activeLayer: .superficial)
        if case .hit(let c) = hitSup {
            XCTAssertEqual(c.structureId, "m_pectoralis_major")
        } else {
            XCTFail("Expected superficial hit")
        }

        let hitDeep = HitTestEngine.hitTest(canvasPoint: Point2D(x: 100, y: 100), in: compiled, activeLayer: .deep)
        if case .hit(let c) = hitDeep {
            XCTAssertEqual(c.structureId, "m_pectoralis_minor")
        } else {
            XCTFail("Expected deep hit when deep layer is active")
        }

        // Hidden layer structure outside superficial bounds must not hit when superficial is active
        let miss = HitTestEngine.hitTest(canvasPoint: Point2D(x: 250, y: 250), in: compiled, activeLayer: .superficial)
        XCTAssertEqual(miss, .miss)
    }

    func testNarrowVesselHitToleranceAndAmbiguity() {
        let artery = IllustrationElement(
            id: "a_radialis_right",
            structureId: "a_radialis",
            side: .right,
            kind: .vesselStroke,
            svgPath: "M 100 50 L 100 250",
            strokeWidth: 2.5,
            hitWidth: 18.0,
            zIndex: 10,
            layer: .superficial,
            labelAnchor: Point2D(x: 100, y: 150),
            boundingBox: Rect2D(x: 96, y: 50, width: 8, height: 200)
        )
        let nerve = IllustrationElement(
            id: "n_radialis_right",
            structureId: "n_radialis",
            side: .right,
            kind: .nerveStroke,
            svgPath: "M 105 50 L 105 250",
            strokeWidth: 2.5,
            hitWidth: 18.0,
            zIndex: 10,
            layer: .superficial,
            labelAnchor: Point2D(x: 105, y: 150),
            boundingBox: Rect2D(x: 101, y: 50, width: 8, height: 200)
        )
        let plate = VectorIllustration(
            id: "test_vessels",
            titleCs: "Test cévy",
            moduleId: .arteries,
            perspective: .anterior,
            availableLayers: [.superficial],
            defaultLayer: .superficial,
            regionId: .upperLimb,
            viewBox: Rect2D(x: 0, y: 0, width: 300, height: 300),
            elements: [artery, nerve]
        )
        let compiled = CompiledIllustration(illustration: plate)

        // Wide invisible hit corridor hits artery 6pt away from centerline
        let clearArteryHit = HitTestEngine.hitTest(canvasPoint: Point2D(x: 94, y: 150), in: compiled, activeLayer: .superficial, zoomScale: 1.0)
        if case .hit(let c) = clearArteryHit {
            XCTAssertEqual(c.structureId, "a_radialis")
        } else {
            XCTFail("Expected clean artery hit on its clear outer side")
        }

        // Between two closely adjacent parallel vessels at zoom 1.0 -> neutral ambiguity
        let ambiguous = HitTestEngine.hitTest(canvasPoint: Point2D(x: 102.5, y: 150), in: compiled, activeLayer: .superficial, zoomScale: 1.0)
        if case .ambiguous(let list) = ambiguous {
            XCTAssertEqual(list.count, 2)
        } else {
            XCTFail("Expected ambiguous outcome between tightly adjacent strokes at low zoom, got \(ambiguous)")
        }

        // Zoomed in resolves precisely
        let zoomedHit = HitTestEngine.hitTest(canvasPoint: Point2D(x: 100.5, y: 150), in: compiled, activeLayer: .superficial, zoomScale: 3.0)
        if case .hit(let c) = zoomedHit {
            XCTAssertEqual(c.structureId, "a_radialis")
        } else {
            XCTFail("Expected resolved hit when zoomed in")
        }
    }

    func testLabelLayoutCollisionAvoidance() {
        let elements = (0..<12).map { i in
            IllustrationElement(
                id: "el_\(i)",
                structureId: "s_\(i)",
                side: .midline,
                kind: .filledRegion,
                svgPath: "M \(180 + (i % 3) * 15) \(100 + i * 18) L \(195 + (i % 3) * 15) \(100 + i * 18) L \(195 + (i % 3) * 15) \(114 + i * 18) L \(180 + (i % 3) * 15) \(114 + i * 18) Z",
                zIndex: i,
                layer: .superficial,
                labelAnchor: Point2D(x: Double(187 + (i % 3) * 15), y: Double(107 + i * 18)),
                boundingBox: Rect2D(x: Double(180 + (i % 3) * 15), y: Double(100 + i * 18), width: 15, height: 14)
            )
        }
        var structures: [String: AnatomicalStructure] = [:]
        for i in 0..<12 {
            structures["s_\(i)"] = AnatomicalStructure(
                id: "s_\(i)",
                modules: [.skeletal],
                regionIds: [.thorax],
                names: LocalizedText(cs: "Struktura \(i)", la: "Structura \(i)", en: "Structure \(i)"),
                difficulty: .easy,
                description: LocalizedCzechText(cs: "Popis Structura \(i)."),
                function: LocalizedCzechText(cs: "Funkce."),
                location: LocalizedCzechText(cs: "Uložení."),
                laterality: .unpaired,
                acceptEitherSide: true,
                representations: [StructureRepresentation(illustrationId: "p", pathIds: ["el_\(i)"])]
            )
        }
        let plate = VectorIllustration(
            id: "p",
            titleCs: "P",
            moduleId: .skeletal,
            perspective: .anterior,
            availableLayers: [.superficial],
            defaultLayer: .superficial,
            regionId: .thorax,
            viewBox: Rect2D(x: 0, y: 0, width: 400, height: 400),
            elements: elements
        )
        let compiled = CompiledIllustration(illustration: plate)
        let placed = LabelLayoutEngine.layoutLabels(
            for: compiled,
            structuresById: structures,
            activeLayer: .superficial,
            displayMode: .czechAndLatin,
            transform: ViewportTransform(),
            viewportSize: Size2D(width: 400, height: 500)
        )
        XCTAssertFalse(placed.isEmpty)
        // Verify zero pairwise overlap among placed labels
        for i in 0..<placed.count {
            for j in (i + 1)..<placed.count {
                XCTAssertFalse(placed[i].boundingBox.intersects(placed[j].boundingBox), "Labels \(i) and \(j) overlapped")
            }
        }
    }
}
