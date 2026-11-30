import AnatomorfCore
import SwiftUI

public struct QuizView: View {
    @Bindable public var store: AnatomorfStore
    public let engine: QuizSessionEngine

    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.horizontalSizeClass) private var hSizeClass
    @Environment(\.verticalSizeClass) private var vSizeClass
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    @State private var transform = ViewportTransform()
    @State private var activeHint: QuizHint?
    @State private var stateTick: Int = 0
    @State private var showExitDialog: Bool = false
    @State private var interactionMode: InputInteractionMode
    @State private var autoAdvanceTask: Task<Void, Never>?
    @State private var processStageOrder: [Int] = []

    public init(store: AnatomorfStore, engine: QuizSessionEngine) {
        self.store = store
        self.engine = engine
        self._interactionMode = State(initialValue: engine.configuration.interactionMode)
    }

    private var isSideBySideLayout: Bool {
        hSizeClass == .regular || vSizeClass == .compact
    }

    private var currentQuestionType: QuizQuestionType {
        engine.currentQuestion?.questionType ?? .identifyStructure
    }

    private var currentUsesSpatialAnswer: Bool {
        engine.currentQuestion?.usesSpatialIllustrationAnswer ?? true
    }

    private var shouldShowPerspectiveBar: Bool {
        guard currentUsesSpatialAnswer else { return false }
        return interactionMode == .visualIllustration
    }

    private var availablePlates: [IllustrationRepository.IllustrationIndexItem] {
        let mod = engine.currentQuestion?.primaryModule ?? engine.configuration.modules.first ?? .skeletal
        let all = store.illustrationRepository.metadata(for: mod)
        return all.isEmpty ? store.illustrationRepository.allMetadata : all
    }

    private var compiledIllustration: CompiledIllustration? {
        try? store.illustrationRepository.loadCompiled(id: store.activeQuizIllustrationId)
    }

    public var body: some View {
        let _ = stateTick

        NavigationStack {
            Group {
                if isSideBySideLayout {
                    HStack(spacing: 0) {
                        VStack(spacing: 0) {
                            illustrationStage
                                .frame(maxWidth: .infinity, maxHeight: .infinity)
                            if shouldShowPerspectiveBar {
                                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                                PerspectiveControlsBar(
                                    availablePlates: availablePlates,
                                    activeIllustrationId: $store.activeQuizIllustrationId,
                                    activeLayer: $store.activeQuizLayer,
                                    onResetOverview: {
                                        if let overview = availablePlates.first(where: { $0.regionId == .wholeBody }) {
                                            store.activeQuizIllustrationId = overview.id
                                            store.activeQuizLayer = overview.defaultLayer
                                        }
                                    }
                                )
                            }
                        }
                        Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(width: 1)
                        controlSidePanel
                            .frame(width: hSizeClass == .regular ? (dynamicTypeSize.isAccessibilitySize ? 404 : 364) : 300)
                            .background(AnatomorfTheme.lightboxSurface(for: colorScheme))
                    }
                } else {
                    VStack(spacing: 0) {
                        if dynamicTypeSize.isAccessibilitySize {
                            ScrollView {
                                questionHeaderCard
                            }
                            .frame(maxHeight: 280)
                        } else {
                            questionHeaderCard
                        }
                        Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                        illustrationStage
                            .frame(maxWidth: .infinity, maxHeight: .infinity)
                        Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                        bottomPortraitControls
                    }
                }
            }
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button {
                        showExitDialog = true
                    } label: {
                        Label("Ukončit", systemImage: "xmark")
                    }
                }
                ToolbarItem(placement: .principal) {
                    Text(engine.configuration.displayTitleCs)
                        .font(.subheadline.bold())
                        .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                }
                ToolbarItem(placement: .topBarTrailing) {
                    if currentUsesSpatialAnswer {
                        Button {
                            interactionMode = (interactionMode == .visualIllustration) ? .accessibleList : .visualIllustration
                        } label: {
                            Image(systemName: interactionMode == .visualIllustration ? "list.bullet.rectangle" : "hand.tap")
                        }
                        .accessibilityLabel(interactionMode == .visualIllustration ? "Přepnout na přístupný seznam" : "Přepnout na interaktivní ilustraci")
                    }
                }
            }
            .confirmationDialog("Pozastavit nebo ukončit kvíz?", isPresented: $showExitDialog, titleVisibility: .visible) {
                Button("Uložit a pokračovat později") {
                    autoAdvanceTask?.cancel()
                    store.pauseAndSaveActiveQuiz()
                }
                if !engine.records.isEmpty {
                    Button("Ukončit a zobrazit výsledky") {
                        autoAdvanceTask?.cancel()
                        store.finalizeActiveQuiz()
                    }
                }
                Button("Zahodit kvíz", role: .destructive) {
                    autoAdvanceTask?.cancel()
                    store.activeQuizEngine = nil
                }
                Button("Pokračovat ve hře", role: .cancel) {}
            }
            .onAppear {
                prepareStageForCurrentQuestion()
            }
            .onDisappear {
                autoAdvanceTask?.cancel()
            }
        }
    }

    @ViewBuilder
    private var illustrationStage: some View {
        if currentQuestionType == .orderProcess {
            processOrderingStage
        } else if !currentUsesSpatialAnswer {
            multipleChoiceStage
        } else if interactionMode == .accessibleList {
            accessibleListView
        } else if let compiled = compiledIllustration {
            InteractiveIllustrationView(
                compiled: compiled,
                activeLayer: store.activeQuizLayer,
                structuresById: store.catalog.structuresById,
                visualStateProvider: { element in
                    visualState(for: element)
                },
                labelDisplayMode: .none,
                selectedStructureId: nil,
                isQuizMode: true,
                rasterImage: store.rasterImage(for: compiled.illustration),
                transform: $transform,
                onHitStructure: { candidate in
                    handleSelection(structureId: candidate.structureId, side: candidate.side)
                }
            )
        } else {
            ContentUnavailableView("Ilustrace se načítá", systemImage: "figure.stand")
        }
    }

    // MARK: - 4-Option Visual / Function Recognition Stage

    private var multipleChoiceStage: some View {
        let q = engine.currentQuestion
        let target = engine.currentStructure
        let submitted = engine.currentQuestionSubmittedRecord
        let optionIds = q?.multipleChoiceOptionIds ?? []
        let options = optionIds.compactMap { store.catalog.structure(id: $0) }

        return ScrollView {
            VStack(alignment: .leading, spacing: 14) {
                // Visual preview (highlighted target on plate without labels!) when target has geometry
                if let target, target.hasVisualGeometry, let compiled = compiledIllustration {
                    InteractiveIllustrationView(
                        compiled: compiled,
                        activeLayer: store.activeQuizLayer,
                        structuresById: store.catalog.structuresById,
                        visualStateProvider: { element in
                            if submitted != nil {
                                return visualState(for: element)
                            }
                            if element.structureId == target.id {
                                return .selectedStudy
                            }
                            return .normal
                        },
                        labelDisplayMode: .none,
                        selectedStructureId: nil,
                        isQuizMode: true,
                        rasterImage: store.rasterImage(for: compiled.illustration),
                        transform: $transform,
                        onHitStructure: { _ in }
                    )
                    .frame(height: hSizeClass == .regular ? 320 : 210)
                    .clipShape(RoundedRectangle(cornerRadius: 10))
                    .overlay(RoundedRectangle(cornerRadius: 10).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                } else if let target, let profile = target.organismProfile {
                    // Non-leaking clinical clue dossier for non-visual microbial species
                    VStack(alignment: .leading, spacing: 6) {
                        HStack {
                            Label(target.primaryModule.czechName, systemImage: target.primaryModule.sfSymbol)
                                .font(.caption.weight(.bold))
                                .foregroundStyle(target.primaryModule.accentColor)
                            Spacer()
                            if let scale = target.scale {
                                Text(scale.approximateSizeCs)
                                    .font(AnatomorfTheme.dataFont(size: 11))
                                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                            }
                        }
                        if let m = profile.morphologyCs, !m.isEmpty {
                            clueRow("Morfologie", m)
                        }
                        if let gr = profile.gramStainingCs, !gr.isEmpty {
                            clueRow("Gramovo barvení", gr)
                        }
                        if let gn = profile.genomeTypeCs, !gn.isEmpty {
                            clueRow("Genom", gn)
                        }
                        if let env = profile.envelopeCs, !env.isEmpty {
                            clueRow("Obal", env)
                        }
                        if let h = profile.typicalHabitatCs ?? profile.hostCs, !h.isEmpty {
                            clueRow("Výskyt / hostitel", h)
                        }
                    }
                    .padding(14)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(AnatomorfTheme.lightboxSurface(for: colorScheme), in: RoundedRectangle(cornerRadius: 10))
                    .overlay(RoundedRectangle(cornerRadius: 10).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                }

                Text("Vyber správnou odpověď")
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))

                VStack(spacing: 8) {
                    ForEach(Array(options.enumerated()), id: \.element.id) { idx, option in
                        let isTarget = option.id == target?.id
                        let isPicked = option.id == submitted?.selectedStructureId
                        let letter = ["A", "B", "C", "D"][min(idx, 3)]
                        let display = multipleChoiceLabel(for: option, terminology: q?.resolvedTerminology ?? .czechAndLatin)

                        Button {
                            handleMultipleChoiceSelection(structureId: option.id)
                        } label: {
                            HStack(spacing: 12) {
                                Text(letter)
                                    .font(AnatomorfTheme.dataFont(size: 12, weight: .bold))
                                    .foregroundStyle(
                                        submitted != nil && isTarget
                                            ? Color.white
                                            : AnatomorfTheme.inkSecondary(for: colorScheme)
                                    )
                                    .frame(width: 26, height: 26)
                                    .background(
                                        submitted != nil && isTarget
                                            ? AnatomorfTheme.feedbackCorrect
                                            : AnatomorfTheme.alabasterGround(for: colorScheme),
                                        in: RoundedRectangle(cornerRadius: 6)
                                    )

                                VStack(alignment: .leading, spacing: 2) {
                                    Text(display.primary)
                                        .font(q?.resolvedTerminology == .latin
                                              ? AnatomorfTheme.latinFont(size: 16, weight: .semibold)
                                              : .body.weight(.semibold))
                                        .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                        .multilineTextAlignment(.leading)
                                    if let sec = display.secondary {
                                        Text(sec)
                                            .font(AnatomorfTheme.latinFont(size: 13))
                                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                            .multilineTextAlignment(.leading)
                                    }
                                }
                                Spacer()
                                if submitted != nil {
                                    if isTarget {
                                        Image(systemName: "checkmark.circle.fill")
                                            .foregroundStyle(AnatomorfTheme.feedbackCorrect)
                                    } else if isPicked {
                                        Image(systemName: "xmark.circle.fill")
                                            .foregroundStyle(AnatomorfTheme.feedbackIncorrect)
                                    }
                                }
                            }
                            .padding(14)
                            .background(AnatomorfTheme.lightboxSurface(for: colorScheme), in: RoundedRectangle(cornerRadius: 9))
                            .overlay(
                                RoundedRectangle(cornerRadius: 9)
                                    .stroke(borderColorForOption(isTarget: isTarget, isPicked: isPicked, submitted: submitted != nil), lineWidth: 1.5)
                            )
                        }
                        .buttonStyle(.plain)
                        .disabled(submitted != nil)
                    }
                }
            }
            .padding(20)
        }
        .background(AnatomorfTheme.alabasterGround(for: colorScheme))
    }

    private func clueRow(_ label: String, _ value: String) -> some View {
        AdaptiveAxisStack(horizontalAlignment: .firstTextBaseline, verticalAlignment: .leading, spacing: 4) {
            Text("\(label):")
                .font(.caption.weight(.semibold))
                .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
            Text(value)
                .font(.caption)
                .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                .fixedSize(horizontal: false, vertical: true)
        }
    }

    private func multipleChoiceLabel(for option: AnatomicalStructure, terminology: TerminologyMode) -> (primary: String, secondary: String?) {
        switch terminology {
        case .czech:
            return (option.names.cs, nil)
        case .latin:
            return (option.names.la.isEmpty ? option.names.cs : option.names.la, nil)
        case .english:
            return (option.names.en, nil)
        case .czechAndLatin, .mixed:
            let sec = (option.names.la.isEmpty || option.names.la.caseInsensitiveCompare(option.names.cs) == .orderedSame)
                ? nil
                : option.names.la
            return (option.names.cs, sec)
        }
    }

    // MARK: - Process Stage Ordering Stage

    private var processOrderingStage: some View {
        let stages = engine.currentStructure?.processStages ?? []
        let submitted = engine.currentQuestionSubmittedRecord

        return ScrollView {
            VStack(alignment: .leading, spacing: 12) {
                HStack {
                    Text(submitted == nil ? "Seřaď fáze od první po poslední" : "Správné pořadí fází")
                        .font(.subheadline.bold())
                        .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                    Spacer()
                    Text("\(stages.count) kroků")
                        .font(AnatomorfTheme.dataFont(size: 11))
                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                }

                if submitted == nil {
                    ForEach(Array(processStageOrder.enumerated()), id: \.element) { position, stageIdx in
                        if stageIdx < stages.count {
                            let stage = stages[stageIdx]
                            AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 10) {
                                HStack(alignment: .top, spacing: 10) {
                                    Text("\(position + 1).")
                                        .font(AnatomorfTheme.dataFont(size: 13, weight: .bold))
                                        .foregroundStyle(AnatomorfTheme.primary(for: colorScheme))
                                        .frame(minWidth: 24, alignment: .leading)

                                    VStack(alignment: .leading, spacing: 3) {
                                        Text(stage.titleCs)
                                            .font(.subheadline.weight(.semibold))
                                            .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                            .fixedSize(horizontal: false, vertical: true)
                                        Text(stage.summaryCs)
                                            .font(.caption)
                                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                            .fixedSize(horizontal: false, vertical: true)
                                    }
                                }

                                if !dynamicTypeSize.isAccessibilitySize { Spacer() }

                                HStack(spacing: 8) {
                                    Button {
                                        moveProcessStage(from: position, delta: -1)
                                    } label: {
                                        Image(systemName: "chevron.up")
                                            .font(.caption.weight(.bold))
                                            .frame(minWidth: 36, minHeight: 36)
                                            .background(AnatomorfTheme.alabasterGround(for: colorScheme), in: RoundedRectangle(cornerRadius: 6))
                                            .overlay(RoundedRectangle(cornerRadius: 6).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                                    }
                                    .buttonStyle(.plain)
                                    .disabled(position == 0)
                                    .accessibilityLabel("Posunout krok \(stage.titleCs) výše")

                                    Button {
                                        moveProcessStage(from: position, delta: 1)
                                    } label: {
                                        Image(systemName: "chevron.down")
                                            .font(.caption.weight(.bold))
                                            .frame(minWidth: 36, minHeight: 36)
                                            .background(AnatomorfTheme.alabasterGround(for: colorScheme), in: RoundedRectangle(cornerRadius: 6))
                                            .overlay(RoundedRectangle(cornerRadius: 6).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                                    }
                                    .buttonStyle(.plain)
                                    .disabled(position >= processStageOrder.count - 1)
                                    .accessibilityLabel("Posunout krok \(stage.titleCs) níže")
                                }
                            }
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .padding(12)
                            .background(AnatomorfTheme.lightboxSurface(for: colorScheme), in: RoundedRectangle(cornerRadius: 9))
                            .overlay(RoundedRectangle(cornerRadius: 9).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                        }
                    }

                    Button {
                        handleProcessOrderSubmission()
                    } label: {
                        Label("Potvrdit pořadí", systemImage: "checkmark")
                            .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(ClinicalPrimaryButtonStyle())
                    .padding(.top, 4)
                } else {
                    ForEach(Array(stages.enumerated()), id: \.element.id) { idx, stage in
                        let userPos = processStageOrder.firstIndex(of: idx)
                        let matchedSlot = userPos == idx
                        HStack(alignment: .top, spacing: 10) {
                            Text("\(idx + 1).")
                                .font(AnatomorfTheme.dataFont(size: 13, weight: .bold))
                                .foregroundStyle(matchedSlot ? AnatomorfTheme.feedbackCorrect : AnatomorfTheme.feedbackIncorrect)
                                .frame(width: 24)
                            VStack(alignment: .leading, spacing: 3) {
                                Text(stage.titleCs)
                                    .font(.subheadline.weight(.bold))
                                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                Text(stage.summaryCs)
                                    .font(.caption)
                                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                    .fixedSize(horizontal: false, vertical: true)
                            }
                            Spacer()
                            Image(systemName: matchedSlot ? "checkmark.circle.fill" : "arrow.up.arrow.down.circle.fill")
                                .foregroundStyle(matchedSlot ? AnatomorfTheme.feedbackCorrect : AnatomorfTheme.feedbackHint)
                        }
                        .padding(12)
                        .background(AnatomorfTheme.lightboxSurface(for: colorScheme), in: RoundedRectangle(cornerRadius: 9))
                        .overlay(
                            RoundedRectangle(cornerRadius: 9)
                                .stroke(matchedSlot ? AnatomorfTheme.feedbackCorrect.opacity(0.45) : AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1)
                        )
                    }
                }
            }
            .padding(20)
        }
        .background(AnatomorfTheme.alabasterGround(for: colorScheme))
    }

    private func moveProcessStage(from index: Int, delta: Int) {
        let target = index + delta
        guard index >= 0, index < processStageOrder.count, target >= 0, target < processStageOrder.count else { return }
        withAnimation(.easeOut(duration: 0.16)) {
            processStageOrder.swapAt(index, target)
        }
        FeedbackManager.shared.playSelection(haptics: store.settings.hapticsEnabled)
    }

    private var accessibleListView: some View {
        let visibleIds = Set(compiledIllustration?.elements.map(\.element.structureId) ?? [])
        let options = engine.accessibleChoiceOptions(visibleStructureIds: visibleIds, maxOptions: 6)
        let submitted = engine.currentQuestionSubmittedRecord

        return ScrollView {
            VStack(alignment: .leading, spacing: 10) {
                Text("Přístupný výběr ze seznamu")
                    .font(.subheadline.bold())
                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))

                ForEach(options) { option in
                    let isTarget = option.id == engine.currentQuestion?.structureId
                    let isPicked = option.id == submitted?.selectedStructureId
                    Button {
                        handleSelection(structureId: option.id, side: engine.currentQuestion?.requiredSide ?? .midline)
                    } label: {
                        HStack {
                            VStack(alignment: .leading, spacing: 2) {
                                Text(option.names.cs)
                                    .font(.body.weight(.semibold))
                                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                Text(option.names.la)
                                    .font(AnatomorfTheme.latinFont(size: 13))
                                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                            }
                            Spacer()
                            if submitted != nil {
                                if isTarget {
                                    Image(systemName: "checkmark.circle.fill").foregroundStyle(AnatomorfTheme.feedbackCorrect)
                                } else if isPicked {
                                    Image(systemName: "xmark.circle.fill").foregroundStyle(AnatomorfTheme.feedbackIncorrect)
                                }
                            }
                        }
                        .padding(14)
                        .background(AnatomorfTheme.lightboxSurface(for: colorScheme), in: RoundedRectangle(cornerRadius: 8))
                        .overlay(
                            RoundedRectangle(cornerRadius: 8)
                                .stroke(borderColorForOption(isTarget: isTarget, isPicked: isPicked, submitted: submitted != nil), lineWidth: 1.5)
                        )
                    }
                    .buttonStyle(.plain)
                    .disabled(submitted != nil)
                }
            }
            .padding(20)
        }
        .background(AnatomorfTheme.alabasterGround(for: colorScheme))
    }

    private func borderColorForOption(isTarget: Bool, isPicked: Bool, submitted: Bool) -> Color {
        guard submitted else { return AnatomorfTheme.hairlineRule(for: colorScheme) }
        if isTarget { return AnatomorfTheme.feedbackCorrect }
        if isPicked { return AnatomorfTheme.feedbackIncorrect }
        return AnatomorfTheme.hairlineRule(for: colorScheme)
    }

    private var questionHeaderCard: some View {
        let accPercent = Int((engine.firstAttemptAccuracy * 100).rounded())
        let qText: String = {
            if let total = engine.totalQuestionDisplayCount {
                return "Otázka \(engine.currentQuestionDisplayNumber)/\(total)"
            }
            return "Otázka #\(engine.currentQuestionDisplayNumber)"
        }()

        return VStack(alignment: .leading, spacing: 10) {
            AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 4) {
                Text(qText)
                if !dynamicTypeSize.isAccessibilitySize { Spacer() }
                Text("Úspěšnost: \(accPercent) %")
            }
            .font(AnatomorfTheme.dataFont(size: 12))
            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))

            if let total = engine.totalQuestionDisplayCount, total > 0 {
                ProgressView(value: min(1.0, Double(engine.currentQuestionDisplayNumber) / Double(total)))
                    .tint(AnatomorfTheme.primary(for: colorScheme))
            }

            if let q = engine.currentQuestion, let structure = engine.currentStructure {
                let prompt = q.promptDisplay(for: structure)
                VStack(alignment: .leading, spacing: 4) {
                    AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 4) {
                        Text(promptHeaderLabel(for: q))
                            .font(.caption)
                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                            .fixedSize(horizontal: false, vertical: true)
                        if !dynamicTypeSize.isAccessibilitySize { Spacer() }
                        Text(q.questionType.czechName)
                            .font(AnatomorfTheme.dataFont(size: 10, weight: .semibold))
                            .foregroundStyle(q.primaryModule.accentColor)
                    }
                    Text(prompt.primary)
                        .font(
                            (q.questionType == .identifyStructure && q.resolvedTerminology == .latin)
                                ? AnatomorfTheme.latinFont(size: 24, weight: .semibold)
                                : (q.questionType == .identifyStructure ? .title2.weight(.bold) : .headline.weight(.bold))
                        )
                        .tracking(-0.3)
                        .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                        .fixedSize(horizontal: false, vertical: true)
                    if let sec = prompt.secondary, !sec.isEmpty {
                        Text(sec)
                            .font(AnatomorfTheme.latinFont(size: 16))
                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                            .fixedSize(horizontal: false, vertical: true)
                    }
                }
                .padding(.top, 4)
            }

            if let hint = activeHint, engine.currentQuestionSubmittedRecord == nil {
                HStack(alignment: .top, spacing: 8) {
                    Image(systemName: "lightbulb.fill")
                        .foregroundStyle(AnatomorfTheme.feedbackHint)
                    Text(hint.messageCs)
                        .font(.caption)
                        .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                }
                .padding(10)
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(AnatomorfTheme.feedbackHint.opacity(0.11), in: RoundedRectangle(cornerRadius: 8))
                .overlay(RoundedRectangle(cornerRadius: 8).stroke(AnatomorfTheme.feedbackHint.opacity(0.35), lineWidth: 1))
            }

            if let submitted = engine.currentQuestionSubmittedRecord, let target = engine.currentStructure {
                feedbackBanner(record: submitted, target: target)
            }
        }
        .padding(18)
        .background(AnatomorfTheme.lightboxSurface(for: colorScheme))
    }

    private func feedbackBanner(record: QuizAnswerRecord, target: AnatomicalStructure) -> some View {
        let isPositive = record.outcome == .correct || record.outcome == .assistedCorrect
        let tint: Color = isPositive ? AnatomorfTheme.feedbackCorrect : AnatomorfTheme.feedbackIncorrect
        let icon = isPositive ? "checkmark.circle.fill" : "xmark.circle.fill"
        let heading: String = {
            switch record.outcome {
            case .correct: return "Správně! +\(record.xpEarned) XP"
            case .assistedCorrect: return "Správně s nápovědou (+\(record.xpEarned) XP)"
            case .incorrect: return "Nesprávná odpověď"
            case .skipped: return "Otázka přeskočena"
            }
        }()

        let targetVisibleOnActivePlate = compiledIllustration?.elements.contains {
            $0.element.structureId == target.id && $0.element.layer == store.activeQuizLayer
        } ?? false

        return VStack(alignment: .leading, spacing: 8) {
            Label(heading, systemImage: icon)
                .font(.subheadline.bold())
                .foregroundStyle(tint)

            VStack(alignment: .leading, spacing: 3) {
                Text("Správná odpověď: \(target.names.cs)")
                    .font(.caption.bold())
                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                if !target.names.la.isEmpty {
                    Text(target.names.la)
                        .font(AnatomorfTheme.latinFont(size: 12.5))
                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                }
                if record.question.questionType != .identifyStructure {
                    Text(target.function.cs)
                        .font(.caption2)
                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                        .fixedSize(horizontal: false, vertical: true)
                        .padding(.top, 2)
                }
            }

            if record.outcome == .incorrect, let selId = record.selectedStructureId, let selStruct = store.catalog.structure(id: selId) {
                if selStruct.id == target.id {
                    Text("Vybral(a) jsi opačnou anatomickou stranu.")
                        .font(.caption2)
                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                } else {
                    Text("Tvoje volba: \(selStruct.names.cs)\(selStruct.names.la.isEmpty ? "" : " – \(selStruct.names.la)")")
                        .font(.caption2)
                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                }
            }

            if record.question.usesSpatialIllustrationAnswer && !targetVisibleOnActivePlate {
                Button {
                    navigateToCorrectPerspective(for: target)
                } label: {
                    Label("Zobrazit správnou odpověď", systemImage: "eye")
                        .frame(maxWidth: .infinity)
                }
                .buttonStyle(ClinicalSecondaryButtonStyle())
            }

            Button {
                advance()
            } label: {
                Text("Další otázka")
                    .frame(maxWidth: .infinity)
            }
            .buttonStyle(ClinicalPrimaryButtonStyle())
        }
        .padding(12)
        .background(tint.opacity(0.10), in: RoundedRectangle(cornerRadius: 8))
        .overlay(RoundedRectangle(cornerRadius: 8).stroke(tint.opacity(0.35), lineWidth: 1))
    }

    private var bottomPortraitControls: some View {
        VStack(spacing: 0) {
            if shouldShowPerspectiveBar {
                PerspectiveControlsBar(
                    availablePlates: availablePlates,
                    activeIllustrationId: $store.activeQuizIllustrationId,
                    activeLayer: $store.activeQuizLayer,
                    onResetOverview: {
                        if let overview = availablePlates.first(where: { $0.regionId == .wholeBody }) {
                            store.activeQuizIllustrationId = overview.id
                            store.activeQuizLayer = overview.defaultLayer
                        }
                    }
                )
                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
            }
            actionButtonsRow
                .padding(12)
                .background(AnatomorfTheme.lightboxSurface(for: colorScheme))
        }
    }

    private var controlSidePanel: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 0) {
                questionHeaderCard
                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                actionButtonsRow
                    .padding(18)
            }
        }
    }

    private var actionButtonsRow: some View {
        AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 8) {
            Button {
                activeHint = engine.requestHint(using: store.illustrationRepository)
                stateTick += 1
            } label: {
                Label("Nápověda", systemImage: "lightbulb")
                    .frame(maxWidth: .infinity)
            }
            .buttonStyle(ClinicalSecondaryButtonStyle())
            .disabled(engine.currentQuestionSubmittedRecord != nil)

            Button {
                engine.skipCurrentQuestion()
                FeedbackManager.shared.playIncorrect(haptics: store.settings.hapticsEnabled, sound: store.settings.soundEffectsEnabled)
                stateTick += 1
            } label: {
                Label("Přeskočit", systemImage: "forward.end")
                    .frame(maxWidth: .infinity)
            }
            .buttonStyle(ClinicalSecondaryButtonStyle())
            .disabled(engine.currentQuestionSubmittedRecord != nil)
        }
    }

    private func promptHeaderLabel(for question: QuizQuestion) -> String {
        switch question.questionType {
        case .identifyStructure:
            return "Najdi následující \(question.primaryModule.promptNounAccusative):"
        case .recognizeStructure:
            return "Rozpoznej zobrazenou strukturu / organismus:"
        case .orderProcess:
            return "Seřaď fáze biologického procesu:"
        case .matchFunction:
            return question.usesSpatialIllustrationAnswer
                ? "Najdi strukturu odpovídající této funkci:"
                : "Vyber položku odpovídající této funkci:"
        }
    }

    private func handleSelection(structureId: String, side: AnatomicalSide) {
        guard engine.currentQuestionSubmittedRecord == nil else { return }
        guard let record = engine.submitAnswer(
            selectedStructureId: structureId,
            selectedSide: side,
            interactionMode: interactionMode
        ) else { return }
        processSubmissionOutcome(record)
    }

    private func handleMultipleChoiceSelection(structureId: String) {
        guard engine.currentQuestionSubmittedRecord == nil else { return }
        guard let record = engine.submitMultipleChoiceAnswer(selectedStructureId: structureId) else { return }
        processSubmissionOutcome(record)
    }

    private func handleProcessOrderSubmission() {
        guard engine.currentQuestionSubmittedRecord == nil else { return }
        guard let record = engine.submitProcessOrderAnswer(submittedStageOrder: processStageOrder) else { return }
        processSubmissionOutcome(record)
    }

    private func processSubmissionOutcome(_ record: QuizAnswerRecord) {
        stateTick += 1
        if record.outcome == .correct || record.outcome == .assistedCorrect {
            FeedbackManager.shared.playCorrect(haptics: store.settings.hapticsEnabled, sound: store.settings.soundEffectsEnabled)
        } else {
            FeedbackManager.shared.playIncorrect(haptics: store.settings.hapticsEnabled, sound: store.settings.soundEffectsEnabled)
        }

        if store.settings.autoAdvanceEnabled && (record.outcome == .correct || record.outcome == .assistedCorrect) {
            let delayNanos = UInt64(max(0.4, store.settings.transitionDelaySeconds) * 1_000_000_000)
            autoAdvanceTask?.cancel()
            autoAdvanceTask = Task {
                try? await Task.sleep(nanoseconds: delayNanos)
                guard !Task.isCancelled else { return }
                await MainActor.run {
                    advance()
                }
            }
        }
    }

    private func prepareStageForCurrentQuestion() {
        guard let q = engine.currentQuestion else { return }
        if q.questionType == .orderProcess {
            let count = engine.currentStructure?.processStages?.count ?? 0
            processStageOrder = q.shuffledStageIndices ?? Array(0..<count)
        } else {
            processStageOrder = []
        }

        if q.questionType == .recognizeStructure, let target = engine.currentStructure, target.hasVisualGeometry {
            // Focus the plate showing the structure to recognize (labels are strictly off!)
            navigateToCorrectPerspective(for: target)
        } else {
            let activePlateMod = store.illustrationRepository.metadata(id: store.activeQuizIllustrationId)?.moduleId
            if activePlateMod != q.primaryModule {
                let plates = store.illustrationRepository.metadata(for: q.primaryModule)
                if let overview = plates.first(where: { $0.perspective == .anterior || $0.perspective == .crossSection }) ?? plates.first {
                    store.activeQuizIllustrationId = overview.id
                    store.activeQuizLayer = overview.defaultLayer
                    transform.reset()
                }
            }
        }
    }

    private func advance() {
        autoAdvanceTask?.cancel()
        activeHint = nil
        engine.advanceToNextQuestion()
        stateTick += 1
        if engine.isFinished {
            store.finalizeActiveQuiz()
        } else {
            prepareStageForCurrentQuestion()
        }
    }

    private func navigateToCorrectPerspective(for structure: AnatomicalStructure) {
        if let best = store.illustrationRepository.bestMetadata(for: structure.id, preferredModule: engine.currentQuestion?.primaryModule) {
            store.activeQuizIllustrationId = best.id
            if let compiled = try? store.illustrationRepository.loadCompiled(id: best.id),
               let el = compiled.elementsByStructureId[structure.id]?.first {
                store.activeQuizLayer = el.element.layer
                transform.focus(on: el.exactBounds, viewBox: compiled.illustration.viewBox, targetZoom: 1.8)
            } else {
                store.activeQuizLayer = best.defaultLayer
            }
        }
    }

    private func visualState(for element: IllustrationElement) -> ElementVisualState {
        if let record = engine.currentQuestionSubmittedRecord {
            let isTargetStruct = element.structureId == record.question.structureId
            let matchesReqSide = record.question.requiredSide == nil || element.side == record.question.requiredSide
            if isTargetStruct && matchesReqSide {
                return .quizCorrect
            }
            if record.outcome == .incorrect,
               element.structureId == record.selectedStructureId,
               (record.selectedSide == nil || element.side == record.selectedSide) {
                return .quizIncorrect
            }
        }

        if engine.configuration.mode == .all && engine.completedSpatialStructureIds.contains(element.structureId) {
            let hasChildren = !(store.catalog.structure(id: element.structureId)?.childStructureIds.isEmpty ?? true)
            return .cumulativeCompleted(outlineOnly: hasChildren)
        }

        return .normal
    }
}
