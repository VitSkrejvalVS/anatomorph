import AnatomorfCore
import SwiftUI

public struct QuizResultsView: View {
    @Bindable public var store: AnatomorfStore
    public let result: QuizSessionResult
    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    public init(store: AnatomorfStore, result: QuizSessionResult) {
        self.store = store
        self.result = result
    }

    public var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 0) {
                    summaryBanner
                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                    metricsLedger
                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

                    if !result.newlyMasteredStructureIds.isEmpty {
                        newlyMasteredSection
                        Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                    }

                    actionsSection
                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                    answerReviewSection
                }
            }
            .background(AnatomorfTheme.lightboxSurface(for: colorScheme))
            .navigationTitle("Výsledky kvízu")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button("Hotovo") {
                        store.latestQuizResult = nil
                    }
                }
            }
        }
    }

    private var summaryBanner: some View {
        let acc = Int((result.firstAttemptAccuracy * 100).rounded())
        let rankAfter = ProgressionEngine.rankInfo(forLevel: result.levelAfter)
        let accColor: Color = acc >= 80 ? AnatomorfTheme.feedbackCorrect : (acc >= 50 ? AnatomorfTheme.feedbackHint : AnatomorfTheme.feedbackIncorrect)

        return AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 16) {
            VStack(alignment: .leading, spacing: 4) {
                Text(result.configuration.displayTitleCs)
                    .font(.title3.bold())
                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                    .fixedSize(horizontal: false, vertical: true)
                Text("\(result.configuration.mode.czechName) · \(result.configuration.difficultyFilter.czechName)")
                    .font(.subheadline)
                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                    .fixedSize(horizontal: false, vertical: true)

                ClinicalFlowLayout(horizontalSpacing: 10, verticalSpacing: 6) {
                    Text("+\(result.totalXPEarned) XP")
                        .font(AnatomorfTheme.dataFont(size: 12, weight: .semibold))
                        .foregroundStyle(AnatomorfTheme.primary(for: colorScheme))
                        .padding(.horizontal, 10)
                        .padding(.vertical, 4)
                        .background(AnatomorfTheme.primary(for: colorScheme).opacity(0.12), in: Capsule())

                    if result.levelAfter > result.levelBefore {
                        Label("Úroveň \(result.levelAfter) · \(rankAfter.fullTitleCs)", systemImage: "arrow.up.circle.fill")
                            .font(.caption.bold())
                            .foregroundStyle(AnatomorfTheme.feedbackCorrect)
                    }
                }
                .padding(.top, 4)
            }

            if !dynamicTypeSize.isAccessibilitySize { Spacer() }

            VStack(alignment: dynamicTypeSize.isAccessibilitySize ? .leading : .trailing, spacing: 2) {
                Text("\(acc) %")
                    .font(AnatomorfTheme.dataFont(size: 38, weight: .bold))
                    .foregroundStyle(accColor)
                Text("1. pokus")
                    .font(.caption)
                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
            }
        }
        .padding(20)
        .background(AnatomorfTheme.alabasterGround(for: colorScheme))
    }

    private var metricsLedger: some View {
        let cols = Array(
            repeating: GridItem(.flexible(), spacing: 0),
            count: dynamicTypeSize.isAccessibilitySize ? 2 : 3
        )
        return LazyVGrid(columns: cols, spacing: 0) {
            ledgerCell(title: "Správně", value: "\(result.firstAttemptCorrectCount)", tint: AnatomorfTheme.feedbackCorrect)
            ledgerCell(title: "Chybně", value: "\(result.incorrectCount)", tint: AnatomorfTheme.feedbackIncorrect)
            ledgerCell(title: "S nápovědou", value: "\(result.assistedCount)", tint: AnatomorfTheme.feedbackHint)
            ledgerCell(title: "Přeskočeno", value: "\(result.skippedCount)", tint: AnatomorfTheme.inkSecondary(for: colorScheme))
            ledgerCell(title: "Dokončeno", value: "\(Int((result.completionPercentage * 100).rounded())) %", tint: AnatomorfTheme.primary(for: colorScheme))
            ledgerCell(title: "Prům. čas", value: String(format: "%.1f s", result.averageResponseSeconds), tint: AnatomorfTheme.inkPrimary(for: colorScheme))
        }
    }

    private func ledgerCell(title: String, value: String, tint: Color) -> some View {
        VStack(alignment: .leading, spacing: 3) {
            Text(value)
                .font(AnatomorfTheme.dataFont(size: 18, weight: .semibold))
                .foregroundStyle(tint)
            Text(title)
                .font(.caption2)
                .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(14)
        .overlay(
            Rectangle()
                .stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 0.5)
        )
    }

    private var newlyMasteredSection: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Nově zvládnuté struktury")
                .font(.subheadline.bold())
                .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
            ForEach(result.newlyMasteredStructureIds, id: \.self) { sid in
                if let s = store.catalog.structure(id: sid) {
                    HStack(spacing: 6) {
                        Circle().fill(AnatomorfTheme.feedbackCorrect).frame(width: 7, height: 7)
                        Text(s.names.cs).font(.subheadline.weight(.medium))
                        Text(s.names.la).font(AnatomorfTheme.latinFont(size: 13.5)).foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                    }
                }
            }
        }
        .padding(20)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(AnatomorfTheme.feedbackCorrect.opacity(0.06))
    }

    private var actionsSection: some View {
        let mistakes = result.uniqueMistakeStructureIds
        return VStack(spacing: 8) {
            AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 8) {
                Button {
                    let cfg = result.configuration
                    store.latestQuizResult = nil
                    store.startQuiz(configuration: cfg)
                } label: {
                    Label("Hrát znovu", systemImage: "arrow.clockwise")
                        .frame(maxWidth: .infinity)
                }
                .buttonStyle(ClinicalPrimaryButtonStyle())

                if !mistakes.isEmpty {
                    Button {
                        let cfg = QuizConfiguration(
                            modules: result.configuration.modules,
                            difficultyFilter: .all,
                            mode: .mistakePractice,
                            terminology: result.configuration.terminology,
                            customStructureIds: mistakes
                        )
                        store.latestQuizResult = nil
                        store.startQuiz(configuration: cfg)
                    } label: {
                        Label("Procvičit chyby (\(mistakes.count))", systemImage: "exclamationmark.triangle")
                            .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(ClinicalSecondaryButtonStyle())
                }
            }

            AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 8) {
                if let firstMistake = mistakes.first {
                    Button {
                        store.latestQuizResult = nil
                        store.openInAtlas(structureId: firstMistake)
                    } label: {
                        Label("Prohlédnout chyby v atlasu", systemImage: "book.pages")
                            .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(ClinicalSecondaryButtonStyle())
                }

                Button {
                    store.latestQuizResult = nil
                    store.selectedTab = .home
                } label: {
                    Label("Zpět do přehledu", systemImage: "house")
                        .frame(maxWidth: .infinity)
                }
                .buttonStyle(ClinicalSecondaryButtonStyle())
            }
        }
        .padding(20)
    }

    private var answerReviewSection: some View {
        VStack(alignment: .leading, spacing: 0) {
            Text("Přehled odpovědí")
                .font(.subheadline.bold())
                .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                .padding(.horizontal, 20)
                .padding(.vertical, 12)
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(AnatomorfTheme.alabasterGround(for: colorScheme))

            Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

            ForEach(result.records) { rec in
                if let target = store.catalog.structure(id: rec.question.structureId) {
                    Button {
                        store.latestQuizResult = nil
                        store.openInAtlas(structureId: target.id)
                    } label: {
                        HStack(spacing: 12) {
                            Image(systemName: icon(for: rec.outcome))
                                .foregroundStyle(color(for: rec.outcome))
                                .font(.body)
                            VStack(alignment: .leading, spacing: 2) {
                                Text(target.names.cs)
                                    .font(.subheadline.weight(.semibold))
                                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                Text(target.names.la)
                                    .font(AnatomorfTheme.latinFont(size: 12.5))
                                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                if rec.outcome == .incorrect, let selId = rec.selectedStructureId, let sel = store.catalog.structure(id: selId) {
                                    Text("Zvoleno: \(sel.names.cs)")
                                        .font(.caption2)
                                        .foregroundStyle(AnatomorfTheme.feedbackIncorrect)
                                }
                            }
                            Spacer()
                            Image(systemName: "arrow.up.right")
                                .font(.caption)
                                .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                        }
                        .padding(.horizontal, 20)
                        .padding(.vertical, 12)
                    }
                    .buttonStyle(.plain)
                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                }
            }
        }
    }

    private func icon(for outcome: AnswerOutcome) -> String {
        switch outcome {
        case .correct: return "checkmark.circle.fill"
        case .assistedCorrect: return "lightbulb.circle.fill"
        case .incorrect: return "xmark.circle.fill"
        case .skipped: return "forward.circle.fill"
        }
    }

    private func color(for outcome: AnswerOutcome) -> Color {
        switch outcome {
        case .correct: return AnatomorfTheme.feedbackCorrect
        case .assistedCorrect: return AnatomorfTheme.feedbackHint
        case .incorrect: return AnatomorfTheme.feedbackIncorrect
        case .skipped: return AnatomorfTheme.inkSecondary(for: colorScheme)
        }
    }
}
