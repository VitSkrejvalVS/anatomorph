import AnatomorfCore
import SwiftUI

public struct PerspectiveControlsBar: View {
    public let availablePlates: [IllustrationRepository.IllustrationIndexItem]
    @Binding public var activeIllustrationId: String
    @Binding public var activeLayer: AnatomicalLayer
    public let onResetOverview: (() -> Void)?

    @Environment(\.colorScheme) private var colorScheme
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize
    @State private var lastPlateByGroup: [String: String] = [:]

    public init(
        availablePlates: [IllustrationRepository.IllustrationIndexItem],
        activeIllustrationId: Binding<String>,
        activeLayer: Binding<AnatomicalLayer>,
        onResetOverview: (() -> Void)? = nil
    ) {
        self.availablePlates = availablePlates
        self._activeIllustrationId = activeIllustrationId
        self._activeLayer = activeLayer
        self.onResetOverview = onResetOverview
    }

    // MARK: - Part & View Grouping Metadata

    private struct PlateMeta {
        let groupId: String
        let groupTitle: String
        let groupOrder: Int
        let viewLabel: String
        let viewOrder: Int
    }

    private struct PartGroup: Identifiable {
        let id: String
        let title: String
        let order: Int
        let plates: [IllustrationRepository.IllustrationIndexItem]
    }

    private static let explicitMeta: [String: PlateMeta] = [
        // Skeleton
        "skeleton_skull_anterior": PlateMeta(groupId: "skull", groupTitle: "Lebka", groupOrder: 10, viewLabel: "Zepředu", viewOrder: 0),
        "skeleton_skull_lateral": PlateMeta(groupId: "skull", groupTitle: "Lebka", groupOrder: 10, viewLabel: "Z boku", viewOrder: 1),
        "skeleton_spine_lateral": PlateMeta(groupId: "spine", groupTitle: "Páteř", groupOrder: 20, viewLabel: "Z boku", viewOrder: 0),
        "skeleton_pelvis_anterior": PlateMeta(groupId: "pelvis", groupTitle: "Pánev", groupOrder: 30, viewLabel: "Zepředu", viewOrder: 0),
        "skeleton_hand_anterior": PlateMeta(groupId: "hand", groupTitle: "Ruka", groupOrder: 40, viewLabel: "Zepředu", viewOrder: 0),
        "skeleton_foot_superior": PlateMeta(groupId: "foot", groupTitle: "Chodidlo", groupOrder: 50, viewLabel: "Shora", viewOrder: 0),

        // Joints (Klouby a vazy)
        "joints_synovial_section": PlateMeta(groupId: "synovial", groupTitle: "Synoviální kloub", groupOrder: 10, viewLabel: "Řez", viewOrder: 0),
        "joints_knee_anterior": PlateMeta(groupId: "knee", groupTitle: "Koleno", groupOrder: 20, viewLabel: "Zepředu", viewOrder: 0),
        "joints_knee_sagittal": PlateMeta(groupId: "knee", groupTitle: "Koleno", groupOrder: 20, viewLabel: "Boční řez", viewOrder: 1),
        "joints_shoulder_anterior": PlateMeta(groupId: "shoulder", groupTitle: "Rameno", groupOrder: 30, viewLabel: "Zepředu", viewOrder: 0),
        "joints_shoulder_coronal": PlateMeta(groupId: "shoulder", groupTitle: "Rameno", groupOrder: 30, viewLabel: "Frontální řez", viewOrder: 1),
        "joints_hip_anterior": PlateMeta(groupId: "hip", groupTitle: "Kyčel", groupOrder: 40, viewLabel: "Zepředu", viewOrder: 0),
        "joints_hip_coronal": PlateMeta(groupId: "hip", groupTitle: "Kyčel", groupOrder: 40, viewLabel: "Frontální řez", viewOrder: 1),
        "joints_elbow_anterior": PlateMeta(groupId: "elbow", groupTitle: "Loket", groupOrder: 50, viewLabel: "Zepředu", viewOrder: 0),
        "joints_ankle_lateral": PlateMeta(groupId: "ankle", groupTitle: "Kotník", groupOrder: 60, viewLabel: "Zevní", viewOrder: 0),
        "joints_ankle_medial": PlateMeta(groupId: "ankle", groupTitle: "Kotník", groupOrder: 60, viewLabel: "Vnitřní", viewOrder: 1),
        "joints_wrist_anterior": PlateMeta(groupId: "wrist", groupTitle: "Zápěstí", groupOrder: 70, viewLabel: "Zepředu", viewOrder: 0),
        "joints_spine_ligaments": PlateMeta(groupId: "spine_ligs", groupTitle: "Páteř", groupOrder: 80, viewLabel: "Řez", viewOrder: 0),

        // Internal Organs
        "organs_heart_anterior": PlateMeta(groupId: "heart", groupTitle: "Srdce", groupOrder: 10, viewLabel: "Zepředu", viewOrder: 0),
        "organs_heart_posterior": PlateMeta(groupId: "heart", groupTitle: "Srdce", groupOrder: 10, viewLabel: "Zezadu", viewOrder: 1),
        "organs_heart_section": PlateMeta(groupId: "heart", groupTitle: "Srdce", groupOrder: 10, viewLabel: "Vnitřní řez", viewOrder: 2),
        "organs_heart_wall_layers": PlateMeta(groupId: "heart", groupTitle: "Srdce", groupOrder: 10, viewLabel: "Vrstvy", viewOrder: 3),
        "organs_heart_conduction": PlateMeta(groupId: "heart", groupTitle: "Srdce", groupOrder: 10, viewLabel: "Převodní", viewOrder: 4),
        "organs_heart_coronary": PlateMeta(groupId: "heart", groupTitle: "Srdce", groupOrder: 10, viewLabel: "Věnčité", viewOrder: 5),
        "organs_kidney_section": PlateMeta(groupId: "kidney", groupTitle: "Ledvina", groupOrder: 20, viewLabel: "Řez", viewOrder: 0),
        "organs_digestive_section": PlateMeta(groupId: "digestive", groupTitle: "Trávicí soustava", groupOrder: 30, viewLabel: "Přehled", viewOrder: 0),

        // Brain (multi-angle single organ)
        "brain_lateral": PlateMeta(groupId: "brain", groupTitle: "Mozek", groupOrder: 10, viewLabel: "Z boku", viewOrder: 0),
        "brain_sagittal": PlateMeta(groupId: "brain", groupTitle: "Mozek", groupOrder: 10, viewLabel: "Sagitální řez", viewOrder: 1),
        "brain_coronal": PlateMeta(groupId: "brain", groupTitle: "Mozek", groupOrder: 10, viewLabel: "Frontální řez", viewOrder: 2),
        "brain_horizontal": PlateMeta(groupId: "brain", groupTitle: "Mozek", groupOrder: 10, viewLabel: "Příčný řez", viewOrder: 3),
        "brain_superior": PlateMeta(groupId: "brain", groupTitle: "Mozek", groupOrder: 10, viewLabel: "Shora", viewOrder: 4),
        "brain_inferior": PlateMeta(groupId: "brain", groupTitle: "Mozek", groupOrder: 10, viewLabel: "Zdola", viewOrder: 5),

        // Arteries, Nerves, Veins, Lymphatic regional plates
        "arteries_coronary": PlateMeta(groupId: "coronary", groupTitle: "Věnčité tepny", groupOrder: 10, viewLabel: "Zepředu", viewOrder: 0),
        "arteries_cerebral": PlateMeta(groupId: "cerebral", groupTitle: "Willisův okruh", groupOrder: 20, viewLabel: "Zdola", viewOrder: 0),
        "nerves_cranial": PlateMeta(groupId: "cranial", groupTitle: "Hlavové nervy", groupOrder: 10, viewLabel: "Zdola", viewOrder: 0),
        "nerves_plexuses": PlateMeta(groupId: "plexuses", groupTitle: "Nervové pleteně", groupOrder: 20, viewLabel: "Zepředu", viewOrder: 0),
        "veins_portal": PlateMeta(groupId: "portal", groupTitle: "Portální systém", groupOrder: 10, viewLabel: "Zepředu", viewOrder: 0),
        "lymphatic_thorax_detail": PlateMeta(groupId: "thorax_lymph", groupTitle: "Hrudní mízovod", groupOrder: 10, viewLabel: "Zepředu", viewOrder: 0),

        // Whole-body multi-layer / sex-variant view labels
        "organs_anterior_male": PlateMeta(groupId: "whole_body", groupTitle: "Celé tělo", groupOrder: 0, viewLabel: "Muž · Zepředu", viewOrder: 0),
        "organs_anterior_female": PlateMeta(groupId: "whole_body", groupTitle: "Celé tělo", groupOrder: 0, viewLabel: "Žena · Zepředu", viewOrder: 1),
        "organs_posterior": PlateMeta(groupId: "whole_body", groupTitle: "Celé tělo", groupOrder: 0, viewLabel: "Zezadu", viewOrder: 2),
        "muscles_anterior_superficial": PlateMeta(groupId: "whole_body", groupTitle: "Celé tělo", groupOrder: 0, viewLabel: "Zepředu · Povrchové", viewOrder: 0),
        "muscles_anterior_deep": PlateMeta(groupId: "whole_body", groupTitle: "Celé tělo", groupOrder: 0, viewLabel: "Zepředu · Hluboké", viewOrder: 1),
        "muscles_posterior_superficial": PlateMeta(groupId: "whole_body", groupTitle: "Celé tělo", groupOrder: 0, viewLabel: "Zezadu · Povrchové", viewOrder: 2),
        "muscles_posterior_deep": PlateMeta(groupId: "whole_body", groupTitle: "Celé tělo", groupOrder: 0, viewLabel: "Zezadu · Hluboké", viewOrder: 3),
        "muscles_lateral": PlateMeta(groupId: "whole_body", groupTitle: "Celé tělo", groupOrder: 0, viewLabel: "Z boku", viewOrder: 4),
        "veins_anterior_superficial": PlateMeta(groupId: "whole_body", groupTitle: "Celé tělo", groupOrder: 0, viewLabel: "Zepředu · Povrchové", viewOrder: 0),
        "veins_anterior_deep": PlateMeta(groupId: "whole_body", groupTitle: "Celé tělo", groupOrder: 0, viewLabel: "Zepředu · Hluboké", viewOrder: 1),
        "veins_posterior": PlateMeta(groupId: "whole_body", groupTitle: "Celé tělo", groupOrder: 0, viewLabel: "Zezadu", viewOrder: 2),

        // Mikrosvět 2.0 plates
        "micro_cell_general": PlateMeta(groupId: "micro_cell_general", groupTitle: "Buňka · Řez", groupOrder: 10, viewLabel: "Řez", viewOrder: 0),
        "micro_cell_nucleus": PlateMeta(groupId: "micro_cell_nucleus", groupTitle: "Jádro", groupOrder: 20, viewLabel: "Řez", viewOrder: 0),
        "micro_cell_mitochondrion": PlateMeta(groupId: "micro_cell_mitochondrion", groupTitle: "Mitochondrie", groupOrder: 30, viewLabel: "Řez", viewOrder: 0),
        "micro_cell_er_golgi": PlateMeta(groupId: "micro_cell_er_golgi", groupTitle: "ER & Golgi", groupOrder: 40, viewLabel: "Schéma", viewOrder: 0),
        "micro_cell_specialized": PlateMeta(groupId: "micro_cell_specialized", groupTitle: "Spec. buňky", groupOrder: 50, viewLabel: "Přehled", viewOrder: 0),
        "micro_bact_gram_pos": PlateMeta(groupId: "micro_bact_gram_pos", groupTitle: "Gram+", groupOrder: 10, viewLabel: "Řez", viewOrder: 0),
        "micro_bact_gram_neg": PlateMeta(groupId: "micro_bact_gram_neg", groupTitle: "Gram−", groupOrder: 20, viewLabel: "Řez", viewOrder: 0),
        "micro_bact_cell_wall": PlateMeta(groupId: "micro_bact_cell_wall", groupTitle: "Stěna G+/G−", groupOrder: 30, viewLabel: "Řez", viewOrder: 0),
        "micro_bact_morphology": PlateMeta(groupId: "micro_bact_morphology", groupTitle: "Morfologie", groupOrder: 40, viewLabel: "Přehled", viewOrder: 0),
        "micro_vir_enveloped": PlateMeta(groupId: "micro_vir_enveloped", groupTitle: "Obalený virus", groupOrder: 10, viewLabel: "Řez", viewOrder: 0),
        "micro_vir_non_enveloped": PlateMeta(groupId: "micro_vir_non_enveloped", groupTitle: "Neobalený", groupOrder: 20, viewLabel: "Řez", viewOrder: 0),
        "micro_vir_retrovirus": PlateMeta(groupId: "micro_vir_retrovirus", groupTitle: "Retrovirus", groupOrder: 30, viewLabel: "Řez", viewOrder: 0),
        "micro_vir_bacteriophage": PlateMeta(groupId: "micro_vir_bacteriophage", groupTitle: "Bakteriofág T4", groupOrder: 40, viewLabel: "Schéma", viewOrder: 0),
        "micro_vir_morphology": PlateMeta(groupId: "micro_vir_morphology", groupTitle: "Typy virů", groupOrder: 50, viewLabel: "Přehled", viewOrder: 0),
        "micro_myc_yeast": PlateMeta(groupId: "micro_myc_yeast", groupTitle: "Kvasinka", groupOrder: 10, viewLabel: "Řez", viewOrder: 0),
        "micro_myc_hypha": PlateMeta(groupId: "micro_myc_hypha", groupTitle: "Hýfa & mycelium", groupOrder: 20, viewLabel: "Schéma", viewOrder: 0),
        "micro_myc_molds": PlateMeta(groupId: "micro_myc_molds", groupTitle: "Plísně", groupOrder: 30, viewLabel: "Přehled", viewOrder: 0),
        "micro_par_protozoa": PlateMeta(groupId: "micro_par_protozoa", groupTitle: "Prvoci", groupOrder: 10, viewLabel: "Přehled", viewOrder: 0),
        "micro_par_helminths": PlateMeta(groupId: "micro_par_helminths", groupTitle: "Helminti", groupOrder: 20, viewLabel: "Přehled", viewOrder: 0),
        "micro_par_lifecycles": PlateMeta(groupId: "micro_par_lifecycles", groupTitle: "Životní cykly", groupOrder: 30, viewLabel: "Schéma", viewOrder: 0),
        "micro_imm_cells": PlateMeta(groupId: "micro_imm_cells", groupTitle: "Imunitní buňky", groupOrder: 10, viewLabel: "Přehled", viewOrder: 0),
        "micro_imm_antibody": PlateMeta(groupId: "micro_imm_antibody", groupTitle: "Protilátka Ig", groupOrder: 20, viewLabel: "Schéma", viewOrder: 0),
        "micro_imm_presentation": PlateMeta(groupId: "micro_imm_presentation", groupTitle: "MHC & TCR", groupOrder: 30, viewLabel: "Schéma", viewOrder: 0),
        "micro_hist_epithelia": PlateMeta(groupId: "micro_hist_epithelia", groupTitle: "Epitely", groupOrder: 10, viewLabel: "Přehled", viewOrder: 0),
        "micro_hist_connective": PlateMeta(groupId: "micro_hist_connective", groupTitle: "Pojiva & krev", groupOrder: 20, viewLabel: "Přehled", viewOrder: 0),
        "micro_hist_muscle_nerve": PlateMeta(groupId: "micro_hist_muscle_nerve", groupTitle: "Sval & nerv", groupOrder: 30, viewLabel: "Přehled", viewOrder: 0),
        "micro_hist_organs": PlateMeta(groupId: "micro_hist_organs", groupTitle: "Orgány", groupOrder: 40, viewLabel: "Přehled", viewOrder: 0),
        "micro_mol_dna_nucleotide": PlateMeta(groupId: "micro_mol_dna_nucleotide", groupTitle: "DNA & ATP", groupOrder: 10, viewLabel: "Schéma", viewOrder: 0),
        "micro_mol_chromosome": PlateMeta(groupId: "micro_mol_chromosome", groupTitle: "Chromozom", groupOrder: 20, viewLabel: "Schéma", viewOrder: 0),
        "micro_mol_expression": PlateMeta(groupId: "micro_mol_expression", groupTitle: "Transkripce", groupOrder: 30, viewLabel: "Schéma", viewOrder: 0),
        "micro_mol_division": PlateMeta(groupId: "micro_mol_division", groupTitle: "Mitóza & meióza", groupOrder: 40, viewLabel: "Schéma", viewOrder: 0),
    ]

    private static let perspectiveOrder: [AnatomicalPerspective: Int] = [
        .anterior: 0, .posterior: 1, .lateralLeft: 2, .lateralRight: 3,
        .superior: 4, .inferior: 5, .sagittalSection: 6, .coronalSection: 7,
        .horizontalSection: 8, .crossSection: 9, .diagram: 10
    ]

    private func meta(for plate: IllustrationRepository.IllustrationIndexItem) -> PlateMeta {
        if let mapped = Self.explicitMeta[plate.id] {
            return mapped
        }
        let pOrder = Self.perspectiveOrder[plate.perspective] ?? 12
        if plate.regionId == .wholeBody {
            var label = plate.perspective.shortLabel
            if plate.sexVariant == .male {
                label = "Muž · \(label)"
            } else if plate.sexVariant == .female {
                label = "Žena · \(label)"
            } else if plate.defaultLayer == .deep {
                label = "\(label) · Hluboké"
            }
            return PlateMeta(groupId: "whole_body", groupTitle: "Celé tělo", groupOrder: 0, viewLabel: label, viewOrder: pOrder)
        }
        return PlateMeta(
            groupId: plate.id,
            groupTitle: plate.regionId.czechName,
            groupOrder: 100,
            viewLabel: plate.perspective.shortLabel,
            viewOrder: pOrder
        )
    }

    private var partGroups: [PartGroup] {
        var bucketed: [String: (title: String, order: Int, plates: [IllustrationRepository.IllustrationIndexItem])] = [:]
        for plate in availablePlates {
            let m = meta(for: plate)
            if var existing = bucketed[m.groupId] {
                existing.plates.append(plate)
                bucketed[m.groupId] = existing
            } else {
                bucketed[m.groupId] = (m.groupTitle, m.groupOrder, [plate])
            }
        }
        return bucketed.map { gid, entry in
            let sortedPlates = entry.plates.sorted { lhs, rhs in
                let lm = meta(for: lhs)
                let rm = meta(for: rhs)
                if lm.viewOrder != rm.viewOrder { return lm.viewOrder < rm.viewOrder }
                return lhs.id < rhs.id
            }
            return PartGroup(id: gid, title: entry.title, order: entry.order, plates: sortedPlates)
        }
        .sorted { lhs, rhs in
            if lhs.order != rhs.order { return lhs.order < rhs.order }
            return lhs.id < rhs.id
        }
    }

    private var activePlate: IllustrationRepository.IllustrationIndexItem? {
        availablePlates.first(where: { $0.id == activeIllustrationId })
    }

    private var activeGroup: PartGroup? {
        partGroups.first(where: { group in
            group.plates.contains(where: { $0.id == activeIllustrationId })
        }) ?? partGroups.first
    }

    private var showViewSwitcherRow: Bool {
        let multiView = (activeGroup?.plates.count ?? 0) > 1
        let multiLayer = (activePlate?.availableLayers.count ?? 0) > 1
        return multiView || multiLayer
    }

    // MARK: - Body

    public var body: some View {
        VStack(spacing: 0) {
            if showViewSwitcherRow, let group = activeGroup {
                viewSwitcherRow(for: group)
                Rectangle()
                    .fill(AnatomorfTheme.hairlineRule(for: colorScheme))
                    .frame(height: 1)
            }

            partSelectorRow
        }
        .background(AnatomorfTheme.alabasterGround(for: colorScheme))
        .dynamicTypeSize(...DynamicTypeSize.accessibility2)
        .animation(.easeInOut(duration: 0.18), value: showViewSwitcherRow)
        .onChange(of: activeIllustrationId) { _, newId in
            if let plate = availablePlates.first(where: { $0.id == newId }) {
                lastPlateByGroup[meta(for: plate).groupId] = newId
            }
        }
    }

    // MARK: - Upper Contextual Angle / View Switcher Row

    private func viewSwitcherRow(for group: PartGroup) -> some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 6) {
                Image(systemName: "rotate.3d")
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(AnatomorfTheme.inkSecondary(for: colorScheme))
                    .padding(.trailing, 2)
                    .accessibilityHidden(true)

                if group.plates.count > 1 {
                    ForEach(group.plates) { plate in
                        let isSelected = plate.id == activeIllustrationId
                        Button {
                            activeIllustrationId = plate.id
                            activeLayer = plate.defaultLayer
                            lastPlateByGroup[group.id] = plate.id
                        } label: {
                            pillLabel(
                                title: meta(for: plate).viewLabel,
                                isSelected: isSelected,
                                selectedFill: AnatomorfTheme.primary(for: colorScheme)
                            )
                        }
                        .buttonStyle(.plain)
                    }
                }

                if let active = activePlate, active.availableLayers.count > 1 {
                    if group.plates.count > 1 {
                        Rectangle()
                            .fill(AnatomorfTheme.hairlineRule(for: colorScheme))
                            .frame(width: 1, height: 18)
                            .padding(.horizontal, 4)
                    }

                    ForEach(active.availableLayers) { layer in
                        let selected = layer == activeLayer
                        Button {
                            activeLayer = layer
                        } label: {
                            pillLabel(
                                title: layer.czechName,
                                isSelected: selected,
                                selectedFill: AnatomorfTheme.primary(for: colorScheme)
                            )
                        }
                        .buttonStyle(.plain)
                    }
                }
            }
            .padding(.horizontal, 14)
        }
        .padding(.vertical, dynamicTypeSize.isAccessibilitySize ? 5 : 7)
    }

    // MARK: - Bottom Primary Part Row

    private var partSelectorRow: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 6) {
                ForEach(partGroups) { group in
                    let isSelected = group.id == activeGroup?.id
                    Button {
                        selectGroup(group)
                    } label: {
                        pillLabel(
                            title: group.title,
                            isSelected: isSelected,
                            selectedFill: AnatomorfTheme.railBackground(for: colorScheme),
                            hasMultipleViews: group.plates.count > 1
                        )
                    }
                    .buttonStyle(.plain)
                }
            }
            .padding(.horizontal, 14)
        }
        .padding(.vertical, dynamicTypeSize.isAccessibilitySize ? 6 : 8)
    }

    private func selectGroup(_ group: PartGroup) {
        if group.id == "whole_body", let onResetOverview, activeGroup?.id != "whole_body" {
            onResetOverview()
            if let rememberedId = lastPlateByGroup[group.id],
               let remembered = group.plates.first(where: { $0.id == rememberedId }) {
                activeIllustrationId = remembered.id
                activeLayer = remembered.defaultLayer
            }
            return
        }
        let target: IllustrationRepository.IllustrationIndexItem?
        if let rememberedId = lastPlateByGroup[group.id],
           let remembered = group.plates.first(where: { $0.id == rememberedId }) {
            target = remembered
        } else {
            target = group.plates.first
        }
        if let target {
            activeIllustrationId = target.id
            activeLayer = target.defaultLayer
        }
    }

    private func pillLabel(
        title: String,
        isSelected: Bool,
        selectedFill: Color,
        hasMultipleViews: Bool = false
    ) -> some View {
        HStack(spacing: 4) {
            Text(title)
                .font(.caption.weight(.semibold))
                .lineLimit(1)
                .fixedSize(horizontal: true, vertical: false)
            if hasMultipleViews {
                Image(systemName: "arrow.triangle.2.circlepath")
                    .font(.system(size: 9.5, weight: .semibold))
                    .opacity(isSelected ? 0.9 : 0.65)
            }
        }
        .foregroundStyle(isSelected ? Color.white : AnatomorfTheme.inkSecondary(for: colorScheme))
        .padding(.horizontal, 12)
        .padding(.vertical, 6)
        .background(
            isSelected ? selectedFill : AnatomorfTheme.lightboxSurface(for: colorScheme),
            in: Capsule()
        )
        .overlay(
            Capsule().stroke(
                isSelected ? selectedFill : AnatomorfTheme.hairlineRule(for: colorScheme),
                lineWidth: 1
            )
        )
    }
}
