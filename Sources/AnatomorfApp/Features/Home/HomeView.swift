import AnatomorfCore
import SwiftUI

public struct HomeView: View {
    @Bindable public var store: AnatomorfStore
    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.horizontalSizeClass) private var hSizeClass
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    @State private var configuringModules: [AnatomicalModuleID]?
    @State private var selectedMode: QuizMode = .tenQuestions
    @State private var selectedDifficulty: DifficultyFilter = .all
    @State private var selectedRegion: AnatomicalRegionID? = nil
    @State private var selectedTerminology: TerminologyMode = .czechAndLatin
    @State private var selectedInteraction: InputInteractionMode = .visualIllustration
    @State private var selectedQuestionTypes: Set<QuizQuestionType> = Set(QuizQuestionType.allCases)
    @State private var includeSideSpecific: Bool = false
    @State private var emptyPoolAlert: Bool = false
    @State private var showDictionary: Bool = false

    public init(store: AnatomorfStore) {
        self.store = store
    }

    private var activeModule: AnatomicalModuleID {
        store.studyState.activeModule
    }

    private var availablePlates: [IllustrationRepository.IllustrationIndexItem] {
        store.illustrationRepository.metadata(for: activeModule)
    }

    private var compiledIllustration: CompiledIllustration? {
        try? store.illustrationRepository.loadCompiled(id: store.studyState.activeIllustrationId)
    }

    public var body: some View {
        Group {
            if hSizeClass == .regular {
                ipadClinicalWorkbench
            } else {
                iphoneClinicalOverview
            }
        }
        .sheet(isPresented: Binding(
            get: { configuringModules != nil },
            set: { if !$0 { configuringModules = nil } }
        )) {
            if let mods = configuringModules {
                QuizConfigurationSheet(
                    modules: mods,
                    catalog: store.catalog,
                    progressByStructure: store.progressByStructure,
                    mode: $selectedMode,
                    difficulty: $selectedDifficulty,
                    region: $selectedRegion,
                    terminology: $selectedTerminology,
                    interactionMode: $selectedInteraction,
                    questionTypes: $selectedQuestionTypes,
                    includeSideSpecific: $includeSideSpecific,
                    onStart: {
                        let supported = Set(mods.flatMap(\.supportedQuestionTypes))
                        let chosenTypes = QuizQuestionType.allCases.filter { supported.contains($0) && selectedQuestionTypes.contains($0) }
                        let effectiveTypes = chosenTypes.isEmpty ? Array(supported) : chosenTypes
                        let hasAnatomy = mods.contains { $0.domain == .anatomy }
                        let config = QuizConfiguration(
                            modules: mods,
                            regionFilter: hasAnatomy ? selectedRegion : nil,
                            difficultyFilter: selectedDifficulty,
                            mode: selectedMode,
                            terminology: selectedTerminology,
                            includeSideSpecificQuestions: hasAnatomy ? includeSideSpecific : false,
                            interactionMode: selectedInteraction,
                            questionTypes: effectiveTypes
                        )
                        configuringModules = nil
                        if !store.startQuiz(configuration: config) {
                            emptyPoolAlert = true
                        }
                    },
                    onOpenStudy: {
                        let firstMod = mods.first ?? .skeletal
                        let reg = selectedRegion ?? .wholeBody
                        configuringModules = nil
                        store.openModuleInAtlas(firstMod, region: reg)
                    }
                )
            }
        }
        .sheet(isPresented: $showDictionary) {
            DictionaryView(store: store) { chosenId in
                showDictionary = false
                store.openInAtlas(structureId: chosenId)
            }
        }
        .alert("Žádné odpovídající struktury", isPresented: $emptyPoolAlert) {
            Button("OK", role: .cancel) {}
        } message: {
            Text("Pro zvolený filtr nejsou k dispozici žádné struktury. Zkus změnit oblast, obtížnost nebo uložit struktury do záložek.")
        }
        .onAppear {
            selectedDifficulty = store.settings.defaultDifficulty
            selectedTerminology = store.settings.terminology
            selectedMode = store.settings.defaultQuizMode
        }
    }

    // MARK: - iPad Clinical Lightbox Workbench (Specimen-First, Zero Lazy Card Grid)

    private var ipadClinicalWorkbench: some View {
        HStack(spacing: 0) {
            // Center Live Anatomical Lightbox
            VStack(spacing: 0) {
                lightboxToolbar
                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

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
                        }
                    )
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
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)

            Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(width: 1)

            // Right Clinical Command & Specimen Dock (widens cleanly for AX1-AX5 Dynamic Type)
            rightWorkbenchDock
                .frame(width: dynamicTypeSize.isAccessibilitySize ? 390 : 328)
                .background(AnatomorfTheme.lightboxSurface(for: colorScheme))
        }
        .toolbar(.hidden, for: .navigationBar)
    }

    private var lightboxToolbar: some View {
        let plateTitle = compiledIllustration?.illustration.titleCs ?? activeModule.czechName
        let toolbarControls = Group {
            Menu {
                Picker("Popisky", selection: $store.studyState.labelDisplayMode) {
                    ForEach(LabelDisplayMode.allCases) { mode in
                        Text(mode.czechName).tag(mode)
                    }
                }
            } label: {
                Text(shortLabelMode(store.studyState.labelDisplayMode))
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                    .lineLimit(1)
                    .fixedSize()
                    .padding(.horizontal, 9)
                    .padding(.vertical, 6)
                    .background(AnatomorfTheme.lightboxSurface(for: colorScheme), in: RoundedRectangle(cornerRadius: 7))
                    .overlay(RoundedRectangle(cornerRadius: 7).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
            }

            Button {
                store.studyState.showKnowledgeOverlay.toggle()
            } label: {
                Text("Znalosti")
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(store.studyState.showKnowledgeOverlay ? Color.white : AnatomorfTheme.inkPrimary(for: colorScheme))
                    .lineLimit(1)
                    .fixedSize()
                    .padding(.horizontal, 9)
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
                Image(systemName: "magnifyingglass")
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                    .padding(.horizontal, 9)
                    .padding(.vertical, 6)
                    .background(AnatomorfTheme.lightboxSurface(for: colorScheme), in: RoundedRectangle(cornerRadius: 7))
                    .overlay(RoundedRectangle(cornerRadius: 7).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Otevřít anatomický slovník")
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
                .padding(.horizontal, 14)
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
                .padding(.horizontal, 14)
                .frame(minHeight: 50)
            }
        }
        .background(AnatomorfTheme.alabasterGround(for: colorScheme))
    }

    private var rightWorkbenchDock: some View {
        let stats = store.overallStatistics
        let modStat = stats.moduleStatistics.first(where: { $0.moduleId == activeModule })
        let selectedStruct = store.studyState.selectedStructureId.flatMap { store.catalog.structure(id: $0) }

        return ScrollView {
            VStack(alignment: .leading, spacing: 0) {
                // Section 1: Active System & Immediate Quiz Launcher
                VStack(alignment: .leading, spacing: 12) {
                    AdaptiveAxisStack(horizontalAlignment: .firstTextBaseline, verticalAlignment: .leading, spacing: 6) {
                        HStack(alignment: .firstTextBaseline, spacing: 8) {
                            Circle()
                                .fill(activeModule.accentColor)
                                .frame(width: 9, height: 9)
                            Text(activeModule.czechName)
                                .font(.title3.weight(.bold))
                                .tracking(-0.4)
                                .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                .fixedSize(horizontal: false, vertical: true)
                        }
                        if !dynamicTypeSize.isAccessibilitySize { Spacer() }
                        if let ms = modStat {
                            Text("\(ms.masteredCount + ms.expertCount)/\(ms.availableCount)")
                                .font(AnatomorfTheme.dataFont(size: 12))
                                .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                        }
                    }

                    Text(activeModule.latinName)
                        .font(AnatomorfTheme.latinFont(size: 15))
                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                        .fixedSize(horizontal: false, vertical: true)

                    // Inline compact quiz selectors (stack cleanly at AX sizes so zero labels clip)
                    AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 8) {
                        Menu {
                            ForEach([QuizMode.tenQuestions, .twentyQuestions, .all, .endless]) { m in
                                Button(m.czechName) { selectedMode = m }
                            }
                        } label: {
                            clinicalPickerChip(title: selectedMode.czechName)
                        }

                        Menu {
                            ForEach(DifficultyFilter.allCases) { d in
                                Button(d.czechName) { selectedDifficulty = d }
                            }
                        } label: {
                            clinicalPickerChip(title: selectedDifficulty.czechName)
                        }

                        Menu {
                            ForEach(TerminologyMode.allCases) { t in
                                Button(t.czechName) { selectedTerminology = t }
                            }
                        } label: {
                            clinicalPickerChip(title: shortTerminology(selectedTerminology))
                        }
                    }

                    AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 8) {
                        Button {
                            let config = QuizConfiguration(
                                modules: [activeModule],
                                regionFilter: nil,
                                difficultyFilter: selectedDifficulty,
                                mode: selectedMode,
                                terminology: selectedTerminology,
                                questionTypes: activeModule.supportedQuestionTypes
                            )
                            if !store.startQuiz(configuration: config) {
                                emptyPoolAlert = true
                            }
                        } label: {
                            Text("Spustit kvíz")
                                .frame(maxWidth: .infinity)
                        }
                        .buttonStyle(ClinicalPrimaryButtonStyle())

                        Button {
                            openConfig(for: [activeModule], mode: selectedMode)
                        } label: {
                            if dynamicTypeSize.isAccessibilitySize {
                                Label("Podrobné nastavení", systemImage: "slider.horizontal.3")
                                    .frame(maxWidth: .infinity)
                            } else {
                                Image(systemName: "slider.horizontal.3")
                            }
                        }
                        .buttonStyle(ClinicalSecondaryButtonStyle())
                        .accessibilityLabel("Podrobné nastavení kvízu")
                    }
                }
                .padding(20)

                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

                // Section 2: Unfinished Quizzes (if any)
                if !store.unfinishedQuizzes.isEmpty {
                    VStack(alignment: .leading, spacing: 10) {
                        Text("Rozehrané kvízy")
                            .font(.subheadline.bold())
                            .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                        ForEach(store.unfinishedQuizzes) { saved in
                            AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 10) {
                                VStack(alignment: .leading, spacing: 2) {
                                    Text(saved.configuration.displayTitleCs)
                                        .font(.subheadline.weight(.semibold))
                                        .fixedSize(horizontal: false, vertical: true)
                                    Text("\(saved.configuration.mode.czechName) · \(saved.currentIndex)/\(saved.queue.count)")
                                        .font(AnatomorfTheme.dataFont(size: 11))
                                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                }
                                if !dynamicTypeSize.isAccessibilitySize { Spacer() }
                                HStack(spacing: 10) {
                                    Button("Pokračovat") {
                                        store.resumeQuiz(saved)
                                    }
                                    .buttonStyle(ClinicalPrimaryButtonStyle())
                                    Button(role: .destructive) {
                                        store.discardUnfinishedQuiz(id: saved.id)
                                    } label: {
                                        Image(systemName: "trash")
                                            .foregroundStyle(AnatomorfTheme.feedbackIncorrect)
                                    }
                                    .buttonStyle(.plain)
                                }
                            }
                            .padding(10)
                            .background(AnatomorfTheme.alabasterGround(for: colorScheme), in: RoundedRectangle(cornerRadius: 8))
                            .overlay(RoundedRectangle(cornerRadius: 8).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                        }
                    }
                    .padding(20)
                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                }

                // Section 3: Focused Practice Modes (Hairline Ledger)
                VStack(alignment: .leading, spacing: 6) {
                    let domainModules = AnatomicalModuleID.modules(for: store.activeDomain)
                    let domainCount = store.catalog.structures(in: store.activeDomain).count
                    Text("Rychlé procvičování")
                        .font(.subheadline.bold())
                        .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                        .padding(.bottom, 4)

                    quickLedgerRow(
                        title: store.activeDomain == .anatomy ? "Celá anatomie" : "Celý Mikrosvět",
                        meta: "\(domainCount)",
                        symbol: store.activeDomain.sfSymbol
                    ) {
                        openConfig(for: domainModules, mode: selectedMode)
                    }

                    quickLedgerRow(
                        title: "Virtuální mikroskop",
                        meta: "\(store.catalog.microscopeChains.count) řetězců",
                        symbol: "scope"
                    ) {
                        store.selectedTab = .microscope
                    }

                    quickLedgerRow(
                        title: "Procvičování chyb",
                        meta: store.mistakeStructureIds.isEmpty ? "Chytrý výběr" : "\(store.mistakeStructureIds.count)",
                        symbol: "arrow.triangle.2.circlepath"
                    ) {
                        openConfig(for: domainModules, mode: .mistakePractice)
                    }

                    quickLedgerRow(
                        title: "Vlastní výběr (záložky)",
                        meta: "\(stats.bookmarkedCount)",
                        symbol: "bookmark"
                    ) {
                        openConfig(for: AnatomicalModuleID.allCases, mode: .customBookmarks)
                    }
                }
                .padding(20)

                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

                // Section 4: Live Selected Specimen Dossier
                if let s = selectedStruct {
                    VStack(alignment: .leading, spacing: 8) {
                        AdaptiveAxisStack(horizontalAlignment: .firstTextBaseline, verticalAlignment: .leading, spacing: 6) {
                            VStack(alignment: .leading, spacing: 2) {
                                Text(s.names.cs)
                                    .font(.headline)
                                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                    .fixedSize(horizontal: false, vertical: true)
                                if !s.names.la.isEmpty {
                                    Text(s.names.la)
                                        .font(AnatomorfTheme.latinFont(size: 14))
                                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                        .fixedSize(horizontal: false, vertical: true)
                                }
                            }
                            if !dynamicTypeSize.isAccessibilitySize { Spacer() }
                            Button("Otevřít v atlasu") {
                                store.openInAtlas(structureId: s.id)
                            }
                            .font(.caption.weight(.semibold))
                            .foregroundStyle(AnatomorfTheme.primary(for: colorScheme))
                        }

                        if let scale = s.scale {
                            ClinicalFlowLayout(horizontalSpacing: 6, verticalSpacing: 4) {
                                Text(s.resolvedItemType.shortBadgeCs)
                                    .font(.caption2.weight(.semibold))
                                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                Text("·")
                                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                Text("\(scale.category.czechName) · \(scale.approximateSizeCs)")
                                    .font(AnatomorfTheme.dataFont(size: 10.5))
                                    .foregroundStyle(AnatomorfTheme.primary(for: colorScheme))
                            }
                        }

                        Text(s.description.cs)
                            .font(.subheadline)
                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                            .lineSpacing(3)
                            .fixedSize(horizontal: false, vertical: true)

                        if !store.catalog.microscopeChains(for: s.id).isEmpty {
                            Button {
                                store.openInMicroscope(structureId: s.id)
                            } label: {
                                Label("Prozkoumat pod mikroskopem", systemImage: "scope")
                                    .frame(maxWidth: .infinity)
                            }
                            .buttonStyle(ClinicalSecondaryButtonStyle())
                            .padding(.top, 4)
                        }

                        if let heads = s.muscleHeads, !heads.isEmpty {
                            VStack(alignment: .leading, spacing: 6) {
                                HStack {
                                    Text("Hlavy a části svalu")
                                        .font(.caption.bold())
                                        .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                    Spacer()
                                    Text("\(heads.count)")
                                        .font(AnatomorfTheme.dataFont(size: 10.5, weight: .semibold))
                                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                }
                                ForEach(Array(heads.enumerated()), id: \.element.id) { idx, head in
                                    VStack(alignment: .leading, spacing: 2) {
                                        HStack(alignment: .firstTextBaseline, spacing: 5) {
                                            Text("\(idx + 1).")
                                                .font(AnatomorfTheme.dataFont(size: 10.5, weight: .semibold))
                                                .foregroundStyle(AnatomicalModuleID.muscles.accentColor)
                                            Text(head.nameCs)
                                                .font(.caption.weight(.semibold))
                                                .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                        }
                                        Text(head.nameLa)
                                            .font(AnatomorfTheme.latinFont(size: 11.5))
                                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                            .padding(.leading, 16)
                                        Text(head.originCs)
                                            .font(.caption2)
                                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                            .fixedSize(horizontal: false, vertical: true)
                                            .padding(.leading, 16)
                                    }
                                    .frame(maxWidth: .infinity, alignment: .leading)
                                    .padding(8)
                                    .background(AnatomorfTheme.alabasterGround(for: colorScheme), in: RoundedRectangle(cornerRadius: 6))
                                    .overlay(RoundedRectangle(cornerRadius: 6).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                                }
                            }
                            .padding(.top, 6)
                        }
                    }
                    .padding(20)
                }
            }
        }
    }

    // MARK: - iPhone Clinical Overview (Hairline Ledger, Zero Bloated Bento Grid)

    private var iphoneClinicalOverview: some View {
        let stats = store.overallStatistics
        return ScrollView {
            VStack(alignment: .leading, spacing: 0) {
                // Dark Surgical Cobalt-Slate Rank Header
                VStack(alignment: .leading, spacing: 10) {
                    AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 6) {
                        VStack(alignment: .leading, spacing: 3) {
                            Text("Úroveň \(stats.rankInfo.level) · \(stats.rankInfo.fullTitleCs)")
                                .font(.headline)
                                .foregroundStyle(.white)
                                .fixedSize(horizontal: false, vertical: true)
                            Text("Zvládnuto \(stats.masteredStructuresCount) z \(stats.totalCatalogStructures) struktur")
                                .font(.caption)
                                .foregroundStyle(AnatomorfTheme.railMuted)
                                .fixedSize(horizontal: false, vertical: true)
                        }
                        if !dynamicTypeSize.isAccessibilitySize { Spacer() }
                        Text("\(stats.totalXP) XP")
                            .font(AnatomorfTheme.dataFont(size: 13, weight: .semibold))
                            .foregroundStyle(Color(hex: "#82B2EC"))
                    }

                    ProgressView(value: stats.rankInfo.progressFraction)
                        .tint(Color(hex: "#4D8EE0"))

                    AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 4) {
                        Text("Úspěšnost \(Int((stats.firstAttemptAccuracy * 100).rounded())) %")
                        if !dynamicTypeSize.isAccessibilitySize { Spacer() }
                        Text("Série \(stats.bestStreak)")
                    }
                    .font(AnatomorfTheme.dataFont(size: 11))
                    .foregroundStyle(AnatomorfTheme.railMuted)

                    // Domain Switcher (Anatomie | Mikrosvět)
                    AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 4) {
                        ForEach(EducationalDomain.allCases) { domain in
                            let isSelected = store.activeDomain == domain
                            let count = store.catalog.structures(in: domain).count
                            Button {
                                withAnimation(.easeOut(duration: 0.16)) {
                                    store.selectDomain(domain)
                                }
                            } label: {
                                HStack(spacing: 5) {
                                    Image(systemName: domain.sfSymbol)
                                        .font(.caption2.weight(.semibold))
                                    Text(domain.czechName)
                                        .font(.caption.weight(isSelected ? .bold : .medium))
                                    Text("\(count)")
                                        .font(AnatomorfTheme.dataFont(size: 10))
                                        .opacity(0.75)
                                }
                                .foregroundStyle(isSelected ? Color.white : AnatomorfTheme.railMuted)
                                .frame(maxWidth: .infinity)
                                .padding(.vertical, 8)
                                .background(
                                    isSelected ? AnatomorfTheme.prussianCobalt : Color.clear,
                                    in: RoundedRectangle(cornerRadius: 7)
                                )
                            }
                            .buttonStyle(.plain)
                        }
                    }
                    .padding(4)
                    .background(Color.black.opacity(0.24), in: RoundedRectangle(cornerRadius: 9))
                    .padding(.top, 4)
                }
                .padding(16)
                .background(AnatomorfTheme.railBackground(for: colorScheme))

                if !store.unfinishedQuizzes.isEmpty {
                    VStack(alignment: .leading, spacing: 8) {
                        Text("Rozehrané kvízy")
                            .font(.subheadline.bold())
                            .padding(.bottom, 2)
                        ForEach(store.unfinishedQuizzes) { saved in
                            AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 8) {
                                VStack(alignment: .leading, spacing: 2) {
                                    Text(saved.configuration.displayTitleCs)
                                        .font(.subheadline.bold())
                                        .fixedSize(horizontal: false, vertical: true)
                                    Text("\(saved.configuration.mode.czechName) · \(saved.currentIndex)/\(saved.queue.count)")
                                        .font(AnatomorfTheme.dataFont(size: 11))
                                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                }
                                if !dynamicTypeSize.isAccessibilitySize { Spacer() }
                                Button("Pokračovat") { store.resumeQuiz(saved) }
                                    .buttonStyle(ClinicalPrimaryButtonStyle())
                            }
                        }
                    }
                    .padding(16)
                    .background(AnatomorfTheme.lightboxSurface(for: colorScheme))
                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                }

                // Quick practice strip
                let domainModules = AnatomicalModuleID.modules(for: store.activeDomain)
                let domainCount = store.catalog.structures(in: store.activeDomain).count
                VStack(spacing: 8) {
                    Button {
                        openConfig(for: domainModules, mode: store.settings.defaultQuizMode)
                    } label: {
                        Label(
                            store.activeDomain == .anatomy
                                ? "Kvíz z celé anatomie (\(domainCount))"
                                : "Kvíz z celého Mikrosvěta (\(domainCount))",
                            systemImage: "play.fill"
                        )
                        .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(ClinicalPrimaryButtonStyle())

                    AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 8) {
                        Button {
                            openConfig(for: domainModules, mode: .mistakePractice)
                        } label: {
                            Label("Chyby", systemImage: "arrow.triangle.2.circlepath")
                                .frame(maxWidth: .infinity)
                        }
                        .buttonStyle(ClinicalSecondaryButtonStyle())

                        Button {
                            store.selectedTab = .microscope
                        } label: {
                            Label("Mikroskop", systemImage: "scope")
                                .frame(maxWidth: .infinity)
                        }
                        .buttonStyle(ClinicalSecondaryButtonStyle())

                        Button {
                            openConfig(for: AnatomicalModuleID.allCases, mode: .customBookmarks)
                        } label: {
                            Label("Záložky (\(stats.bookmarkedCount))", systemImage: "bookmark")
                                .frame(maxWidth: .infinity)
                        }
                        .buttonStyle(ClinicalSecondaryButtonStyle())
                    }
                }
                .padding(16)
                .background(AnatomorfTheme.alabasterGround(for: colorScheme))

                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

                // Hairline Indexed System Ledger
                let domainStats = stats.moduleStatistics.filter { $0.moduleId.domain == store.activeDomain }
                VStack(alignment: .leading, spacing: 0) {
                    HStack {
                        Text(store.activeDomain == .anatomy ? "Anatomické soustavy" : "Moduly Mikrosvěta")
                            .font(.headline)
                        Spacer()
                        if !dynamicTypeSize.isAccessibilitySize {
                            Text("Položek")
                                .font(AnatomorfTheme.dataFont(size: 11))
                                .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                        }
                    }
                    .padding(.horizontal, 16)
                    .padding(.vertical, 12)
                    .background(AnatomorfTheme.alabasterGround(for: colorScheme))

                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

                    ForEach(domainStats) { modStat in
                        let mod = modStat.moduleId
                        VStack(spacing: 0) {
                            AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 10) {
                                HStack(spacing: 12) {
                                    Circle()
                                        .fill(mod.accentColor)
                                        .frame(width: 10, height: 10)
                                    VStack(alignment: .leading, spacing: 2) {
                                        Text(mod.czechName)
                                            .font(.subheadline.bold())
                                            .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                            .fixedSize(horizontal: false, vertical: true)
                                        Text(mod.latinName)
                                            .font(AnatomorfTheme.latinFont(size: 12.5))
                                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                            .fixedSize(horizontal: false, vertical: true)
                                    }
                                    Spacer()
                                    Text("\(modStat.availableCount)")
                                        .font(AnatomorfTheme.dataFont(size: 12))
                                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                }

                                HStack(spacing: 8) {
                                    Button("Kvíz") {
                                        openConfig(for: [mod], mode: store.settings.defaultQuizMode)
                                    }
                                    .font(.caption.weight(.semibold))
                                    .foregroundStyle(.white)
                                    .padding(.horizontal, 12)
                                    .padding(.vertical, 7)
                                    .background(AnatomorfTheme.primary(for: colorScheme), in: RoundedRectangle(cornerRadius: 6))

                                    Button("Atlas") {
                                        store.openModuleInAtlas(mod)
                                    }
                                    .font(.caption.weight(.semibold))
                                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                    .padding(.horizontal, 10)
                                    .padding(.vertical, 7)
                                    .background(AnatomorfTheme.alabasterGround(for: colorScheme), in: RoundedRectangle(cornerRadius: 6))
                                    .overlay(RoundedRectangle(cornerRadius: 6).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                                }
                            }
                            .buttonStyle(.plain)
                            .padding(.horizontal, 16)
                            .padding(.vertical, 12)
                            .background(AnatomorfTheme.lightboxSurface(for: colorScheme))

                            Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                        }
                    }
                }
            }
        }
        .background(AnatomorfTheme.alabasterGround(for: colorScheme))
        .navigationTitle("Anatomorf")
        .navigationBarTitleDisplayMode(.inline)
    }

    // MARK: - Helpers

    private func clinicalPickerChip(title: String) -> some View {
        HStack(spacing: 4) {
            Text(title)
                .font(.caption.weight(.semibold))
                .lineLimit(dynamicTypeSize.isAccessibilitySize ? 2 : 1)
                .multilineTextAlignment(.leading)
            if dynamicTypeSize.isAccessibilitySize { Spacer() }
            Image(systemName: "chevron.down")
                .font(.caption2.weight(.bold))
        }
        .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
        .padding(.horizontal, 9)
        .padding(.vertical, 7)
        .frame(maxWidth: .infinity)
        .background(AnatomorfTheme.alabasterGround(for: colorScheme), in: RoundedRectangle(cornerRadius: 7))
        .overlay(RoundedRectangle(cornerRadius: 7).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
    }

    private func quickLedgerRow(title: String, meta: String, symbol: String, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 6) {
                HStack(spacing: 10) {
                    Image(systemName: symbol)
                        .font(.caption.weight(.semibold))
                        .foregroundStyle(AnatomorfTheme.primary(for: colorScheme))
                        .frame(width: 18)
                    Text(title)
                        .font(.subheadline.weight(.medium))
                        .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                        .multilineTextAlignment(.leading)
                        .fixedSize(horizontal: false, vertical: true)
                }
                if !dynamicTypeSize.isAccessibilitySize { Spacer() }
                Text(meta)
                    .font(AnatomorfTheme.dataFont(size: 11.5))
                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.horizontal, 11)
            .padding(.vertical, 9)
            .background(AnatomorfTheme.alabasterGround(for: colorScheme), in: RoundedRectangle(cornerRadius: 7))
            .overlay(RoundedRectangle(cornerRadius: 7).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
        }
        .buttonStyle(.plain)
    }

    private func openConfig(for modules: [AnatomicalModuleID], mode: QuizMode) {
        selectedMode = mode
        selectedDifficulty = store.settings.defaultDifficulty
        selectedTerminology = store.settings.terminology
        selectedRegion = nil
        selectedInteraction = .visualIllustration
        selectedQuestionTypes = Set(modules.flatMap(\.supportedQuestionTypes))
        includeSideSpecific = (selectedDifficulty == .hard)
        configuringModules = modules
    }

    private func shortLabelMode(_ mode: LabelDisplayMode) -> String {
        switch mode {
        case .none: return "Bez"
        case .czech: return "ČJ"
        case .latin: return "LA"
        case .czechAndLatin: return "ČJ + LA"
        }
    }

    private func shortTerminology(_ mode: TerminologyMode) -> String {
        switch mode {
        case .czech: return "ČJ"
        case .latin: return "Latina"
        case .czechAndLatin: return "ČJ + LA"
        case .mixed: return "Mix"
        case .english: return "EN"
        }
    }
}

private struct QuizConfigurationSheet: View {
    let modules: [AnatomicalModuleID]
    let catalog: AnatomyCatalog
    let progressByStructure: [String: StructureProgress]

    @Binding var mode: QuizMode
    @Binding var difficulty: DifficultyFilter
    @Binding var region: AnatomicalRegionID?
    @Binding var terminology: TerminologyMode
    @Binding var interactionMode: InputInteractionMode
    @Binding var questionTypes: Set<QuizQuestionType>
    @Binding var includeSideSpecific: Bool

    let onStart: () -> Void
    let onOpenStudy: () -> Void
    @Environment(\.dismiss) private var dismiss

    private var hasAnatomyModules: Bool {
        modules.contains { $0.domain == .anatomy }
    }

    private func questionTypeSubtitle(_ type: QuizQuestionType) -> String {
        switch type {
        case .identifyStructure: return "Klepni na hledanou strukturu přímo na ilustraci."
        case .recognizeStructure: return "Vyber správný název zobrazené struktury či organismu ze 4 možností."
        case .orderProcess: return "Seřaď fáze biologického procesu do správného pořadí."
        case .matchFunction: return "Urči strukturu nebo organismus podle jeho funkce."
        }
    }

    private var supportedQuestionTypes: [QuizQuestionType] {
        let supportedSet = Set(modules.flatMap(\.supportedQuestionTypes))
        return QuizQuestionType.allCases.filter { supportedSet.contains($0) }
    }

    private var eligibleCount: Int {
        let chosen = supportedQuestionTypes.filter { questionTypes.contains($0) }
        let cfg = QuizConfiguration(
            modules: modules,
            regionFilter: hasAnatomyModules ? region : nil,
            difficultyFilter: difficulty,
            mode: mode,
            terminology: terminology,
            includeSideSpecificQuestions: hasAnatomyModules ? includeSideSpecific : false,
            interactionMode: interactionMode,
            questionTypes: chosen.isEmpty ? supportedQuestionTypes : chosen
        )
        return QuizQuestionGenerator.eligibleStructures(
            for: cfg,
            catalog: catalog,
            progressByStructure: progressByStructure
        ).count
    }

    var body: some View {
        NavigationStack {
            Form {
                Section("Režim kvízu") {
                    Picker("Režim", selection: $mode) {
                        ForEach(QuizMode.allCases) { m in
                            Text(m.czechName).tag(m)
                        }
                    }
                    Text(mode.subtitleCs)
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }

                if supportedQuestionTypes.count > 1 {
                    Section("Typy otázek") {
                        ForEach(supportedQuestionTypes) { qType in
                            let isOn = Binding<Bool>(
                                get: { questionTypes.contains(qType) },
                                set: { enabled in
                                    if enabled {
                                        questionTypes.insert(qType)
                                    } else if questionTypes.intersection(supportedQuestionTypes).count > 1 {
                                        questionTypes.remove(qType)
                                    }
                                }
                            )
                            Toggle(isOn: isOn) {
                                VStack(alignment: .leading, spacing: 2) {
                                    Text(qType.czechName)
                                        .font(.subheadline)
                                    Text(questionTypeSubtitle(qType))
                                        .font(.caption)
                                        .foregroundStyle(.secondary)
                                }
                            }
                        }
                    }
                }

                Section("Filtr položek") {
                    Picker("Obtížnost", selection: $difficulty) {
                        ForEach(DifficultyFilter.allCases) { d in
                            Text(d.czechName).tag(d)
                        }
                    }
                    .onChange(of: difficulty) { _, newValue in
                        if newValue == .hard && hasAnatomyModules { includeSideSpecific = true }
                    }

                    if hasAnatomyModules {
                        Picker("Anatomická oblast", selection: $region) {
                            Text("Celé tělo (vše)").tag(AnatomicalRegionID?.none)
                            ForEach(AnatomicalRegionID.allCases.filter {
                                $0 != .wholeBody && ![.cellular, .microbial, .histological, .molecular].contains($0)
                            }) { reg in
                                Text(reg.czechName).tag(AnatomicalRegionID?.some(reg))
                            }
                        }

                        Toggle("Rozlišovat pravou a levou stranu", isOn: $includeSideSpecific)
                    }
                }

                Section("Názvosloví a ovládání") {
                    Picker("Názvosloví otázek", selection: $terminology) {
                        ForEach(TerminologyMode.allCases) { t in
                            Text(t.czechName).tag(t)
                        }
                    }
                    Picker("Způsob výběru", selection: $interactionMode) {
                        ForEach(InputInteractionMode.allCases) { im in
                            Text(im.czechName).tag(im)
                        }
                    }
                }

                Section {
                    HStack {
                        Text("Dostupných struktur")
                        Spacer()
                        Text("\(eligibleCount)")
                            .font(AnatomorfTheme.dataFont(size: 14, weight: .semibold))
                            .foregroundStyle(eligibleCount > 0 ? Color.primary : AnatomorfTheme.feedbackIncorrect)
                    }

                    Button {
                        onStart()
                    } label: {
                        Text("Spustit kvíz")
                            .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(ClinicalPrimaryButtonStyle())
                    .disabled(eligibleCount == 0)
                    .listRowInsets(EdgeInsets(top: 6, leading: 16, bottom: 6, trailing: 16))

                    Button {
                        onOpenStudy()
                    } label: {
                        Text("Otevřít v režimu studia")
                            .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(ClinicalSecondaryButtonStyle())
                    .listRowInsets(EdgeInsets(top: 6, leading: 16, bottom: 6, trailing: 16))
                }
            }
            .navigationTitle(modules.count == 1 ? modules[0].czechName : "Nastavení kvízu")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Zavřít") { dismiss() }
                }
            }
        }
    }
}
