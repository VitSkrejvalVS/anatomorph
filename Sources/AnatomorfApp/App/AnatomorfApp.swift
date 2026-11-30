import AnatomorfCore
import SwiftUI

@main
public struct AnatomorfApp: App {
    @State private var store = AnatomorfStore()

    public init() {}

    public var body: some Scene {
        WindowGroup {
            RootNavigationView(store: store)
                .preferredColorScheme(preferredScheme)
                .tint(AnatomorfTheme.prussianCobalt)
        }
    }

    private var preferredScheme: ColorScheme? {
        switch store.settings.appearance {
        case .system: return nil
        case .light: return .light
        case .dark: return .dark
        }
    }
}

public struct RootNavigationView: View {
    @Bindable public var store: AnatomorfStore
    @Environment(\.horizontalSizeClass) private var hSizeClass
    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    public init(store: AnatomorfStore) {
        self.store = store
    }

    private var sidebarWidth: CGFloat {
        dynamicTypeSize.isAccessibilitySize ? 304 : 236
    }

    public var body: some View {
        Group {
            if hSizeClass == .regular {
                // Committed Clinical Lightbox Workbench for iPad:
                // Collapsible Deep Surgical Cobalt-Slate left rail (#132232) + active workspace
                HStack(spacing: 0) {
                    if store.isSidebarVisible {
                        ClinicalNavigationRail(store: store)
                            .frame(width: sidebarWidth)
                            .transition(.move(edge: .leading))
                        Rectangle()
                            .fill(AnatomorfTheme.hairlineRule(for: colorScheme))
                            .frame(width: 1)
                            .transition(.opacity)
                    }
                    NavigationStack {
                        detailView(for: store.selectedTab)
                    }
                    .frame(maxWidth: .infinity, maxHeight: .infinity)
                }
                .animation(.spring(response: 0.28, dampingFraction: 0.88), value: store.isSidebarVisible)
                .simultaneousGesture(
                    DragGesture(minimumDistance: 24, coordinateSpace: .global)
                        .onEnded { value in
                            let dx = value.translation.width
                            let dy = abs(value.translation.height)
                            guard abs(dx) > dy * 1.4 else { return }
                            if !store.isSidebarVisible && value.startLocation.x < 36 && dx > 44 {
                                withAnimation(.spring(response: 0.28, dampingFraction: 0.88)) {
                                    store.isSidebarVisible = true
                                }
                            } else if store.isSidebarVisible && value.startLocation.x < (sidebarWidth + 12) && dx < -54 {
                                withAnimation(.spring(response: 0.28, dampingFraction: 0.88)) {
                                    store.isSidebarVisible = false
                                }
                            }
                        }
                )
                .ignoresSafeArea(.keyboard)
            } else {
                // Native adaptive iPhone TabView
                TabView(selection: $store.selectedTab) {
                    NavigationStack { HomeView(store: store) }
                        .tabItem { Label(MainTab.home.titleCs, systemImage: MainTab.home.sfSymbol) }
                        .tag(MainTab.home)

                    NavigationStack { StudyAtlasView(store: store) }
                        .tabItem { Label(MainTab.atlas.titleCs, systemImage: MainTab.atlas.sfSymbol) }
                        .tag(MainTab.atlas)

                    NavigationStack { VirtualMicroscopeView(store: store) }
                        .tabItem { Label(MainTab.microscope.titleCs, systemImage: MainTab.microscope.sfSymbol) }
                        .tag(MainTab.microscope)

                    NavigationStack { StatisticsView(store: store) }
                        .tabItem { Label(MainTab.statistics.titleCs, systemImage: MainTab.statistics.sfSymbol) }
                        .tag(MainTab.statistics)

                    NavigationStack { SettingsView(store: store) }
                        .tabItem { Label(MainTab.settings.titleCs, systemImage: MainTab.settings.sfSymbol) }
                        .tag(MainTab.settings)
                }
            }
        }
        .fullScreenCover(isPresented: Binding(
            get: { store.activeQuizEngine != nil },
            set: { if !$0 { store.activeQuizEngine = nil } }
        )) {
            if let engine = store.activeQuizEngine {
                QuizView(store: store, engine: engine)
            }
        }
        .sheet(isPresented: Binding(
            get: { store.latestQuizResult != nil },
            set: { if !$0 { store.latestQuizResult = nil } }
        )) {
            if let result = store.latestQuizResult {
                QuizResultsView(store: store, result: result)
            }
        }
        .sheet(isPresented: $store.showOnboarding) {
            OnboardingView {
                store.completeOnboarding()
            }
        }
    }

    @ViewBuilder
    private func detailView(for tab: MainTab) -> some View {
        switch tab {
        case .home: HomeView(store: store)
        case .atlas: StudyAtlasView(store: store)
        case .microscope: VirtualMicroscopeView(store: store)
        case .statistics: StatisticsView(store: store)
        case .settings: SettingsView(store: store)
        }
    }
}

/// Persistent Deep Surgical Cobalt-Slate (#132232) navigation & anatomical system rail for iPad.
public struct ClinicalNavigationRail: View {
    @Bindable public var store: AnatomorfStore
    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    public init(store: AnatomorfStore) {
        self.store = store
    }

    public var body: some View {
        let stats = store.overallStatistics

        VStack(spacing: 0) {
            // Brand lockup
            HStack(spacing: 10) {
                ZStack {
                    RoundedRectangle(cornerRadius: 7)
                        .fill(AnatomorfTheme.prussianCobalt)
                        .frame(width: 28, height: 28)
                    Image(systemName: "figure.stand")
                        .font(.subheadline.weight(.bold))
                        .foregroundStyle(.white)
                }
                VStack(alignment: .leading, spacing: 1) {
                    Text("Anatomorf")
                        .font(.headline.weight(.bold))
                        .tracking(-0.3)
                        .foregroundStyle(.white)
                        .lineLimit(1)
                        .minimumScaleFactor(0.8)
                    Text("\(stats.totalCatalogStructures) položek · v2.0")
                        .font(AnatomorfTheme.dataFont(size: 10.5))
                        .foregroundStyle(AnatomorfTheme.railMuted)
                        .lineLimit(1)
                        .minimumScaleFactor(0.8)
                }
                Spacer(minLength: 0)
            }
            .padding(.horizontal, 16)
            .padding(.vertical, 14)

            Rectangle().fill(AnatomorfTheme.railRule).frame(height: 1)

            // Scrollable rail body so at AX5 every control, tab, and module remains reachable!
            ScrollView {
                VStack(alignment: .leading, spacing: 0) {
                    // Primary Educational Area Switcher (Anatomie | Mikrosvět)
                    AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 4) {
                        ForEach(EducationalDomain.allCases) { domain in
                            let isSelected = store.activeDomain == domain
                            let count = store.catalog.structures(in: domain).count
                            Button {
                                withAnimation(.easeOut(duration: 0.16)) {
                                    store.selectDomain(domain)
                                }
                            } label: {
                                HStack(spacing: 4) {
                                    Image(systemName: domain.sfSymbol)
                                        .font(.caption2.weight(.semibold))
                                    Text(domain.czechName)
                                        .font(.caption.weight(isSelected ? .bold : .medium))
                                        .lineLimit(1)
                                        .minimumScaleFactor(0.85)
                                    Text("\(count)")
                                        .font(AnatomorfTheme.dataFont(size: 9.5))
                                        .opacity(0.75)
                                }
                                .foregroundStyle(isSelected ? Color.white : AnatomorfTheme.railMuted)
                                .frame(maxWidth: .infinity)
                                .padding(.horizontal, 6)
                                .padding(.vertical, 7)
                                .background(
                                    isSelected ? AnatomorfTheme.prussianCobalt : Color.clear,
                                    in: RoundedRectangle(cornerRadius: 7)
                                )
                            }
                            .buttonStyle(.plain)
                        }
                    }
                    .padding(4)
                    .background(Color.black.opacity(0.22), in: RoundedRectangle(cornerRadius: 9))
                    .padding(.horizontal, 10)
                    .padding(.vertical, 10)

                    Rectangle().fill(AnatomorfTheme.railRule).frame(height: 1)

                    // Main navigation items
                    VStack(spacing: 2) {
                        ForEach(MainTab.allCases) { tab in
                            let active = store.selectedTab == tab
                            Button {
                                store.selectedTab = tab
                            } label: {
                                HStack(spacing: 12) {
                                    Image(systemName: tab.sfSymbol)
                                        .font(.subheadline.weight(.medium))
                                        .frame(minWidth: 28, alignment: .center)
                                    Text(tab.titleCs)
                                        .font(.subheadline.weight(active ? .semibold : .medium))
                                        .multilineTextAlignment(.leading)
                                        .fixedSize(horizontal: false, vertical: true)
                                    Spacer()
                                }
                                .foregroundStyle(active ? Color.white : AnatomorfTheme.railMuted)
                                .padding(.horizontal, 10)
                                .padding(.vertical, 9)
                                .background(
                                    active ? AnatomorfTheme.prussianCobalt : Color.clear,
                                    in: RoundedRectangle(cornerRadius: 8)
                                )
                            }
                            .buttonStyle(.plain)
                        }
                    }
                    .padding(.horizontal, 10)
                    .padding(.vertical, 10)

                    Rectangle().fill(AnatomorfTheme.railRule).frame(height: 1)

                    // Indexed Domain Modules Ledger (8 Anatomie systems or 8 Mikrosvět modules)
                    let domainModules = stats.moduleStatistics.filter { $0.moduleId.domain == store.activeDomain }
                    VStack(alignment: .leading, spacing: 2) {
                        HStack {
                            Text(store.activeDomain == .anatomy ? "Anatomické soustavy" : "Moduly Mikrosvěta")
                            Spacer()
                            if !dynamicTypeSize.isAccessibilitySize {
                                Text("Počet")
                            }
                        }
                        .font(.caption.weight(.semibold))
                        .foregroundStyle(AnatomorfTheme.railMuted)
                        .padding(.horizontal, 10)
                        .padding(.top, 12)
                        .padding(.bottom, 6)

                        ForEach(domainModules) { modStat in
                            let mod = modStat.moduleId
                            let isActive = store.studyState.activeModule == mod && (store.selectedTab == .home || store.selectedTab == .atlas)
                            Button {
                                let shouldSwitch = (store.selectedTab != .home && store.selectedTab != .atlas)
                                store.openModuleInAtlas(mod, switchToAtlas: shouldSwitch)
                            } label: {
                                ZStack(alignment: .leading) {
                                    VStack(alignment: .leading, spacing: 5) {
                                        HStack(alignment: .firstTextBaseline, spacing: 10) {
                                            Circle()
                                                .fill(mod.accentColor)
                                                .frame(width: 8, height: 8)
                                            VStack(alignment: .leading, spacing: 1) {
                                                Text(mod.czechName)
                                                    .font(.subheadline.weight(.semibold))
                                                    .foregroundStyle(.white)
                                                    .multilineTextAlignment(.leading)
                                                    .fixedSize(horizontal: false, vertical: true)
                                                Text(mod.latinName)
                                                    .font(AnatomorfTheme.latinFont(size: 11))
                                                    .foregroundStyle(AnatomorfTheme.railMuted)
                                                    .multilineTextAlignment(.leading)
                                                    .fixedSize(horizontal: false, vertical: true)
                                            }
                                            Spacer(minLength: 4)
                                            Text("\(modStat.availableCount)")
                                                .font(AnatomorfTheme.dataFont(size: 11))
                                                .foregroundStyle(AnatomorfTheme.railMuted)
                                        }
                                        GeometryReader { barGeo in
                                            ZStack(alignment: .leading) {
                                                RoundedRectangle(cornerRadius: 1)
                                                    .fill(Color.white.opacity(0.08))
                                                    .frame(height: 2)
                                                RoundedRectangle(cornerRadius: 1)
                                                    .fill(mod.accentColor)
                                                    .frame(
                                                        width: max(modStat.masteredCount > 0 ? 6 : 0, barGeo.size.width * modStat.masteryFraction),
                                                        height: 2
                                                    )
                                            }
                                        }
                                        .frame(height: 2)
                                        .padding(.leading, 18)
                                    }
                                    .padding(.horizontal, 10)
                                    .padding(.vertical, 8)
                                    .background(
                                        isActive ? AnatomorfTheme.railElevated(for: colorScheme) : Color.clear,
                                        in: RoundedRectangle(cornerRadius: 8)
                                    )

                                    if isActive {
                                        RoundedRectangle(cornerRadius: 2)
                                            .fill(Color.white)
                                            .frame(width: 3, height: 28)
                                    }
                                }
                            }
                            .buttonStyle(.plain)
                        }
                    }
                    .padding(.horizontal, 10)
                    .padding(.bottom, 12)
                }
            }

            // Bottom Rank & XP Strip
            VStack(alignment: .leading, spacing: 7) {
                AdaptiveAxisStack(horizontalAlignment: .firstTextBaseline, verticalAlignment: .leading, spacing: 4) {
                    Text("Úroveň \(stats.rankInfo.level) · \(stats.rankInfo.fullTitleCs)")
                        .font(.caption.weight(.semibold))
                        .foregroundStyle(.white)
                        .fixedSize(horizontal: false, vertical: true)
                    if !dynamicTypeSize.isAccessibilitySize { Spacer() }
                    Text("\(stats.totalXP) XP")
                        .font(AnatomorfTheme.dataFont(size: 11, weight: .semibold))
                        .foregroundStyle(Color(hex: "#82B2EC"))
                }
                GeometryReader { g in
                    ZStack(alignment: .leading) {
                        Capsule().fill(Color.white.opacity(0.12)).frame(height: 4)
                        Capsule()
                            .fill(Color(hex: "#4D8EE0"))
                            .frame(width: max(6, g.size.width * stats.rankInfo.progressFraction), height: 4)
                    }
                }
                .frame(height: 4)
            }
            .padding(.horizontal, 16)
            .padding(.vertical, 14)
            .background(Color.black.opacity(0.18))
            .overlay(alignment: .top) {
                Rectangle().fill(AnatomorfTheme.railRule).frame(height: 1)
            }
        }
        .dynamicTypeSize(...DynamicTypeSize.accessibility2)
        .background(AnatomorfTheme.railBackground(for: colorScheme), ignoresSafeAreaEdges: [.bottom, .leading])
        .background(AnatomorfTheme.alabasterGround(for: colorScheme), ignoresSafeAreaEdges: .top)
    }
}

/// Standard iPadOS sidebar visibility toggle (`sidebar.left`) matching native NavigationSplitView behavior.
public struct SidebarToggleButton: View {
    public enum Style {
        case workbenchToolbar
        case navigationBar
    }

    @Bindable public var store: AnatomorfStore
    public var style: Style
    @Environment(\.colorScheme) private var colorScheme

    public init(store: AnatomorfStore, style: Style = .workbenchToolbar) {
        self.store = store
        self.style = style
    }

    public var body: some View {
        Button {
            withAnimation(.spring(response: 0.28, dampingFraction: 0.88)) {
                store.isSidebarVisible.toggle()
            }
        } label: {
            if style == .workbenchToolbar {
                Image(systemName: "sidebar.left")
                    .font(.system(size: 13.5, weight: .semibold))
                    .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                    .frame(width: 30, height: 28)
                    .background(AnatomorfTheme.lightboxSurface(for: colorScheme), in: RoundedRectangle(cornerRadius: 7))
                    .overlay(RoundedRectangle(cornerRadius: 7).stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
            } else {
                Label(
                    store.isSidebarVisible ? "Skrýt postranní panel" : "Zobrazit postranní panel",
                    systemImage: "sidebar.left"
                )
            }
        }
        .buttonStyle(.plain)
        .keyboardShortcut("s", modifiers: [.command, .control])
        .accessibilityLabel(store.isSidebarVisible ? "Skrýt postranní panel" : "Zobrazit postranní panel")
    }
}
