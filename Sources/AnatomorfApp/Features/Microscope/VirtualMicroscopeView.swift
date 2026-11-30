import AnatomorfCore
import SwiftUI

/// Multi-scale Virtual Microscope connecting macroscopic Anatomy (Orgán) down through
/// Histology (Tkáň), Cell Biology (Buňka / Organela), and Molecular Biology (Molekula).
/// Styled strictly in the Clinical Lightbox Workbench design language.
public struct VirtualMicroscopeView: View {
    @Bindable public var store: AnatomorfStore
    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.horizontalSizeClass) private var hSizeClass
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    @State private var transform = ViewportTransform()

    public init(store: AnatomorfStore) {
        self.store = store
    }

    private var chains: [VirtualMicroscopeChain] {
        store.catalog.microscopeChains
    }

    private var activeChain: VirtualMicroscopeChain? {
        if let id = store.activeMicroscopeChainId, let match = chains.first(where: { $0.id == id }) {
            return match
        }
        return chains.first
    }

    private var clampedStepIndex: Int {
        guard let chain = activeChain, !chain.steps.isEmpty else { return 0 }
        return max(0, min(chain.steps.count - 1, store.activeMicroscopeStepIndex))
    }

    private var activeStep: VirtualMicroscopeStep? {
        guard let chain = activeChain, !chain.steps.isEmpty else { return nil }
        return chain.steps[clampedStepIndex]
    }

    private var activeItem: AnatomicalStructure? {
        guard let step = activeStep else { return nil }
        return store.catalog.structure(id: step.itemId)
    }

    private var activeIllustrationId: String? {
        if let id = activeStep?.illustrationId { return id }
        if let itemId = activeStep?.itemId {
            return store.illustrationRepository.bestMetadata(for: itemId)?.id
        }
        return nil
    }

    private var compiledIllustration: CompiledIllustration? {
        guard let id = activeIllustrationId else { return nil }
        return try? store.illustrationRepository.loadCompiled(id: id)
    }

    public var body: some View {
        Group {
            if hSizeClass == .regular {
                ipadMicroscopeWorkbench
            } else {
                iphoneMicroscopeView
            }
        }
        .onChange(of: store.activeMicroscopeChainId) { _, _ in
            transform.reset()
        }
        .onChange(of: store.activeMicroscopeStepIndex) { _, _ in
            transform.reset()
        }
    }

    // MARK: - iPad Clinical Lightbox Layout

    private var ipadMicroscopeWorkbench: some View {
        HStack(spacing: 0) {
            VStack(spacing: 0) {
                microscopeToolbar
                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

                if let chain = activeChain {
                    scaleBreadcrumbStrip(chain: chain)
                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                }

                microscopeCanvas
                    .frame(maxWidth: .infinity, maxHeight: .infinity)

                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                chainSelectorStrip
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)

            Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(width: 1)

            microscopeInspector
                .frame(width: dynamicTypeSize.isAccessibilitySize ? 392 : 344)
                .background(AnatomorfTheme.lightboxSurface(for: colorScheme))
        }
        .toolbar(.hidden, for: .navigationBar)
    }

    // MARK: - iPhone Adaptive Layout

    private var iphoneMicroscopeView: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 0) {
                chainSelectorStrip
                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

                if let chain = activeChain {
                    scaleBreadcrumbStrip(chain: chain)
                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                }

                microscopeCanvas
                    .frame(height: 310)

                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                microscopeInspector
            }
        }
        .background(AnatomorfTheme.lightboxSurface(for: colorScheme))
        .navigationTitle("Virtuální mikroskop")
        .navigationBarTitleDisplayMode(.inline)
    }

    // MARK: - Subviews

    private var microscopeToolbar: some View {
        let navButtons = Group {
            Button {
                stepScale(by: -1)
            } label: {
                Label("Zpět", systemImage: "arrow.up.left")
                    .font(.caption.weight(.semibold))
                    .lineLimit(1)
                    .fixedSize()
                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                    .padding(.horizontal, 10)
                    .padding(.vertical, 6)
                    .background(AnatomorfTheme.lightboxSurface(for: colorScheme), in: RoundedRectangle(cornerRadius: 7))
                    .overlay(RoundedRectangle(cornerRadius: 7).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
            }
            .buttonStyle(.plain)
            .disabled(clampedStepIndex <= 0)
            .opacity(clampedStepIndex <= 0 ? 0.45 : 1.0)

            Button {
                stepScale(by: 1)
            } label: {
                Label("Hlouběji", systemImage: "plus.magnifyingglass")
                    .font(.caption.weight(.semibold))
                    .lineLimit(1)
                    .fixedSize()
                    .foregroundStyle(.white)
                    .padding(.horizontal, 10)
                    .padding(.vertical, 6)
                    .background(AnatomorfTheme.primary(for: colorScheme), in: RoundedRectangle(cornerRadius: 7))
            }
            .buttonStyle(.plain)
            .disabled(activeChain == nil || clampedStepIndex >= (activeChain?.steps.count ?? 1) - 1)
            .opacity((activeChain == nil || clampedStepIndex >= (activeChain?.steps.count ?? 1) - 1) ? 0.45 : 1.0)
        }

        return Group {
            if dynamicTypeSize.isAccessibilitySize {
                VStack(alignment: .leading, spacing: 8) {
                    HStack(spacing: 8) {
                        SidebarToggleButton(store: store)
                        Text(activeChain?.titleCs ?? "Virtuální mikroskop")
                            .font(.subheadline.weight(.bold))
                            .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                            .fixedSize(horizontal: false, vertical: true)
                        Spacer(minLength: 0)
                    }
                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: 8) {
                            navButtons
                            if let step = activeStep {
                                Text("\(step.scaleCategory.czechName) · \(step.approximateSizeCs)")
                                    .font(AnatomorfTheme.dataFont(size: 11))
                                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                    .fixedSize()
                            }
                        }
                    }
                }
                .padding(.horizontal, 14)
                .padding(.vertical, 8)
                .dynamicTypeSize(...DynamicTypeSize.accessibility2)
            } else {
                HStack(spacing: 8) {
                    SidebarToggleButton(store: store)
                    Text(activeChain?.titleCs ?? "Virtuální mikroskop")
                        .font(.subheadline.weight(.bold))
                        .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                        .lineLimit(1)
                    if let step = activeStep {
                        Text("\(step.scaleCategory.czechName) · \(step.approximateSizeCs)")
                            .font(AnatomorfTheme.dataFont(size: 11))
                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                            .lineLimit(1)
                    }
                    Spacer(minLength: 4)
                    navButtons
                }
                .padding(.horizontal, 14)
                .frame(minHeight: 50)
            }
        }
        .background(AnatomorfTheme.alabasterGround(for: colorScheme))
    }

    private func scaleBreadcrumbStrip(chain: VirtualMicroscopeChain) -> some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 6) {
                ForEach(Array(chain.steps.enumerated()), id: \.element.id) { idx, step in
                    let isCurrent = idx == clampedStepIndex
                    let item = store.catalog.structure(id: step.itemId)

                    Button {
                        selectStep(idx)
                    } label: {
                        HStack(spacing: 6) {
                            Text(step.scaleCategory.czechName)
                                .font(AnatomorfTheme.dataFont(size: 10, weight: .semibold))
                                .foregroundStyle(isCurrent ? Color(hex: "#B8CEE4") : AnatomorfTheme.inkSecondary(for: colorScheme))
                            Text(item?.names.cs ?? step.itemId)
                                .font(.caption.weight(.semibold))
                                .foregroundStyle(isCurrent ? Color.white : AnatomorfTheme.inkPrimary(for: colorScheme))
                                .lineLimit(1)
                            Text(step.approximateSizeCs)
                                .font(AnatomorfTheme.dataFont(size: 10))
                                .foregroundStyle(isCurrent ? Color(hex: "#82B2EC") : AnatomorfTheme.inkSecondary(for: colorScheme))
                        }
                        .padding(.horizontal, 10)
                        .padding(.vertical, 6)
                        .background(
                            isCurrent
                                ? AnatomorfTheme.railBackground(for: colorScheme)
                                : AnatomorfTheme.lightboxSurface(for: colorScheme),
                            in: Capsule()
                        )
                        .overlay(Capsule().stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                    }
                    .buttonStyle(.plain)

                    if idx < chain.steps.count - 1 {
                        Image(systemName: "chevron.right")
                            .font(.system(size: 10, weight: .semibold))
                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                    }
                }
            }
            .padding(.horizontal, 14)
            .padding(.vertical, 9)
        }
        .background(AnatomorfTheme.alabasterGround(for: colorScheme))
    }

    @ViewBuilder
    private var microscopeCanvas: some View {
        if let compiled = compiledIllustration, let step = activeStep {
            InteractiveIllustrationView(
                compiled: compiled,
                activeLayer: compiled.illustration.defaultLayer,
                structuresById: store.catalog.structuresById,
                visualStateProvider: { element in
                    element.structureId == step.itemId ? .selectedStudy : .normal
                },
                labelDisplayMode: .czechAndLatin,
                selectedStructureId: step.itemId,
                isQuizMode: false,
                rasterImage: store.rasterImage(for: compiled.illustration),
                transform: $transform,
                onHitStructure: { candidate in
                    store.openInAtlas(structureId: candidate.structureId)
                }
            )
            .id("\(compiled.illustration.id)_\(step.itemId)")
            .transition(reduceMotion ? .opacity : .opacity.combined(with: .scale(scale: 0.97)))
        } else {
            ContentUnavailableView(
                "Vyber řetězec měřítek",
                systemImage: "magnifyingglass.circle",
                description: Text("Procházej plynule od orgánů přes tkáně a buňky až k organelám a molekulám.")
            )
            .background(AnatomorfTheme.lightboxSurface(for: colorScheme))
        }
    }

    private var chainSelectorStrip: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 6) {
                ForEach(chains) { chain in
                    let isSelected = chain.id == activeChain?.id
                    Button {
                        let action = {
                            store.activeMicroscopeChainId = chain.id
                            store.activeMicroscopeStepIndex = 0
                        }
                        if reduceMotion { action() } else { withAnimation(.easeOut(duration: 0.22)) { action() } }
                    } label: {
                        Text(chain.titleCs)
                            .font(.caption.weight(.semibold))
                            .foregroundStyle(isSelected ? Color.white : AnatomorfTheme.inkSecondary(for: colorScheme))
                            .padding(.horizontal, 11)
                            .padding(.vertical, 6)
                            .background(
                                isSelected
                                    ? AnatomorfTheme.railBackground(for: colorScheme)
                                    : AnatomorfTheme.lightboxSurface(for: colorScheme),
                                in: Capsule()
                            )
                            .overlay(Capsule().stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                    }
                    .buttonStyle(.plain)
                }
            }
            .padding(.horizontal, 14)
            .padding(.vertical, 9)
        }
        .background(AnatomorfTheme.alabasterGround(for: colorScheme))
    }

    private var microscopeInspector: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 0) {
                if let chain = activeChain, let step = activeStep, let item = activeItem {
                    VStack(alignment: .leading, spacing: 8) {
                        ClinicalFlowLayout(horizontalSpacing: 8, verticalSpacing: 6) {
                            Text(step.scaleCategory.czechName)
                                .font(.caption.weight(.semibold))
                                .foregroundStyle(.white)
                                .padding(.horizontal, 8)
                                .padding(.vertical, 3)
                                .background(item.primaryModule.accentColor, in: Capsule())
                            Text(step.approximateSizeCs)
                                .font(AnatomorfTheme.dataFont(size: 11.5, weight: .semibold))
                                .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                            Text("\(clampedStepIndex + 1)/\(chain.steps.count)")
                                .font(AnatomorfTheme.dataFont(size: 11))
                                .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                        }

                        Text(item.names.cs)
                            .font(.title3.weight(.bold))
                            .tracking(-0.3)
                            .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                            .fixedSize(horizontal: false, vertical: true)

                        Text(item.names.la)
                            .font(AnatomorfTheme.latinFont(size: 15))
                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                            .fixedSize(horizontal: false, vertical: true)

                        Text(step.captionCs)
                            .font(.subheadline)
                            .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                            .lineSpacing(3)
                            .fixedSize(horizontal: false, vertical: true)
                            .padding(.top, 2)

                        Text(item.description.cs)
                            .font(.caption)
                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                            .lineSpacing(2.5)
                            .fixedSize(horizontal: false, vertical: true)

                        AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 8) {
                            Button {
                                store.openInAtlas(structureId: item.id)
                            } label: {
                                Text("Otevřít v atlasu")
                                    .frame(maxWidth: .infinity)
                            }
                            .buttonStyle(ClinicalPrimaryButtonStyle())

                            Button {
                                _ = store.startQuiz(configuration: QuizConfiguration(
                                    modules: [item.primaryModule],
                                    mode: .tenQuestions,
                                    terminology: store.settings.terminology
                                ))
                            } label: {
                                Text("Procvičit")
                                    .frame(maxWidth: dynamicTypeSize.isAccessibilitySize ? .infinity : nil)
                            }
                            .buttonStyle(ClinicalSecondaryButtonStyle())
                        }
                        .padding(.top, 6)
                    }
                    .padding(20)

                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

                    // Scale ladder inside the chain
                    VStack(alignment: .leading, spacing: 8) {
                        Text("Úrovně biologického měřítka")
                            .font(.subheadline.bold())
                            .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))

                        ForEach(Array(chain.steps.enumerated()), id: \.element.id) { idx, s in
                            let isCurrent = idx == clampedStepIndex
                            let stItem = store.catalog.structure(id: s.itemId)
                            Button {
                                selectStep(idx)
                            } label: {
                                HStack(spacing: 10) {
                                    Text("\(idx + 1)")
                                        .font(AnatomorfTheme.dataFont(size: 11, weight: .bold))
                                        .foregroundStyle(isCurrent ? .white : AnatomorfTheme.inkSecondary(for: colorScheme))
                                        .frame(width: 22, height: 22)
                                        .background(
                                            isCurrent ? AnatomorfTheme.primary(for: colorScheme) : AnatomorfTheme.subtleSurface(for: colorScheme),
                                            in: Circle()
                                        )
                                    VStack(alignment: .leading, spacing: 1) {
                                        Text(stItem?.names.cs ?? s.itemId)
                                            .font(.system(size: 13.5, weight: isCurrent ? .bold : .medium))
                                            .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                        Text("\(s.scaleCategory.czechName) · \(s.approximateSizeCs)")
                                            .font(AnatomorfTheme.dataFont(size: 10.5))
                                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                    }
                                    Spacer()
                                    if isCurrent {
                                        Image(systemName: "scope")
                                            .font(.caption.weight(.semibold))
                                            .foregroundStyle(AnatomorfTheme.primary(for: colorScheme))
                                    }
                                }
                                .padding(10)
                                .background(
                                    isCurrent ? AnatomorfTheme.alabasterGround(for: colorScheme) : Color.clear,
                                    in: RoundedRectangle(cornerRadius: 7)
                                )
                                .overlay(
                                    RoundedRectangle(cornerRadius: 7)
                                        .stroke(isCurrent ? AnatomorfTheme.primary(for: colorScheme).opacity(0.45) : AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1)
                                )
                            }
                            .buttonStyle(.plain)
                        }
                    }
                    .padding(20)

                    // Related microorganisms (separate relevant links — never conflated with cell->molecule scale!)
                    if let microIds = chain.relatedMicroorganismIds, !microIds.isEmpty {
                        let micros = microIds.compactMap { store.catalog.structure(id: $0) }
                        if !micros.isEmpty {
                            Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                            VStack(alignment: .leading, spacing: 8) {
                                Text("Související mikroorganismy")
                                    .font(.subheadline.bold())
                                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                Text("Klinicky či biologicky významné mikroorganismy vázané k tomuto orgánu (samostatná úroveň, nikoli součást lidských tkání).")
                                    .font(.caption2)
                                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                ForEach(micros) { m in
                                    Button {
                                        store.openInAtlas(structureId: m.id)
                                    } label: {
                                        HStack {
                                            Circle().fill(m.primaryModule.accentColor).frame(width: 7, height: 7)
                                            VStack(alignment: .leading, spacing: 1) {
                                                Text(m.names.cs)
                                                    .font(.system(size: 13, weight: .semibold))
                                                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                                Text(m.names.la)
                                                    .font(AnatomorfTheme.latinFont(size: 11.5))
                                                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                            }
                                            Spacer()
                                            Image(systemName: "arrow.up.right")
                                                .font(.caption2)
                                                .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                        }
                                        .padding(10)
                                        .background(AnatomorfTheme.alabasterGround(for: colorScheme), in: RoundedRectangle(cornerRadius: 7))
                                        .overlay(RoundedRectangle(cornerRadius: 7).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                                    }
                                    .buttonStyle(.plain)
                                }
                            }
                            .padding(20)
                        }
                    }
                }
            }
        }
    }

    private func stepScale(by delta: Int) {
        guard let chain = activeChain else { return }
        let next = max(0, min(chain.steps.count - 1, clampedStepIndex + delta))
        selectStep(next)
    }

    private func selectStep(_ index: Int) {
        let action = {
            store.activeMicroscopeStepIndex = index
        }
        if reduceMotion { action() } else { withAnimation(.easeOut(duration: 0.22)) { action() } }
    }
}
