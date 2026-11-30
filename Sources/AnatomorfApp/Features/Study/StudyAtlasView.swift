import AnatomorfCore
import SwiftUI

public struct StudyAtlasView: View {
    @Bindable public var store: AnatomorfStore
    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.horizontalSizeClass) private var hSizeClass
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    @State private var showDictionary: Bool = false
    @State private var showPhoneDetailSheet: Bool = false

    public init(store: AnatomorfStore) {
        self.store = store
    }

    private var availablePlates: [IllustrationRepository.IllustrationIndexItem] {
        store.illustrationRepository.metadata(for: store.studyState.activeModule)
    }

    private var compiledIllustration: CompiledIllustration? {
        try? store.illustrationRepository.loadCompiled(id: store.studyState.activeIllustrationId)
    }

    private var selectedStructure: AnatomicalStructure? {
        guard let id = store.studyState.selectedStructureId else { return nil }
        return store.catalog.structure(id: id)
    }

    public var body: some View {
        Group {
            if hSizeClass == .regular {
                HStack(spacing: 0) {
                    atlasMainColumn
                        .frame(maxWidth: .infinity, maxHeight: .infinity)
                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(width: 1)
                    sideDetailPanel
                        .frame(width: dynamicTypeSize.isAccessibilitySize ? 390 : 328)
                        .background(AnatomorfTheme.lightboxSurface(for: colorScheme))
                }
                .toolbar(.hidden, for: .navigationBar)
            } else {
                atlasMainColumn
                    .navigationTitle("Atlas")
                    .navigationBarTitleDisplayMode(.inline)
                    .toolbar {
                        ToolbarItem(placement: .topBarLeading) {
                            Menu {
                                Picker("Popisky", selection: $store.studyState.labelDisplayMode) {
                                    ForEach(LabelDisplayMode.allCases) { mode in
                                        Text(mode.czechName).tag(mode)
                                    }
                                }
                                Toggle("Mapa znalostí", isOn: $store.studyState.showKnowledgeOverlay)
                            } label: {
                                Label("Zobrazení", systemImage: "tag")
                            }
                        }
                        ToolbarItem(placement: .topBarTrailing) {
                            Button {
                                showDictionary = true
                            } label: {
                                Label("Slovník", systemImage: "magnifyingglass")
                            }
                        }
                    }
                    .sheet(isPresented: $showPhoneDetailSheet) {
                        if let structure = selectedStructure {
                            NavigationStack {
                                StructureDetailContentView(
                                    store: store,
                                    structure: structure,
                                    onSelectRelated: { relatedId in
                                        store.openInAtlas(structureId: relatedId)
                                    },
                                    onPracticeRegion: {
                                        showPhoneDetailSheet = false
                                        startPracticeFromStructure(structure)
                                    }
                                )
                                .navigationTitle(structure.names.cs)
                                .navigationBarTitleDisplayMode(.inline)
                                .toolbar {
                                    ToolbarItem(placement: .confirmationAction) {
                                        Button("Zavřít") { showPhoneDetailSheet = false }
                                    }
                                }
                            }
                            .presentationDetents([.medium, .large])
                        }
                    }
            }
        }
        .sheet(isPresented: $showDictionary) {
            DictionaryView(store: store) { chosenId in
                showDictionary = false
                store.openInAtlas(structureId: chosenId)
                if hSizeClass != .regular {
                    showPhoneDetailSheet = true
                }
            }
        }
        .onAppear {
            store.beginStudyTracking()
        }
        .onDisappear {
            store.endStudyTracking()
        }
    }

    private var atlasMainColumn: some View {
        VStack(spacing: 0) {
            if hSizeClass == .regular {
                ipadAtlasToolbar
                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
            } else {
                // Compact dark cobalt-slate domain + system strip on iPhone
                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 6) {
                        Button {
                            let next: EducationalDomain = (store.activeDomain == .anatomy) ? .microbiology : .anatomy
                            store.selectDomain(next)
                        } label: {
                            HStack(spacing: 4) {
                                Image(systemName: store.activeDomain.sfSymbol)
                                    .font(.caption2.weight(.bold))
                                Text(store.activeDomain.czechName)
                                    .font(.caption.weight(.bold))
                                Image(systemName: "arrow.left.arrow.right")
                                    .font(.system(size: 9, weight: .bold))
                            }
                            .foregroundStyle(.white)
                            .padding(.horizontal, 10)
                            .padding(.vertical, 6)
                            .background(Color.white.opacity(0.16), in: Capsule())
                        }
                        .buttonStyle(.plain)

                        ForEach(AnatomicalModuleID.modules(for: store.activeDomain)) { mod in
                            let selected = store.studyState.activeModule == mod
                            Button {
                                store.openModuleInAtlas(mod)
                            } label: {
                                HStack(spacing: 6) {
                                    Circle().fill(mod.accentColor).frame(width: 7, height: 7)
                                    Text(mod.czechName)
                                        .font(.caption.weight(selected ? .bold : .medium))
                                        .foregroundStyle(selected ? .white : AnatomorfTheme.railMuted)
                                }
                                .padding(.horizontal, 11)
                                .padding(.vertical, 6)
                                .background(
                                    selected ? AnatomorfTheme.prussianCobalt : AnatomorfTheme.railElevated(for: colorScheme),
                                    in: Capsule()
                                )
                            }
                            .buttonStyle(.plain)
                        }
                    }
                    .padding(.horizontal, 12)
                    .padding(.vertical, 8)
                }
                .background(AnatomorfTheme.railBackground(for: colorScheme))
            }

            // Interactive Clinical Lightbox Canvas
            ZStack(alignment: .bottomLeading) {
                if let compiled = compiledIllustration {
                    InteractiveIllustrationView(
                        compiled: compiled,
                        activeLayer: store.studyState.activeLayer,
                        structuresById: store.catalog.structuresById,
                        visualStateProvider: { element in
                            if element.structureId == store.studyState.selectedStructureId {
                                return .selectedStudy
                            }
                            if store.studyState.showKnowledgeOverlay {
                                let m = MasteryEvaluator.evaluate(store.progressByStructure[element.structureId])
                                return .knowledgeOverlay(m)
                            }
                            return .normal
                        },
                        labelDisplayMode: store.studyState.labelDisplayMode,
                        selectedStructureId: store.studyState.selectedStructureId,
                        isQuizMode: false,
                        rasterImage: store.rasterImage(for: compiled.illustration),
                        transform: $store.studyState.viewportTransform,
                        onHitStructure: { candidate in
                            store.studyState.selectedStructureId = candidate.structureId
                            FeedbackManager.shared.playSelection(haptics: store.settings.hapticsEnabled)
                            if hSizeClass != .regular {
                                showPhoneDetailSheet = true
                            }
                        }
                    )
                }

                if store.studyState.showKnowledgeOverlay {
                    knowledgeLegendBar
                        .padding(14)
                }
            }

            Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

            PerspectiveControlsBar(
                availablePlates: availablePlates,
                activeIllustrationId: $store.studyState.activeIllustrationId,
                activeLayer: $store.studyState.activeLayer,
                onResetOverview: {
                    if let overview = availablePlates.first(where: { $0.regionId == .wholeBody }) {
                        store.studyState.activeIllustrationId = overview.id
                        store.studyState.activeLayer = overview.defaultLayer
                        store.studyState.viewportTransform.reset()
                    }
                }
            )

            if store.studyState.activeModule.domain == .microbiology {
                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                microbiologyModuleItemsStrip
            }

            if hSizeClass != .regular, let structure = selectedStructure {
                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                Button {
                    showPhoneDetailSheet = true
                } label: {
                    HStack {
                        VStack(alignment: .leading, spacing: 2) {
                            Text(structure.names.cs)
                                .font(.subheadline.bold())
                                .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                            Text(structure.names.la)
                                .font(AnatomorfTheme.latinFont(size: 12.5))
                                .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                        }
                        Spacer()
                        Label("Detail", systemImage: "chevron.up")
                            .font(.caption.weight(.semibold))
                            .foregroundStyle(AnatomorfTheme.primary(for: colorScheme))
                    }
                    .padding(.horizontal, 16)
                    .padding(.vertical, 10)
                    .background(AnatomorfTheme.lightboxSurface(for: colorScheme))
                }
                .buttonStyle(.plain)
            }
        }
    }

    private var ipadAtlasToolbar: some View {
        let plateTitle = compiledIllustration?.illustration.titleCs ?? store.studyState.activeModule.czechName
        let toolbarControls = Group {
            Menu {
                Picker("Popisky", selection: $store.studyState.labelDisplayMode) {
                    ForEach(LabelDisplayMode.allCases) { mode in
                        Text(mode.czechName).tag(mode)
                    }
                }
            } label: {
                Text("Popisky: \(store.studyState.labelDisplayMode.czechName)")
                    .font(.caption.weight(.semibold))
                    .lineLimit(1)
                    .fixedSize()
                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                    .padding(.horizontal, 10)
                    .padding(.vertical, 6)
                    .background(AnatomorfTheme.lightboxSurface(for: colorScheme), in: RoundedRectangle(cornerRadius: 7))
                    .overlay(RoundedRectangle(cornerRadius: 7).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
            }

            Button {
                store.studyState.showKnowledgeOverlay.toggle()
            } label: {
                Text("Znalosti")
                    .font(.caption.weight(.semibold))
                    .lineLimit(1)
                    .fixedSize()
                    .foregroundStyle(store.studyState.showKnowledgeOverlay ? Color.white : AnatomorfTheme.inkPrimary(for: colorScheme))
                    .padding(.horizontal, 10)
                    .padding(.vertical, 6)
                    .background(
                        store.studyState.showKnowledgeOverlay
                            ? AnatomorfTheme.railBackground(for: colorScheme)
                            : AnatomorfTheme.lightboxSurface(for: colorScheme),
                        in: RoundedRectangle(cornerRadius: 7)
                    )
                    .overlay(RoundedRectangle(cornerRadius: 7).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
            }
            .buttonStyle(.plain)

            Button {
                showDictionary = true
            } label: {
                Label("Slovník", systemImage: "magnifyingglass")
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
        }

        return Group {
            if dynamicTypeSize.isAccessibilitySize {
                VStack(alignment: .leading, spacing: 8) {
                    HStack(spacing: 8) {
                        SidebarToggleButton(store: store)
                        Text(plateTitle)
                            .font(.subheadline.weight(.bold))
                            .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                            .fixedSize(horizontal: false, vertical: true)
                        Spacer(minLength: 4)
                        Text(String(format: "%.1f×", store.studyState.viewportTransform.zoomScale))
                            .font(AnatomorfTheme.dataFont(size: 11))
                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                            .fixedSize()
                    }
                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: 8) {
                            toolbarControls
                        }
                    }
                }
                .padding(.horizontal, 16)
                .padding(.vertical, 8)
                .dynamicTypeSize(...DynamicTypeSize.accessibility2)
            } else {
                HStack(spacing: 8) {
                    SidebarToggleButton(store: store)
                    Text(plateTitle)
                        .font(.subheadline.weight(.bold))
                        .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                        .lineLimit(1)
                        .minimumScaleFactor(0.85)
                    Text(String(format: "%.1f×", store.studyState.viewportTransform.zoomScale))
                        .font(AnatomorfTheme.dataFont(size: 11))
                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                        .fixedSize()
                    Spacer(minLength: 4)
                    toolbarControls
                }
                .padding(.horizontal, 16)
                .frame(minHeight: 52)
            }
        }
        .background(AnatomorfTheme.alabasterGround(for: colorScheme))
    }

    private var knowledgeLegendBar: some View {
        ClinicalFlowLayout(horizontalSpacing: 10, verticalSpacing: 6) {
            ForEach(MasteryLevel.allCases) { level in
                HStack(spacing: 4) {
                    Circle().fill(level.badgeColor).frame(width: 8, height: 8)
                    Text(level.czechName)
                        .font(.caption2.weight(.medium))
                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                }
            }
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 8)
        .background(AnatomorfTheme.lightboxSurface(for: colorScheme), in: RoundedRectangle(cornerRadius: 12))
        .overlay(RoundedRectangle(cornerRadius: 12).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
        .shadow(color: Color(hex: "#0F1D2B").opacity(0.08), radius: 8, x: 0, y: 3)
        .dynamicTypeSize(...DynamicTypeSize.accessibility2)
    }

    private var sideDetailPanel: some View {
        Group {
            if let structure = selectedStructure {
                StructureDetailContentView(
                    store: store,
                    structure: structure,
                    onSelectRelated: { relatedId in
                        store.openInAtlas(structureId: relatedId)
                    },
                    onPracticeRegion: {
                        startPracticeFromStructure(structure)
                    }
                )
            } else {
                ContentUnavailableView(
                    "Vyber strukturu v atlasu",
                    systemImage: "hand.tap",
                    description: Text("Klepni na libovolnou kost, orgán, sval, cévu nebo nerv a zobrazí se podrobný popis s latinským názvoslovím.")
                )
            }
        }
    }

    private var microbiologyModuleItemsStrip: some View {
        let items = store.catalog.structuresByModule[store.studyState.activeModule] ?? []
        return ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 6) {
                Text("Položky (\(items.count))")
                    .font(AnatomorfTheme.dataFont(size: 10.5, weight: .semibold))
                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                    .padding(.trailing, 2)

                ForEach(items) { item in
                    let isSelected = store.studyState.selectedStructureId == item.id
                    Button {
                        store.openInAtlas(structureId: item.id)
                        if hSizeClass != .regular {
                            showPhoneDetailSheet = true
                        }
                    } label: {
                        HStack(spacing: 5) {
                            if item.processStages != nil {
                                Image(systemName: "arrow.triangle.2.circlepath")
                                    .font(.system(size: 9.5, weight: .semibold))
                            } else if item.organismProfile != nil {
                                Image(systemName: "microbe")
                                    .font(.system(size: 9.5, weight: .semibold))
                            }
                            Text(item.names.cs)
                                .font(.caption2.weight(isSelected ? .bold : .medium))
                                .lineLimit(1)
                        }
                        .foregroundStyle(isSelected ? Color.white : AnatomorfTheme.inkPrimary(for: colorScheme))
                        .padding(.horizontal, 10)
                        .padding(.vertical, 5)
                        .background(
                            isSelected ? AnatomorfTheme.primary(for: colorScheme) : AnatomorfTheme.lightboxSurface(for: colorScheme),
                            in: Capsule()
                        )
                        .overlay(
                            Capsule().stroke(
                                isSelected ? AnatomorfTheme.primary(for: colorScheme) : AnatomorfTheme.hairlineRule(for: colorScheme),
                                lineWidth: 1
                            )
                        )
                    }
                    .buttonStyle(.plain)
                }
            }
            .padding(.horizontal, 14)
            .padding(.vertical, 7)
        }
        .background(AnatomorfTheme.alabasterGround(for: colorScheme))
    }

    private func startPracticeFromStructure(_ structure: AnatomicalStructure) {
        let mod = store.studyState.activeModule
        let cfg = QuizConfiguration(
            modules: [mod],
            regionFilter: mod.domain == .anatomy ? structure.regionIds.first : nil,
            difficultyFilter: .all,
            mode: .tenQuestions,
            terminology: store.settings.terminology,
            questionTypes: mod.supportedQuestionTypes
        )
        store.startQuiz(configuration: cfg)
    }
}

public struct StructureDetailContentView: View {
    @Bindable public var store: AnatomorfStore
    public let structure: AnatomicalStructure
    public let onSelectRelated: (String) -> Void
    public let onPracticeRegion: () -> Void

    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    public var body: some View {
        let progress = store.progressByStructure[structure.id]
        let mastery = MasteryEvaluator.evaluate(progress)
        let bookmarked = store.isBookmarked(structure.id)
        let related = store.catalog.relatedStructures(for: structure)
        let children = store.catalog.childStructures(for: structure)

        ScrollView {
            VStack(alignment: .leading, spacing: 0) {
                // Header Dossier
                VStack(alignment: .leading, spacing: 6) {
                    Text(structure.names.cs)
                        .font(.title2.weight(.bold))
                        .tracking(-0.4)
                        .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                        .fixedSize(horizontal: false, vertical: true)

                    if !structure.names.la.isEmpty {
                        Text(structure.names.la)
                            .font(AnatomorfTheme.latinFont(size: 16.5, weight: .medium))
                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                            .fixedSize(horizontal: false, vertical: true)
                    }

                    Text("Anglicky: \(structure.names.en)")
                        .font(.caption)
                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                        .fixedSize(horizontal: false, vertical: true)

                    FlowMetaBadges(structure: structure, mastery: mastery)
                        .padding(.top, 6)

                    AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 8) {
                        Button {
                            onPracticeRegion()
                        } label: {
                            Text(structure.domain == .anatomy ? "Procvičit oblast" : "Procvičit modul")
                                .frame(maxWidth: .infinity)
                        }
                        .buttonStyle(ClinicalPrimaryButtonStyle())

                        Button {
                            store.toggleBookmark(for: structure.id)
                        } label: {
                            Text(bookmarked ? "Uloženo" : "Uložit")
                                .frame(maxWidth: dynamicTypeSize.isAccessibilitySize ? .infinity : nil)
                        }
                        .buttonStyle(ClinicalSecondaryButtonStyle())
                    }
                    .padding(.top, 8)

                    if !store.catalog.microscopeChains(for: structure.id).isEmpty {
                        Button {
                            store.openInMicroscope(structureId: structure.id)
                        } label: {
                            Label("Prozkoumat pod mikroskopem", systemImage: "scope")
                                .frame(maxWidth: .infinity)
                        }
                        .buttonStyle(ClinicalSecondaryButtonStyle())
                        .padding(.top, 4)
                    }
                }
                .padding(20)

                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

                // Descriptions
                VStack(alignment: .leading, spacing: 16) {
                    detailSection(title: "Popis", body: structure.description.cs)
                    detailSection(title: "Funkce", body: structure.function.cs)
                    detailSection(title: structure.domain == .anatomy ? "Uložení" : "Výskyt a lokalizace", body: structure.location.cs)
                }
                .padding(20)

                if let profile = structure.organismProfile {
                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                    OrganismProfileLedgerView(profile: profile)
                        .padding(20)
                }

                if let stages = structure.processStages, !stages.isEmpty {
                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                    ProcessStageExplorerView(stages: stages, accent: structure.primaryModule.accentColor)
                        .padding(20)
                }

                if let heads = structure.muscleHeads, !heads.isEmpty {
                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                    VStack(alignment: .leading, spacing: 10) {
                        HStack {
                            Text("Hlavy a části svalu")
                                .font(.subheadline.bold())
                                .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                            Spacer()
                            Text("\(heads.count)")
                                .font(AnatomorfTheme.dataFont(size: 11.5, weight: .semibold))
                                .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                        }
                        ForEach(Array(heads.enumerated()), id: \.element.id) { idx, head in
                            VStack(alignment: .leading, spacing: 4) {
                                HStack(alignment: .firstTextBaseline, spacing: 6) {
                                    Text("\(idx + 1).")
                                        .font(AnatomorfTheme.dataFont(size: 11, weight: .semibold))
                                        .foregroundStyle(AnatomicalModuleID.muscles.accentColor)
                                    Text(head.nameCs)
                                        .font(.system(size: 13.5, weight: .semibold))
                                        .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                }
                                Text(head.nameLa)
                                    .font(AnatomorfTheme.latinFont(size: 12.5))
                                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                    .padding(.leading, 18)
                                Text(head.originCs)
                                    .font(.system(size: 12.5))
                                    .lineSpacing(2.5)
                                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                    .fixedSize(horizontal: false, vertical: true)
                                    .padding(.leading, 18)
                            }
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .padding(10)
                            .background(AnatomorfTheme.alabasterGround(for: colorScheme), in: RoundedRectangle(cornerRadius: 7))
                            .overlay(RoundedRectangle(cornerRadius: 7).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                        }
                    }
                    .padding(20)
                }

                if !children.isEmpty {
                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                    VStack(alignment: .leading, spacing: 8) {
                        Text("Podjednotky a části")
                            .font(.subheadline.bold())
                            .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                        ForEach(children) { child in
                            relationRow(child)
                        }
                    }
                    .padding(20)
                }

                if !related.isEmpty {
                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                    VStack(alignment: .leading, spacing: 8) {
                        Text("Související struktury")
                            .font(.subheadline.bold())
                            .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                        ForEach(related) { rel in
                            relationRow(rel)
                        }
                    }
                    .padding(20)
                }
            }
        }
    }

    private func detailSection(title: String, body: String) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(title)
                .font(.subheadline.bold())
                .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
            Text(body)
                .font(.callout)
                .lineSpacing(3)
                .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                .fixedSize(horizontal: false, vertical: true)
        }
    }

    private func relationRow(_ item: AnatomicalStructure) -> some View {
        Button {
            onSelectRelated(item.id)
        } label: {
            AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 4) {
                Text(item.names.cs)
                    .font(.subheadline.weight(.medium))
                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                    .multilineTextAlignment(.leading)
                    .fixedSize(horizontal: false, vertical: true)
                if !dynamicTypeSize.isAccessibilitySize { Spacer() }
                Text(item.names.la)
                    .font(AnatomorfTheme.latinFont(size: 12))
                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                    .multilineTextAlignment(.leading)
                    .fixedSize(horizontal: false, vertical: true)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.horizontal, 10)
            .padding(.vertical, 8)
            .background(AnatomorfTheme.alabasterGround(for: colorScheme), in: RoundedRectangle(cornerRadius: 7))
            .overlay(RoundedRectangle(cornerRadius: 7).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
        }
        .buttonStyle(.plain)
    }
}

private struct FlowMetaBadges: View {
    let structure: AnatomicalStructure
    let mastery: MasteryLevel
    @Environment(\.colorScheme) private var colorScheme

    var body: some View {
        ClinicalFlowLayout(horizontalSpacing: 6, verticalSpacing: 6) {
            badgePill(dot: structure.primaryModule.accentColor, text: structure.primaryModule.czechName)
            badgePill(dot: nil, text: structure.resolvedItemType.czechName)
            badgePill(dot: nil, text: structure.difficulty.czechName)
            badgePill(dot: mastery.badgeColor, text: mastery.czechName)
            if let scale = structure.scale {
                badgePill(dot: nil, text: "\(scale.category.czechName) · \(scale.approximateSizeCs)")
            } else if let reg = structure.regionIds.first {
                badgePill(dot: nil, text: reg.czechName)
            }
        }
    }

    private func badgePill(dot: Color?, text: String) -> some View {
        HStack(spacing: 5) {
            if let dot {
                Circle().fill(dot).frame(width: 7, height: 7)
            }
            Text(text)
                .font(.caption2.weight(.semibold))
                .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                .fixedSize(horizontal: false, vertical: true)
        }
        .padding(.horizontal, 9)
        .padding(.vertical, 4)
        .background(AnatomorfTheme.alabasterGround(for: colorScheme), in: Capsule())
        .overlay(Capsule().stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
    }
}

private struct OrganismProfileLedgerView: View {
    let profile: OrganismProfile
    @Environment(\.colorScheme) private var colorScheme

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Klasifikace a profil organismu")
                .font(.subheadline.bold())
                .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))

            VStack(spacing: 0) {
                row("Typ", profile.organismKindCs)
                if let g = profile.genus, !g.isEmpty { row("Rod", g, italic: true) }
                if let f = profile.family, !f.isEmpty { row("Čeleď", f, italic: true) }
                if let m = profile.morphologyCs, !m.isEmpty { row("Morfologie", m) }
                if let gr = profile.gramStainingCs, !gr.isEmpty { row("Gramovo barvení", gr) }
                if let gn = profile.genomeTypeCs, !gn.isEmpty { row("Genom", gn) }
                if let env = profile.envelopeCs, !env.isEmpty { row("Obal", env) }
                if let h = profile.typicalHabitatCs, !h.isEmpty { row("Výskyt", h) }
                if let host = profile.hostCs, !host.isEmpty { row("Hostitel", host) }
                if let t = profile.transmissionCs, !t.isEmpty { row("Přenos", t) }
                if let dev = profile.developmentalStagesCs, !dev.isEmpty { row("Vývojová stadia", dev) }
                row("Význam pro člověka", profile.humanSignificanceCs)
                if let dis = profile.associatedDiseasesCs, !dis.isEmpty { row("Související stavy", dis) }
            }
            .background(AnatomorfTheme.alabasterGround(for: colorScheme), in: RoundedRectangle(cornerRadius: 8))
            .overlay(RoundedRectangle(cornerRadius: 8).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
        }
    }

    private func row(_ label: String, _ value: String, italic: Bool = false) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            Text(label)
                .font(.caption2.weight(.semibold))
                .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
            Text(value)
                .font(italic ? AnatomorfTheme.latinFont(size: 13) : .caption)
                .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                .fixedSize(horizontal: false, vertical: true)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.horizontal, 10)
        .padding(.vertical, 7)
        .overlay(alignment: .bottom) {
            Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 0.5)
        }
    }
}

private struct ProcessStageExplorerView: View {
    let stages: [ProcessStage]
    let accent: Color

    @State private var activeIndex: Int = 0
    @Environment(\.colorScheme) private var colorScheme

    private var clampedIndex: Int {
        guard !stages.isEmpty else { return 0 }
        return max(0, min(stages.count - 1, activeIndex))
    }

    var body: some View {
        let stage = stages[clampedIndex]
        VStack(alignment: .leading, spacing: 10) {
            HStack {
                Text("Průběh procesu krok za krokem")
                    .font(.subheadline.bold())
                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                Spacer()
                Text("\(clampedIndex + 1)/\(stages.count)")
                    .font(AnatomorfTheme.dataFont(size: 11, weight: .semibold))
                    .foregroundStyle(accent)
            }

            HStack(spacing: 4) {
                ForEach(Array(stages.enumerated()), id: \.element.id) { idx, _ in
                    Button {
                        withAnimation(.easeOut(duration: 0.16)) {
                            activeIndex = idx
                        }
                    } label: {
                        Text("\(idx + 1)")
                            .font(AnatomorfTheme.dataFont(size: 11, weight: .semibold))
                            .foregroundStyle(idx == clampedIndex ? Color.white : AnatomorfTheme.inkSecondary(for: colorScheme))
                            .frame(maxWidth: .infinity)
                            .padding(.vertical, 6)
                            .background(
                                idx == clampedIndex ? accent : AnatomorfTheme.alabasterGround(for: colorScheme),
                                in: RoundedRectangle(cornerRadius: 6)
                            )
                            .overlay(
                                RoundedRectangle(cornerRadius: 6)
                                    .stroke(idx == clampedIndex ? accent : AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1)
                            )
                    }
                    .buttonStyle(.plain)
                }
            }

            VStack(alignment: .leading, spacing: 6) {
                Text(stage.titleCs)
                    .font(.subheadline.weight(.bold))
                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                if !stage.scientificTerm.isEmpty {
                    Text(stage.scientificTerm)
                        .font(AnatomorfTheme.latinFont(size: 12))
                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                }
                Text(stage.summaryCs)
                    .font(.system(size: 13.5))
                    .lineSpacing(2.5)
                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                    .fixedSize(horizontal: false, vertical: true)
            }
            .padding(12)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(AnatomorfTheme.alabasterGround(for: colorScheme), in: RoundedRectangle(cornerRadius: 8))
            .overlay(RoundedRectangle(cornerRadius: 8).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))

            AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 8) {
                Button {
                    withAnimation(.easeOut(duration: 0.16)) {
                        activeIndex = max(0, clampedIndex - 1)
                    }
                } label: {
                    Label("Předchozí", systemImage: "chevron.left")
                        .font(.caption.weight(.semibold))
                        .frame(maxWidth: .infinity)
                }
                .buttonStyle(ClinicalSecondaryButtonStyle())
                .disabled(clampedIndex == 0)

                Button {
                    withAnimation(.easeOut(duration: 0.16)) {
                        activeIndex = min(stages.count - 1, clampedIndex + 1)
                    }
                } label: {
                    HStack(spacing: 4) {
                        Text("Další krok")
                        Image(systemName: "chevron.right")
                    }
                    .font(.caption.weight(.semibold))
                    .frame(maxWidth: .infinity)
                }
                .buttonStyle(ClinicalSecondaryButtonStyle())
                .disabled(clampedIndex >= stages.count - 1)
            }
        }
    }
}
