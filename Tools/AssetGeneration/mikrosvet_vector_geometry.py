#!/usr/bin/env python3
"""Scientifically accurate Bezier vector geometry builders for Mikrosvět's 31 interactive plates
across all 8 modules (Cell Biology, Bacteriology, Virology, Mycology, Parasitology,
Immunology, Histology, Molecular Biology).
"""

import math
from typing import Dict, List, Tuple
from mikrosvet_ultrastructure import mikrosvet_ultrastructure_paths
from vector_geometry import capsule_path, closed_smooth_poly, ellipse_path, fmt, ring_path, smooth_curve_path


def _mini_y_antibody(cx: float, cy: float, scale: float = 1.0, angle_deg: float = 0.0) -> str:
    """Draws a crisp Y-shaped immunoglobulin rotated by angle_deg around (cx, cy)."""
    raw = [
        (-4, 16), (4, 16), (4, 2), (16, -12), (10, -17), (0, -5),
        (-10, -17), (-16, -12), (-4, 2),
    ]
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    pts = []
    for x, y in raw:
        xs, ys = x * scale, y * scale
        rx = cx + xs * ca - ys * sa
        ry = cy + xs * sa + ys * ca
        pts.append((rx, ry))
    return "M " + " L ".join(f"{fmt(x)} {fmt(y)}" for x, y in pts) + " Z"


def _hex_poly(cx: float, cy: float, rx: float, ry: float, rot: float = 0.0) -> str:
    pts = [(cx + math.cos(rot + i * math.pi / 3) * rx, cy + math.sin(rot + i * math.pi / 3) * ry) for i in range(6)]
    return "M " + " L ".join(f"{fmt(x)} {fmt(y)}" for x, y in pts) + " Z"

MIKROSVET_PLATE_DEFINITIONS = [
    # Cell Biology (5 plates)
    ("micro_cell_general", "Lidská eukaryotická buňka – řez", "cell_biology", "CellBiology", "cross_section", ["internal"], "internal", "cellular", "neutral", (0, 0, 480, 440)),
    ("micro_cell_nucleus", "Buněčné jádro – detail", "cell_biology", "CellBiology", "cross_section", ["internal"], "internal", "cellular", "neutral", (0, 0, 440, 430)),
    ("micro_cell_mitochondrion", "Mitochondrie – řez", "cell_biology", "CellBiology", "cross_section", ["internal"], "internal", "cellular", "neutral", (0, 0, 440, 420)),
    ("micro_cell_er_golgi", "Endoplazmatické retikulum a Golgiho aparát", "cell_biology", "CellBiology", "diagram", ["internal"], "internal", "cellular", "neutral", (0, 0, 440, 430)),
    ("micro_cell_specialized", "Specializované lidské buňky", "cell_biology", "CellBiology", "diagram", ["internal"], "internal", "cellular", "neutral", (0, 0, 440, 460)),

    # Bacteriology (4 plates)
    ("micro_bact_gram_pos", "Grampozitivní bakterie – řez", "bacteriology", "Bacteriology", "cross_section", ["internal"], "internal", "microbial", "neutral", (0, 0, 480, 420)),
    ("micro_bact_gram_neg", "Gramnegativní bakterie – řez", "bacteriology", "Bacteriology", "cross_section", ["internal"], "internal", "microbial", "neutral", (0, 0, 480, 420)),
    ("micro_bact_cell_wall", "Srovnání buněčné stěny (G+ vs. G−)", "bacteriology", "Bacteriology", "diagram", ["internal"], "internal", "microbial", "neutral", (0, 0, 440, 420)),
    ("micro_bact_morphology", "Morfologie bakterií a uspořádání bičíků", "bacteriology", "Bacteriology", "diagram", ["internal"], "internal", "microbial", "neutral", (0, 0, 450, 450)),

    # Virology (5 plates)
    ("micro_vir_enveloped", "Obalený virus (koronavirus / chřipka)", "virology", "Virology", "cross_section", ["internal"], "internal", "microbial", "neutral", (0, 0, 440, 430)),
    ("micro_vir_non_enveloped", "Neobalený ikosaedrický virus (adenovirus)", "virology", "Virology", "cross_section", ["internal"], "internal", "microbial", "neutral", (0, 0, 440, 430)),
    ("micro_vir_retrovirus", "Retrovirus (HIV) – řez", "virology", "Virology", "cross_section", ["internal"], "internal", "microbial", "neutral", (0, 0, 440, 430)),
    ("micro_vir_bacteriophage", "Bakteriofág (T4) – stavba", "virology", "Virology", "diagram", ["internal"], "internal", "microbial", "neutral", (0, 0, 440, 440)),
    ("micro_vir_morphology", "Symetrie a typy virových částic", "virology", "Virology", "diagram", ["internal"], "internal", "microbial", "neutral", (0, 0, 440, 430)),

    # Mycology (3 plates)
    ("micro_myc_yeast", "Kvasinka – stavba, pučení a pseudohýfa", "mycology", "Mycology", "cross_section", ["internal"], "internal", "microbial", "neutral", (0, 0, 440, 430)),
    ("micro_myc_hypha", "Hýfa, septum a mycelium", "mycology", "Mycology", "cross_section", ["internal"], "internal", "microbial", "neutral", (0, 0, 440, 430)),
    ("micro_myc_molds", "Rozmnožovací struktury plísní (Aspergillus, Penicillium, Rhizopus)", "mycology", "Mycology", "diagram", ["internal"], "internal", "microbial", "neutral", (0, 0, 440, 430)),

    # Parasitology (3 plates)
    ("micro_par_protozoa", "Parazitičtí prvoci (Giardia, Entamoeba, Plasmodium, Trypanosoma)", "parasitology", "Parasitology", "diagram", ["internal"], "internal", "microbial", "neutral", (0, 0, 440, 430)),
    ("micro_par_helminths", "Anatomie helmintů (tasemnice, hlístice, motolice)", "parasitology", "Parasitology", "diagram", ["internal"], "internal", "microbial", "neutral", (0, 0, 440, 450)),
    ("micro_par_lifecycles", "Vývojová stadia parazitů", "parasitology", "Parasitology", "diagram", ["internal"], "internal", "microbial", "neutral", (0, 0, 440, 460)),

    # Immunology (3 plates)
    ("micro_imm_cells", "Buňky imunitního systému", "immunology", "Immunology", "diagram", ["internal"], "internal", "cellular", "neutral", (0, 0, 440, 460)),
    ("micro_imm_antibody", "Struktura protilátky a třídy imunoglobulinů", "immunology", "Immunology", "diagram", ["internal"], "internal", "molecular", "neutral", (0, 0, 440, 450)),
    ("micro_imm_presentation", "Prezentace antigenu (MHC I/II, TCR, BCR, komplement)", "immunology", "Immunology", "diagram", ["internal"], "internal", "cellular", "neutral", (0, 0, 440, 420)),

    # Histology (4 educational schematic plates — explicitly isGenuineMicroscopy=False)
    ("micro_hist_epithelia", "Přehled epitelových tkání (schéma H&E)", "histology", "Histology", "diagram", ["internal"], "internal", "histological", "neutral", (0, 0, 440, 440)),
    ("micro_hist_connective", "Pojivové tkáně, chrupavka, kost a krev (schéma)", "histology", "Histology", "diagram", ["internal"], "internal", "histological", "neutral", (0, 0, 440, 430)),
    ("micro_hist_muscle_nerve", "Svalové tkáně a nervová tkáň (schéma)", "histology", "Histology", "diagram", ["internal"], "internal", "histological", "neutral", (0, 0, 440, 430)),
    ("micro_hist_organs", "Orgánová histologie – klíčové mikrostruktury (schéma)", "histology", "Histology", "diagram", ["internal"], "internal", "histological", "neutral", (0, 0, 440, 450)),

    # Molecular Biology (4 plates)
    ("micro_mol_dna_nucleotide", "Dvoušroubovice DNA, nukleotid a ATP", "molecular_biology", "MolecularBiology", "diagram", ["internal"], "internal", "molecular", "neutral", (0, 0, 440, 430)),
    ("micro_mol_chromosome", "Chromatin, nukleosom a chromozom", "molecular_biology", "MolecularBiology", "diagram", ["internal"], "internal", "molecular", "neutral", (0, 0, 440, 430)),
    ("micro_mol_expression", "Transkripce a translace (ústřední dogma)", "molecular_biology", "MolecularBiology", "diagram", ["internal"], "internal", "molecular", "neutral", (0, 0, 440, 430)),
    ("micro_mol_division", "Mitóza, meióza a buněčný cyklus", "molecular_biology", "MolecularBiology", "diagram", ["internal"], "internal", "molecular", "neutral", (0, 0, 440, 430)),
]

MIKROSVET_PALETTE = {
    "cell_biology": ("#2DA89C", "#135952"),
    "bacteriology": ("#7EA144", "#3F571C"),
    "virology": ("#8D5CF6", "#4B22A3"),
    "mycology": ("#B8743B", "#693B14"),
    "parasitology": ("#E39624", "#875109"),
    "immunology": ("#3B82F6", "#1A4BA0"),
    "histology": ("#D46A92", "#7D2347"),
    "molecular_biology": ("#5B5CE6", "#2B2B8C"),
}

MIKROSVET_COLOR_OVERRIDES = {
    # Cell biology natural scientific colors
    "cell_plasma_membrane": ("#45B3A8", "#15635C"),
    "cell_cytoplasm": ("#E6F4F3", "#94C4C0"),
    "cell_nucleus": ("#7C68B8", "#3E2E73"),
    "cell_nucleolus": ("#4C368A", "#271854"),
    "cell_nuclear_envelope": ("#6551A3", "#322263"),
    "cell_nuclear_pores": ("#E5A93B", "#8F6111"),
    "cell_chromatin": ("#C7B8EE", "#543E91"),
    "cell_mitochondrion": ("#D96B43", "#7D3016"),
    "cell_mitochondrial_cristae": ("#F09A6E", "#99421E"),
    "cell_mitochondrial_matrix": ("#F7C59F", "#A65B2B"),
    "cell_rough_er": ("#3B82A6", "#1A4A66"),
    "cell_smooth_er": ("#5AA6C4", "#225B73"),
    "cell_golgi": ("#D99B26", "#7D540B"),
    "cell_lysosome": ("#C94A5A", "#731E2A"),
    "cell_peroxisome": ("#5CA86E", "#285E36"),
    "cell_centrosome": ("#E0B038", "#8A660F"),
    "cell_centrioles": ("#C98A1C", "#6E4808"),
    "cell_ribosome": ("#334E68", "#102A43"),
    "cell_vesicles": ("#E8B54A", "#8F6714"),
    "cell_erythrocyte": ("#CC3B43", "#781B21"),
    "cell_neuron": ("#D99B26", "#7A520B"),
    "cell_cardiomyocyte": ("#C4525E", "#6E1F29"),
    "cell_hepatocyte": ("#A35443", "#59261B"),
    "cell_adipocyte": ("#E8C65A", "#8F741D"),
    # Bacteriology (Gram+ purple vs Gram- pink)
    "bact_peptidoglycan": ("#7A52B3", "#40236B"),
    "bact_outer_membrane": ("#D46187", "#7D2443"),
    "bact_periplasmic_space": ("#F0B7C9", "#A15570"),
    "bact_capsule": ("#A7C773", "#56702B"),
    "bact_nucleoid": ("#2C5E8A", "#153654"),
    "bact_plasmid": ("#D9822B", "#7D4510"),
    "bact_endospore": ("#C99A2E", "#6E4F0B"),
    # Virology
    "vir_envelope": ("#7B61C9", "#3C2680"),
    "vir_glycoproteins": ("#D9465F", "#7D1B2D"),
    "vir_capsid": ("#5B8AD4", "#244780"),
    "vir_genome": ("#E6A23C", "#8F5C0E"),
    "vir_phage_head": ("#6D5BD0", "#342780"),
    "vir_phage_sheath": ("#4A80C4", "#1F4478"),
    "vir_phage_baseplate": ("#D97836", "#7A3B12"),
    # Immunology
    "imm_antibody": ("#2563EB", "#133B94"),
    "imm_fab_fragment": ("#3B82F6", "#184699"),
    "imm_fc_fragment": ("#1D4ED8", "#0F2C7A"),
    "imm_antigen": ("#DC2626", "#7F1D1D"),
    "imm_epitope": ("#F59E0B", "#92400E"),
    "imm_mhc1": ("#0D9488", "#115E59"),
    "imm_mhc2": ("#7C3AED", "#4C1D95"),
    "imm_tcr": ("#2563EB", "#1E3A8A"),
    "imm_bcr": ("#0284C7", "#0C4A6E"),
    "imm_complement": ("#E11D48", "#881337"),
    # Histology H&E authentic palette
    "hist_simple_squamous": ("#E08FA8", "#853852"),
    "hist_simple_cuboidal": ("#D97CA0", "#7D2C4D"),
    "hist_simple_columnar": ("#D46F96", "#782446"),
    "hist_stratified_squamous": ("#C9648C", "#6E1E40"),
    "hist_pseudostratified_columnar": ("#CF749A", "#73284A"),
    "hist_transitional_urothelium": ("#C46B9E", "#69224D"),
    "hist_basement_membrane": ("#7A4BA3", "#40215E"),
    "hist_goblet_cell": ("#EBF4FA", "#5C83A3"),
    "hist_bone_tissue": ("#E5D9C3", "#857458"),
    "hist_osteon": ("#D9C7A7", "#756347"),
    "hist_blood": ("#DC5B63", "#85262D"),
    "hist_adipose_tissue": ("#F2DF96", "#998233"),
    "hist_hyaline_cartilage": ("#B5B0DE", "#554E8A"),
    "hist_skeletal_muscle": ("#C95D66", "#73242B"),
    "hist_cardiac_muscle": ("#B84654", "#661B25"),
    "hist_smooth_muscle": ("#D67A82", "#80343B"),
    "hist_nervous_tissue": ("#9E82C4", "#4D3770"),
    "hist_myelin_sheath": ("#E8E0CE", "#8A7E66"),
    # Molecular Biology
    "mol_dna": ("#3B5BDB", "#1B318F"),
    "mol_rna": ("#D9480F", "#7D2405"),
    "mol_adenine": ("#10B981", "#065F46"),
    "mol_thymine": ("#EF4444", "#991B1B"),
    "mol_guanine": ("#3B82F6", "#1E40AF"),
    "mol_cytosine": ("#F59E0B", "#92400E"),
    "mol_uracil": ("#EC4899", "#9D174D"),
    "mol_phosphate_group": ("#F59E0B", "#92400E"),
    "mol_deoxyribose": ("#6366F1", "#312E81"),
    "mol_ribose": ("#EC4899", "#831843"),
    "mol_chromosome": ("#4F46E5", "#241E78"),
    "mol_centromere": ("#F59E0B", "#92400E"),
    "mol_telomere": ("#10B981", "#065F46"),
    "mol_atp": ("#F59E0B", "#92400E"),
    "mol_atp_synthase": ("#0D9488", "#134E4A"),
}


def build_mikrosvet_element(
    structure_id: str,
    plate_id: str,
    layer: str,
    kind: str,
    spec: tuple,
    z_index: int,
    module_id: str,
) -> Dict:
    fill_hex, stroke_hex = MIKROSVET_COLOR_OVERRIDES.get(
        structure_id,
        MIKROSVET_PALETTE.get(module_id, ("#3B82F6", "#1D4ED8")),
    )
    fill_hex_out = None if kind in ("vessel_stroke", "nerve_stroke") else fill_hex
    stroke_w = 3.2 if kind in ("vessel_stroke", "nerve_stroke") else 1.6
    hit_w = 18.0 if kind in ("vessel_stroke", "nerve_stroke") else 0.0
    fill_rule = "non_zero"

    st = spec[0]
    d = ""
    bb = (180.0, 180.0, 40.0, 40.0)
    anc = (200.0, 200.0)

    if st == "micro_oval":
        _, cx, cy, rx, ry = spec
        d = ellipse_path(cx, cy, rx, ry)
        bb = (cx - rx, cy - ry, rx * 2, ry * 2)
        anc = (cx, cy)

    elif st == "cell_membrane_ring":
        _, cx, cy, rx, ry = spec
        d = f"{ellipse_path(cx, cy, rx, ry)} {ellipse_path(cx, cy, rx - 10, ry - 10)}"
        bb = (cx - rx, cy - ry, rx * 2, ry * 2)
        anc = (cx + rx - 5, cy)
        fill_rule = "even_odd"

    elif st == "cell_cytoplasm_fill":
        _, cx, cy, rx, ry = spec
        d = ellipse_path(cx, cy, rx, ry)
        bb = (cx - rx, cy - ry, rx * 2, ry * 2)
        anc = (cx - rx * 0.55, cy + ry * 0.55)

    elif st == "cell_nucleus_body":
        _, cx, cy, rx, ry = spec
        d = ellipse_path(cx, cy, rx, ry)
        bb = (cx - rx, cy - ry, rx * 2, ry * 2)
        anc = (cx, cy)

    elif st == "nuclear_pore_ring":
        _, cx, cy, rx, ry = spec
        paths = []
        for i in range(12):
            ang = i * (2 * math.pi / 12)
            px = cx + math.cos(ang) * rx
            py = cy + math.sin(ang) * ry
            paths.append(ellipse_path(px, py, 7, 7))
        d = " ".join(paths)
        bb = (cx - rx - 8, cy - ry - 8, (rx + 8) * 2, (ry + 8) * 2)
        anc = (cx + rx, cy)

    elif st == "chromatin_strands":
        _, cx, cy, rx, ry = spec
        p1 = smooth_curve_path([(cx - rx * 0.7, cy - ry * 0.3), (cx - rx * 0.2, cy - ry * 0.7), (cx + rx * 0.4, cy - ry * 0.4), (cx + rx * 0.7, cy + ry * 0.1)])[0]
        p2 = smooth_curve_path([(cx - rx * 0.6, cy + ry * 0.4), (cx - rx * 0.1, cy + ry * 0.1), (cx + rx * 0.3, cy + ry * 0.6), (cx + rx * 0.65, cy + ry * 0.35)])[0]
        d = f"{p1} {p2}"
        bb = (cx - rx, cy - ry, rx * 2, ry * 2)
        anc = (cx + rx * 0.35, cy + ry * 0.4)

    elif st in ("mitochondrion_bean", "mitochondrion_outer"):
        _, cx, cy, rx, ry = spec
        # Bean-shaped mitochondrion outer silhouette
        d = (
            f"M {fmt(cx - rx * 0.85)} {fmt(cy - ry * 0.45)} "
            f"C {fmt(cx - rx * 0.35)} {fmt(cy - ry * 1.15)} {fmt(cx + rx * 0.45)} {fmt(cy - ry * 1.15)} {fmt(cx + rx * 0.88)} {fmt(cy - ry * 0.38)} "
            f"C {fmt(cx + rx * 1.12)} {fmt(cy + ry * 0.18)} {fmt(cx + rx * 0.86)} {fmt(cy + ry * 0.96)} {fmt(cx + rx * 0.22)} {fmt(cy + ry * 0.96)} "
            f"C {fmt(cx - rx * 0.12)} {fmt(cy + ry * 0.86)} {fmt(cx - rx * 0.35)} {fmt(cy + ry * 0.98)} {fmt(cx - rx * 0.78)} {fmt(cy + ry * 0.72)} "
            f"C {fmt(cx - rx * 1.12)} {fmt(cy + ry * 0.38)} {fmt(cx - rx * 1.10)} {fmt(cy - ry * 0.12)} {fmt(cx - rx * 0.85)} {fmt(cy - ry * 0.45)} Z"
        )
        bb = (cx - rx, cy - ry, rx * 2, ry * 2)
        anc = (cx, cy)

    elif st == "mitochondrion_cristae":
        _, cx, cy, rx, ry = spec
        # Smooth textbook hairpin-invaginated inner mitochondrial membrane cristae baffles
        d = (
            f"M {fmt(cx - rx * 0.90)} {fmt(cy)} "
            f"C {fmt(cx - rx * 0.90)} {fmt(cy - ry * 0.78)} {fmt(cx - rx * 0.68)} {fmt(cy - ry * 0.92)} {fmt(cx - rx * 0.56)} {fmt(cy - ry * 0.88)} "
            f"C {fmt(cx - rx * 0.50)} {fmt(cy - ry * 0.35)} {fmt(cx - rx * 0.38)} {fmt(cy - ry * 0.35)} {fmt(cx - rx * 0.34)} {fmt(cy - ry * 0.90)} "
            f"C {fmt(cx - rx * 0.24)} {fmt(cy - ry * 0.94)} {fmt(cx - rx * 0.14)} {fmt(cy - ry * 0.94)} {fmt(cx - rx * 0.08)} {fmt(cy - ry * 0.90)} "
            f"C {fmt(cx - rx * 0.04)} {fmt(cy - ry * 0.30)} {fmt(cx + rx * 0.10)} {fmt(cy - ry * 0.30)} {fmt(cx + rx * 0.14)} {fmt(cy - ry * 0.90)} "
            f"C {fmt(cx + rx * 0.26)} {fmt(cy - ry * 0.92)} {fmt(cx + rx * 0.38)} {fmt(cy - ry * 0.90)} {fmt(cx + rx * 0.44)} {fmt(cy - ry * 0.84)} "
            f"C {fmt(cx + rx * 0.48)} {fmt(cy - ry * 0.32)} {fmt(cx + rx * 0.60)} {fmt(cy - ry * 0.32)} {fmt(cx + rx * 0.66)} {fmt(cy - ry * 0.74)} "
            f"C {fmt(cx + rx * 0.84)} {fmt(cy - ry * 0.62)} {fmt(cx + rx * 0.92)} {fmt(cy - ry * 0.26)} {fmt(cx + rx * 0.92)} {fmt(cy)} "
            f"C {fmt(cx + rx * 0.92)} {fmt(cy + ry * 0.36)} {fmt(cx + rx * 0.82)} {fmt(cy + ry * 0.72)} {fmt(cx + rx * 0.62)} {fmt(cy + ry * 0.80)} "
            f"C {fmt(cx + rx * 0.56)} {fmt(cy + ry * 0.28)} {fmt(cx + rx * 0.44)} {fmt(cy + ry * 0.28)} {fmt(cx + rx * 0.38)} {fmt(cy + ry * 0.86)} "
            f"C {fmt(cx + rx * 0.26)} {fmt(cy + ry * 0.92)} {fmt(cx + rx * 0.12)} {fmt(cy + ry * 0.92)} {fmt(cx + rx * 0.04)} {fmt(cy + ry * 0.88)} "
            f"C {fmt(cx)} {fmt(cy + ry * 0.28)} {fmt(cx - rx * 0.12)} {fmt(cy + ry * 0.28)} {fmt(cx - rx * 0.18)} {fmt(cy + ry * 0.88)} "
            f"C {fmt(cx - rx * 0.32)} {fmt(cy + ry * 0.92)} {fmt(cx - rx * 0.44)} {fmt(cy + ry * 0.88)} {fmt(cx - rx * 0.52)} {fmt(cy + ry * 0.82)} "
            f"C {fmt(cx - rx * 0.56)} {fmt(cy + ry * 0.30)} {fmt(cx - rx * 0.68)} {fmt(cy + ry * 0.30)} {fmt(cx - rx * 0.74)} {fmt(cy + ry * 0.68)} "
            f"C {fmt(cx - rx * 0.88)} {fmt(cy + ry * 0.52)} {fmt(cx - rx * 0.90)} {fmt(cy + ry * 0.22)} {fmt(cx - rx * 0.90)} {fmt(cy)} Z"
        )
        bb = (cx - rx, cy - ry, rx * 2, ry * 2)
        anc = (cx, cy - ry * 0.62)

    elif st == "mol_atp_rotor":
        _, cx, cy, w, h = spec
        # Authentic F0F1 ATP synthase: membrane F0 rotor base + central gamma stalk + spherical F1 catalytic head
        d = (
            f"{capsule_path(cx, cy - h * 0.34, w * 0.85, h * 0.28)} "
            f"{capsule_path(cx, cy, w * 0.28, h * 0.44)} "
            f"{ellipse_path(cx, cy + h * 0.34, w * 0.48, h * 0.32)}"
        )
        bb = (cx - w * 0.55, cy - h * 0.55, w * 1.1, h * 1.1)
        anc = (cx, cy)

    elif st == "mitochondrion_matrix_core":
        _, cx, cy, rx, ry = spec
        d = ellipse_path(cx, cy, rx * 0.68, ry * 0.56)
        bb = (cx - rx * 0.68, cy - ry * 0.56, rx * 1.36, ry * 1.12)
        anc = (cx, cy)

    elif st == "er_cisternae":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        paths = []
        for i in range(4):
            ox = cx - hw + i * (w * 0.24)
            paths.append(
                f"M {fmt(ox)} {fmt(cy - hh)} "
                f"C {fmt(ox - 12)} {fmt(cy - hh * 0.35)} {fmt(ox - 12)} {fmt(cy + hh * 0.35)} {fmt(ox)} {fmt(cy + hh)} "
                f"L {fmt(ox + 9)} {fmt(cy + hh)} "
                f"C {fmt(ox - 3)} {fmt(cy + hh * 0.35)} {fmt(ox - 3)} {fmt(cy - hh * 0.35)} {fmt(ox + 9)} {fmt(cy - hh)} Z"
            )
        d = " ".join(paths)
        bb = (cx - hw - 10, cy - hh, w + 16, h)
        anc = (cx, cy)

    elif st == "smooth_er_tubules":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        paths = [
            capsule_path(cx - hw * 0.45, cy - hh * 0.3, w * 0.52, 13),
            capsule_path(cx + hw * 0.35, cy, w * 0.52, 13),
            capsule_path(cx - hw * 0.25, cy + hh * 0.4, w * 0.64, 13),
        ]
        d = " ".join(paths)
        bb = (cx - hw, cy - hh, w, h)
        anc = (cx, cy)

    elif st == "golgi_stack":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        paths = []
        for i in range(5):
            t = i / 4.0
            y = cy - hh + t * h
            span = hw * (0.72 + 0.28 * math.sin(t * math.pi))
            paths.append(
                f"M {fmt(cx - span)} {fmt(y - 3)} Q {fmt(cx)} {fmt(y - 12)} {fmt(cx + span)} {fmt(y - 3)} "
                f"Q {fmt(cx + span + 5)} {fmt(y + 2)} {fmt(cx + span)} {fmt(y + 6)} "
                f"Q {fmt(cx)} {fmt(y - 3)} {fmt(cx - span)} {fmt(y + 6)} "
                f"Q {fmt(cx - span - 5)} {fmt(y + 2)} {fmt(cx - span)} {fmt(y - 3)} Z"
            )
        d = " ".join(paths)
        bb = (cx - hw - 6, cy - hh - 10, w + 12, h + 18)
        anc = (cx, cy)

    elif st in ("ribosome_dots", "vesicle_trail", "conidia_chains", "capsomere_hex"):
        _, cx, cy, count = spec
        paths = []
        r = 6.5 if st == "vesicle_trail" else (5.5 if st in ("conidia_chains", "capsomere_hex") else 3.8)
        for i in range(count):
            if st == "vesicle_trail":
                px = cx - 22 + i * 11
                py = cy + math.sin(i * 1.1) * 14
            elif st == "conidia_chains":
                ang = -math.pi * 0.85 + (i / max(1, count - 1)) * (math.pi * 0.70)
                px = cx + math.cos(ang) * 34
                py = cy + math.sin(ang) * 34
            else:
                ang = (2 * math.pi * i) / max(1, count)
                rad = 14 if st == "capsomere_hex" else (8 + (i % 3) * 8)
                px = cx + math.cos(ang) * rad
                py = cy + math.sin(ang) * rad
            paths.append(ellipse_path(px, py, r, r))
        d = " ".join(paths)
        bb = (cx - 38, cy - 38, 76, 76)
        anc = (cx, cy)

    elif st == "centrosome_star":
        _, cx, cy, rx, ry = spec
        # Radiating pericentriolar material starburst
        pts = []
        for i in range(16):
            ang = i * (2 * math.pi / 16)
            rad_x = rx * (1.15 if i % 2 == 0 else 0.62)
            rad_y = ry * (1.15 if i % 2 == 0 else 0.62)
            pts.append((cx + math.cos(ang) * rad_x, cy + math.sin(ang) * rad_y))
        d, bb, anc = closed_smooth_poly(pts)

    elif st == "centriole_pair":
        _, cx, cy, w, h = spec
        # Orthogonal 9-triplet barrel pair (vertical + horizontal triplet cylinders)
        d = (
            f"{capsule_path(cx - 6, cy - 1, 9, 19)} {capsule_path(cx - 6, cy - 1, 3, 17)} "
            f"{capsule_path(cx + 7, cy + 5, 19, 9)} {capsule_path(cx + 7, cy + 5, 17, 3)}"
        )
        bb = (cx - 14, cy - 12, 32, 26)
        anc = (cx, cy)

    elif st == "cytoskeleton_mesh":
        _, cx, cy, rx, ry = spec
        p1 = smooth_curve_path([(cx - rx * 0.8, cy - ry * 0.2), (cx - rx * 0.2, cy + ry * 0.4), (cx + rx * 0.5, cy + ry * 0.7)])[0]
        p2 = smooth_curve_path([(cx - rx * 0.5, cy + ry * 0.6), (cx + rx * 0.1, cy - ry * 0.2), (cx + rx * 0.7, cy - ry * 0.5)])[0]
        d = f"{p1} {p2}"
        bb = (cx - rx, cy - ry, rx * 2, ry * 2)
        anc = (cx - rx * 0.3, cy + ry * 0.35)

    elif st == "microtubule_rays":
        _, cx, cy, radius = spec
        paths = []
        for ang in (-2.4, -1.6, -0.5, 0.3, 1.3):
            paths.append(smooth_curve_path([(cx, cy), (cx + math.cos(ang) * radius, cy + math.sin(ang) * radius)])[0])
        d = " ".join(paths)
        bb = (cx - radius, cy - radius, radius * 2, radius * 2)
        anc = (cx + radius * 0.5, cy - radius * 0.3)

    elif st == "actin_cortex_arc":
        _, cx, cy, span = spec
        d, bb, anc = smooth_curve_path([(cx - span * 0.5, cy - 26), (cx - span * 0.15, cy + 8), (cx + span * 0.5, cy + 20)])

    elif st == "interm_filaments_web":
        _, cx, cy, span = spec
        d, bb, anc = smooth_curve_path([(cx - span * 0.4, cy - 30), (cx, cy), (cx + span * 0.45, cy + 22)])

    elif st == "cilia_fringe":
        _, cx, cy, span = spec
        paths = []
        for i in range(6):
            x = cx - span * 0.45 + i * (span / 5.5)
            paths.append(smooth_curve_path([(x, cy + 16), (x + 5, cy - 4), (x - 3, cy - 22)])[0])
        d = " ".join(paths)
        bb = (cx - span * 0.5, cy - 24, span, 44)
        anc = (cx, cy - 6)

    elif st == "microvilli_brush":
        _, cx, cy, w, h = spec
        hw = w * 0.5
        paths = []
        for i in range(6):
            x = cx - hw + i * (w / 5.5) + 5
            paths.append(capsule_path(x, cy, 8, h))
        d = " ".join(paths)
        bb = (cx - hw, cy - h * 0.5, w, h)
        anc = (cx, cy)

    # Specialized cells
    elif st == "spec_neuron":
        _, cx, cy, w, h = spec
        soma = closed_smooth_poly([
            (cx - 26, cy - 36), (cx - 4, cy - 16), (cx + 18, cy - 38), (cx + 14, cy - 6),
            (cx + 62, cy + 2), (cx + 62, cy + 12), (cx + 12, cy + 14), (cx + 18, cy + 40),
            (cx - 6, cy + 18), (cx - 32, cy + 36), (cx - 16, cy + 6), (cx - 42, cy - 4),
        ])[0]
        d = soma
        bb = (cx - w * 0.5, cy - h * 0.5, w, h)
        anc = (cx, cy)

    elif st == "spec_cardiomyocyte":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        pts = [
            (cx - hw, cy - hh * 0.35), (cx + hw * 0.25, cy - hh * 0.40), (cx + hw, cy - hh * 0.90),
            (cx + hw, cy - hh * 0.25), (cx + hw * 0.42, cy), (cx + hw, cy + hh * 0.25),
            (cx + hw, cy + hh * 0.90), (cx + hw * 0.20, cy + hh * 0.42), (cx - hw, cy + hh * 0.40),
        ]
        d, bb, anc = closed_smooth_poly(pts)

    elif st == "spec_erythrocyte":
        _, cx, cy, w, h = spec
        rx, ry = w * 0.5, h * 0.5
        d = f"{ellipse_path(cx, cy, rx, ry)} {ellipse_path(cx, cy, rx * 0.42, ry * 0.42)}"
        bb = (cx - rx, cy - ry, w, h)
        anc = (cx, cy)
        fill_rule = "even_odd"

    elif st == "spec_leukocyte":
        _, cx, cy, w, h = spec
        rx, ry = w * 0.5, h * 0.5
        d = ellipse_path(cx, cy, rx, ry)
        bb = (cx - rx, cy - ry, w, h)
        anc = (cx, cy)

    elif st == "spec_hepatocyte":
        _, cx, cy, w, h = spec
        rx, ry = w * 0.5, h * 0.5
        pts = [(cx + math.cos(i * math.pi / 3) * rx, cy + math.sin(i * math.pi / 3) * ry) for i in range(6)]
        d, bb, anc = closed_smooth_poly(pts)

    elif st == "spec_adipocyte":
        _, cx, cy, w, h = spec
        rx, ry = w * 0.5, h * 0.5
        d = f"{ellipse_path(cx, cy, rx, ry)} {ellipse_path(cx - 4, cy, rx * 0.72, ry * 0.72)}"
        bb = (cx - rx, cy - ry, w, h)
        anc = (cx, cy)
        fill_rule = "even_odd"

    elif st == "spec_epithelial":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        paths = [capsule_path(cx - hw * 0.6 + i * (w * 0.30), cy, w * 0.28, h) for i in range(3)]
        d = " ".join(paths)
        bb = (cx - hw, cy - hh, w, h)
        anc = (cx, cy)

    # Bacteriology
    elif st in ("bact_inner_membrane", "bact_wall_ring", "bact_outer_mem_ring", "bact_periplasm_ring", "bact_capsule_halo"):
        _, cx, cy, rx, ry = spec
        outer = capsule_path(cx, cy, rx * 2, ry * 2)
        thick = 14 if st == "bact_capsule_halo" else (12 if st in ("bact_wall_ring", "bact_outer_mem_ring") else 9)
        inner = capsule_path(cx, cy, max(20, (rx - thick) * 2), max(20, (ry - thick) * 2))
        d = f"{outer} {inner}"
        bb = (cx - rx, cy - ry, rx * 2, ry * 2)
        anc = (cx, cy - ry + thick * 0.5)
        fill_rule = "even_odd"

    elif st in ("wall_band", "peptidoglycan_mesh"):
        _, cx, cy, w, h = spec
        d = capsule_path(cx, cy, w, h)
        bb = (cx - w * 0.5, cy - h * 0.5, w, h)
        anc = (cx, cy)

    elif st == "nucleoid_tangle":
        _, cx, cy, rx, ry = spec
        # Dense multi-loop supercoiled circular bacterial chromosome
        pts1 = [(cx + math.cos(i * 0.72) * rx * (0.45 + 0.45 * math.sin(i * 1.3)),
                 cy + math.sin(i * 0.95) * ry * (0.50 + 0.42 * math.cos(i * 1.1))) for i in range(14)]
        pts2 = [(cx - rx * 0.78 + i * (rx * 1.56 / 8), cy + math.sin(i * 1.8) * ry * 0.68) for i in range(9)]
        d = f"{smooth_curve_path(pts1)[0]} {smooth_curve_path(pts2)[0]}"
        bb = (cx - rx, cy - ry, rx * 2, ry * 2)
        anc = (cx, cy)

    elif st == "plasmid_ring":
        _, cx, cy, rx, ry = spec
        d = ring_path(cx, cy, rx, ry, 0.58)
        bb = (cx - rx, cy - ry, rx * 2, ry * 2)
        anc = (cx, cy)
        fill_rule = "even_odd"

    elif st == "flagellum_whip":
        _, x0, y0, span = spec
        d, bb, anc = smooth_curve_path([(x0, y0), (x0 + span * 0.35, y0 - 26), (x0 + span * 0.7, y0 + 28), (x0 + span, y0 - 12)])

    elif st == "pilus_tube":
        _, x0, y0, span = spec
        d, bb, anc = smooth_curve_path([(x0, y0), (x0 - span * 0.4, y0 - span * 0.65), (x0 - span, y0 - span * 0.9)])

    elif st == "fimbriae_bristles":
        _, cx, cy, rx, ry = spec
        paths = []
        for i in range(14):
            ang = i * (2 * math.pi / 14)
            x1, y1 = cx + math.cos(ang) * (rx - 4), cy + math.sin(ang) * (ry - 4)
            x2, y2 = cx + math.cos(ang) * (rx + 18), cy + math.sin(ang) * (ry + 18)
            paths.append(f"M {fmt(x1)} {fmt(y1)} L {fmt(x2)} {fmt(y2)}")
        d = " ".join(paths)
        bb = (cx - rx - 18, cy - ry - 18, (rx + 18) * 2, (ry + 18) * 2)
        anc = (cx - rx - 8, cy - ry * 0.5)

    elif st == "endospore_core":
        _, cx, cy, w, h = spec
        d = f"{ellipse_path(cx, cy, w * 0.5, h * 0.5)} {ellipse_path(cx, cy, w * 0.28, h * 0.28)}"
        bb = (cx - w * 0.5, cy - h * 0.5, w, h)
        anc = (cx, cy)
        fill_rule = "even_odd"

    elif st == "morph_cocci":
        _, cx, cy, r = spec
        d = f"{ellipse_path(cx - 12, cy - 6, r * 0.6, r * 0.6)} {ellipse_path(cx + 14, cy + 8, r * 0.6, r * 0.6)}"
        bb = (cx - 24, cy - 20, 48, 40)
        anc = (cx, cy)

    elif st == "morph_diplococci":
        _, cx, cy, r = spec
        d = f"{ellipse_path(cx - r * 0.85, cy, r * 0.8, r * 0.8)} {ellipse_path(cx + r * 0.85, cy, r * 0.8, r * 0.8)}"
        bb = (cx - r * 1.8, cy - r, r * 3.6, r * 2)
        anc = (cx, cy)

    elif st == "morph_streptococci":
        _, cx, cy, r = spec
        paths = [ellipse_path(cx - 32 + i * 16, cy + math.sin(i * 0.9) * 8, r * 0.72, r * 0.72) for i in range(5)]
        d = " ".join(paths)
        bb = (cx - 42, cy - 20, 84, 40)
        anc = (cx, cy)

    elif st == "morph_staphylococci":
        _, cx, cy, r = spec
        offs = [(0, -14), (-12, -2), (12, -2), (-20, 12), (0, 10), (20, 12), (-8, 22), (10, 22)]
        d = " ".join(ellipse_path(cx + dx, cy + dy, r * 0.85, r * 0.85) for dx, dy in offs)
        bb = (cx - 30, cy - 26, 60, 58)
        anc = (cx, cy)

    elif st == "morph_tetrads":
        _, cx, cy, r = spec
        d = " ".join(ellipse_path(cx + sx * r * 0.85, cy + sy * r * 0.85, r * 0.78, r * 0.78) for sx in (-1, 1) for sy in (-1, 1))
        bb = (cx - r * 2, cy - r * 2, r * 4, r * 4)
        anc = (cx, cy)

    elif st == "morph_bacilli":
        _, cx, cy, w, h = spec
        d = f"{capsule_path(cx - 8, cy - 10, w, h)} {capsule_path(cx + 12, cy + 12, w * 0.9, h)}"
        bb = (cx - w * 0.7, cy - 24, w * 1.4, 48)
        anc = (cx, cy)

    elif st == "morph_coccobacilli":
        _, cx, cy, w, h = spec
        d = f"{ellipse_path(cx - 12, cy - 6, w * 0.5, h * 0.5)} {ellipse_path(cx + 14, cy + 8, w * 0.5, h * 0.5)}"
        bb = (cx - 28, cy - 18, 56, 36)
        anc = (cx, cy)

    elif st == "morph_vibrio":
        _, cx, cy, w, h = spec
        pts = [(cx - 18, cy - 14), (cx - 4, cy - 12), (cx + 10, cy + 2), (cx + 18, cy + 16), (cx + 4, cy + 18), (cx - 10, cy + 2)]
        d, bb, anc = closed_smooth_poly(pts)

    elif st in ("morph_spirilla", "morph_spirochete"):
        _, cx, cy, span = spec
        turns = 4 if st == "morph_spirilla" else 7
        pts = [(cx - span * 0.5 + i * (span / (turns * 2)), cy + (14 if i % 2 == 0 else -14)) for i in range(turns * 2 + 1)]
        d, bb, anc = smooth_curve_path(pts)

    elif st in ("flag_arrangement_mono", "flag_arrangement_lopho", "flag_arrangement_peri"):
        _, cx, cy, w, h = spec
        body = capsule_path(cx, cy, w, h)
        if st == "flag_arrangement_mono":
            whips = f"M {fmt(cx + w * 0.5)} {fmt(cy)} Q {fmt(cx + w * 0.9)} {fmt(cy - 14)} {fmt(cx + w * 1.3)} {fmt(cy + 6)}"
        elif st == "flag_arrangement_lopho":
            whips = " ".join(f"M {fmt(cx + w * 0.5)} {fmt(cy + dy)} Q {fmt(cx + w * 0.9)} {fmt(cy + dy * 2 - 8)} {fmt(cx + w * 1.25)} {fmt(cy + dy * 2.5)}" for dy in (-5, 0, 5))
        else:
            whips = " ".join(f"M {fmt(cx + dx)} {fmt(cy + sy * h * 0.5)} L {fmt(cx + dx * 1.35)} {fmt(cy + sy * (h * 0.5 + 16))}" for dx in (-14, 0, 14) for sy in (-1, 1))
        d = f"{body} {whips}"
        bb = (cx - w * 0.7, cy - h - 18, w * 2.1, h * 2 + 36)
        anc = (cx, cy)

    # Virology
    elif st in ("icosahedron_shell", "icosahedron_facets", "vmorph_icosa"):
        _, cx, cy, rad = spec
        pts = [(cx + math.cos(i * math.pi / 3 - math.pi / 6) * rad, cy + math.sin(i * math.pi / 3 - math.pi / 6) * rad) for i in range(6)]
        d = "M " + " L ".join(f"{fmt(x)} {fmt(y)}" for x, y in pts) + " Z"
        bb = (cx - rad, cy - rad, rad * 2, rad * 2)
        anc = (cx, cy)

    elif st == "conical_capsid":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        pts = [(cx - hw, cy - hh * 0.7), (cx, cy - hh), (cx + hw, cy - hh * 0.7), (cx + hw * 0.55, cy + hh), (cx - hw * 0.55, cy + hh)]
        d, bb, anc = closed_smooth_poly(pts)

    elif st in ("helical_nucleocapsid", "viral_genome_coil", "vmorph_helical"):
        _, cx, cy, rad = spec
        pts = [(cx - rad * 0.75 + i * (rad * 1.5 / 8), cy + (rad * 0.36 if i % 2 == 0 else -rad * 0.36)) for i in range(9)]
        d, bb, anc = smooth_curve_path(pts)

    elif st == "viral_spikes_ring":
        _, cx, cy, rad, count = spec
        # Authentic club/crown-shaped trimeric spike glycoproteins (stalk + bulbous trilobed RBD head)
        paths = []
        for i in range(count):
            ang = i * (2 * math.pi / count)
            ca, sa = math.cos(ang), math.sin(ang)
            px, py = -sa, ca
            x0, y0 = cx + ca * (rad - 2), cy + sa * (rad - 2)
            x1, y1 = cx + ca * (rad + 14), cy + sa * (rad + 14)
            x2, y2 = cx + ca * (rad + 26), cy + sa * (rad + 26)
            paths.append(
                f"M {fmt(x0 - px * 2.2)} {fmt(y0 - py * 2.2)} "
                f"L {fmt(x1 - px * 2.6)} {fmt(y1 - py * 2.6)} "
                f"C {fmt(x1 - px * 9.5)} {fmt(y1 - py * 9.5)} {fmt(x2 - px * 8.0)} {fmt(y2 - py * 8.0)} {fmt(x2)} {fmt(y2)} "
                f"C {fmt(x2 + px * 8.0)} {fmt(y2 + py * 8.0)} {fmt(x1 + px * 9.5)} {fmt(y1 + py * 9.5)} {fmt(x1 + px * 2.6)} {fmt(y1 + py * 2.6)} "
                f"L {fmt(x0 + px * 2.2)} {fmt(y0 + py * 2.2)} Z"
            )
        d = " ".join(paths)
        bb = (cx - rad - 30, cy - rad - 30, (rad + 30) * 2, (rad + 30) * 2)
        anc = (cx + rad + 14, cy - rad * 0.4)

    elif st == "matrix_inner_ring":
        _, cx, cy, rx, ry = spec
        d = f"{ellipse_path(cx, cy, rx, ry)} {ellipse_path(cx, cy, rx - 8, ry - 8)}"
        bb = (cx - rx, cy - ry, rx * 2, ry * 2)
        anc = (cx - rx + 4, cy)
        fill_rule = "even_odd"

    elif st == "phage_head_poly":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        d = f"M {fmt(cx)} {fmt(cy - hh)} L {fmt(cx + hw)} {fmt(cy - hh * 0.42)} L {fmt(cx + hw)} {fmt(cy + hh * 0.42)} L {fmt(cx)} {fmt(cy + hh)} L {fmt(cx - hw)} {fmt(cy + hh * 0.42)} L {fmt(cx - hw)} {fmt(cy - hh * 0.42)} Z"
        bb = (cx - hw, cy - hh, w, h)
        anc = (cx, cy)

    elif st == "phage_baseplate_hex":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        # True spiked hexagonal T4 baseplate
        d = (
            f"M {fmt(cx - hw * 0.72)} {fmt(cy - hh)} L {fmt(cx + hw * 0.72)} {fmt(cy - hh)} "
            f"L {fmt(cx + hw)} {fmt(cy)} L {fmt(cx + hw * 0.76)} {fmt(cy + hh)} "
            f"L {fmt(cx - hw * 0.76)} {fmt(cy + hh)} L {fmt(cx - hw)} {fmt(cy)} Z"
        )
        bb = (cx - hw, cy - hh, w, h)
        anc = (cx, cy)

    elif st in ("phage_sheath_col", "phage_collar", "vir_core_accent"):
        _, cx, cy, w, h = spec
        d = capsule_path(cx, cy, w, h)
        bb = (cx - w * 0.5, cy - h * 0.5, w, h)
        anc = (cx, cy)

    elif st == "phage_legs":
        _, cx, y0, spread, drop = spec
        paths = []
        for s in (-1, 1):
            for k in (0.45, 0.78, 1.0):
                paths.append(f"M {fmt(cx + s * 18)} {fmt(y0)} L {fmt(cx + s * spread * k * 0.65)} {fmt(y0 + drop * 0.42)} L {fmt(cx + s * spread * k)} {fmt(y0 + drop)}")
        d = " ".join(paths)
        bb = (cx - spread, y0, spread * 2, drop)
        anc = (cx + spread * 0.6, y0 + drop * 0.5)

    elif st == "vmorph_enveloped":
        _, cx, cy, r = spec
        d = f"{ellipse_path(cx, cy, r, r)} {ellipse_path(cx, cy, r * 0.56, r * 0.56)}"
        bb = (cx - r, cy - r, r * 2, r * 2)
        anc = (cx, cy)
        fill_rule = "even_odd"

    elif st == "vmorph_complex":
        _, cx, cy, s = spec
        d = f"{ellipse_path(cx, cy - s * 0.42, s * 0.34, s * 0.38)} {capsule_path(cx, cy + s * 0.16, s * 0.22, s * 0.62)}"
        bb = (cx - s * 0.5, cy - s * 0.8, s, s * 1.4)
        anc = (cx, cy)

    # Mycology
    elif st == "hypha_branch":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        d = f"{capsule_path(cx, cy, w, h)} {capsule_path(cx + 42, cy - 58, h * 0.85, 110)}"
        bb = (cx - hw, cy - 115, w, 140)
        anc = (cx - 24, cy)

    elif st == "mycelium_network":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        p1 = smooth_curve_path([(cx - hw, cy), (cx - hw * 0.3, cy - hh * 0.5), (cx + hw * 0.4, cy + hh * 0.3), (cx + hw, cy - hh * 0.2)])[0]
        p2 = smooth_curve_path([(cx - hw * 0.8, cy + hh * 0.6), (cx, cy), (cx + hw * 0.7, cy + hh * 0.7)])[0]
        p3 = smooth_curve_path([(cx - hw * 0.2, cy - hh * 0.7), (cx + hw * 0.2, cy + hh * 0.5)])[0]
        d = f"{p1} {p2} {p3}"
        bb = (cx - hw, cy - hh, w, h)
        anc = (cx, cy)

    elif st == "hypha_septa_bars":
        _, cx, cy, span, h = spec
        paths = [capsule_path(cx - span * 0.35 + i * (span * 0.35), cy, 6, h - 4) for i in range(3)]
        d = " ".join(paths)
        bb = (cx - span * 0.4, cy - h * 0.5, span * 0.8, h)
        anc = (cx, cy)

    elif st == "yeast_bud_lobe":
        _, cx, cy, w, h = spec
        # Attached budding daughter blastospore with chitinous constriction neck meeting mother cell wall
        bx, by = cx - 18, cy + 12
        d = (
            f"{ellipse_path(bx, by, w * 0.52, h * 0.52)} "
            f"M {fmt(bx - 22)} {fmt(by + 16)} Q {fmt(bx - 12)} {fmt(by + 6)} {fmt(bx - 8)} {fmt(by + 20)} "
            f"L {fmt(bx - 16)} {fmt(by + 26)} Z"
        )
        bb = (bx - w * 0.55, by - h * 0.55, w * 1.1, h * 1.1)
        anc = (bx, by)

    elif st in ("conidiophore_stalk", "sporangium_globe"):
        _, cx, cy, w, h = spec
        d = ellipse_path(cx, cy, w * 0.5, h * 0.5) if st != "conidiophore_stalk" else f"{capsule_path(cx, cy, w, h)} {ellipse_path(cx, cy - h * 0.52, 24, 24)}"
        bb = (cx - max(24, w * 0.5), cy - h * 0.6, max(48, w), h * 1.2)
        anc = (cx, cy)

    elif st == "pseudohypha_chain":
        _, cx, cy, w, h = spec
        paths = [ellipse_path(cx - w * 0.36 + i * (w * 0.36), cy, w * 0.20, h * 0.42) for i in range(3)]
        d = " ".join(paths)
        bb = (cx - w * 0.58, cy - h * 0.5, w * 1.16, h)
        anc = (cx, cy)

    elif st == "penicillium_brush":
        _, cx, cy, w, h = spec
        stalk = capsule_path(cx, cy + 45, 12, 130)
        branches = " ".join(capsule_path(cx - 22 + i * 22, cy - 35, 9, 46) for i in range(3))
        dots = " ".join(ellipse_path(cx - 22 + i * 22, cy - 72 - j * 14, 5.5, 5.5) for i in range(3) for j in range(3))
        d = f"{stalk} {branches} {dots}"
        bb = (cx - 38, cy - 108, 76, 220)
        anc = (cx, cy - 20)

    # Parasitology
    elif st == "par_giardia_body":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        pts = [(cx, cy - hh), (cx + hw, cy - hh * 0.35), (cx + hw * 0.72, cy + hh * 0.45), (cx, cy + hh), (cx - hw * 0.72, cy + hh * 0.45), (cx - hw, cy - hh * 0.35)]
        d, bb, anc = closed_smooth_poly(pts)

    elif st == "par_amoeba_body":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        pts = [(cx - hw * 0.9, cy - hh * 0.3), (cx - hw * 0.3, cy - hh), (cx + hw * 0.4, cy - hh * 0.7), (cx + hw, cy - hh * 0.1), (cx + hw * 0.7, cy + hh * 0.8), (cx - hw * 0.1, cy + hh), (cx - hw * 0.8, cy + hh * 0.6)]
        d, bb, anc = closed_smooth_poly(pts)

    elif st == "par_plasmodium_ring":
        _, cx, cy, w, h = spec
        r = w * 0.5
        d = f"{ellipse_path(cx, cy, r, r)} {ellipse_path(cx, cy, r * 0.55, r * 0.55)} {ellipse_path(cx, cy - r * 0.55, r * 0.22, r * 0.22)}"
        bb = (cx - r, cy - r, w, h)
        anc = (cx, cy)
        fill_rule = "even_odd"

    elif st == "par_trypanosoma_body":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        pts = [(cx - hw, cy + hh * 0.3), (cx - hw * 0.3, cy - hh * 0.7), (cx + hw * 0.4, cy - hh * 0.5), (cx + hw, cy - hh * 0.1), (cx + hw * 0.3, cy + hh * 0.8), (cx - hw * 0.4, cy + hh * 0.5)]
        d, bb, anc = closed_smooth_poly(pts)

    elif st in ("par_undulating_wave", "par_axostyle_rod"):
        _, cx, cy, span = spec
        if st == "par_undulating_wave":
            d, bb, anc = smooth_curve_path([(cx - span * 0.45, cy + 8), (cx - span * 0.15, cy - 12), (cx + span * 0.15, cy + 6), (cx + span * 0.48, cy - 10)])
        else:
            d, bb, anc = smooth_curve_path([(cx, cy - span * 0.45), (cx, cy + span * 0.45)])

    elif st in ("par_scolex_head", "par_suckers_pair", "par_rostellum_crown", "par_proglottid_chain", "par_nematode_worm", "par_schistosoma_pair", "par_egg_oval"):
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        if st == "par_suckers_pair":
            # 4 muscular acetabular cup suckers (2 prominent anterior + 2 lateral)
            d = (
                f"{ring_path(cx - hw * 0.52, cy, 12, 12, 0.45)} "
                f"{ring_path(cx + hw * 0.52, cy, 12, 12, 0.45)}"
            )
            fill_rule = "even_odd"
        elif st == "par_rostellum_crown":
            # Conical rostellum dome above scolex
            d = f"M {fmt(cx - hw)} {fmt(cy + hh)} C {fmt(cx - hw * 0.7)} {fmt(cy - hh)} {fmt(cx + hw * 0.7)} {fmt(cy - hh)} {fmt(cx + hw)} {fmt(cy + hh)} Z"
        elif st == "par_proglottid_chain":
            # Expanding trapezoid proglottid segments
            segs = []
            for i in range(4):
                tw = w * (0.58 + i * 0.13)
                bw = w * (0.68 + i * 0.13)
                y0 = cy - hh + 8 + i * 44
                y1 = y0 + 38
                segs.append(f"M {fmt(cx - tw * 0.5)} {fmt(y0)} L {fmt(cx + tw * 0.5)} {fmt(y0)} L {fmt(cx + bw * 0.5)} {fmt(y1)} L {fmt(cx - bw * 0.5)} {fmt(y1)} Z")
            d = " ".join(segs)
        elif st == "par_nematode_worm":
            d = closed_smooth_poly([(cx - hw, cy + 8), (cx - hw * 0.4, cy - hh * 0.6), (cx + hw * 0.3, cy + hh * 0.5), (cx + hw, cy - 6), (cx + hw * 0.3, cy + hh * 0.9), (cx - hw * 0.4, cy - hh * 0.1)])[0]
        elif st == "par_schistosoma_pair":
            # Coupled broad flat male embracing slender cylindrical female
            male = closed_smooth_poly([
                (cx - hw * 0.2, cy - hh * 0.9), (cx + hw * 0.55, cy - hh * 0.5),
                (cx + hw * 0.48, cy + hh * 0.65), (cx - hw * 0.1, cy + hh * 0.95),
                (cx - hw * 0.62, cy + hh * 0.5), (cx - hw * 0.55, cy - hh * 0.55),
            ])[0]
            female = f"M {fmt(cx + hw * 0.08)} {fmt(cy - hh * 0.98)} C {fmt(cx + hw * 0.28)} {fmt(cy - hh * 0.2)} {fmt(cx + hw * 0.22)} {fmt(cy + hh * 0.4)} {fmt(cx + hw * 0.04)} {fmt(cy + hh * 0.98)} L {fmt(cx + hw * 0.22)} {fmt(cy + hh * 0.98)} C {fmt(cx + hw * 0.42)} {fmt(cy + hh * 0.4)} {fmt(cx + hw * 0.44)} {fmt(cy - hh * 0.2)} {fmt(cx + hw * 0.26)} {fmt(cy - hh * 0.98)} Z"
            d = f"{male} {female}"
        else:
            d = ellipse_path(cx, cy, hw, hh)
        bb = (cx - hw, cy - hh, w, h)
        anc = (cx, cy)

    elif st.startswith("stage_"):
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        if st == "stage_gametocyte":
            # Crescent/banana gametocyte of P. falciparum
            pts = [(cx - hw, cy + hh * 0.3), (cx - hw * 0.2, cy - hh), (cx + hw * 0.4, cy - hh * 0.7), (cx + hw, cy + hh * 0.4), (cx + hw * 0.2, cy + hh * 0.2), (cx - hw * 0.3, cy + hh * 0.5)]
            d, bb, anc = closed_smooth_poly(pts)
        elif st == "stage_sporozoite":
            # Slender curved crescentic apicomplexan sporozoite tapering at both poles
            d = (
                f"M {fmt(cx - hw)} {fmt(cy + hh * 0.35)} "
                f"C {fmt(cx - hw * 0.35)} {fmt(cy - hh * 1.1)} {fmt(cx + hw * 0.35)} {fmt(cy - hh * 1.1)} {fmt(cx + hw)} {fmt(cy + hh * 0.35)} "
                f"C {fmt(cx + hw * 0.35)} {fmt(cy - hh * 0.15)} {fmt(cx - hw * 0.35)} {fmt(cy - hh * 0.15)} {fmt(cx - hw)} {fmt(cy + hh * 0.35)} Z"
            )
            bb = (cx - hw, cy - hh, w, h)
            anc = (cx, cy)
        elif st == "stage_cercaria":
            # Furcocercous fork-tailed Schistosoma cercaria
            body = ellipse_path(cx, cy - hh * 0.36, hw * 0.36, hh * 0.48)
            tail = (
                f"M {fmt(cx - 4)} {fmt(cy + hh * 0.08)} L {fmt(cx + 4)} {fmt(cy + hh * 0.08)} "
                f"L {fmt(cx + 4)} {fmt(cy + hh * 0.58)} L {fmt(cx + 22)} {fmt(cy + hh)} L {fmt(cx + 14)} {fmt(cy + hh)} "
                f"L {fmt(cx)} {fmt(cy + hh * 0.70)} L {fmt(cx - 14)} {fmt(cy + hh)} L {fmt(cx - 22)} {fmt(cy + hh)} "
                f"L {fmt(cx - 4)} {fmt(cy + hh * 0.58)} Z"
            )
            d = f"{body} {tail}"
            bb = (cx - hw, cy - hh, w, h)
            anc = (cx, cy)
        elif st == "stage_trophozoite":
            # Organic ameboid trophozoite with blunt pseudopodia
            pts = [(cx - hw * 0.85, cy - hh * 0.25), (cx - hw * 0.25, cy - hh * 0.92), (cx + hw * 0.48, cy - hh * 0.65),
                   (cx + hw * 0.92, cy + hh * 0.08), (cx + hw * 0.45, cy + hh * 0.88), (cx - hw * 0.35, cy + hh * 0.78)]
            d, bb, anc = closed_smooth_poly(pts)
        else:
            d = ellipse_path(cx, cy, hw, hh)
            bb = (cx - hw, cy - hh, w, h)
            anc = (cx, cy)

    # Immunology
    elif st.startswith("imm_cell_"):
        _, cx, cy, r = spec
        if st == "imm_cell_dc":
            # Star-like dendritic cell with radiating projections
            pts = []
            for i in range(12):
                ang = i * (2 * math.pi / 12)
                rad = r * (1.28 if i % 2 == 0 else 0.64)
                pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
            d, bb, anc = closed_smooth_poly(pts)
        elif st == "imm_cell_macro":
            # Ameboid macrophage
            pts = [(cx + math.cos(i * math.pi / 4) * r * (1.18 if i % 2 == 0 else 0.82), cy + math.sin(i * math.pi / 4) * r * (1.12 if i % 2 == 1 else 0.85)) for i in range(8)]
            d, bb, anc = closed_smooth_poly(pts)
        else:
            # Round leukocyte with distinct nucleus cut-out hint
            d = ellipse_path(cx, cy, r, r)
            bb = (cx - r, cy - r, r * 2, r * 2)
            anc = (cx, cy)

    elif st == "imm_antibody_y":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        # Classic Y-shaped immunoglobulin
        d = (
            f"M {fmt(cx - 22)} {fmt(cy + hh)} L {fmt(cx + 22)} {fmt(cy + hh)} "
            f"L {fmt(cx + 22)} {fmt(cy + 14)} L {fmt(cx + hw)} {fmt(cy - hh * 0.68)} "
            f"L {fmt(cx + hw - 28)} {fmt(cy - hh)} L {fmt(cx)} {fmt(cy - 18)} "
            f"L {fmt(cx - hw + 28)} {fmt(cy - hh)} L {fmt(cx - hw)} {fmt(cy - hh * 0.68)} "
            f"L {fmt(cx - 22)} {fmt(cy + 14)} Z"
        )
        bb = (cx - hw, cy - hh, w, h)
        anc = (cx, cy)

    elif st in ("imm_fab_arm", "imm_fc_stem", "imm_antigen_shape", "imm_igg_mini", "imm_iga_dimer", "imm_igm_pentamer", "mhc_dock", "tcr_dock", "receptor_y_dock", "complement_mac_ring"):
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        if st == "imm_igm_pentamer":
            # Authentic 5-pointed star of 5 complete Y-antibodies radiating from central J-chain!
            parts = []
            for i in range(5):
                deg = i * 72.0
                rad = math.radians(deg - 90.0)
                parts.append(_mini_y_antibody(cx + math.cos(rad) * 20, cy + math.sin(rad) * 20, scale=0.72, angle_deg=deg))
            d = " ".join(parts)
        elif st == "imm_iga_dimer":
            # Authentic tail-to-tail double-Y secretory IgA dimer!
            d = f"{_mini_y_antibody(cx - 21, cy, scale=0.95, angle_deg=-90)} {_mini_y_antibody(cx + 21, cy, scale=0.95, angle_deg=90)}"
        elif st == "imm_igg_mini":
            d = _mini_y_antibody(cx, cy, scale=1.22, angle_deg=0)
        elif st == "imm_fab_arm":
            # Exact-fit sculpted Fab heavy+light chain arm matching the upper-left arm of imm_antibody_y
            d = "M 198 228 L 216 208 L 160 121 L 132 154 Z"
        elif st == "imm_antigen_shape":
            # Organic pathogen antigen with protruding epitope dock
            pts = [(cx - hw, cy - hh * 0.2), (cx - hw * 0.35, cy - hh), (cx + hw * 0.5, cy - hh * 0.8),
                   (cx + hw, cy), (cx + hw * 0.45, cy + hh), (cx - hw * 0.55, cy + hh * 0.85)]
            d, _, _ = closed_smooth_poly(pts)
        elif st == "mhc_dock":
            # Transmembrane MHC peptide-binding U-cradle facing rightward toward TCR
            d = (
                f"M {fmt(cx - hw)} {fmt(cy - 6)} L {fmt(cx + hw * 0.2)} {fmt(cy - 6)} "
                f"L {fmt(cx + hw * 0.2)} {fmt(cy - hh)} L {fmt(cx + hw)} {fmt(cy - hh)} "
                f"L {fmt(cx + hw)} {fmt(cy - 5)} L {fmt(cx + hw * 0.45)} {fmt(cy - 5)} "
                f"L {fmt(cx + hw * 0.45)} {fmt(cy + 5)} L {fmt(cx + hw)} {fmt(cy + 5)} "
                f"L {fmt(cx + hw)} {fmt(cy + hh)} L {fmt(cx + hw * 0.2)} {fmt(cy + hh)} "
                f"L {fmt(cx + hw * 0.2)} {fmt(cy + 6)} L {fmt(cx - hw)} {fmt(cy + 6)} Z"
            )
        elif st == "tcr_dock":
            # Transmembrane alpha/beta TCR facing leftward toward MHC
            d = (
                f"M {fmt(cx + hw)} {fmt(cy - 6)} L {fmt(cx - hw * 0.2)} {fmt(cy - 6)} "
                f"L {fmt(cx - hw * 0.2)} {fmt(cy - hh)} L {fmt(cx - hw)} {fmt(cy - hh)} "
                f"L {fmt(cx - hw)} {fmt(cy - 4)} L {fmt(cx - hw * 0.45)} {fmt(cy - 4)} "
                f"L {fmt(cx - hw * 0.45)} {fmt(cy + 4)} L {fmt(cx - hw)} {fmt(cy + 4)} "
                f"L {fmt(cx - hw)} {fmt(cy + hh)} L {fmt(cx - hw * 0.2)} {fmt(cy + hh)} "
                f"L {fmt(cx - hw * 0.2)} {fmt(cy + 6)} L {fmt(cx + hw)} {fmt(cy + 6)} Z"
            )
        elif st == "receptor_y_dock":
            d = _mini_y_antibody(cx, cy, scale=1.18, angle_deg=0)
        elif st == "complement_mac_ring":
            # Multi-subunit C5b-9 barrel pore (8 transmembrane subunits arranged around central lytic lumen!)
            subunits = [
                ellipse_path(cx + math.cos(i * math.pi / 4) * (hw * 0.68), cy + math.sin(i * math.pi / 4) * (hh * 0.68), hw * 0.26, hh * 0.26)
                for i in range(8)
            ]
            d = f"{ring_path(cx, cy, hw * 0.85, hh * 0.85, 0.48)} " + " ".join(subunits)
            fill_rule = "even_odd"
        else:
            d = capsule_path(cx, cy, w, h)
        bb = (cx - hw, cy - hh, w, h)
        anc = (cx, cy)

    # Histology schemas
    elif st.startswith("epi_") or st.startswith("conn_") or st.startswith("hist_") or st.startswith("org_"):
        if len(spec) == 5:
            _, cx, cy, w, h = spec
            hw, hh = w * 0.5, h * 0.5
            if st == "epi_simple_squamous":
                d = " ".join(ellipse_path(cx - 58.5 + i * 39.0, cy, 19.0, hh * 0.42) for i in range(4))
            elif st == "epi_simple_cuboidal":
                d = " ".join(capsule_path(cx - 58.5 + i * 39.0, cy, 35.0, h * 0.82) for i in range(4))
            elif st == "epi_simple_columnar":
                d = " ".join(capsule_path(cx - 62.4 + i * 31.2, cy, 28.0, h) for i in range(5))
            elif st == "epi_stratified_squamous":
                rows = [capsule_path(cx - 58.5 + c * 39.0, cy + hh * 0.55 - r * (h * 0.34), 35.0, h * (0.28 - r * 0.05)) for r in range(3) for c in range(4)]
                d = " ".join(rows)
            elif st == "epi_pseudostratified":
                d = " ".join(capsule_path(cx - 62.4 + i * 31.2, cy + (6 if i % 2 else -4), 27.5, h * (0.78 if i % 2 else 0.96)) for i in range(5))
            elif st == "epi_urothelium":
                d = " ".join(ellipse_path(cx - 52.0 + i * 52.0, cy - hh * 0.28, 25.0, hh * 0.46) for i in range(3)) + " " + capsule_path(cx, cy + hh * 0.42, 154.0, hh * 0.56)
            elif st == "epi_goblet_cell":
                # Authentic chalice / wine-glass Goblet cell (swollen apical mucin theca + narrow basal stem)
                d = (
                    f"M {fmt(cx - hw * 0.88)} {fmt(cy - hh)} "
                    f"C {fmt(cx - hw * 1.05)} {fmt(cy - hh * 0.15)} {fmt(cx - hw * 0.45)} {fmt(cy + hh * 0.25)} {fmt(cx - hw * 0.34)} {fmt(cy + hh)} "
                    f"L {fmt(cx + hw * 0.34)} {fmt(cy + hh)} "
                    f"C {fmt(cx + hw * 0.45)} {fmt(cy + hh * 0.25)} {fmt(cx + hw * 1.05)} {fmt(cy - hh * 0.15)} {fmt(cx + hw * 0.88)} {fmt(cy - hh)} Z"
                )
            elif st == "hist_synapse_cleft":
                # Swollen presynaptic axon bouton + synaptic cleft + curved postsynaptic receptor density!
                pre = f"M {fmt(cx - hw * 0.35)} {fmt(cy - hh)} L {fmt(cx + hw * 0.35)} {fmt(cy - hh)} C {fmt(cx + hw)} {fmt(cy - hh * 0.2)} {fmt(cx + hw * 0.9)} {fmt(cy + hh * 0.18)} {fmt(cx)} {fmt(cy + hh * 0.18)} C {fmt(cx - hw * 0.9)} {fmt(cy + hh * 0.18)} {fmt(cx - hw)} {fmt(cy - hh * 0.2)} {fmt(cx - hw * 0.35)} {fmt(cy - hh)} Z"
                post = f"M {fmt(cx - hw * 0.85)} {fmt(cy + hh * 0.56)} Q {fmt(cx)} {fmt(cy + hh * 0.32)} {fmt(cx + hw * 0.85)} {fmt(cy + hh * 0.56)} L {fmt(cx + hw * 0.72)} {fmt(cy + hh)} L {fmt(cx - hw * 0.72)} {fmt(cy + hh)} Z"
                d = f"{pre} {post}"
            elif st == "org_villus":
                d = f"M {fmt(cx - hw)} {fmt(cy + hh)} C {fmt(cx - hw * 0.8)} {fmt(cy - hh)} {fmt(cx + hw * 0.8)} {fmt(cy - hh)} {fmt(cx + hw)} {fmt(cy + hh)} Z"
            elif st == "hist_myelin_segs":
                d = " ".join(capsule_path(cx - hw * 0.6 + i * (w * 0.40), cy, w * 0.32, h) for i in range(3))
            else:
                d = capsule_path(cx, cy, w, h)
            bb = (cx - hw, cy - hh, w, h)
            anc = (cx, cy)
        elif len(spec) == 4:
            _, cx, cy, rad = spec
            if st in ("hist_intercalated_lines", "hist_sarcomere_bands"):
                if st == "hist_intercalated_lines":
                    # Stepped staircase intercalated discs
                    d = " ".join(
                        f"M {fmt(cx - rad * 0.38 + i * rad * 0.28)} {fmt(cy - 34)} L {fmt(cx - rad * 0.38 + i * rad * 0.28)} {fmt(cy - 10)} "
                        f"L {fmt(cx - rad * 0.34 + i * rad * 0.28)} {fmt(cy - 10)} L {fmt(cx - rad * 0.34 + i * rad * 0.28)} {fmt(cy + 14)} "
                        f"L {fmt(cx - rad * 0.38 + i * rad * 0.28)} {fmt(cy + 14)} L {fmt(cx - rad * 0.38 + i * rad * 0.28)} {fmt(cy + 36)}"
                        for i in range(4)
                    )
                else:
                    d = " ".join(f"M {fmt(cx - rad * 0.45 + i * rad * 0.16)} {fmt(cy - 42)} L {fmt(cx - rad * 0.45 + i * rad * 0.16)} {fmt(cy + 42)}" for i in range(7))
                bb = (cx - rad * 0.5, cy - 42, rad, 84)
                anc = (cx, cy)
            elif st == "org_glomerulus":
                # C-shaped Bowman's capsule ring enclosing glomerular capillary knot
                d = f"{ring_path(cx, cy, rad * 0.92, rad * 0.92, 0.72)} {ellipse_path(cx, cy, rad * 0.48, rad * 0.46)}"
                fill_rule = "even_odd"
                bb = (cx - rad, cy - rad, rad * 2, rad * 2)
                anc = (cx, cy)
            elif st == "org_hepatic_hex":
                pts = [(cx + math.cos(i * math.pi / 3) * rad, cy + math.sin(i * math.pi / 3) * rad) for i in range(6)]
                d = "M " + " L ".join(f"{fmt(x)} {fmt(y)}" for x, y in pts) + f" Z {ellipse_path(cx, cy, 8, 8)}"
                fill_rule = "even_odd"
                bb = (cx - rad, cy - rad, rad * 2, rad * 2)
                anc = (cx, cy)
            elif st == "org_alveoli_cluster":
                d = " ".join(ellipse_path(cx + math.cos(i * 2 * math.pi / 5) * rad * 0.48, cy + math.sin(i * 2 * math.pi / 5) * rad * 0.48, rad * 0.38, rad * 0.38) for i in range(5))
                bb = (cx - rad, cy - rad, rad * 2, rad * 2)
                anc = (cx, cy)
            elif st == "org_thyroid_follicles":
                d = f"{ring_path(cx - 22, cy - 12, 22, 22, 0.55)} {ring_path(cx + 22, cy + 12, 24, 24, 0.55)}"
                fill_rule = "even_odd"
                bb = (cx - rad, cy - rad, rad * 2, rad * 2)
                anc = (cx, cy)
            elif st == "osteon_rings":
                d = f"{ring_path(cx, cy, rad, rad, 0.28)}"
                fill_rule = "even_odd"
                bb = (cx - rad, cy - rad, rad * 2, rad * 2)
                anc = (cx, cy)
            else:
                d = ellipse_path(cx, cy, rad, rad)
                bb = (cx - rad, cy - rad, rad * 2, rad * 2)
                anc = (cx, cy)

    # Molecular Biology
    elif st == "mol_dna_helix":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        s1 = [(cx + math.sin(i * 0.72) * hw, cy - hh + i * (h / 12.0)) for i in range(13)]
        s2 = [(cx - math.sin(i * 0.72) * hw, cy - hh + i * (h / 12.0)) for i in range(13)]
        d = f"{smooth_curve_path(s1)[0]} {smooth_curve_path(s2)[0]}"
        bb = (cx - hw - 6, cy - hh, w + 12, h)
        anc = (cx, cy)

    elif st in ("mol_rna_strand", "mol_mrna_ribbon", "mol_peptide_chain"):
        _, cx, cy, span = spec
        pts = [(cx - span * 0.5 + i * (span / 6.0), cy + math.sin(i * 1.2) * 14) for i in range(7)]
        d, bb, anc = smooth_curve_path(pts)

    elif st in ("mol_pentose_ring", "mol_cycle_wheel"):
        _, cx, cy, rad = spec
        if st == "mol_pentose_ring":
            pts = [(cx + math.cos(i * 2 * math.pi / 5 - math.pi / 2) * rad, cy + math.sin(i * 2 * math.pi / 5 - math.pi / 2) * rad) for i in range(5)]
            d = "M " + " L ".join(f"{fmt(x)} {fmt(y)}" for x, y in pts) + " Z"
        else:
            d = ring_path(cx, cy, rad * 0.5, rad * 0.5, 0.58)
            fill_rule = "even_odd"
        bb = (cx - rad, cy - rad, rad * 2, rad * 2)
        anc = (cx, cy)

    elif st == "mol_chromosome_x":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        d = (
            f"M {fmt(cx - hw)} {fmt(cy - hh)} C {fmt(cx - hw * 0.5)} {fmt(cy - hh * 0.3)} {fmt(cx - hw * 0.3)} {fmt(cy - hh * 0.08)} {fmt(cx - 12)} {fmt(cy - 10)} "
            f"C {fmt(cx - hw * 0.35)} {fmt(cy + hh * 0.12)} {fmt(cx - hw * 0.7)} {fmt(cy + hh * 0.5)} {fmt(cx - hw)} {fmt(cy + hh)} "
            f"L {fmt(cx - hw * 0.45)} {fmt(cy + hh)} L {fmt(cx)} {fmt(cy + 18)} L {fmt(cx + hw * 0.45)} {fmt(cy + hh)} "
            f"L {fmt(cx + hw)} {fmt(cy + hh)} C {fmt(cx + hw * 0.7)} {fmt(cy + hh * 0.5)} {fmt(cx + hw * 0.35)} {fmt(cy + hh * 0.12)} {fmt(cx + 12)} {fmt(cy - 10)} "
            f"C {fmt(cx + hw * 0.3)} {fmt(cy - hh * 0.08)} {fmt(cx + hw * 0.5)} {fmt(cy - hh * 0.3)} {fmt(cx + hw)} {fmt(cy - hh)} "
            f"L {fmt(cx + hw * 0.45)} {fmt(cy - hh)} L {fmt(cx)} {fmt(cy - 26)} L {fmt(cx - hw * 0.45)} {fmt(cy - hh)} Z"
        )
        bb = (cx - hw, cy - hh, w, h)
        anc = (cx, cy)

    elif st == "mol_trna_clover":
        _, cx, cy, w, h = spec
        d = f"{ellipse_path(cx, cy - 18, 13, 13)} {ellipse_path(cx - 18, cy, 13, 13)} {ellipse_path(cx + 18, cy, 13, 13)} {capsule_path(cx, cy + 16, 14, 24)}"
        bb = (cx - 32, cy - 32, 64, 66)
        anc = (cx, cy)

    elif st == "mol_ribosome_bilobe":
        _, cx, cy, w, h = spec
        d = f"{ellipse_path(cx, cy - 18, w * 0.46, h * 0.34)} {ellipse_path(cx, cy + 18, w * 0.36, h * 0.26)}"
        bb = (cx - w * 0.5, cy - h * 0.5, w, h)
        anc = (cx, cy)

    elif st == "mol_base_bar":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        if structure_id in ("mol_adenine", "mol_guanine"):
            # Purine = fused bicyclic 6-ring + 5-ring
            d = f"{_hex_poly(cx - hw * 0.25, cy, hw * 0.62, hh * 0.88)} {_hex_poly(cx + hw * 0.42, cy, hw * 0.45, hh * 0.72)}"
        else:
            # Pyrimidine = monocyclic hexagonal ring
            d = _hex_poly(cx, cy, hw * 0.85, hh * 0.88)
        bb = (cx - hw, cy - hh, w, h)
        anc = (cx, cy)

    elif st == "mol_atp_chain":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        # Authentic ATP: Adenine bicyclic + Ribose pentose + 3 high-energy linked phosphate spheres (P~P~P)!
        d = (
            f"{_hex_poly(cx - hw * 0.68, cy, 16, 14)} "
            f"{ellipse_path(cx + 12, cy, 11, 11)} "
            f"{ellipse_path(cx + 38, cy, 11, 11)} "
            f"{ellipse_path(cx + 64, cy, 11, 11)}"
        )
        bb = (cx - hw, cy - hh, w, h)
        anc = (cx + 38, cy)

    elif st == "mol_nucleosome_beads":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        # 3 histone octamer spools connected as beads-on-a-string
        d = " ".join(ellipse_path(cx - 36 + i * 36, cy, 15, 19) for i in range(3))
        bb = (cx - hw, cy - hh, w, h)
        anc = (cx, cy)

    elif st == "mol_telomere_caps":
        _, cx, cy, w, h = spec
        hw = w * 0.5
        # All 4 chromosome arm telomere end-caps (top & bottom of both sister chromatids)
        d = (
            f"{capsule_path(cx - hw * 0.84, cy, 24, 14)} {capsule_path(cx + hw * 0.84, cy, 24, 14)} "
            f"{capsule_path(cx - hw * 0.84, cy + 236, 24, 14)} {capsule_path(cx + hw * 0.84, cy + 236, 24, 14)}"
        )
        bb = (cx - hw - 12, cy - 10, w + 24, 256)
        anc = (cx, cy)

    elif st == "mol_folded_protein":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        # Globular tertiary protein fold silhouette
        pts = [
            (cx - hw * 0.85, cy - hh * 0.1), (cx - hw * 0.45, cy - hh * 0.92), (cx + hw * 0.25, cy - hh * 0.72),
            (cx + hw * 0.92, cy - hh * 0.25), (cx + hw * 0.75, cy + hh * 0.72), (cx + hw * 0.05, cy + hh * 0.95),
            (cx - hw * 0.68, cy + hh * 0.65),
        ]
        d, bb, anc = closed_smooth_poly(pts)

    elif st in ("mol_mitosis_stage", "mol_meiosis_stage"):
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        # Dividing cell oval envelope enclosing condensed metaphase chromosomes
        d = f"{ellipse_path(cx, cy, hw, hh * 0.82)} {capsule_path(cx - 8, cy - 18, 12, 26)} {capsule_path(cx + 8, cy + 16, 12, 26)}"
        bb = (cx - hw, cy - hh, w, h)
        anc = (cx, cy)

    else:
        if len(spec) >= 5:
            _, cx, cy, w, h = spec[:5]
            d = capsule_path(cx, cy, w, h)
            bb = (cx - w * 0.5, cy - h * 0.5, w, h)
            anc = (cx, cy)
        else:
            _, cx, cy, rad = spec[:4]
            d = ellipse_path(cx, cy, rad, rad)
            bb = (cx - rad, cy - rad, rad * 2, rad * 2)
            anc = (cx, cy)

    return {
        "id": f"{structure_id}_midline_{plate_id}",
        "structureId": structure_id,
        "side": "midline",
        "kind": kind,
        "svgPath": d,
        "fillHex": fill_hex_out,
        "strokeHex": stroke_hex,
        "strokeWidth": stroke_w,
        "hitWidth": hit_w,
        "fillRule": fill_rule,
        "zIndex": z_index,
        "layer": layer,
        "labelAnchor": {"x": round(anc[0], 1), "y": round(anc[1], 1)},
        "boundingBox": {
            "x": round(bb[0], 1),
            "y": round(bb[1], 1),
            "width": round(max(4.0, bb[2]), 1),
            "height": round(max(4.0, bb[3]), 1),
        },
        "transform": None,
    }


def mikrosvet_context_paths(plate_id: str, vb: Tuple[int, int, int, int]) -> List[Dict]:
    return mikrosvet_ultrastructure_paths(plate_id, vb)


def microscopy_metadata_for_plate(plate_id: str, module_id: str) -> Dict:
    """Transparently labels conceptual educational diagrams as isGenuineMicroscopy=False
    (never presenting diagrams as genuine microscopy photographs)."""
    stain = None
    if module_id == "histology":
        stain = "Vzdělávací schéma (barevná konvence H&E)"
    elif plate_id == "micro_bact_gram_pos":
        stain = "Vzdělávací schéma (Grampozitivní buňka)"
    elif plate_id == "micro_bact_gram_neg":
        stain = "Vzdělávací schéma (Gramnegativní buňka)"
    else:
        stain = "Vzdělávací vektorové schéma"
    return {
        "rasterImageName": None,
        "isGenuineMicroscopy": False,
        "stainingMethodCs": stain,
        "magnificationLabel": None,
        "scaleBarMicrometers": None,
        "scaleBarViewBoxWidth": None,
        "sourceCredit": "Anatomorf Mikrosvět 2.0 (vzdělávací vektorové schéma)",
    }
