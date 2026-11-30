import AnatomorfCore
import SwiftUI

public struct DictionaryView: View {
    @Bindable public var store: AnatomorfStore
    public let onSelectStructure: (String) -> Void
    @Environment(\.dismiss) private var dismiss
    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    @State private var query: String = ""
    @State private var domainFilter: EducationalDomain? = nil
    @State private var moduleFilter: AnatomicalModuleID? = nil
    @State private var itemTypeFilter: LearningItemType? = nil
    @State private var regionFilter: AnatomicalRegionID? = nil
    @State private var difficultyFilter: DifficultyFilter = .all
    @State private var onlyBookmarks: Bool = false

    public init(store: AnatomorfStore, onSelectStructure: @escaping (String) -> Void) {
        self.store = store
        self.onSelectStructure = onSelectStructure
    }

    private var results: [AnatomicalStructure] {
        DictionarySearchEngine.search(
            query: query,
            in: store.catalog.structures,
            domainFilter: domainFilter,
            moduleFilter: moduleFilter,
            regionFilter: regionFilter,
            itemTypeFilter: itemTypeFilter,
            difficultyFilter: difficultyFilter,
            onlyBookmarkedIds: onlyBookmarks ? store.bookmarkedStructureIds : nil
        )
    }

    private var availableModulesForFilter: [AnatomicalModuleID] {
        if let d = domainFilter {
            return AnatomicalModuleID.modules(for: d)
        }
        return AnatomicalModuleID.allCases
    }

    public var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 6) {
                        Button {
                            onlyBookmarks.toggle()
                        } label: {
                            Label("Záložky", systemImage: onlyBookmarks ? "bookmark.fill" : "bookmark")
                                .font(.caption.weight(.semibold))
                                .foregroundStyle(onlyBookmarks ? Color.white : AnatomorfTheme.inkSecondary(for: colorScheme))
                                .padding(.horizontal, 11)
                                .padding(.vertical, 6)
                                .background(
                                    onlyBookmarks ? AnatomorfTheme.railBackground(for: colorScheme) : AnatomorfTheme.lightboxSurface(for: colorScheme),
                                    in: Capsule()
                                )
                                .overlay(Capsule().stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                        }
                        .buttonStyle(.plain)

                        Menu {
                            Button("Všechny oblasti") {
                                domainFilter = nil
                            }
                            ForEach(EducationalDomain.allCases) { dom in
                                Button(dom.czechName) {
                                    domainFilter = dom
                                    if let mf = moduleFilter, mf.domain != dom {
                                        moduleFilter = nil
                                    }
                                }
                            }
                        } label: {
                            filterChip(title: domainFilter?.czechName ?? "Oblast", active: domainFilter != nil)
                        }

                        Menu {
                            Button("Všechny moduly") { moduleFilter = nil }
                            ForEach(availableModulesForFilter) { mod in
                                Button(mod.czechName) { moduleFilter = mod }
                            }
                        } label: {
                            filterChip(title: moduleFilter?.czechName ?? "Modul", active: moduleFilter != nil)
                        }

                        Menu {
                            Button("Všechny typy") { itemTypeFilter = nil }
                            ForEach(LearningItemType.allCases) { kind in
                                Button(kind.czechName) { itemTypeFilter = kind }
                            }
                        } label: {
                            filterChip(title: itemTypeFilter?.czechName ?? "Typ", active: itemTypeFilter != nil)
                        }

                        Menu {
                            ForEach(DifficultyFilter.allCases) { d in
                                Button(d.czechName) { difficultyFilter = d }
                            }
                        } label: {
                            filterChip(title: difficultyFilter.czechName, active: difficultyFilter != .all)
                        }
                    }
                    .padding(.horizontal, 14)
                    .padding(.vertical, 9)
                }
                .background(AnatomorfTheme.alabasterGround(for: colorScheme))

                Rectangle().fill(AnatomorfTheme.hairlineRule(for: colorScheme)).frame(height: 1)

                List(results) { structure in
                    let mastery = MasteryEvaluator.evaluate(store.progressByStructure[structure.id])
                    Button {
                        onSelectStructure(structure.id)
                    } label: {
                        AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 8) {
                            HStack(alignment: .firstTextBaseline, spacing: 10) {
                                Circle()
                                    .fill(mastery.badgeColor)
                                    .frame(width: 8, height: 8)
                                VStack(alignment: .leading, spacing: 2) {
                                    Text(structure.names.cs)
                                        .font(.body.weight(.semibold))
                                        .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                        .fixedSize(horizontal: false, vertical: true)
                                    if !structure.names.la.isEmpty {
                                        Text(structure.names.la)
                                            .font(AnatomorfTheme.latinFont(size: 13))
                                            .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                            .fixedSize(horizontal: false, vertical: true)
                                    }
                                }
                            }
                            if !dynamicTypeSize.isAccessibilitySize { Spacer() }
                            HStack(spacing: 8) {
                                VStack(alignment: dynamicTypeSize.isAccessibilitySize ? .leading : .trailing, spacing: 2) {
                                    Text(structure.primaryModule.czechName)
                                        .font(AnatomorfTheme.dataFont(size: 10.5))
                                        .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                                    Text(structure.resolvedItemType.czechName)
                                        .font(.caption2.weight(.semibold))
                                        .foregroundStyle(structure.primaryModule.accentColor)
                                }
                                if store.isBookmarked(structure.id) {
                                    Image(systemName: "bookmark.fill")
                                        .font(.caption)
                                        .foregroundStyle(AnatomorfTheme.primary(for: colorScheme))
                                }
                            }
                        }
                    }
                }
                .listStyle(.plain)
            }
            .searchable(text: $query, prompt: "Hledej česky, latinsky, anglicky nebo rodem (bez diakritiky)")
            .navigationTitle("Slovník (\(results.count))")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button("Zavřít") { dismiss() }
                }
            }
        }
    }

    private func filterChip(title: String, active: Bool) -> some View {
        HStack(spacing: 4) {
            Text(title)
                .font(.caption.weight(.semibold))
            Image(systemName: "chevron.down")
                .font(.system(size: 9, weight: .bold))
        }
        .foregroundStyle(active ? Color.white : AnatomorfTheme.inkSecondary(for: colorScheme))
        .padding(.horizontal, 11)
        .padding(.vertical, 6)
        .background(
            active ? AnatomorfTheme.railBackground(for: colorScheme) : AnatomorfTheme.lightboxSurface(for: colorScheme),
            in: Capsule()
        )
        .overlay(Capsule().stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
    }
}
