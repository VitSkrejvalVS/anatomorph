import Foundation

/// Pure state container and navigation helper for Study Mode ("Režim studia").
/// Note: Study taps NEVER grant repeatable XP.
public struct StudySessionState: Sendable, Hashable {
    public var activeModule: AnatomicalModuleID
    public var activeRegion: AnatomicalRegionID
    public var activeIllustrationId: String
    public var activeLayer: AnatomicalLayer
    public var sexVariant: AnatomicalSexVariant
    public var selectedStructureId: String?
    public var labelDisplayMode: LabelDisplayMode
    public var showKnowledgeOverlay: Bool
    public var viewportTransform: ViewportTransform

    public init(
        activeModule: AnatomicalModuleID = .skeletal,
        activeRegion: AnatomicalRegionID = .wholeBody,
        activeIllustrationId: String = "skeleton_anterior",
        activeLayer: AnatomicalLayer = .superficial,
        sexVariant: AnatomicalSexVariant = .neutral,
        selectedStructureId: String? = nil,
        labelDisplayMode: LabelDisplayMode = .czechAndLatin,
        showKnowledgeOverlay: Bool = false,
        viewportTransform: ViewportTransform = ViewportTransform()
    ) {
        self.activeModule = activeModule
        self.activeRegion = activeRegion
        self.activeIllustrationId = activeIllustrationId
        self.activeLayer = activeLayer
        self.sexVariant = sexVariant
        self.selectedStructureId = selectedStructureId
        self.labelDisplayMode = labelDisplayMode
        self.showKnowledgeOverlay = showKnowledgeOverlay
        self.viewportTransform = viewportTransform
    }
}

public enum StudyNavigationCoordinator {
    /// Navigates Study Mode automatically to the best module, perspective, and layer showing `structureId`.
    public static func focusStructure(
        _ structureId: String,
        in state: inout StudySessionState,
        catalog: AnatomyCatalog,
        repository: IllustrationRepository
    ) {
        guard let structure = catalog.structure(id: structureId) else { return }
        state.selectedStructureId = structureId

        let preferredModule = structure.modules.contains(state.activeModule)
            ? state.activeModule
            : structure.primaryModule

        if let best = repository.bestMetadata(
            for: structureId,
            preferredModule: preferredModule,
            preferredSex: state.sexVariant
        ) {
            state.activeModule = best.moduleId
            state.activeRegion = best.regionId
            state.activeIllustrationId = best.id
            state.sexVariant = best.sexVariant
            if let compiled = try? repository.loadCompiled(id: best.id),
               let element = compiled.elementsByStructureId[structureId]?.first {
                state.activeLayer = element.element.layer
                state.viewportTransform.focus(
                    on: element.exactBounds,
                    viewBox: compiled.illustration.viewBox,
                    targetZoom: max(1.6, state.viewportTransform.zoomScale)
                )
            } else {
                state.activeLayer = best.defaultLayer
            }
        } else {
            // Non-visual items (e.g. microbial species profiles or processes without a direct path)
            // still open cleanly in their primary module with that module's overview plate.
            state.activeModule = preferredModule
            if let fallback = repository.metadata(for: preferredModule).first {
                state.activeRegion = fallback.regionId
                state.activeIllustrationId = fallback.id
                state.activeLayer = fallback.defaultLayer
                state.sexVariant = fallback.sexVariant
                state.viewportTransform.reset()
            }
        }
    }
}
