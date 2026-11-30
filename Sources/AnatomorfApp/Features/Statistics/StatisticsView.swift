import AnatomorfCore
import Charts
import SwiftUI

public struct StatisticsView: View {
    @Bindable public var store: AnatomorfStore
    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.horizontalSizeClass) private var hSizeClass
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize
    @State private var selectedDomainFilter: EducationalDomain? = nil

    public init(store: AnatomorfStore) {
        self.store = store
    }

    private func filteredModules(from stats: OverallStatistics) -> [ModuleStatistics] {
        guard let dom = selectedDomainFilter else { return stats.moduleStatistics }
        return stats.moduleStatistics.filter { $0.moduleId.domain == dom }
    }

    public var body: some View {
        let stats = store.overallStatistics

        ScrollView {
            VStack(alignment: .leading, spacing: 0) {
                rankHeader(stats: stats)
                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

                overallMetricsLedger(stats: stats)
                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

                domainComparisonSection(stats: stats)
                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

                if hSizeClass == .regular && !dynamicTypeSize.isAccessibilitySize {
                    HStack(alignment: .top, spacing: 0) {
                        moduleProgressChart(stats: stats)
                            .frame(maxWidth: .infinity)
                        Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(width: 1)
                        masteryDistributionSection(stats: stats)
                            .frame(width: 340)
                    }
                } else {
                    moduleProgressChart(stats: stats)
                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                    masteryDistributionSection(stats: stats)
                }

                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                perModuleLedger(stats: stats)

                if !stats.questionTypeAccuracy.isEmpty {
                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                    questionTypeSection(stats: stats)
                }

                if !stats.terminologyAccuracy.isEmpty {
                    Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
                    terminologySection(stats: stats)
                }
            }
        }
        .background(AnatomorfTheme.lightboxSurface(for: colorScheme))
        .navigationTitle("Statistiky")
        .navigationBarTitleDisplayMode(.inline)
        .toolbar {
            if hSizeClass == .regular {
                ToolbarItem(placement: .topBarLeading) {
                    SidebarToggleButton(store: store, style: .navigationBar)
                }
            }
        }
    }

    private func rankHeader(stats: OverallStatistics) -> some View {
        VStack(alignment: .leading, spacing: 10) {
            AdaptiveAxisStack(horizontalAlignment: .firstTextBaseline, verticalAlignment: .leading, spacing: 8) {
                VStack(alignment: .leading, spacing: 3) {
                    Text(stats.rankInfo.fullTitleCs)
                        .font(.title.weight(.bold))
                        .tracking(-0.5)
                        .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                        .fixedSize(horizontal: false, vertical: true)
                    Text("Úroveň \(stats.rankInfo.level) z \(ProgressionEngine.maxLevel)")
                        .font(AnatomorfTheme.dataFont(size: 12))
                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                }
                if !dynamicTypeSize.isAccessibilitySize { Spacer() }
                VStack(alignment: dynamicTypeSize.isAccessibilitySize ? .leading : .trailing, spacing: 2) {
                    Text("\(stats.totalXP) XP")
                        .font(AnatomorfTheme.dataFont(size: 20, weight: .bold))
                        .foregroundStyle(AnatomorfTheme.primary(for: colorScheme))
                    if stats.rankInfo.level < ProgressionEngine.maxLevel {
                        Text("Další úroveň: \(stats.rankInfo.nextLevelXP) XP")
                            .font(AnatomorfTheme.dataFont(size: 11))
                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                    }
                }
            }
            ProgressView(value: stats.rankInfo.progressFraction)
                .tint(AnatomorfTheme.primary(for: colorScheme))
        }
        .padding(20)
        .background(AnatomorfTheme.alabasterGround(for: colorScheme))
    }

    private func overallMetricsLedger(stats: OverallStatistics) -> some View {
        let colCount: Int = {
            if dynamicTypeSize.isAccessibilitySize {
                return hSizeClass == .regular ? 2 : 1
            }
            return hSizeClass == .regular ? 4 : 2
        }()
        let cols = Array(repeating: GridItem(.flexible(), spacing: 0), count: colCount)
        return LazyVGrid(columns: cols, spacing: 0) {
            metricCell(label: "Celkem odpovědí", value: "\(stats.totalAnswered)")
            metricCell(label: "Úspěšnost (1. pokus)", value: "\(Int((stats.firstAttemptAccuracy * 100).rounded())) %")
            metricCell(label: "Zvládnuté struktury", value: "\(stats.masteredStructuresCount)/\(stats.totalCatalogStructures)")
            metricCell(label: "Procvičené struktury", value: "\(stats.practicedStructuresCount)")
            metricCell(label: "Dokončené kvízy", value: "\(stats.completedSessionsCount)")
            metricCell(label: "Nejlepší série", value: "\(stats.bestStreak)")
            metricCell(label: "Čas v kvízech", value: formatDuration(stats.totalQuizSeconds))
            metricCell(label: "Čas v atlasu", value: formatDuration(stats.totalStudySeconds))
        }
    }

    private func metricCell(label: String, value: String) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(value)
                .font(AnatomorfTheme.dataFont(size: 20, weight: .semibold))
                .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                .minimumScaleFactor(0.75)
            Text(label)
                .font(.caption)
                .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                .fixedSize(horizontal: false, vertical: true)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(16)
        .overlay(Rectangle().stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 0.5))
    }

    private func domainComparisonSection(stats: OverallStatistics) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 8) {
                Text("Anatomie vs. Mikrosvět")
                    .font(.headline)
                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                if !dynamicTypeSize.isAccessibilitySize { Spacer() }
                ClinicalFlowLayout(horizontalSpacing: 6, verticalSpacing: 6) {
                    domainFilterPill(label: "Vše", domain: nil)
                    ForEach(EducationalDomain.allCases) { dom in
                        domainFilterPill(label: dom.czechName, domain: dom)
                    }
                }
            }

            AdaptiveAxisStack(horizontalAlignment: .top, verticalAlignment: .leading, spacing: 12) {
                ForEach(stats.domainStatistics) { dStat in
                    VStack(alignment: .leading, spacing: 6) {
                        AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 4) {
                            Label(dStat.domain.czechName, systemImage: dStat.domain.sfSymbol)
                                .font(.subheadline.bold())
                                .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                            if !dynamicTypeSize.isAccessibilitySize { Spacer() }
                            Text("\(Int((dStat.firstAttemptAccuracy * 100).rounded())) %")
                                .font(AnatomorfTheme.dataFont(size: 13, weight: .semibold))
                                .foregroundStyle(AnatomorfTheme.primary(for: colorScheme))
                        }
                        ProgressView(value: dStat.masteryFraction)
                            .tint(AnatomorfTheme.primary(for: colorScheme))
                        AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 4) {
                            Text("Zvládnuto \(dStat.masteredCount)/\(dStat.availableCount)")
                            if !dynamicTypeSize.isAccessibilitySize { Spacer() }
                            Text("Procvičeno \(dStat.practicedCount)")
                        }
                        .font(AnatomorfTheme.dataFont(size: 10.5))
                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                    }
                    .padding(14)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(AnatomorfTheme.alabasterGround(for: colorScheme), in: RoundedRectangle(cornerRadius: 8))
                    .overlay(RoundedRectangle(cornerRadius: 8).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                }
            }
        }
        .padding(20)
    }

    private func domainFilterPill(label: String, domain: EducationalDomain?) -> some View {
        let active = selectedDomainFilter == domain
        return Button {
            selectedDomainFilter = domain
        } label: {
            Text(label)
                .font(.caption.weight(.semibold))
                .foregroundStyle(active ? Color.white : AnatomorfTheme.inkSecondary(for: colorScheme))
                .padding(.horizontal, 10)
                .padding(.vertical, 5)
                .background(
                    active ? AnatomorfTheme.railBackground(for: colorScheme) : AnatomorfTheme.alabasterGround(for: colorScheme),
                    in: Capsule()
                )
                .overlay(Capsule().stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
        }
        .buttonStyle(.plain)
    }

    private func moduleProgressChart(stats: OverallStatistics) -> some View {
        let modules = filteredModules(from: stats)
        return VStack(alignment: .leading, spacing: 12) {
            Text("Zvládnutí podle modulů")
                .font(.headline)
                .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
            Chart(modules) { item in
                BarMark(
                    x: .value("Modul", item.moduleId.czechName),
                    y: .value("Procenta", item.masteryFraction * 100.0)
                )
                .foregroundStyle(item.moduleId.accentColor)
                .cornerRadius(4)
            }
            .chartYScale(domain: 0...100)
            .chartXAxis {
                AxisMarks { value in
                    AxisValueLabel {
                        if let label = value.as(String.self) {
                            Text(String(label.prefix(6)))
                                .font(.caption2)
                        }
                    }
                }
            }
            .frame(height: 200)
        }
        .padding(20)
    }

    private func masteryDistributionSection(stats: OverallStatistics) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Rozdělení znalostí")
                .font(.headline)
                .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
            ForEach(MasteryLevel.allCases) { level in
                let count = stats.masteryDistribution[level, default: 0]
                let frac = stats.totalCatalogStructures > 0 ? Double(count) / Double(stats.totalCatalogStructures) : 0
                VStack(alignment: .leading, spacing: 4) {
                    HStack {
                        Circle().fill(level.badgeColor).frame(width: 8, height: 8)
                        Text(level.czechName).font(.caption).foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                        Spacer()
                        Text("\(count)").font(AnatomorfTheme.dataFont(size: 11.5, weight: .semibold)).foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                    }
                    ProgressView(value: frac)
                        .tint(level.badgeColor)
                }
            }
        }
        .padding(20)
    }

    private func perModuleLedger(stats: OverallStatistics) -> some View {
        let modules = filteredModules(from: stats)
        return VStack(alignment: .leading, spacing: 0) {
            HStack {
                Text("Přehled modulů (\(modules.count))")
                    .font(.headline)
                Spacer()
                Text("Zvládnuto · Úspěšnost")
                    .font(AnatomorfTheme.dataFont(size: 11))
                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
            }
            .padding(.horizontal, 20)
            .padding(.vertical, 12)
            .background(AnatomorfTheme.alabasterGround(for: colorScheme))

            Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

            ForEach(modules) { item in
                AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 8) {
                    HStack(spacing: 12) {
                        Circle().fill(item.moduleId.accentColor).frame(width: 9, height: 9)
                        VStack(alignment: .leading, spacing: 2) {
                            Text(item.moduleId.czechName)
                                .font(.subheadline.weight(.semibold))
                                .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                .fixedSize(horizontal: false, vertical: true)
                            Text(item.moduleId.latinName)
                                .font(AnatomorfTheme.latinFont(size: 12))
                                .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                .fixedSize(horizontal: false, vertical: true)
                        }
                    }
                    if !dynamicTypeSize.isAccessibilitySize { Spacer() }
                    Text("\(item.masteredCount + item.expertCount)/\(item.availableCount) · \(Int((item.firstAttemptAccuracy * 100).rounded())) %")
                        .font(AnatomorfTheme.dataFont(size: 12))
                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                }
                .padding(.horizontal, 20)
                .padding(.vertical, 12)
                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)
            }
        }
    }

    private func questionTypeSection(stats: OverallStatistics) -> some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("Úspěšnost podle typu otázky")
                .font(.headline)
            ForEach(QuizQuestionType.allCases) { qType in
                if let acc = stats.questionTypeAccuracy[qType] {
                    HStack {
                        Text(qType.czechName).font(.subheadline)
                        Spacer()
                        Text("\(Int((acc * 100).rounded())) %")
                            .font(AnatomorfTheme.dataFont(size: 13, weight: .semibold))
                    }
                }
            }
        }
        .padding(20)
    }

    private func terminologySection(stats: OverallStatistics) -> some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("Úspěšnost podle názvosloví")
                .font(.headline)
            ForEach(TerminologyMode.allCases) { mode in
                if let acc = stats.terminologyAccuracy[mode] {
                    HStack {
                        Text(mode.czechName).font(.subheadline)
                        Spacer()
                        Text("\(Int((acc * 100).rounded())) %")
                            .font(AnatomorfTheme.dataFont(size: 13, weight: .semibold))
                    }
                }
            }
        }
        .padding(20)
    }

    private func formatDuration(_ seconds: Double) -> String {
        let mins = Int(seconds) / 60
        let hrs = mins / 60
        let remMins = mins % 60
        if hrs > 0 { return "\(hrs) h \(remMins) m" }
        if mins > 0 { return "\(mins) min" }
        return "\(Int(seconds)) s"
    }
}
