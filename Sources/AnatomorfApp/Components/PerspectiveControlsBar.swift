import AnatomorfCore
import SwiftUI

public struct PerspectiveControlsBar: View {
    public let availablePlates: [IllustrationRepository.IllustrationIndexItem]
    @Binding public var activeIllustrationId: String
    @Binding public var activeLayer: AnatomicalLayer
    public let onResetOverview: (() -> Void)?

    @Environment(\.colorScheme) private var colorScheme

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

    private var activePlate: IllustrationRepository.IllustrationIndexItem? {
        availablePlates.first(where: { $0.id == activeIllustrationId })
    }

    private static let compactTitles: [String: String] = [
        "skeleton_skull_anterior": "Lebka · Zepředu",
        "skeleton_skull_lateral": "Lebka · Z boku",
        "skeleton_spine_lateral": "Páteř",
        "skeleton_hand_anterior": "Ruka",
        "skeleton_foot_superior": "Chodidlo",
        "skeleton_pelvis_anterior": "Pánev",
        "organs_heart_anterior": "Srdce · Zepředu",
        "organs_heart_posterior": "Srdce · Zezadu",
        "organs_heart_section": "Srdce · Řez",
        "organs_heart_wall_layers": "Srdce · Vrstvy",
        "organs_heart_conduction": "Srdce · Převodní",
        "organs_heart_coronary": "Srdce · Věnčité",
        "organs_kidney_section": "Ledvina · Řez",
        "organs_digestive_section": "Trávicí soustava",
        "arteries_coronary": "Věnčité tepny",
        "arteries_cerebral": "Willisův okruh",
        "nerves_cranial": "Hlavové nervy",
        "nerves_plexuses": "Nervové pleteně",
        "veins_portal": "Portální systém",
        "lymphatic_thorax_detail": "Hrudní mízovod",
        // Mikrosvět 2.0 plates
        "micro_cell_general": "Buňka · Řez",
        "micro_cell_nucleus": "Jádro",
        "micro_cell_mitochondrion": "Mitochondrie",
        "micro_cell_er_golgi": "ER & Golgi",
        "micro_cell_specialized": "Spec. buňky",
        "micro_bact_gram_pos": "Gram+",
        "micro_bact_gram_neg": "Gram−",
        "micro_bact_cell_wall": "Stěna G+/G−",
        "micro_bact_morphology": "Morfologie",
        "micro_vir_enveloped": "Obalený virus",
        "micro_vir_non_enveloped": "Neobalený",
        "micro_vir_retrovirus": "Retrovirus",
        "micro_vir_bacteriophage": "Bakteriofág T4",
        "micro_vir_morphology": "Typy virů",
        "micro_myc_yeast": "Kvasinka",
        "micro_myc_hypha": "Hýfa & mycelium",
        "micro_myc_molds": "Plísně",
        "micro_par_protozoa": "Prvoci",
        "micro_par_helminths": "Helminti",
        "micro_par_lifecycles": "Životní cykly",
        "micro_imm_cells": "Imunitní buňky",
        "micro_imm_antibody": "Protilátka Ig",
        "micro_imm_presentation": "MHC & TCR",
        "micro_hist_epithelia": "Epitely",
        "micro_hist_connective": "Pojiva & krev",
        "micro_hist_muscle_nerve": "Sval & nerv",
        "micro_hist_organs": "Orgány",
        "micro_mol_dna_nucleotide": "DNA & ATP",
        "micro_mol_chromosome": "Chromozom",
        "micro_mol_expression": "Transkripce",
        "micro_mol_division": "Mitóza & meióza"
    ]

    private static let heartViewOrder: [String: Int] = [
        "organs_heart_anterior": 0,
        "organs_heart_posterior": 1,
        "organs_heart_section": 2,
        "organs_heart_wall_layers": 3,
        "organs_heart_conduction": 4,
        "organs_heart_coronary": 5,
    ]

    private var orderedPlates: [IllustrationRepository.IllustrationIndexItem] {
        let perspOrder: [AnatomicalPerspective: Int] = [
            .anterior: 0, .posterior: 1, .lateralLeft: 2, .lateralRight: 3,
            .superior: 4, .inferior: 5, .sagittalSection: 6, .coronalSection: 7, .horizontalSection: 8,
            .crossSection: 9, .diagram: 10
        ]
        return availablePlates.sorted { lhs, rhs in
            let lWhole = lhs.regionId == .wholeBody ? 0 : 1
            let rWhole = rhs.regionId == .wholeBody ? 0 : 1
            if lWhole != rWhole { return lWhole < rWhole }
            if let lH = Self.heartViewOrder[lhs.id], let rH = Self.heartViewOrder[rhs.id] {
                return lH < rH
            }
            if Self.heartViewOrder[lhs.id] != nil { return true }
            if Self.heartViewOrder[rhs.id] != nil { return false }
            let lP = perspOrder[lhs.perspective] ?? 12
            let rP = perspOrder[rhs.perspective] ?? 12
            if lP != rP { return lP < rP }
            return lhs.id < rhs.id
        }
    }

    public var body: some View {
        VStack(spacing: 6) {
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 6) {
                    if let active = activePlate, active.moduleId.domain == .anatomy, active.regionId != .wholeBody, let onResetOverview {
                        Button {
                            onResetOverview()
                        } label: {
                            Label("Celé tělo", systemImage: "arrow.uturn.backward")
                                .font(.caption.weight(.semibold))
                                .foregroundStyle(AnatomorfTheme.inkPrimary(for: colorScheme))
                                .padding(.horizontal, 11)
                                .padding(.vertical, 6)
                                .background(AnatomorfTheme.lightboxSurface(for: colorScheme), in: Capsule())
                                .overlay(Capsule().stroke(AnatomorfTheme.hairlineRule(for: colorScheme), lineWidth: 1))
                        }
                        .buttonStyle(.plain)
                    }

                    ForEach(orderedPlates) { plate in
                        let isSelected = plate.id == activeIllustrationId
                        Button {
                            activeIllustrationId = plate.id
                            activeLayer = plate.defaultLayer
                        } label: {
                            Text(chipTitle(for: plate))
                                .font(.caption.weight(.semibold))
                                .foregroundStyle(isSelected ? Color.white : AnatomorfTheme.inkSecondary(for: colorScheme))
                                .padding(.horizontal, 12)
                                .padding(.vertical, 6)
                                .background(
                                    isSelected
                                        ? AnatomorfTheme.railBackground(for: colorScheme)
                                        : AnatomorfTheme.lightboxSurface(for: colorScheme),
                                    in: Capsule()
                                )
                                .overlay(
                                    Capsule().stroke(
                                        isSelected
                                            ? AnatomorfTheme.railBackground(for: colorScheme)
                                            : AnatomorfTheme.hairlineRule(for: colorScheme),
                                        lineWidth: 1
                                    )
                                )
                        }
                        .buttonStyle(.plain)
                    }

                    if let active = activePlate, active.availableLayers.count > 1 {
                        Rectangle()
                            .fill(AnatomorfTheme.hairlineRule(for: colorScheme))
                            .frame(width: 1, height: 18)
                            .padding(.horizontal, 4)

                        ForEach(active.availableLayers) { layer in
                            let selected = layer == activeLayer
                            Button {
                                activeLayer = layer
                            } label: {
                                Text(layer.czechName)
                                    .font(.caption.weight(.semibold))
                                    .foregroundStyle(selected ? Color.white : AnatomorfTheme.inkSecondary(for: colorScheme))
                                    .padding(.horizontal, 11)
                                    .padding(.vertical, 6)
                                    .background(
                                        selected
                                            ? AnatomorfTheme.primary(for: colorScheme)
                                            : AnatomorfTheme.lightboxSurface(for: colorScheme),
                                        in: Capsule()
                                    )
                                    .overlay(
                                        Capsule().stroke(
                                            selected
                                                ? AnatomorfTheme.primary(for: colorScheme)
                                                : AnatomorfTheme.hairlineRule(for: colorScheme),
                                            lineWidth: 1
                                        )
                                    )
                            }
                            .buttonStyle(.plain)
                        }
                    }
                }
                .padding(.horizontal, 14)
            }
        }
        .padding(.vertical, 8)
        .background(AnatomorfTheme.alabasterGround(for: colorScheme))
    }

    private func chipTitle(for plate: IllustrationRepository.IllustrationIndexItem) -> String {
        if let mapped = Self.compactTitles[plate.id] {
            return mapped
        }
        if plate.sexVariant == .male {
            return "Muž · \(plate.perspective.shortLabel)"
        }
        if plate.sexVariant == .female {
            return "Žena · \(plate.perspective.shortLabel)"
        }
        if plate.regionId != .wholeBody {
            return "\(plate.regionId.czechName) · \(plate.perspective.shortLabel)"
        }
        if plate.defaultLayer == .deep {
            return "\(plate.perspective.shortLabel) (hluboká)"
        }
        return plate.perspective.shortLabel
    }
}
