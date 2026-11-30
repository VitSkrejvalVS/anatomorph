import AnatomorfCore
import SwiftUI

public struct InteractiveIllustrationView: View {
    public let compiled: CompiledIllustration
    public let activeLayer: AnatomicalLayer
    public let structuresById: [String: AnatomicalStructure]
    public let visualStateProvider: (IllustrationElement) -> ElementVisualState
    public let labelDisplayMode: LabelDisplayMode
    public let selectedStructureId: String?
    public let isQuizMode: Bool
    public let rasterImage: Image?
    @Binding public var transform: ViewportTransform
    public let onHitStructure: (HitCandidate) -> Void

    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    @State private var dragStartFocus: Point2D?
    @State private var pinchStartZoom: Double?
    @State private var lastGestureEndedAt: Date = .distantPast
    @State private var ambiguousCandidates: [HitCandidate] = []
    @State private var showAmbiguousPicker: Bool = false

    public init(
        compiled: CompiledIllustration,
        activeLayer: AnatomicalLayer,
        structuresById: [String: AnatomicalStructure],
        visualStateProvider: @escaping (IllustrationElement) -> ElementVisualState,
        labelDisplayMode: LabelDisplayMode = .none,
        selectedStructureId: String? = nil,
        isQuizMode: Bool = false,
        rasterImage: Image? = nil,
        transform: Binding<ViewportTransform>,
        onHitStructure: @escaping (HitCandidate) -> Void
    ) {
        self.compiled = compiled
        self.activeLayer = activeLayer
        self.structuresById = structuresById
        self.visualStateProvider = visualStateProvider
        self.labelDisplayMode = labelDisplayMode
        self.selectedStructureId = selectedStructureId
        self.isQuizMode = isQuizMode
        self.rasterImage = rasterImage
        self._transform = transform
        self.onHitStructure = onHitStructure
    }

    public var body: some View {
        GeometryReader { geo in
            let viewportSize = Size2D(width: Double(geo.size.width), height: Double(geo.size.height))
            let placedLabels = labelDisplayMode == .none ? [] : LabelLayoutEngine.layoutLabels(
                for: compiled,
                structuresById: structuresById,
                activeLayer: activeLayer,
                displayMode: labelDisplayMode,
                transform: transform,
                viewportSize: viewportSize,
                selectedStructureId: selectedStructureId
            )

            ZStack(alignment: .bottomTrailing) {
                AnatomorfTheme.lightboxSurface(for: colorScheme)

                Canvas { context, size in
                    let sz = Size2D(width: Double(size.width), height: Double(size.height))
                    let affine = transform.cgAffineTransform(
                        viewBox: compiled.illustration.viewBox,
                        viewportSize: sz
                    )
                    let isDark = colorScheme == .dark

                    // 0. Subtle clinical lightbox perimeter calibration ticks
                    let tickColor = isDark
                        ? Color(hex: "#93A7BC").opacity(0.15)
                        : Color(hex: "#0F1D2B").opacity(0.08)
                    var ticks = Path()
                    var tx: CGFloat = 40
                    while tx < size.width - 36 {
                        let len: CGFloat = (Int(tx) % 160 == 0) ? 8 : 4
                        ticks.move(to: CGPoint(x: tx, y: 0))
                        ticks.addLine(to: CGPoint(x: tx, y: len))
                        tx += 40
                    }
                    var ty: CGFloat = 40
                    while ty < size.height - 36 {
                        let len: CGFloat = (Int(ty) % 160 == 0) ? 8 : 4
                        ticks.move(to: CGPoint(x: 0, y: ty))
                        ticks.addLine(to: CGPoint(x: len, y: ty))
                        ty += 40
                    }
                    context.stroke(ticks, with: .color(tickColor), lineWidth: 1)

                    context.drawLayer { layerCtx in
                        layerCtx.concatenate(affine)

                        // 0b. Optional verified raster microscopy image (drawn aligned to viewBox)
                        if let rasterImage {
                            let vb = compiled.illustration.viewBox
                            let rect = CGRect(x: vb.x, y: vb.y, width: vb.width, height: vb.height)
                            layerCtx.draw(rasterImage, in: rect)
                        }

                        // 1. Subtle anatomical silhouette / under-layer context paths
                        for ctxItem in compiled.contextPaths where ctxItem.context.aboveElements != true {
                            let path = Path(ctxItem.cgPath)
                            if let fillHex = ctxItem.context.fillHex {
                                layerCtx.fill(
                                    path,
                                    with: .color(Color(hex: fillHex).opacity(isDark ? min(1.0, ctxItem.context.opacity * 1.25) : ctxItem.context.opacity))
                                )
                            }
                            if let strokeHex = ctxItem.context.strokeHex {
                                layerCtx.stroke(
                                    path,
                                    with: .color(Color(hex: strokeHex).opacity(isDark ? max(0.35, ctxItem.context.opacity) : max(0.25, ctxItem.context.opacity))),
                                    lineWidth: ctxItem.context.strokeWidth / max(1, sqrt(transform.zoomScale))
                                )
                            }
                        }

                        // 2. Interactive anatomical elements on active layer
                        for item in compiled.elements where item.element.layer == activeLayer {
                            let el = item.element
                            let state = visualStateProvider(el)
                            let style = HighlightManager.style(for: state, element: el, isDarkMode: isDark)
                            let path = Path(item.cgPath)

                            let fillColorHex: String? = (state == .selectedStudy) ? "#1754A0" : style.fillHex
                            let strokeColorHex: String = {
                                if state == .selectedStudy { return isDark ? "#6BA5EC" : "#0E3C76" }
                                if state == .quizCorrect { return isDark ? "#4ADE80" : "#1B7A4B" }
                                if state == .quizIncorrect { return isDark ? "#F87171" : "#C0292B" }
                                return style.strokeHex
                            }()

                            if !el.kind.isLinearStroke, let fillHex = fillColorHex, style.fillOpacity > 0.01 {
                                layerCtx.fill(
                                    path,
                                    with: .color(Color(hex: fillHex).opacity(style.fillOpacity)),
                                    style: FillStyle(eoFill: el.fillRule == .evenOdd)
                                )
                            }

                            let strokeW = max(1.0, el.strokeWidth * style.strokeWidthMultiplier) / max(1.0, pow(transform.zoomScale, 0.45))
                            let strokeStyle = StrokeStyle(
                                lineWidth: strokeW,
                                lineCap: .round,
                                lineJoin: .round,
                                dash: style.dashedStroke ? [6, 4] : []
                            )
                            layerCtx.stroke(
                                path,
                                with: .color(Color(hex: strokeColorHex)),
                                style: strokeStyle
                            )
                        }

                        // 2b. Foreground non-interactive anatomical surface details (fibers, specular highlights, tracts)
                        for ctxItem in compiled.contextPaths where ctxItem.context.aboveElements == true {
                            let path = Path(ctxItem.cgPath)
                            if let fillHex = ctxItem.context.fillHex {
                                layerCtx.fill(
                                    path,
                                    with: .color(Color(hex: fillHex).opacity(ctxItem.context.opacity))
                                )
                            }
                            if let strokeHex = ctxItem.context.strokeHex {
                                layerCtx.stroke(
                                    path,
                                    with: .color(Color(hex: strokeHex).opacity(ctxItem.context.opacity)),
                                    style: StrokeStyle(
                                        lineWidth: ctxItem.context.strokeWidth / max(1, pow(transform.zoomScale, 0.45)),
                                        lineCap: .round,
                                        lineJoin: .round
                                    )
                                )
                            }
                        }
                    }

                    // 3. Non-color feedback icons (drawn vector badge discs + crisp SF symbol)
                    for item in compiled.elements where item.element.layer == activeLayer {
                        let state = visualStateProvider(item.element)
                        let style = HighlightManager.style(for: state, element: item.element, isDarkMode: isDark)
                        if let symbolName = style.badgeSymbol {
                            let pt = transform.canvasToView(
                                item.element.labelAnchor,
                                viewBox: compiled.illustration.viewBox,
                                viewportSize: sz
                            )
                            let discColor: Color = (state == .quizCorrect)
                                ? AnatomorfTheme.feedbackCorrect
                                : (state == .quizIncorrect ? AnatomorfTheme.feedbackIncorrect : AnatomorfTheme.feedbackHint)
                            let disc = Path(ellipseIn: CGRect(x: pt.x - 11, y: pt.y - 11, width: 22, height: 22))
                            context.fill(disc, with: .color(discColor))
                            let resolved = context.resolve(
                                Text(Image(systemName: symbolName))
                                    .font(.system(size: 13, weight: .bold))
                                    .foregroundColor(.white)
                            )
                            context.draw(resolved, at: CGPoint(x: pt.x, y: pt.y))
                        }
                    }

                    // 4. Crisp leader lines for Study Atlas callouts
                    if !placedLabels.isEmpty {
                        for lbl in placedLabels {
                            let isSelected = lbl.structureId == selectedStructureId
                            let lineColor = isSelected
                                ? AnatomorfTheme.primary(for: colorScheme)
                                : (isDark ? Color(hex: "#93A7BC").opacity(0.40) : Color(hex: "#0F1D2B").opacity(0.24))
                            var leader = Path()
                            leader.move(to: CGPoint(x: lbl.anchorViewPoint.x, y: lbl.anchorViewPoint.y))
                            leader.addLine(to: CGPoint(x: lbl.labelCenterViewPoint.x, y: lbl.labelCenterViewPoint.y))
                            context.stroke(leader, with: .color(lineColor), lineWidth: isSelected ? 1.5 : 1.0)
                            let dot = Path(ellipseIn: CGRect(x: lbl.anchorViewPoint.x - 2.8, y: lbl.anchorViewPoint.y - 2.8, width: 5.6, height: 5.6))
                            context.fill(dot, with: .color(lineColor))
                        }
                    }
                }
                .contentShape(Rectangle())
                .gesture(
                    SpatialTapGesture(count: 2)
                        .onEnded { value in
                            let anchor = Point2D(x: Double(value.location.x), y: Double(value.location.y))
                            let nextZoom = transform.zoomScale < 2.0 ? 2.6 : 1.0
                            let action = {
                                if nextZoom <= 1.01 {
                                    transform.reset()
                                } else {
                                    transform.zoom(to: nextZoom, aroundViewPoint: anchor, viewBox: compiled.illustration.viewBox, viewportSize: viewportSize)
                                }
                            }
                            if reduceMotion { action() } else { withAnimation(.easeOut(duration: 0.22)) { action() } }
                        }
                        .exclusively(before:
                            SpatialTapGesture(count: 1)
                                .onEnded { value in
                                    // Prevent accidental answer submission immediately after pan/zoom gestures
                                    guard dragStartFocus == nil,
                                          pinchStartZoom == nil,
                                          Date().timeIntervalSince(lastGestureEndedAt) > 0.16 else {
                                        return
                                    }
                                    let tapPt = Point2D(x: Double(value.location.x), y: Double(value.location.y))
                                    handleTap(at: tapPt, viewportSize: viewportSize)
                                }
                        )
                )
                .simultaneousGesture(
                    DragGesture(minimumDistance: 8)
                        .onChanged { value in
                            if dragStartFocus == nil {
                                dragStartFocus = transform.normalizedFocus
                            }
                            if let baseFocus = dragStartFocus {
                                var updated = transform
                                updated.normalizedFocus = baseFocus
                                updated.pan(
                                    byViewDelta: Size2D(width: Double(value.translation.width), height: Double(value.translation.height)),
                                    viewBox: compiled.illustration.viewBox,
                                    viewportSize: viewportSize
                                )
                                transform = updated
                            }
                        }
                        .onEnded { _ in
                            dragStartFocus = nil
                            lastGestureEndedAt = Date()
                        }
                )
                .simultaneousGesture(
                    MagnifyGesture()
                        .onChanged { value in
                            if pinchStartZoom == nil {
                                pinchStartZoom = transform.zoomScale
                            }
                            let baseZoom = pinchStartZoom ?? 1.0
                            let targetZoom = baseZoom * Double(value.magnification)
                            let anchor = Point2D(
                                x: Double(value.startLocation.x),
                                y: Double(value.startLocation.y)
                            )
                            transform.zoom(
                                to: targetZoom,
                                aroundViewPoint: anchor,
                                viewBox: compiled.illustration.viewBox,
                                viewportSize: viewportSize
                            )
                        }
                        .onEnded { _ in
                            pinchStartZoom = nil
                            lastGestureEndedAt = Date()
                        }
                )

                // Microscopy / modality provenance & calibrated scale bar (only calibrated when verified!)
                if let micro = compiled.illustration.microscopy {
                    VStack(alignment: .leading, spacing: 6) {
                        if let stain = micro.stainingMethodCs {
                            HStack(spacing: 6) {
                                Image(systemName: micro.isGenuineMicroscopy ? "camera.aperture" : "square.stack.3d.up")
                                    .font(.system(size: 10, weight: .semibold))
                                Text(micro.magnificationLabel.map { "\(stain) · \($0)" } ?? stain)
                                    .font(AnatomorfTheme.dataFont(size: 10.5))
                            }
                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                            .padding(.horizontal, 9)
                            .padding(.vertical, 5)
                            .background(AnatomorfTheme.lightboxSurface(for: colorScheme).opacity(0.92), in: RoundedRectangle(cornerRadius: 6))
                            .overlay(RoundedRectangle(cornerRadius: 6).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                        }

                        if let um = micro.scaleBarMicrometers, let vbWidth = micro.scaleBarViewBoxWidth, um > 0, vbWidth > 0 {
                            let baseScale = min(viewportSize.width / max(1, compiled.illustration.viewBox.width), viewportSize.height / max(1, compiled.illustration.viewBox.height))
                            let pixelWidth = max(24, min(140, vbWidth * baseScale * transform.zoomScale))
                            VStack(alignment: .leading, spacing: 2) {
                                Rectangle()
                                    .fill(AnatomorfTheme.inkPrimary(for: colorScheme))
                                    .frame(width: pixelWidth, height: 2.5)
                                Text(String(format: "%.0f µm", um))
                                    .font(AnatomorfTheme.dataFont(size: 10, weight: .semibold))
                                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                            }
                            .padding(.horizontal, 8)
                            .padding(.vertical, 5)
                            .background(AnatomorfTheme.lightboxSurface(for: colorScheme).opacity(0.90), in: RoundedRectangle(cornerRadius: 6))
                            .overlay(RoundedRectangle(cornerRadius: 6).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                        }
                    }
                    .padding(14)
                    .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .bottomLeading)
                    .dynamicTypeSize(...DynamicTypeSize.xLarge)
                    .allowsHitTesting(false)
                }

                // Study Mode bilingual callout plates (Clinical Lightbox style: white or #132232 selected)
                if !placedLabels.isEmpty {
                    ForEach(placedLabels) { lbl in
                        let isSelected = lbl.structureId == selectedStructureId
                        Button {
                            if let el = compiled.elementsById[lbl.id] {
                                onHitStructure(
                                    HitCandidate(
                                        elementId: el.element.id,
                                        structureId: el.element.structureId,
                                        side: el.element.side,
                                        zIndex: el.element.zIndex,
                                        isDirectFillHit: true,
                                        distanceToAnchor: 0,
                                        boundingArea: el.exactBounds.area
                                    )
                                )
                            }
                        } label: {
                            VStack(alignment: .leading, spacing: 1) {
                                Text(lbl.primaryText)
                                    .font(.system(size: 11, weight: .semibold))
                                    .foregroundStyle(isSelected ? Color.white : AnatomorfTheme.inkPrimary(for: colorScheme))
                                    .lineLimit(1)
                                if let sec = lbl.secondaryText {
                                    Text(sec)
                                        .font(.system(size: 10, weight: .regular, design: .serif).italic())
                                        .foregroundStyle(isSelected ? Color(hex: "#B8CEE4") : AnatomorfTheme.inkSecondary(for: colorScheme))
                                        .lineLimit(1)
                                }
                            }
                            .padding(.horizontal, 8)
                            .padding(.vertical, 4)
                            .background(
                                isSelected
                                    ? AnatomorfTheme.railBackground(for: colorScheme)
                                    : AnatomorfTheme.lightboxSurface(for: colorScheme),
                                in: RoundedRectangle(cornerRadius: 6)
                            )
                            .overlay(
                                RoundedRectangle(cornerRadius: 6)
                                    .stroke(
                                        isSelected
                                            ? AnatomorfTheme.railBackground(for: colorScheme)
                                            : AnatomorfTheme.hairlineRule(for: colorScheme),
                                        lineWidth: 1
                                    )
                            )
                        }
                        .buttonStyle(.plain)
                        .dynamicTypeSize(.large)
                        .position(x: lbl.labelCenterViewPoint.x, y: lbl.labelCenterViewPoint.y)
                    }
                }

                // Floating Clinical Zoom Cluster (+ / - / tabular scale readout)
                VStack(spacing: 0) {
                    Button {
                        adjustZoom(factor: 1.35, viewportSize: viewportSize)
                    } label: {
                        Image(systemName: "plus")
                            .font(.system(size: 14, weight: .semibold))
                            .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                            .frame(width: 42, height: 36)
                    }
                    .accessibilityLabel("Přiblížit ilustraci")

                    Rectangle()
                        .fill(AnatomorfTheme.hairlineRule(for: colorScheme))
                        .frame(width: 42, height: 1)

                    Button {
                        adjustZoom(factor: 1.0 / 1.35, viewportSize: viewportSize)
                    } label: {
                        Image(systemName: "minus")
                            .font(.system(size: 14, weight: .semibold))
                            .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                            .frame(width: 42, height: 36)
                    }
                    .accessibilityLabel("Oddálit ilustraci")

                    Rectangle()
                        .fill(AnatomorfTheme.hairlineRule(for: colorScheme))
                        .frame(width: 42, height: 1)

                    Button {
                        if reduceMotion {
                            transform.reset()
                        } else {
                            withAnimation(.easeOut(duration: 0.2)) { transform.reset() }
                        }
                    } label: {
                        Text(String(format: "%.1f×", transform.zoomScale))
                            .font(.system(size: 10.5, weight: .semibold, design: .monospaced).monospacedDigit())
                            .lineLimit(1)
                            .foregroundStyle(transform.zoomScale > 1.05 ? AnatomorfTheme.primary(for: colorScheme) : AnatomorfTheme.inkSecondary(for: colorScheme))
                            .frame(width: 42, height: 34)
                    }
                    .accessibilityLabel("Obnovit výchozí přiblížení")
                }
                .frame(width: 42)
                .dynamicTypeSize(.large)
                .buttonStyle(.plain)
                .background(AnatomorfTheme.lightboxSurface(for: colorScheme), in: RoundedRectangle(cornerRadius: 10))
                .overlay(RoundedRectangle(cornerRadius: 10).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                .shadow(color: Color(hex: "#0F1D2B").opacity(0.08), radius: 10, x: 0, y: 4)
                .padding(14)
            }
            .accessibilityElement(children: .contain)
            .accessibilityLabel(isQuizMode ? "Interaktivní anatomická ilustrace – klepnutím vyber hledanou strukturu" : compiled.illustration.titleCs)
            .confirmationDialog(
                "Kterou strukturu jsi chtěl(a) vybrat?",
                isPresented: $showAmbiguousPicker,
                titleVisibility: .visible
            ) {
                ForEach(ambiguousCandidates, id: \.elementId) { candidate in
                    let label: String = {
                        if isQuizMode {
                            let sideLabel = candidate.side == .midline ? "" : " (\(candidate.side.czechShort))"
                            return "Přiblížit a vybrat oblast\(sideLabel)"
                        } else if let s = structuresById[candidate.structureId] {
                            return "\(s.names.cs) – \(s.names.la)"
                        }
                        return candidate.structureId
                    }()
                    Button(label) {
                        if isQuizMode {
                            if let el = compiled.elementsById[candidate.elementId] {
                                transform.focus(on: el.exactBounds, viewBox: compiled.illustration.viewBox, targetZoom: max(2.8, transform.zoomScale * 1.6))
                            }
                        } else {
                            onHitStructure(candidate)
                        }
                    }
                }
                Button("Zrušit", role: .cancel) {}
            } message: {
                Text(isQuizMode ? "Struktury se v tomto oddálení překrývají. Přibliž ilustraci pro přesný výběr." : "Na tomto místě se překrývá více struktur.")
            }
        }
    }

    private func handleTap(at viewPoint: Point2D, viewportSize: Size2D) {
        let outcome = HitTestEngine.hitTest(
            viewPoint: viewPoint,
            viewportSize: viewportSize,
            transform: transform,
            in: compiled,
            activeLayer: activeLayer
        )
        switch outcome {
        case .miss:
            break
        case .hit(let candidate):
            onHitStructure(candidate)
        case .ambiguous(let candidates):
            ambiguousCandidates = candidates
            showAmbiguousPicker = true
        }
    }

    private func adjustZoom(factor: Double, viewportSize: Size2D) {
        let center = Point2D(x: viewportSize.width * 0.5, y: viewportSize.height * 0.5)
        let action = {
            transform.zoom(
                to: transform.zoomScale * factor,
                aroundViewPoint: center,
                viewBox: compiled.illustration.viewBox,
                viewportSize: viewportSize
            )
        }
        if reduceMotion { action() } else { withAnimation(.easeOut(duration: 0.2)) { action() } }
    }
}
