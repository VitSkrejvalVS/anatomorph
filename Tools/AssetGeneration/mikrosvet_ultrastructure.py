#!/usr/bin/env python3
"""Scientific ultrastructure overlays (under-layer & foreground `aboveElements: true`)
for all 31 Mikrosvět plates across all 8 modules.

Adds non-interactive textbook-grade biological details aligned precisely to each
plate's interactive elements: phospholipid bilayers, nuclear pore rosettes, cristae
mtDNA & ATP synthases, bacterial LPS/porins/basal bodies, viral 3D icosahedral
facets & trimeric spikes, fungal phialides/septa pores, protozoan karyosomes &
flagella, hematologic leukocyte multi-lobed nuclei & granules, H&E hematoxylin
nuclei & sarcomere striations, DNA hydrogen bonds, G-bands & mitotic spindles.
"""

import math
from typing import Dict, List, Optional, Tuple
from vector_geometry import capsule_path, ellipse_path, fmt, smooth_curve_path


def _ctx(
    cid: str,
    svg_path: str,
    fill_hex: Optional[str] = None,
    stroke_hex: Optional[str] = None,
    stroke_width: float = 1.3,
    opacity: float = 0.55,
    above: bool = True,
) -> Dict:
    d = {
        "id": cid,
        "svgPath": svg_path,
        "fillHex": fill_hex,
        "strokeHex": stroke_hex,
        "strokeWidth": stroke_width,
        "opacity": opacity,
    }
    if above:
        d["aboveElements"] = True
    return d


def _dot_ring(cx: float, cy: float, rx: float, ry: float, count: int, r: float) -> str:
    parts = []
    for i in range(count):
        a = i * (2 * math.pi / count)
        parts.append(ellipse_path(cx + math.cos(a) * rx, cy + math.sin(a) * ry, r, r))
    return " ".join(parts)


def _cell_biology_paths(plate_id: str) -> List[Dict]:
    out: List[Dict] = []
    if plate_id == "micro_cell_general":
        # Phospholipid head-group stippling around plasma membrane
        out.append(_ctx(
            "ctx_cell_bilayer_heads",
            _dot_ring(240, 230, 193, 173, 64, 2.3),
            fill_hex="#A7F3D0", stroke_hex=None, stroke_width=0.6, opacity=0.65,
        ))
        # Inner nuclear envelope double-membrane rim + nuclear pores + chromatin loops
        out.append(_ctx(
            "ctx_cell_nuc_detail",
            f"{ellipse_path(218, 206, 56, 52)} "
            + _dot_ring(218, 206, 61, 57, 14, 2.4)
            + " M 184 202 C 198 184 224 186 242 204 C 254 218 238 238 214 234",
            fill_hex=None, stroke_hex="#DDD6FE", stroke_width=1.2, opacity=0.58,
        ))
        # Internal cristae baffles inside the mitochondrion at (342, 168, 42, 22)
        out.append(_ctx(
            "ctx_cell_mito_cristae",
            "M 312 168 C 316 156 322 156 324 168 C 326 178 332 178 334 166 "
            "C 336 154 344 154 346 168 C 348 180 354 180 356 166 C 358 156 366 156 370 168",
            fill_hex=None, stroke_hex="#FDE68A", stroke_width=1.6, opacity=0.82,
        ))
        # Studded membrane-bound ribosomes along Rough ER cisternae + lysosome/peroxisome internal cores
        rer_dots = []
        for i in range(4):
            ox = 121 + i * 13.0
            for j in range(6):
                ry = 172 + j * 16.0
                rer_dots.append(ellipse_path(ox - 2.5, ry, 1.9, 1.9))
        # Lysosome hydrolytic granules + peroxisome crystalline urate-oxidase diamond core
        out.append(_ctx(
            "ctx_cell_organelle_cores",
            " ".join(rer_dots)
            + " " + ellipse_path(348, 236, 2.5, 2.5) + " " + ellipse_path(356, 244, 2.5, 2.5)
            + " " + ellipse_path(350, 246, 2.0, 2.0)
            + " M 316 111 L 323 118 L 316 125 L 309 118 Z",
            fill_hex="#FEF3C7", stroke_hex="#78350F", stroke_width=0.7, opacity=0.85,
        ))
        # Basal bodies beneath cilia + internal actin rods inside microvilli
        bb_parts = [ellipse_path(135.6 + i * 13.1, 74, 3.0, 2.2) for i in range(6)]
        mv_rods = [f"M {fmt(276 + i * 13.45)} 70 L {fmt(276 + i * 13.45)} 54" for i in range(6)]
        out.append(_ctx(
            "ctx_cell_apical_cores",
            " ".join(bb_parts) + " " + " ".join(mv_rods),
            fill_hex="#99F6E4", stroke_hex="#CCFBF1", stroke_width=1.1, opacity=0.75,
        ))

    elif plate_id == "micro_cell_nucleus":
        # Double nuclear membrane (outer + inner lamina) + dark heterochromatin peripheral islands
        out.append(_ctx(
            "ctx_nuc_double_lamina",
            f"{ellipse_path(220, 215, 134, 126)} {ellipse_path(220, 215, 128, 120)}",
            fill_hex=None, stroke_hex="#C4B5FD", stroke_width=1.3, opacity=0.65,
        ))
        # Nucleolus fibrillar center + granular component concentric rings
        out.append(_ctx(
            "ctx_nucleolus_zones",
            f"{ellipse_path(205, 205, 26, 23)} {ellipse_path(198, 200, 10, 9)} {ellipse_path(214, 212, 8, 7)}",
            fill_hex="#312E81", stroke_hex="#A78BFA", stroke_width=1.1, opacity=0.65,
        ))
        # Octagonal inner pore channels inside the 12 nuclear pore complexes
        pore_holes = _dot_ring(220, 215, 140, 132, 12, 2.8)
        # Studded ribosomes on continuous Rough ER at right (362, 215)
        er_ribo = " ".join(
            ellipse_path(343 + c * 11, 168 + r * 14, 2.0, 2.0)
            for c in range(4) for r in range(7)
        )
        out.append(_ctx(
            "ctx_nuc_pores_and_ribo",
            f"{pore_holes} {er_ribo}",
            fill_hex="#FEF08A", stroke_hex="#1E1B4B", stroke_width=0.7, opacity=0.88,
        ))

    elif plate_id == "micro_cell_mitochondrion":
        # Intermembrane space subtle shadow + circular mtDNA rings + mitoribosomes + F0F1 ATP synthase stalks
        mtdna = (
            f"{ellipse_path(144, 210, 14, 10)} {ellipse_path(144, 210, 10, 6.5)} "
            f"{ellipse_path(226, 224, 13, 9)} {ellipse_path(226, 224, 9, 5.5)}"
        )
        mitoribo = " ".join(
            ellipse_path(x, y, 2.4, 2.4)
            for x, y in [(170, 198), (186, 216), (206, 196), (248, 208), (266, 222), (160, 224), (294, 208), (126, 204)]
        )
        # Stalked ATP synthase lollipops projecting into matrix along cristae walls
        atp_stalks = []
        for x, y, dy in [(136, 178, 9), (176, 176, 9), (216, 176, 9), (256, 178, 9),
                         (156, 242, -9), (196, 244, -9), (236, 244, -9), (288, 240, -9)]:
            atp_stalks.append(f"M {x} {y} L {x} {y + dy}")
            atp_stalks.append(ellipse_path(x, y + dy, 3.2, 3.2))
        out.append(_ctx(
            "ctx_mito_mtdna",
            mtdna,
            fill_hex=None, stroke_hex="#FEF08A", stroke_width=1.4, opacity=0.85,
        ))
        out.append(_ctx(
            "ctx_mito_ribo_atp",
            mitoribo + " " + " ".join(atp_stalks),
            fill_hex="#99F6E4", stroke_hex="#134E4A", stroke_width=0.9, opacity=0.88,
        ))

    elif plate_id == "micro_cell_er_golgi":
        # Ribosome rows studded onto RER cisternae + secretory transport arrows (RER -> cis-Golgi -> trans-Golgi)
        rer_ribo = " ".join(
            ellipse_path(92 + c * 22, 128 + r * 18, 2.2, 2.2)
            for c in range(4) for r in range(8)
        )
        out.append(_ctx(
            "ctx_er_ribosome_studs",
            rer_ribo,
            fill_hex="#E2E8F0", stroke_hex="#0F172A", stroke_width=0.7, opacity=0.85,
        ))
        # Transport vesicle trajectory & budding arcs + catalase crystal inside peroxisome (256, 356)
        out.append(_ctx(
            "ctx_er_golgi_flow",
            "M 192 198 C 214 198 232 198 250 198 M 244 193 L 251 198 L 244 203 "
            "M 344 270 C 344 288 344 298 344 306 M 339 300 L 344 307 L 349 300 "
            "M 256 346 L 266 356 L 256 366 L 246 356 Z "
            + ellipse_path(338, 332, 3.2, 3.2) + " " + ellipse_path(350, 340, 3.0, 3.0) + " " + ellipse_path(342, 344, 2.6, 2.6),
            fill_hex="#FEF3C7", stroke_hex="#FDE68A", stroke_width=1.4, opacity=0.78,
        ))

    elif plate_id == "micro_cell_specialized":
        # 1. Neuron (105, 118): nucleus + Nissl granules + myelin internodes along axon
        # 2. Cardiomyocyte (285, 118): central nucleus + cross-striations + dark stepped intercalated discs
        # 3. Erythrocyte (95, 255): soft biconcave shadow ring
        # 4. Leukocyte (215, 255): authentic 4-lobed neutrophil nucleus + fine granules
        # 5. Hepatocyte (345, 255): binucleate round nuclei + nucleoli
        # 6. Adipocyte (135, 385): pushed peripheral flattened signet-ring nucleus
        # 7. Epithelial (295, 385): basal oval nuclei + apical brush border microvilli
        out.append(_ctx(
            "ctx_spec_nuclei_dark",
            # Neuron nucleus + nucleolus
            ellipse_path(96, 118, 9, 8) + " "
            # Cardiomyocyte central oval nucleus
            + ellipse_path(272, 118, 12, 6) + " "
            # Neutrophil 4-lobed nucleus with chromatin threads!
            + ellipse_path(200, 248, 8, 7) + " " + ellipse_path(216, 240, 7, 7) + " "
            + ellipse_path(230, 254, 8, 7) + " " + ellipse_path(212, 266, 7.5, 6.5) + " "
            # Hepatocyte binucleate nuclei
            + ellipse_path(336, 252, 8.5, 8.5) + " " + ellipse_path(356, 258, 7.5, 7.5) + " "
            # Adipocyte eccentric flattened signet-ring nucleus on right rim
            + ellipse_path(173, 385, 4.5, 12) + " "
            # Epithelial columnar basal nuclei (3 cells)
            + ellipse_path(260, 408, 6.5, 11) + " " + ellipse_path(295, 408, 6.5, 11) + " " + ellipse_path(330, 408, 6.5, 11),
            fill_hex="#312E81", stroke_hex="#C4B5FD", stroke_width=1.0, opacity=0.90,
        ))
        # Cardiomyocyte sarcomere striations & stepped intercalated discs + neuron myelin sheaths + enterocyte brush border
        striations = " ".join(f"M {226 + i * 9} 102 L {226 + i * 9} 134" for i in range(11))
        discs = "M 250 100 L 250 112 L 254 112 L 254 124 L 250 124 L 250 136 M 304 96 L 304 112 L 308 112 L 308 128 L 304 128 L 304 140"
        brush = " ".join(f"M {246 + i * 6} 342 L {246 + i * 6} 333" for i in range(17))
        myelin = capsule_path(132, 123, 14, 9) + " " + capsule_path(150, 123, 14, 9)
        neutro_bridges = "M 206 246 L 212 242 M 222 244 L 226 250 M 224 260 L 218 264"
        out.append(_ctx(
            "ctx_spec_striations_and_sheaths",
            f"{striations} {brush} {neutro_bridges}",
            fill_hex=None, stroke_hex="#FDE68A", stroke_width=1.0, opacity=0.55,
        ))
        out.append(_ctx(
            "ctx_spec_intercalated_myelin",
            f"{discs} {myelin}",
            fill_hex="#F8FAFC", stroke_hex="#1E1B4B", stroke_width=2.0, opacity=0.82,
        ))
    return out


def _bacteriology_paths(plate_id: str) -> List[Dict]:
    out: List[Dict] = []
    if plate_id == "micro_bact_gram_pos":
        # Thick cross-linked peptidoglycan lattice + vertical teichoic acid struts + flagellar rotary basal body
        struts = []
        for i in range(14):
            x = 112 + i * 18
            struts.append(f"M {x} 104 L {x} 116 M {x} 304 L {x} 316")
        # Basal body motor rings (MS/C rings) + curved hook anchoring flagellum at (412, 210)
        motor = f"{capsule_path(398, 210, 12, 26)} {capsule_path(406, 210, 8, 18)}"
        # Endospore multi-layered spore coat & cortex at (132, 206)
        spore_rings = ellipse_path(132, 206, 13, 9.5)
        out.append(_ctx(
            "ctx_gpos_teichoic_motor",
            " ".join(struts) + " " + motor + " " + spore_rings,
            fill_hex="#FDE68A", stroke_hex="#E9D5FF", stroke_width=1.4, opacity=0.72,
        ))

    elif plate_id == "micro_bact_gram_neg":
        # Outer membrane LPS O-antigen whiskers + barrel porin channels + flagellar L/P/MS basal body
        lps = []
        for i in range(16):
            x = 104 + i * 16
            lps.append(f"M {x} 102 L {x - 2} 92 M {x} 318 L {x + 2} 328")
        porins = " ".join(capsule_path(x, y, 8, 12) for x, y in [(144, 108), (224, 108), (304, 108), (184, 312), (274, 312)])
        motor = f"{capsule_path(384, 210, 16, 26)} {capsule_path(394, 210, 8, 16)}"
        out.append(_ctx(
            "ctx_gneg_lps_porins",
            " ".join(lps) + " " + porins + " " + motor,
            fill_hex="#38BDF8", stroke_hex="#FBCFE8", stroke_width=1.4, opacity=0.76,
        ))

    elif plate_id == "micro_bact_cell_wall":
        # Center divider comparing Gram+ (left) vs Gram- (right)
        out.append(_ctx(
            "ctx_wall_divider",
            "M 220 64 L 220 388",
            fill_hex=None, stroke_hex="#94A3B8", stroke_width=1.4, opacity=0.45, above=False,
        ))
        # Phospholipid bilayer polar head dots along bottom plasma membrane (y=340, w=340, h=26)
        heads = " ".join(
            ellipse_path(58 + i * 12, 330, 3.0, 3.0) + " " + ellipse_path(58 + i * 12, 350, 3.0, 3.0)
            for i in range(28)
        )
        # Cross-linked NAM/NAG peptidoglycan brick lattice on G+ left side (cx=115, cy=195, w=140, h=110)
        bricks = []
        for r in range(5):
            y = 148 + r * 20
            bricks.append(f"M 52 {y} L 178 {y}")
            for c in range(5):
                x = 64 + c * 24 + (10 if r % 2 else 0)
                bricks.append(f"M {x} {y} L {x} {y + 18}")
        # Vertical lipoteichoic acid chains on G+ left
        teichoic = " ".join(f"M {74 + i * 38} 136 L {74 + i * 38} 330" for i in range(3))
        # G- right side: thin peptidoglycan sheet in periplasm (y=245) + LPS O-antigen wavy chains on outer membrane (y=133) + 3 porin barrels
        thin_pg = "M 248 240 L 382 240 M 248 250 L 382 250 " + " ".join(f"M {258 + i * 18} 240 L {258 + i * 18} 250" for i in range(7))
        lps_chains = " ".join(f"M {254 + i * 16} 133 C {250 + i * 16} 118 {258 + i * 16} 106 {254 + i * 16} 94" for i in range(8))
        porins = " ".join(capsule_path(272 + i * 42, 150, 14, 36) for i in range(3))
        out.append(_ctx(
            "ctx_wall_bilayer_and_pg",
            f"{heads} {porins}",
            fill_hex="#38BDF8", stroke_hex="#0C4A6E", stroke_width=0.9, opacity=0.82,
        ))
        out.append(_ctx(
            "ctx_wall_lattice_lps",
            " ".join(bricks) + " " + teichoic + " " + thin_pg + " " + lps_chains,
            fill_hex=None, stroke_hex="#FDE68A", stroke_width=1.4, opacity=0.78,
        ))

    elif plate_id == "micro_bact_morphology":
        # Subtle 3D specular highlights on cocci/bacilli + polar flagellum on Vibrio (386, 186) + axial filament on Spirochete
        out.append(_ctx(
            "ctx_morph_details",
            "M 404 200 Q 422 212 436 196 "  # Vibrio polar flagellum
            "M 224 290 L 320 290 "           # Spirochete internal axial endoflagellum hint
            + ellipse_path(55, 73, 2.5, 2.0) + " " + ellipse_path(81, 87, 2.5, 2.0)
            + " " + ellipse_path(148, 79, 2.5, 2.0) + " " + ellipse_path(172, 79, 2.5, 2.0),
            fill_hex="#ECFCCB", stroke_hex="#D9F99D", stroke_width=1.4, opacity=0.72,
        ))
    return out


def _virology_paths(plate_id: str) -> List[Dict]:
    out: List[Dict] = []
    if plate_id == "micro_vir_enveloped":
        # Bilayer lipid leaflet heads + RNP nucleoprotein beads along helical core
        out.append(_ctx(
            "ctx_vir_env_bilayer",
            _dot_ring(220, 215, 130, 130, 48, 2.2) + " " + _dot_ring(220, 215, 122, 122, 44, 1.8),
            fill_hex="#DDD6FE", stroke_hex=None, stroke_width=0.5, opacity=0.65,
        ))

    elif plate_id == "micro_vir_non_enveloped":
        # True 3D icosahedral triangulated facet creases (stroke-only!) + 6 adenovirus penton vertex fibers & knobs!
        cx, cy, r = 220.0, 215.0, 118.0
        outer_v = [(cx + math.cos(i * math.pi / 3 - math.pi / 6) * r, cy + math.sin(i * math.pi / 3 - math.pi / 6) * r) for i in range(6)]
        inner_v = [(cx + math.cos(i * math.pi / 3 + math.pi / 6) * (r * 0.54), cy + math.sin(i * math.pi / 3 + math.pi / 6) * (r * 0.54)) for i in range(6)]
        lines = []
        knobs = []
        for i in range(6):
            ox, oy = outer_v[i]
            ix, iy = inner_v[i]
            nx, ny = inner_v[(i + 5) % 6]
            lines.append(f"M {fmt(ox)} {fmt(oy)} L {fmt(ix)} {fmt(iy)} M {fmt(ox)} {fmt(oy)} L {fmt(nx)} {fmt(ny)}")
            ang = i * math.pi / 3 - math.pi / 6
            kx, ky = cx + math.cos(ang) * (r + 34), cy + math.sin(ang) * (r + 34)
            lines.append(f"M {fmt(ox)} {fmt(oy)} L {fmt(kx)} {fmt(ky)}")
            knobs.append(ellipse_path(kx, ky, 6.0, 6.0))
        lines.append("M " + " L ".join(f"{fmt(x)} {fmt(y)}" for x, y in inner_v) + " Z")
        out.append(_ctx(
            "ctx_vir_icosa_facets",
            " ".join(lines),
            fill_hex=None, stroke_hex="#BFDBFE", stroke_width=1.5, opacity=0.82,
        ))
        out.append(_ctx(
            "ctx_vir_icosa_knobs",
            " ".join(knobs),
            fill_hex="#F43F5E", stroke_hex="#FECDD3", stroke_width=1.1, opacity=0.92,
        ))

    elif plate_id == "micro_vir_retrovirus":
        # Bilayer dots + fullerene hex-lattice hints on conical HIV p24 capsid + twin ssRNA + enzyme labels
        out.append(_ctx(
            "ctx_hiv_bilayer_cone",
            _dot_ring(220, 215, 142, 142, 52, 2.0)
            + " M 192 184 L 248 184 M 196 206 L 244 206 M 200 228 L 240 228 M 204 250 L 236 250",
            fill_hex="#DDD6FE", stroke_hex="#93C5FD", stroke_width=1.1, opacity=0.58,
        ))

    elif plate_id == "micro_vir_bacteriophage":
        # 3D icosahedral facets on prolate phage head + helical ring striations on contractile sheath + baseplate pins
        cx = 220.0
        facets = (
            "M 220 71 L 200 94 L 240 94 Z "
            "M 200 94 L 187 92 M 240 94 L 253 92 "
            "M 200 94 L 200 124 L 240 124 L 240 94 "
            "M 200 124 L 187 124 M 240 124 L 253 124 "
            "M 200 124 L 220 145 L 240 124"
        )
        # Sheath helical coil rings (y=178..288) + central hollow DNA injection core tube
        sheath_rings = " ".join(f"M 205 {180 + i * 10} L 235 {184 + i * 10}" for i in range(11))
        tail_pins = " ".join(f"M {196 + i * 12} 315 L {196 + i * 12} 326" for i in range(5))
        whiskers = "M 202 166 Q 186 160 176 168 M 238 166 Q 254 160 264 168"
        out.append(_ctx(
            "ctx_phage_ultrastructure",
            f"{facets} {sheath_rings} {tail_pins} {whiskers}",
            fill_hex=None, stroke_hex="#E0E7FF", stroke_width=1.3, opacity=0.78,
        ))

    elif plate_id == "micro_vir_morphology":
        # Spikes on enveloped virion (110, 125, 58) + 3D facets on icosahedron (315, 125, 56) + helical TMV protein discs (110, 295) + phage legs (315, 295)
        spike_stems = []
        spike_knobs = []
        for i in range(12):
            a = i * (2 * math.pi / 12)
            x1, y1 = 110 + math.cos(a) * 58, 125 + math.sin(a) * 58
            x2, y2 = 110 + math.cos(a) * 70, 125 + math.sin(a) * 70
            spike_stems.append(f"M {fmt(x1)} {fmt(y1)} L {fmt(x2)} {fmt(y2)}")
            spike_knobs.append(ellipse_path(x2, y2, 3.5, 3.5))
        # Icosahedron facets at (315, 125)
        icosa_f = (
            "M 315 69 L 296 112 L 334 112 Z "
            "M 296 112 L 266 97 M 334 112 L 364 97 "
            "M 296 112 L 315 154 L 334 112 M 315 154 L 315 181 "
            "M 266 153 L 296 112 M 364 153 L 334 112"
        )
        # TMV stacked capsomere cylinder discs around helical RNA at (110, 295)
        tmv_discs = " ".join(capsule_path(72 + i * 12, 295, 9, 44) for i in range(7))
        # Complex phage legs at (315, 295)
        legs = (
            "M 307 332 L 284 352 L 270 374 M 311 332 L 296 356 L 288 378 "
            "M 323 332 L 346 352 L 360 374 M 319 332 L 334 356 L 342 378"
        )
        out.append(_ctx(
            "ctx_vmorph_details",
            " ".join(spike_stems) + " " + icosa_f + " " + legs,
            fill_hex=None, stroke_hex="#E0E7FF", stroke_width=1.4, opacity=0.80,
        ))
        out.append(_ctx(
            "ctx_vmorph_spike_knobs",
            " ".join(spike_knobs),
            fill_hex="#F43F5E", stroke_hex="#FFE4E6", stroke_width=0.9, opacity=0.90,
        ))
        out.append(_ctx(
            "ctx_vmorph_tmv",
            tmv_discs,
            fill_hex="#60A5FA", stroke_hex="#1E3A8A", stroke_width=1.1, opacity=0.35, above=False,
        ))
    return out


def _mycology_paths(plate_id: str) -> List[Dict]:
    out: List[Dict] = []
    if plate_id == "micro_myc_yeast":
        # Large central fungal vacuole, bud scars on mother wall, migrating daughter nucleus, pseudohypha nuclei
        out.append(_ctx(
            "ctx_yeast_organelles",
            ellipse_path(188, 286, 42, 34) + " "  # Central storage vacuole
            + ellipse_path(112, 168, 12, 7) + " " + ellipse_path(104, 246, 7, 12) + " "  # Chitin bud scars
            + ellipse_path(294, 146, 9, 8) + " "  # Daughter bud nucleus
            + ellipse_path(279, 312, 7, 6) + " " + ellipse_path(322, 312, 7, 6) + " " + ellipse_path(365, 312, 7, 6),  # Pseudohypha nuclei
            fill_hex="#A855F7", stroke_hex="#FDE68A", stroke_width=1.3, opacity=0.58,
        ))

    elif plate_id == "micro_myc_hypha":
        # Septal central pores + Woronin bodies + compartment nuclei along tubular hypha
        septa_pores = " ".join(ellipse_path(136 + i * 84, 210, 3.2, 4.5) for i in range(3))
        nuclei = " ".join(ellipse_path(x, y, 7.5, 6.0) for x, y in [(96, 210), (178, 210), (262, 210), (344, 210), (262, 146)])
        out.append(_ctx(
            "ctx_hypha_pores_nuclei",
            f"{septa_pores} {nuclei}",
            fill_hex="#FDE68A", stroke_hex="#78350F", stroke_width=1.1, opacity=0.82,
        ))

    elif plate_id == "micro_myc_molds":
        # 1. Aspergillus (115, 144 vesicle): radiating flask-shaped phialides + outer conidial chains
        phialides = []
        for i in range(11):
            a = -math.pi * 0.92 + i * (math.pi * 0.84 / 10.0)
            x1, y1 = 115 + math.cos(a) * 23, 144 + math.sin(a) * 23
            x2, y2 = 115 + math.cos(a) * 35, 144 + math.sin(a) * 35
            phialides.append(f"M {fmt(x1)} {fmt(y1)} L {fmt(x2)} {fmt(y2)}")
            # Outer beaded conidia chain
            for j in range(1, 4):
                cx = 115 + math.cos(a) * (37 + j * 9.5)
                cy = 144 + math.sin(a) * (37 + j * 9.5)
                phialides.append(ellipse_path(cx, cy, 3.6, 3.6))
        # 2. Rhizopus (336, 128 sporangium): sporangiophore stalk + internal columella dome + basal root-like rhizoids!
        rhizopus_stalk = (
            "M 329 172 L 329 332 L 343 332 L 343 172 Z "
            + ellipse_path(336, 146, 20, 20)  # Columella dome inside sporangium
            + " M 336 332 Q 312 344 294 364 M 336 332 Q 324 352 316 372 "
            "M 336 332 Q 348 352 356 372 M 336 332 Q 360 344 378 364"
        )
        out.append(_ctx(
            "ctx_molds_rhizopus_stalk",
            rhizopus_stalk,
            fill_hex="#92400E", stroke_hex="#FDE68A", stroke_width=1.5, opacity=0.72, above=False,
        ))
        out.append(_ctx(
            "ctx_molds_aspergillus_phialides",
            " ".join(phialides),
            fill_hex="#FBBF24", stroke_hex="#78350F", stroke_width=1.1, opacity=0.84,
        ))
    return out


def _parasitology_paths(plate_id: str) -> List[Dict]:
    out: List[Dict] = []
    if plate_id == "micro_par_protozoa":
        # 1. Giardia (108, 126): 2 iconic "smiling" eyes (nuclei + karyosomes), median bodies, & 4 pairs of flagella!
        giardia = (
            ellipse_path(96, 106, 6.5, 8) + " " + ellipse_path(120, 106, 6.5, 8)
            + " " + ellipse_path(96, 107, 2.5, 3) + " " + ellipse_path(120, 107, 2.5, 3)
            + " M 96 132 Q 108 138 120 132 "  # Median body smile
            "M 84 128 Q 62 152 56 184 M 132 128 Q 154 152 160 184 "  # Lateral flagella
            "M 96 168 Q 84 196 80 218 M 120 168 Q 132 196 136 218 "  # Ventral flagella
            "M 105 174 L 102 222 M 111 174 L 114 222"                # Caudal flagella
        )
        # 2. Entamoeba (322, 126): wheel-like karyosome nucleus + ingested RBC vacuoles
        amoeba = (
            ellipse_path(312, 118, 11, 11) + " " + ellipse_path(312, 118, 3.2, 3.2) + " "
            + ellipse_path(338, 134, 6.5, 6.5) + " " + ellipse_path(328, 146, 5.5, 5.5)
        )
        # 3. Plasmodium (108, 304): ruby chromatin dot on signet-ring + host RBC subtle halo
        plasmo = ellipse_path(108, 282, 5.5, 5.5)
        # 4. Trypanosoma (322, 304): central oval nucleus + anterior free flagellum whip
        tryp = ellipse_path(320, 304, 9, 6) + " M 266 290 Q 246 280 232 292"
        out.append(_ctx(
            "ctx_protozoa_organelles",
            f"{giardia} {amoeba} {tryp}",
            fill_hex="#312E81", stroke_hex="#FEF08A", stroke_width=1.4, opacity=0.84,
        ))
        out.append(_ctx(
            "ctx_plasmodium_chromatin",
            plasmo,
            fill_hex="#DC2626", stroke_hex="#FEE2E2", stroke_width=1.2, opacity=0.95,
        ))

    elif plate_id == "micro_par_helminths":
        # 1. Taenia rostellum double crown of chitinous hooks + branched dendritic gravid uterus in proglottids
        hooks = " ".join(f"M {102 + i * 5.2} 54 L {100 + i * 5.2} 44 L {105 + i * 5.2} 49" for i in range(7))
        uterus = (
            "M 118 184 L 118 334 "
            + " ".join(
                f"M 118 {194 + i * 44} L {100 + (i % 2) * 3} {188 + i * 44} "
                f"M 118 {194 + i * 44} L {136 - (i % 2) * 3} {188 + i * 44} "
                f"M 118 {206 + i * 44} L {96} {208 + i * 44} M 118 {206 + i * 44} L {140} {208 + i * 44}"
                for i in range(4)
            )
        )
        # 2. Helminth egg inner embryophore + operculum cap at (315, 395)
        egg_detail = ellipse_path(315, 395, 20, 12) + " M 290 384 Q 288 395 290 406"
        # 3. Schistosoma gynecophoral canal seam + slender female peeking out (315, 290)
        schisto = "M 304 256 C 314 274 316 306 306 326 M 322 252 C 330 278 330 308 322 330"
        out.append(_ctx(
            "ctx_helminth_internal",
            f"{hooks} {uterus} {egg_detail} {schisto}",
            fill_hex=None, stroke_hex="#FEF08A", stroke_width=1.4, opacity=0.80,
        ))

    elif plate_id == "micro_par_lifecycles":
        # Rich diagnostic internal details for all 9 life cycle stages
        details = (
            # Cyst (220, 118): thick double wall + 4 nuclei
            ellipse_path(220, 118, 25, 21) + " "
            + ellipse_path(212, 112, 4, 4) + " " + ellipse_path(228, 112, 4, 4) + " "
            + ellipse_path(212, 124, 4, 4) + " " + ellipse_path(228, 124, 4, 4) + " "
            # Oocyst (340, 118): 2 sporocysts
            + ellipse_path(330, 118, 9, 13) + " " + ellipse_path(350, 118, 9, 13) + " "
            # Gametocyte (340, 260): central hemozoin pigment granules
            + ellipse_path(334, 256, 3, 3) + " " + ellipse_path(344, 258, 3, 3) + " " + ellipse_path(338, 263, 2.5, 2.5) + " "
            # Miracidium (220, 392): peripheral swimming cilia
            + " ".join(f"M {220 + math.cos(a) * 24} {392 + math.sin(a) * 17} L {220 + math.cos(a) * 31} {392 + math.sin(a) * 23}" for a in [i * math.pi / 6 for i in range(12)])
            # Cysticercus (340, 392): invaginated scolex inside fluid bladder
            + " " + ellipse_path(348, 392, 11, 10)
        )
        out.append(_ctx(
            "ctx_lifecycle_internal",
            details,
            fill_hex="#451A03", stroke_hex="#FEF08A", stroke_width=1.2, opacity=0.78,
        ))
    return out


def _immunology_paths(plate_id: str) -> List[Dict]:
    out: List[Dict] = []
    if plate_id == "micro_imm_cells":
        # Authentic hematology-atlas nuclear morphology for ALL 15 immune cells!
        nuclei = (
            # 1. Neutrophil (72, 78): 4-lobed segmented nucleus
            ellipse_path(58, 72, 7, 6) + " " + ellipse_path(72, 66, 6.5, 6) + " "
            + ellipse_path(86, 76, 7, 6) + " " + ellipse_path(72, 90, 6.5, 5.5) + " "
            # 2. Eosinophil (170, 78): classic bilobed spectacle nucleus
            + ellipse_path(158, 78, 9, 10) + " " + ellipse_path(182, 78, 9, 10) + " "
            # 3. Basophil (268, 78): S-shaped nucleus
            + capsule_path(268, 78, 22, 14) + " "
            # 4. Monocyte (366, 78): classic large kidney/horseshoe nucleus!
            + "M 352 64 C 368 54 388 64 386 80 C 384 96 364 102 352 92 C 360 84 360 72 352 64 Z "
            # 5. Macrophage (76, 186): large oval nucleus + phagolysosomes
            + ellipse_path(72, 184, 12, 10) + " "
            # 6. Dendritic cell (180, 186): central indented nucleus
            + ellipse_path(180, 186, 11, 10) + " "
            # 7. Mast cell (284, 186): central round nucleus
            + ellipse_path(284, 186, 10, 10) + " "
            # 8. NK cell (374, 186): large eccentric kidney nucleus
            + ellipse_path(368, 184, 14, 15) + " "
            # 9-13. Lymphocytes (B, T, Th, Tc, Treg): high N:C ratio huge round nuclei!
            + ellipse_path(74, 294, 21, 21) + " " + ellipse_path(166, 294, 21, 21) + " "
            + ellipse_path(258, 294, 20, 20) + " " + ellipse_path(350, 294, 20, 20) + " "
            + ellipse_path(102, 396, 19, 19) + " "
            # 14. Plasma cell (220, 396): eccentric cartwheel/clock-face nucleus!
            + ellipse_path(206, 396, 12, 13) + " "
            # 15. Memory lymphocyte (336, 396): large round nucleus
            + ellipse_path(334, 396, 20, 20)
        )
        out.append(_ctx(
            "ctx_imm_leukocyte_nuclei",
            nuclei,
            fill_hex="#312E81", stroke_hex="#A5B4FC", stroke_width=1.0, opacity=0.88,
        ))
        # Distinctive granules: red-orange eosinophil granules, dark violet basophil/mast granules, NK perforin granules, plasma Golgi halo
        eos_dots = " ".join(ellipse_path(170 + dx, 78 + dy, 2.5, 2.5) for dx, dy in [(-18, -12), (0, -18), (18, -12), (-16, 14), (0, 18), (16, 14), (0, 0)])
        nk_dots = " ".join(ellipse_path(388 + dx, 180 + dy, 2.4, 2.4) for dx, dy in [(0, -8), (5, 0), (2, 10), (-3, 14)])
        plasma_golgi = ellipse_path(230, 396, 9, 11)
        out.append(_ctx(
            "ctx_imm_eos_granules",
            eos_dots + " " + nk_dots,
            fill_hex="#F97316", stroke_hex="#7C2D12", stroke_width=0.6, opacity=0.90,
        ))
        out.append(_ctx(
            "ctx_imm_plasma_golgi",
            plasma_golgi,
            fill_hex="#E0F2FE", stroke_hex="#38BDF8", stroke_width=1.0, opacity=0.65,
        ))

    elif plate_id == "micro_imm_antibody":
        # Light chains flanking Fab arms + hinge disulfide S-S bridges + constant/variable domain dividers!
        disulfides = (
            "M 206 232 L 234 232 M 206 242 L 234 242 "  # Hinge S-S bridges
            "M 220 212 L 220 326 "                       # Heavy chain central cleft
            "M 184 188 L 198 176 M 256 188 L 242 176 "   # Fab S-S bridges
            # Light chain domain lines
            "M 134 152 L 164 128 M 306 152 L 276 128 "
            # IgA dimer J-chain & secretory component at (214, 392)
            + ellipse_path(214, 392, 6, 10) + " "
            # IgM pentamer central J-chain & disulfide ring at (352, 392)
            + ellipse_path(352, 392, 11, 11)
        )
        out.append(_ctx(
            "ctx_antibody_chains_ss",
            disulfides,
            fill_hex="#FDE047", stroke_hex="#FEF08A", stroke_width=1.8, opacity=0.86,
        ))

    elif plate_id == "micro_imm_presentation":
        # APC cell membrane (left, x=88) + T-cell membrane (right, x=264) + target cell membrane under MAC pore + presented peptide dots!
        membranes = (
            "M 86 62 L 86 364 M 94 62 L 94 364 "          # APC bilayer
            "M 262 62 L 262 214 M 270 62 L 270 214 "      # T-cell bilayer
            "M 294 310 L 310 310 M 402 310 L 418 310"     # Target bilayer around MAC pore
        )
        peptides = ellipse_path(162, 134, 7, 5) + " " + ellipse_path(162, 290, 7, 5)
        out.append(_ctx(
            "ctx_imm_membranes",
            membranes,
            fill_hex=None, stroke_hex="#94A3B8", stroke_width=2.0, opacity=0.55, above=False,
        ))
        out.append(_ctx(
            "ctx_imm_peptides",
            peptides,
            fill_hex="#EF4444", stroke_hex="#FEF08A", stroke_width=1.4, opacity=0.95,
        ))
    return out


def _histology_paths(plate_id: str) -> List[Dict]:
    out: List[Dict] = []
    if plate_id == "micro_hist_epithelia":
        # Authentic basophilic H&E hematoxylin nuclei for ALL 6 epithelial types + apical cilia on pseudostratified!
        nuclei = []
        # 1. Simple squamous (112, 82): flattened central nuclei
        for i in range(4):
            nuclei.append(ellipse_path(53.5 + i * 39.0, 82, 8.5, 3.0))
        # 2. Simple cuboidal (316, 82): round central nuclei
        for i in range(4):
            nuclei.append(ellipse_path(257.5 + i * 39.0, 82, 7.5, 7.5))
        # 3. Simple columnar (112, 198): elongated basal oval nuclei
        for i in range(5):
            nuclei.append(ellipse_path(49.6 + i * 31.2, 214, 5.5, 11.0))
        # 4. Stratified squamous (316, 198): round basal -> cuboidal mid -> flattened apical nuclei
        for r in range(3):
            for c in range(4):
                nuclei.append(ellipse_path(257.5 + c * 39.0, 222 - r * 28, 7.5, 6.0 - r * 1.6))
        # 5. Pseudostratified ciliated columnar (112, 326): staggered-height nuclei!
        for i in range(5):
            ny = 342 if i % 2 else 318
            nuclei.append(ellipse_path(49.6 + i * 31.2, ny, 5.2, 10.5))
        # 6. Urothelium (316, 326): binucleate umbrella dome cells!
        for i in range(3):
            ux = 264.0 + i * 52.0
            nuclei.append(ellipse_path(ux - 6, 302, 4.5, 4.5))
            nuclei.append(ellipse_path(ux + 6, 302, 4.5, 4.5))
        out.append(_ctx(
            "ctx_epi_he_nuclei",
            " ".join(nuclei),
            fill_hex="#3B1D6E", stroke_hex="#C4B5FD", stroke_width=0.7, opacity=0.92,
        ))
        # Apical motile cilia fringe on pseudostratified epithelium + mucin droplets inside goblet cell (156, 198)
        cilia = " ".join(f"M {38 + i * 6.5} 282 Q {40 + i * 6.5} 274 {36 + i * 6.5} 268" for i in range(23))
        mucin = " ".join(ellipse_path(156 + dx, 184 + dy, 3.0, 3.0) for dx, dy in [(-4, -8), (4, -8), (0, -2), (-5, 4), (5, 4)])
        out.append(_ctx(
            "ctx_epi_cilia",
            cilia,
            fill_hex=None, stroke_hex="#FDE68A", stroke_width=1.1, opacity=0.84,
        ))
        out.append(_ctx(
            "ctx_epi_mucin",
            mucin,
            fill_hex="#E0F2FE", stroke_hex="#38BDF8", stroke_width=0.9, opacity=0.82,
        ))

    elif plate_id == "micro_hist_connective":
        # Authentic tissue textures inside all 6 connective tissue panels:
        # Loose connective (104, 86): wavy pink collagen + dark elastic threads + spindle fibroblasts
        loose = (
            "M 38 66 Q 76 54 114 70 T 170 62 M 36 96 Q 82 114 128 92 T 172 104 "
            "M 52 50 Q 98 86 154 120 M 156 52 Q 108 88 46 118"
        )
        # Dense connective (296, 86): tightly parallel wavy collagen bundles + flattened nuclei
        dense = " ".join(f"M 224 {52 + i * 13} Q 260 {45 + i * 13} 296 {52 + i * 13} T 368 {52 + i * 13}" for i in range(6))
        # Adipose (104, 212): polygonal honeycomb lipid vacuoles with peripheral nuclei
        adipo = " ".join(ellipse_path(58 + c * 32, 184 + r * 28, 14, 12) for r in range(3) for c in range(3))
        # Osteon (104, 344, rad=42): concentric Haversian lamellae + radiating canaliculi!
        osteon = (
            f"{ellipse_path(104, 344, 32, 32)} {ellipse_path(104, 344, 22, 22)} "
            + " ".join(
                f"M {104 + math.cos(a) * 14} {344 + math.sin(a) * 14} L {104 + math.cos(a) * 40} {344 + math.sin(a) * 40}"
                for a in [i * math.pi / 6 for i in range(12)]
            )
        )
        # Blood smear (296, 344): biconcave erythrocytes + multi-lobed neutrophil + platelets
        blood_rbcs = " ".join(
            ellipse_path(x, y, 10, 10) + " " + ellipse_path(x, y, 4, 4)
            for x, y in [(248, 322), (278, 316), (344, 322), (254, 362), (336, 366), (298, 372)]
        )
        out.append(_ctx(
            "ctx_conn_textures",
            f"{loose} {dense} {adipo} {osteon}",
            fill_hex=None, stroke_hex="#FEF3C7", stroke_width=1.1, opacity=0.62,
        ))
        out.append(_ctx(
            "ctx_conn_blood_cells",
            blood_rbcs,
            fill_hex="#EF4444", stroke_hex="#7F1D1D", stroke_width=1.0, opacity=0.82,
        ))

    elif plate_id == "micro_hist_muscle_nerve":
        # Skeletal (112, 112): parallel fibers + peripheral flattened nuclei + sarcomere striations
        skel_fibers = "M 32 76 L 192 76 M 32 112 L 192 112 M 32 148 L 192 148"
        skel_nuclei = " ".join(ellipse_path(x, y, 8, 2.8) for x, y in [(62, 68), (144, 82), (86, 104), (156, 120), (70, 140), (148, 156)])
        # Cardiac (315, 112): branched anastomosing fiber lines + central oval nuclei
        card_branch = "M 236 82 L 310 82 L 348 112 L 394 112 M 236 140 L 310 140 L 348 112"
        card_nuclei = " ".join(ellipse_path(x, y, 9, 4.5) for x, y in [(274, 82), (356, 112), (274, 140)])
        # Smooth (112, 315): interlocking fusiform spindle fibers + central cigar nuclei
        smooth_spindles = (
            "M 36 286 Q 112 272 188 286 Q 112 300 36 286 Z "
            "M 36 315 Q 112 301 188 315 Q 112 329 36 315 Z "
            "M 36 344 Q 112 330 188 344 Q 112 358 36 344 Z"
        )
        smooth_nuclei = " ".join(ellipse_path(x, y, 13, 3.2) for x, y in [(106, 286), (124, 315), (98, 344)])
        # Synapse synaptic vesicles inside bouton (364, 274)
        syn_ves = " ".join(ellipse_path(356 + dx, 268 + dy, 2.5, 2.5) for dx, dy in [(-6, -4), (0, -6), (6, -3), (-3, 3), (4, 3)])
        out.append(_ctx(
            "ctx_muscle_architecture",
            f"{skel_fibers} {card_branch} {smooth_spindles}",
            fill_hex=None, stroke_hex="#FFE4E6", stroke_width=1.3, opacity=0.58,
        ))
        out.append(_ctx(
            "ctx_muscle_nuclei_synapse",
            f"{skel_nuclei} {card_nuclei} {smooth_nuclei} {syn_ves}",
            fill_hex="#312E81", stroke_hex="#C4B5FD", stroke_width=0.8, opacity=0.90,
        ))

    elif plate_id == "micro_hist_organs":
        # Glomerulus capillary tuft (78, 88) + Hepatic lobule radiating sinusoids & 6 portal triads (198, 88)
        # + Intestinal villus central lacteal (326, 88) + Epidermis undulating dermal papillae (112, 365)
        glom = "M 56 88 C 66 64 90 64 98 88 C 90 112 66 112 56 88 M 64 80 C 74 96 84 74 92 94"
        hep_rays = " ".join(
            f"M {198 + math.cos(a) * 11} {88 + math.sin(a) * 11} L {198 + math.cos(a) * 52} {88 + math.sin(a) * 52}"
            for a in [i * math.pi / 6 for i in range(12)]
        )
        portal_triads = " ".join(ellipse_path(198 + math.cos(i * math.pi / 3) * 58, 88 + math.sin(i * math.pi / 3) * 58, 4.5, 4.5) for i in range(6))
        lacteal = "M 326 132 L 326 56 M 312 132 C 312 88 318 60 326 52 C 334 60 340 88 340 132"
        papillae = "M 38 365 Q 56 353 74 365 T 110 365 T 146 365 T 186 365"
        germ_ring = ellipse_path(326, 368, 34, 34)
        out.append(_ctx(
            "ctx_organs_micro_detail",
            f"{glom} {hep_rays} {lacteal} {papillae} {germ_ring}",
            fill_hex=None, stroke_hex="#FEF08A", stroke_width=1.4, opacity=0.78,
        ))
        out.append(_ctx(
            "ctx_organs_portal_triads",
            portal_triads,
            fill_hex="#38BDF8", stroke_hex="#0C4A6E", stroke_width=0.9, opacity=0.88,
        ))
    return out


def _molecular_biology_paths(plate_id: str) -> List[Dict]:
    out: List[Dict] = []
    if plate_id == "micro_mol_dna_nucleotide":
        # Hydrogen-bonded base-pair ladder rungs along the DNA double helix (cx=112, cy=220, w=86, h=330)
        rungs = []
        for i in range(1, 12):
            y = 55 + i * (330.0 / 12.0)
            dx = math.sin(i * 0.72) * 41.0
            if abs(dx) > 6:
                rungs.append(f"M {fmt(112 - dx)} {fmt(y)} L {fmt(112 + dx)} {fmt(y)}")
        # Chemical phosphoester & glycosidic bonds inside the nucleotide card (268,134 -> 318,146 -> 362,146)
        bonds = "M 286 134 L 298 140 M 340 146 L 348 146"
        # High-energy ATP triphosphate wavy ~ links at (316, 336)
        atp_bonds = "M 332 336 Q 336 328 340 336 T 348 336 M 360 336 Q 364 328 368 336 T 376 336"
        out.append(_ctx(
            "ctx_dna_rungs_bonds",
            " ".join(rungs) + " " + bonds + " " + atp_bonds,
            fill_hex=None, stroke_hex="#FDE047", stroke_width=1.7, opacity=0.80,
        ))

    elif plate_id == "micro_mol_chromosome":
        # Realistic cytogenetic horizontal G-bands across sister chromatids (296, 220) + DNA wrapping around nucleosome (104, 240)
        gbands = (
            "M 252 134 L 278 134 M 314 134 L 340 134 "
            "M 262 162 L 284 162 M 308 162 L 330 162 "
            "M 266 254 L 288 254 M 304 254 L 326 254 "
            "M 254 294 L 280 294 M 312 294 L 338 294"
        )
        # 1.65 turns of dsDNA wrapping around each histone octamer bead
        nuc_wraps = " ".join(
            f"M {x - 16} {236} Q {x} {222} {x + 16} {236} M {x - 16} {246} Q {x} {260} {x + 16} {246}"
            for x in (68, 104, 140)
        )
        out.append(_ctx(
            "ctx_chrom_gbands_wraps",
            f"{gbands} {nuc_wraps}",
            fill_hex=None, stroke_hex="#E0E7FF", stroke_width=2.0, opacity=0.72,
        ))

    elif plate_id == "micro_mol_expression":
        # Opened DNA transcription bubble around RNA Polymerase (148, 118) + codon triplet tick marks along mRNA (y=290)
        bubble = (
            "M 42 118 L 106 118 C 122 92 174 92 190 118 L 388 118 "
            "M 42 126 L 106 126 C 122 152 174 152 190 126 L 388 126"
        )
        codons = " ".join(f"M {96 + i * 16} 286 L {96 + i * 16} 298" for i in range(16))
        out.append(_ctx(
            "ctx_expr_bubble_codons",
            f"{bubble} {codons}",
            fill_hex=None, stroke_hex="#93C5FD", stroke_width=1.6, opacity=0.72, above=False,
        ))

    elif plate_id == "micro_mol_division":
        # Stroke-only spindle microtubules, chiasma crossing-over, and cycle quadrant dividers
        spindle_lines = (
            "M 54 134 Q 112 86 170 134 M 54 134 Q 112 108 170 134 "
            "M 54 134 L 170 134 M 54 134 Q 112 160 170 134 M 54 134 Q 112 182 170 134 "
            "M 112 90 L 112 178 "
            "M 284 88 C 296 114 308 132 328 152 L 344 176 "
            "M 348 88 C 336 114 324 132 304 152 L 288 176 "
            "M 220 258 L 220 292 M 288 326 L 254 326 M 220 394 L 220 360 M 152 326 L 186 326"
        )
        # Filled centrosome poles + checkpoint dots
        poles = (
            ellipse_path(48, 134, 6, 6) + " " + ellipse_path(176, 134, 6, 6) + " "
            + ellipse_path(220, 272, 4.5, 4.5) + " " + ellipse_path(274, 326, 4.5, 4.5) + " " + ellipse_path(166, 326, 4.5, 4.5)
        )
        out.append(_ctx(
            "ctx_div_spindle_lines",
            spindle_lines,
            fill_hex=None, stroke_hex="#FDE047", stroke_width=1.6, opacity=0.84,
        ))
        out.append(_ctx(
            "ctx_div_poles_checkpoints",
            poles,
            fill_hex="#FACC15", stroke_hex="#FEF08A", stroke_width=1.1, opacity=0.92,
        ))
    return out


def mikrosvet_ultrastructure_paths(plate_id: str, vb: Tuple[int, int, int, int]) -> List[Dict]:
    """Returns full layered under + foreground (`aboveElements: true`) ultrastructure paths."""
    _, _, vw, vh = vb
    base = [{
        "id": f"ctx_micro_{plate_id}",
        "svgPath": capsule_path(vw * 0.5, vh * 0.5, vw * 0.94, vh * 0.94),
        "fillHex": "#94A3B8",
        "strokeHex": "#64748B",
        "strokeWidth": 1.1,
        "opacity": 0.05,
    }]

    if plate_id.startswith("micro_cell_"):
        return base + _cell_biology_paths(plate_id)
    if plate_id.startswith("micro_bact_"):
        return base + _bacteriology_paths(plate_id)
    if plate_id.startswith("micro_vir_"):
        return base + _virology_paths(plate_id)
    if plate_id.startswith("micro_myc_"):
        return base + _mycology_paths(plate_id)
    if plate_id.startswith("micro_par_"):
        return base + _parasitology_paths(plate_id)
    if plate_id.startswith("micro_imm_"):
        return base + _immunology_paths(plate_id)
    if plate_id.startswith("micro_hist_"):
        return base + _histology_paths(plate_id)
    if plate_id.startswith("micro_mol_"):
        return base + _molecular_biology_paths(plate_id)
    return base
