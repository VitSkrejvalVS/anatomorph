import AnatomorfCore
import SwiftUI
import UniformTypeIdentifiers

public struct AnatomorfBackupDocument: FileDocument {
    public static var readableContentTypes: [UTType] { [.json] }
    public var data: Data

    public init(data: Data) {
        self.data = data
    }

    public init(configuration: ReadConfiguration) throws {
        self.data = configuration.file.regularFileContents ?? Data()
    }

    public func fileWrapper(configuration: WriteConfiguration) throws -> FileWrapper {
        FileWrapper(regularFileWithContents: data)
    }
}

public struct SettingsView: View {
    @Bindable public var store: AnatomorfStore
    @Environment(\.horizontalSizeClass) private var hSizeClass

    @State private var showResetConfirmation: Bool = false
    @State private var showExporter: Bool = false
    @State private var showImporter: Bool = false
    @State private var exportDoc: AnatomorfBackupDocument?
    @State private var statusAlertMessage: String?

    public init(store: AnatomorfStore) {
        self.store = store
    }

    public var body: some View {
        Form {
            Section("Názvosloví a vzhled") {
                Picker("Jazyk názvosloví", selection: Binding(
                    get: { store.settings.terminology },
                    set: { val in store.updateSettings { $0.terminology = val } }
                )) {
                    ForEach(TerminologyMode.allCases) { mode in
                        Text(mode.czechName).tag(mode)
                    }
                }

                Picker("Vzhled aplikace", selection: Binding(
                    get: { store.settings.appearance },
                    set: { val in store.updateSettings { $0.appearance = val } }
                )) {
                    ForEach(AppAppearance.allCases) { app in
                        Text(app.czechName).tag(app)
                    }
                }
            }

            Section("Kvíz a odezva") {
                Toggle("Zvukové efekty", isOn: Binding(
                    get: { store.settings.soundEffectsEnabled },
                    set: { val in store.updateSettings { $0.soundEffectsEnabled = val } }
                ))

                Toggle("Haptická odezva", isOn: Binding(
                    get: { store.settings.hapticsEnabled },
                    set: { val in store.updateSettings { $0.hapticsEnabled = val } }
                ))

                Toggle("Automatický přechod na další otázku", isOn: Binding(
                    get: { store.settings.autoAdvanceEnabled },
                    set: { val in store.updateSettings { $0.autoAdvanceEnabled = val } }
                ))

                VStack(alignment: .leading) {
                    HStack {
                        Text("Rychlost přechodu mezi otázkami")
                        Spacer()
                        Text(String(format: "%.1f s", store.settings.transitionDelaySeconds))
                            .foregroundStyle(.secondary)
                    }
                    Slider(
                        value: Binding(
                            get: { store.settings.transitionDelaySeconds },
                            set: { val in store.updateSettings { $0.transitionDelaySeconds = val } }
                        ),
                        in: 0.5...3.0,
                        step: 0.1
                    )
                }

                Picker("Výchozí obtížnost", selection: Binding(
                    get: { store.settings.defaultDifficulty },
                    set: { val in store.updateSettings { $0.defaultDifficulty = val } }
                )) {
                    ForEach(DifficultyFilter.allCases) { diff in
                        Text(diff.czechName).tag(diff)
                    }
                }

                Picker("Výchozí počet otázek / režim", selection: Binding(
                    get: { store.settings.defaultQuizMode },
                    set: { val in store.updateSettings { $0.defaultQuizMode = val } }
                )) {
                    ForEach([QuizMode.tenQuestions, .twentyQuestions, .all, .endless]) { mode in
                        Text(mode.czechName).tag(mode)
                    }
                }
            }

            Section("Atlas") {
                Picker("Zobrazení popisků v atlasu", selection: Binding(
                    get: { store.settings.atlasLabelMode },
                    set: { val in store.updateSettings { $0.atlasLabelMode = val } }
                )) {
                    ForEach(LabelDisplayMode.allCases) { mode in
                        Text(mode.czechName).tag(mode)
                    }
                }

                NavigationLink {
                    BookmarksManagerView(store: store)
                } label: {
                    HStack {
                        Text("Správa uložených struktur")
                        Spacer()
                        Text("\(store.bookmarkedStructureIds.count)")
                            .foregroundStyle(.secondary)
                    }
                }
            }

            Section("Data a záloha") {
                Button("Exportovat uživatelský pokrok (JSON)") {
                    do {
                        let data = try store.exportBackupData()
                        exportDoc = AnatomorfBackupDocument(data: data)
                        showExporter = true
                    } catch {
                        statusAlertMessage = error.localizedDescription
                    }
                }

                Button("Importovat uživatelský pokrok (JSON)") {
                    showImporter = true
                }

                Button("Obnovit statistiky", role: .destructive) {
                    showResetConfirmation = true
                }
            }

            Section("Informace") {
                Button("Znovu zobrazit úvodní průvodce") {
                    store.showOnboarding = true
                }

                NavigationLink("Zdroje a licence") {
                    AttributionAndLicensesView(store: store)
                }

                NavigationLink("O aplikaci Anatomorf") {
                    AboutAnatomorfView(store: store)
                }
            }
        }
        .navigationTitle("Nastavení")
        .toolbar {
            if hSizeClass == .regular {
                ToolbarItem(placement: .topBarLeading) {
                    SidebarToggleButton(store: store, style: .navigationBar)
                }
            }
        }
        .confirmationDialog(
            "Opravdu chceš smazat všechny statistiky a pokrok?",
            isPresented: $showResetConfirmation,
            titleVisibility: .visible
        ) {
            Button("Smazat všechny statistiky", role: .destructive) {
                store.resetAllStatistics()
                statusAlertMessage = "Statistiky byly úspěšně obnoveny."
            }
            Button("Zrušit", role: .cancel) {}
        } message: {
            Text("Tato akce nevratně vynuluje úroveň, XP, historii kvízů i znalost jednotlivých struktur.")
        }
        .fileExporter(
            isPresented: $showExporter,
            document: exportDoc,
            contentType: .json,
            defaultFilename: "anatomorf-pokrok"
        ) { result in
            switch result {
            case .success:
                statusAlertMessage = "Záloha pokroku byla úspěšně uložena."
            case .failure(let error):
                statusAlertMessage = "Export selhal: \(error.localizedDescription)"
            }
        }
        .fileImporter(isPresented: $showImporter, allowedContentTypes: [.json]) { result in
            switch result {
            case .success(let url):
                let accessing = url.startAccessingSecurityScopedResource()
                defer { if accessing { url.stopAccessingSecurityScopedResource() } }
                do {
                    let data = try Data(contentsOf: url)
                    try store.importBackupData(data)
                    statusAlertMessage = "Pokrok byl úspěšně importován."
                } catch {
                    statusAlertMessage = "Import selhal: \(error.localizedDescription)"
                }
            case .failure(let error):
                statusAlertMessage = "Import selhal: \(error.localizedDescription)"
            }
        }
        .alert("Anatomorf", isPresented: Binding(
            get: { statusAlertMessage != nil },
            set: { if !$0 { statusAlertMessage = nil } }
        )) {
            Button("OK", role: .cancel) {}
        } message: {
            Text(statusAlertMessage ?? "")
        }
    }
}

public struct BookmarksManagerView: View {
    @Bindable public var store: AnatomorfStore

    public init(store: AnatomorfStore) {
        self.store = store
    }

    private var bookmarkedStructures: [AnatomicalStructure] {
        store.catalog.structures.filter { store.isBookmarked($0.id) }
    }

    public var body: some View {
        List {
            if bookmarkedStructures.isEmpty {
                ContentUnavailableView(
                    "Zatím žádné uložené struktury",
                    systemImage: "bookmark",
                    description: Text("V atlasu klepni na „Uložit k procvičení“ a vytvoř si vlastní výběr.")
                )
            } else {
                ForEach(bookmarkedStructures) { s in
                    AdaptiveAxisStack(horizontalAlignment: .center, verticalAlignment: .leading, spacing: 8) {
                        VStack(alignment: .leading, spacing: 2) {
                            Text(s.names.cs)
                                .font(.body.weight(.semibold))
                                .fixedSize(horizontal: false, vertical: true)
                            Text(s.names.la)
                                .font(.caption.italic())
                                .foregroundStyle(.secondary)
                                .fixedSize(horizontal: false, vertical: true)
                        }
                        Spacer()
                        Button("Atlas") {
                            store.openInAtlas(structureId: s.id)
                        }
                        .buttonStyle(.bordered)
                        .controlSize(.small)
                    }
                    .swipeActions {
                        Button("Odebrat", role: .destructive) {
                            store.toggleBookmark(for: s.id)
                        }
                    }
                }
            }
        }
        .navigationTitle("Uložené struktury")
    }
}

public struct AttributionAndLicensesView: View {
    @Bindable public var store: AnatomorfStore

    public init(store: AnatomorfStore) {
        self.store = store
    }

    public var body: some View {
        List {
            Section("Anatomické nomenklaturní zdroje") {
                ForEach(store.catalog.references) { ref in
                    VStack(alignment: .leading, spacing: 3) {
                        Text(ref.title).font(.subheadline.bold())
                        Text(ref.authority).font(.caption).foregroundStyle(.secondary)
                    }
                }
            }

            Section("Licence anatomických ilustrací (\(store.assetManifest.entries.count) tabulí)") {
                ForEach(store.assetManifest.entries) { entry in
                    VStack(alignment: .leading, spacing: 3) {
                        Text(entry.title).font(.subheadline.bold())
                        Text("\(entry.author) · Licence: \(entry.license)")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                        Text("Stav revize: \(entry.reviewStatus)")
                            .font(.caption2)
                            .foregroundStyle(.tertiary)
                    }
                }
            }
        }
        .navigationTitle("Zdroje a licence")
    }
}

public struct AboutAnatomorfView: View {
    @Bindable public var store: AnatomorfStore

    public init(store: AnatomorfStore) {
        self.store = store
    }

    public var body: some View {
        List {
            Section {
                VStack(alignment: .leading, spacing: 8) {
                    Text("Anatomorf")
                        .font(.title.bold())
                    Text("Interaktivní kvíz a studijní atlas lidské anatomie v češtině s latinským názvoslovím dle Terminologia Anatomica.")
                        .font(.body)
                        .foregroundStyle(.secondary)
                }
                .padding(.vertical, 6)
            }
            Section("Katalog verze \(store.catalog.version)") {
                LabeledContent("Anatomických soustav", value: "\(AnatomicalModuleID.allCases.count)")
                LabeledContent("Kanonických struktur", value: "\(store.catalog.structures.count)")
                LabeledContent("Vektorových tabulí", value: "\(store.assetManifest.entries.count)")
                LabeledContent("Režim provozu", value: "100 % offline")
            }
        }
        .navigationTitle("O aplikaci")
    }
}
