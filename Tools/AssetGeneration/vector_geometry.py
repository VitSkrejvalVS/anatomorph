#!/usr/bin/env python3
"""Anatomically refined Bezier vector geometry builders for Anatomorf's 41 vector plates.
Generates smooth cubic/quadratic Bezier SVG paths, compound even-odd paths (skull orbits/
piriform aperture, pelvic obturator foramina, sacral foramina), structure-specific bone,
muscle, organ, and neuroanatomy silhouettes, bilateral subject-perspective mirroring,
and subtle anatomical body/organ context outlines.
"""

import math
from typing import Dict, List, Tuple

# Plate registry: (plate_id, title_cs, module_id, folder, perspective, available_layers, default_layer, region_id, sex_variant, viewbox)
PLATE_DEFINITIONS = [
    # Skeletal (9 plates)
    ("skeleton_anterior", "Kostra – zepředu", "skeletal", "Skeleton", "anterior", ["superficial"], "superficial", "whole_body", "neutral", (0, 0, 400, 840)),
    ("skeleton_posterior", "Kostra – zezadu", "skeletal", "Skeleton", "posterior", ["superficial"], "superficial", "whole_body", "neutral", (0, 0, 400, 840)),
    ("skeleton_lateral", "Kostra – z boku", "skeletal", "Skeleton", "lateral_left", ["superficial"], "superficial", "whole_body", "neutral", (0, 0, 400, 840)),
    ("skeleton_skull_anterior", "Lebka – zepředu", "skeletal", "Skeleton", "anterior", ["superficial"], "superficial", "head_neck", "neutral", (0, 0, 400, 440)),
    ("skeleton_skull_lateral", "Lebka – z boku", "skeletal", "Skeleton", "lateral_left", ["superficial"], "superficial", "head_neck", "neutral", (0, 0, 400, 440)),
    ("skeleton_spine_lateral", "Páteř – z boku", "skeletal", "Skeleton", "lateral_left", ["superficial"], "superficial", "spine", "neutral", (0, 0, 400, 620)),
    ("skeleton_hand_anterior", "Kostra ruky – dlaňový pohled", "skeletal", "Skeleton", "anterior", ["superficial"], "superficial", "hand", "neutral", (0, 0, 400, 500)),
    ("skeleton_foot_superior", "Kostra chodidla – shora", "skeletal", "Skeleton", "superior", ["superficial"], "superficial", "foot", "neutral", (0, 0, 400, 560)),
    ("skeleton_pelvis_anterior", "Pánev – zepředu", "skeletal", "Skeleton", "anterior", ["superficial"], "superficial", "pelvis", "neutral", (0, 0, 400, 380)),

    # Internal Organs (6 plates)
    ("organs_anterior_male", "Vnitřní orgány – muž (zepředu)", "organs", "Organs", "anterior", ["external"], "external", "whole_body", "male", (0, 0, 400, 580)),
    ("organs_anterior_female", "Vnitřní orgány – žena (zepředu)", "organs", "Organs", "anterior", ["external"], "external", "whole_body", "female", (0, 0, 400, 580)),
    ("organs_posterior", "Vnitřní orgány – zezadu", "organs", "Organs", "posterior", ["external"], "external", "whole_body", "neutral", (0, 0, 400, 580)),
    ("organs_heart_section", "Srdce – frontální řez", "organs", "Organs", "coronal_section", ["internal"], "internal", "thorax", "neutral", (0, 0, 400, 460)),
    ("organs_kidney_section", "Ledvina – frontální řez", "organs", "Organs", "coronal_section", ["internal"], "internal", "abdomen", "neutral", (0, 0, 400, 520)),
    ("organs_digestive_section", "Trávicí soustava – přehled", "organs", "Organs", "anterior", ["internal"], "internal", "abdomen", "neutral", (0, 0, 400, 590)),

    # Arterial System (4 plates)
    ("arteries_anterior", "Tepenná soustava – zepředu", "arteries", "Arteries", "anterior", ["superficial"], "superficial", "whole_body", "neutral", (0, 0, 400, 840)),
    ("arteries_posterior", "Tepenná soustava – zezadu", "arteries", "Arteries", "posterior", ["superficial"], "superficial", "whole_body", "neutral", (0, 0, 400, 840)),
    ("arteries_coronary", "Věnčité tepny srdce", "arteries", "Arteries", "anterior", ["superficial"], "superficial", "thorax", "neutral", (0, 0, 400, 460)),
    ("arteries_cerebral", "Mozkové tepny a Willisův okruh", "arteries", "Arteries", "inferior", ["superficial"], "superficial", "head_neck", "neutral", (0, 0, 400, 480)),

    # Brain (6 plates)
    ("brain_lateral", "Mozek – z levého boku", "brain", "Brain", "lateral_left", ["external"], "external", "head_neck", "neutral", (0, 0, 400, 440)),
    ("brain_sagittal", "Mozek – sagittální řez", "brain", "Brain", "sagittal_section", ["internal"], "internal", "head_neck", "neutral", (0, 0, 400, 440)),
    ("brain_coronal", "Mozek – frontální řez", "brain", "Brain", "coronal_section", ["internal"], "internal", "head_neck", "neutral", (0, 0, 400, 420)),
    ("brain_horizontal", "Mozek – příčný řez", "brain", "Brain", "horizontal_section", ["internal"], "internal", "head_neck", "neutral", (0, 0, 400, 460)),
    ("brain_superior", "Mozek – shora", "brain", "Brain", "superior", ["external"], "external", "head_neck", "neutral", (0, 0, 400, 480)),
    ("brain_inferior", "Mozek – zdola", "brain", "Brain", "inferior", ["external"], "external", "head_neck", "neutral", (0, 0, 400, 480)),

    # Muscular System (5 plates)
    ("muscles_anterior_superficial", "Svaly – zepředu (povrchová vrstva)", "muscles", "Muscles", "anterior", ["superficial"], "superficial", "whole_body", "neutral", (0, 0, 400, 840)),
    ("muscles_anterior_deep", "Svaly – zepředu (hluboká vrstva)", "muscles", "Muscles", "anterior", ["deep"], "deep", "whole_body", "neutral", (0, 0, 400, 840)),
    ("muscles_posterior_superficial", "Svaly – zezadu (povrchová vrstva)", "muscles", "Muscles", "posterior", ["superficial"], "superficial", "whole_body", "neutral", (0, 0, 400, 840)),
    ("muscles_posterior_deep", "Svaly – zezadu (hluboká vrstva)", "muscles", "Muscles", "posterior", ["deep"], "deep", "whole_body", "neutral", (0, 0, 400, 840)),
    ("muscles_lateral", "Svaly – z boku", "muscles", "Muscles", "lateral_left", ["superficial"], "superficial", "whole_body", "neutral", (0, 0, 400, 840)),

    # Nervous System (4 plates)
    ("nerves_anterior", "Nervová soustava – zepředu", "nerves", "Nerves", "anterior", ["superficial"], "superficial", "whole_body", "neutral", (0, 0, 400, 840)),
    ("nerves_posterior", "Nervová soustava – zezadu", "nerves", "Nerves", "posterior", ["superficial"], "superficial", "whole_body", "neutral", (0, 0, 400, 840)),
    ("nerves_cranial", "Hlavové nervy (I–XII)", "nerves", "Nerves", "inferior", ["superficial"], "superficial", "head_neck", "neutral", (0, 0, 400, 500)),
    ("nerves_plexuses", "Nervové pleteně", "nerves", "Nerves", "anterior", ["superficial"], "superficial", "spine", "neutral", (0, 0, 400, 600)),

    # Venous System (4 plates)
    ("veins_anterior_superficial", "Žilní soustava – zepředu (povrchová)", "veins", "Veins", "anterior", ["superficial"], "superficial", "whole_body", "neutral", (0, 0, 400, 840)),
    ("veins_anterior_deep", "Žilní soustava – zepředu (hluboká)", "veins", "Veins", "anterior", ["deep"], "deep", "whole_body", "neutral", (0, 0, 400, 840)),
    ("veins_posterior", "Žilní soustava – zezadu", "veins", "Veins", "posterior", ["superficial", "deep"], "deep", "whole_body", "neutral", (0, 0, 400, 840)),
    ("veins_portal", "Portální (vrátnicový) žilní systém", "veins", "Veins", "anterior", ["deep"], "deep", "abdomen", "neutral", (0, 0, 400, 540)),

    # Lymphatic System (3 plates)
    ("lymphatic_anterior", "Lymfatická soustava – zepředu", "lymphatic", "Lymphatic", "anterior", ["superficial"], "superficial", "whole_body", "neutral", (0, 0, 400, 840)),
    ("lymphatic_posterior", "Lymfatická soustava – zezadu", "lymphatic", "Lymphatic", "posterior", ["superficial"], "superficial", "whole_body", "neutral", (0, 0, 400, 840)),
    ("lymphatic_thorax_detail", "Hrudní mízovod a uzliny hrudníku", "lymphatic", "Lymphatic", "anterior", ["superficial"], "superficial", "thorax", "neutral", (0, 0, 400, 580)),
]

PLATE_MAP = {p[0]: p for p in PLATE_DEFINITIONS}

# Anatomically grounded palettes (consistent across light & dark modes)
MODULE_PALETTE = {
    "skeletal": {"fill": "#EAE2CE", "stroke": "#7E6F54"},
    "organs": {"fill": "#B8555F", "stroke": "#6B222B"},
    "arteries": {"fill": "#C92F36", "stroke": "#B52028"},
    "brain": {"fill": "#C8A0C4", "stroke": "#664075"},
    "muscles": {"fill": "#BA5543", "stroke": "#732A1F"},
    "nerves": {"fill": "#D9AA1E", "stroke": "#997200"},
    "veins": {"fill": "#2A6DB0", "stroke": "#184A80"},
    "lymphatic": {"fill": "#459B67", "stroke": "#22613C"},
}

STRUCTURE_COLOR_OVERRIDES = {
    # Organs
    "cor": ("#B83846", "#6E1D27"),
    "atrium_dextrum": ("#8A456A", "#4F233C"),
    "atrium_sinistrum": ("#C74A57", "#73232D"),
    "ventriculus_dexter": ("#9E3C54", "#591D2C"),
    "ventriculus_sinister": ("#C93B47", "#731E26"),
    "pulmo_dexter": ("#D98F93", "#8A4B50"),
    "pulmo_sinister": ("#D98F93", "#8A4B50"),
    "trachea": ("#B8C7D4", "#607385"),
    "larynx": ("#BCCAD6", "#607385"),
    "bronchi": ("#9AB0C2", "#586F82"),
    "hepar": ("#8A3A2B", "#4C1C13"),
    "vesica_biliaris": ("#4B8A47", "#275124"),
    "gaster": ("#D47D6A", "#854134"),
    "pancreas": ("#E0B86A", "#8A6B2C"),
    "duodenum": ("#D9947A", "#87503C"),
    "jejunum": ("#DDA08C", "#8A5848"),
    "ileum": ("#D49480", "#824F40"),
    "caecum": ("#C7836E", "#754434"),
    "colon_ascendens": ("#C47E6B", "#734133"),
    "colon_transversum": ("#C47E6B", "#734133"),
    "colon_descendens": ("#C47E6B", "#734133"),
    "colon_sigmoideum": ("#BF7866", "#6E3D2F"),
    "rectum": ("#B86F5E", "#69372B"),
    "splen": ("#7A3554", "#451A2D"),
    "ren": ("#9C443B", "#57201A"),
    "cortex_renalis": ("#C46A5E", "#75352C"),
    "medulla_renalis": ("#8C352E", "#4C1915"),
    "pelvis_renalis": ("#E5CE9A", "#917B49"),
    "ureter": ("#D9C086", "#877140"),
    "vesica_urinaria": ("#D6A874", "#825F38"),
    "glandula_suprarenalis": ("#E3B652", "#8C6921"),
    "glandula_thyroidea": ("#C96D6B", "#783634"),
    "thymus": ("#9BC286", "#50703F"),
    # Brain lobes & deep nuclei
    "lobus_frontalis": ("#C89AC9", "#6B4170"),
    "lobus_parietalis": ("#A5B5D9", "#485A82"),
    "lobus_temporalis": ("#98C7B8", "#3C6E5E"),
    "lobus_occipitalis": ("#D9AE94", "#80553B"),
    "insula": ("#D494B2", "#783F5B"),
    "cerebellum": ("#C28F7C", "#6B4537"),
    "corpus_callosum": ("#EFE6D6", "#8F8470"),
    "thalamus": ("#B599CF", "#5A3F73"),
    "hypothalamus": ("#D1879A", "#783B4B"),
    "hippocampus": ("#85B89A", "#38694C"),
    "amygdala": ("#D9826C", "#803D2D"),
    "ventriculus_lateralis": ("#7DB9E3", "#34698F"),
    "ventriculus_tertius": ("#7DB9E3", "#34698F"),
    "ventriculus_quartus": ("#7DB9E3", "#34698F"),
    # Tendons & aponeuroses
    "tendo_calcaneus": ("#EAE4D8", "#8F8777"),
    "tractus_iliotibialis": ("#E8E2D5", "#8C8575"),
    "aponeurosis_plantaris": ("#E8E2D5", "#8C8575"),
    "cartilago_costalis": ("#CBDCE6", "#6D8696"),
    "disci_intervertebrales": ("#C9D9E4", "#6B8294"),
}


def fmt(v: float) -> str:
    return f"{v:.1f}"


def ellipse_path(cx: float, cy: float, rx: float, ry: float) -> str:
    k = 0.5522847498
    ox, oy = rx * k, ry * k
    return (
        f"M {fmt(cx - rx)} {fmt(cy)} "
        f"C {fmt(cx - rx)} {fmt(cy - oy)} {fmt(cx - ox)} {fmt(cy - ry)} {fmt(cx)} {fmt(cy - ry)} "
        f"C {fmt(cx + ox)} {fmt(cy - ry)} {fmt(cx + rx)} {fmt(cy - oy)} {fmt(cx + rx)} {fmt(cy)} "
        f"C {fmt(cx + rx)} {fmt(cy + oy)} {fmt(cx + ox)} {fmt(cy + ry)} {fmt(cx)} {fmt(cy + ry)} "
        f"C {fmt(cx - ox)} {fmt(cy + ry)} {fmt(cx - rx)} {fmt(cy + oy)} {fmt(cx - rx)} {fmt(cy)} Z"
    )


def ring_path(cx: float, cy: float, rx: float, ry: float, hole_ratio: float = 0.55) -> str:
    outer = ellipse_path(cx, cy, rx, ry)
    inner = ellipse_path(cx, cy, rx * hole_ratio, ry * hole_ratio)
    return f"{outer} {inner}"


def capsule_path(cx: float, cy: float, w: float, h: float) -> str:
    rx = w * 0.5
    ry = h * 0.5
    r = min(rx, ry) * 0.65
    x0, x1 = cx - rx, cx + rx
    y0, y1 = cy - ry, cy + ry
    return (
        f"M {fmt(x0 + r)} {fmt(y0)} L {fmt(x1 - r)} {fmt(y0)} "
        f"Q {fmt(x1)} {fmt(y0)} {fmt(x1)} {fmt(y0 + r)} L {fmt(x1)} {fmt(y1 - r)} "
        f"Q {fmt(x1)} {fmt(y1)} {fmt(x1 - r)} {fmt(y1)} L {fmt(x0 + r)} {fmt(y1)} "
        f"Q {fmt(x0)} {fmt(y1)} {fmt(x0)} {fmt(y1 - r)} L {fmt(x0)} {fmt(y0 + r)} "
        f"Q {fmt(x0)} {fmt(y0)} {fmt(x0 + r)} {fmt(y0)} Z"
    )


def closed_smooth_poly(pts: List[Tuple[float, float]]) -> Tuple[str, Tuple[float, float, float, float], Tuple[float, float]]:
    """Builds a smooth closed quadratic Bezier loop through anatomical control vertices."""
    n = len(pts)
    if n < 3:
        p = pts[0] if pts else (200.0, 200.0)
        return ellipse_path(p[0], p[1], 6, 6), (p[0] - 6, p[1] - 6, 12, 12), p
    mids = [((pts[i][0] + pts[(i + 1) % n][0]) * 0.5, (pts[i][1] + pts[(i + 1) % n][1]) * 0.5) for i in range(n)]
    parts = [f"M {fmt(mids[-1][0])} {fmt(mids[-1][1])}"]
    for i in range(n):
        parts.append(f"Q {fmt(pts[i][0])} {fmt(pts[i][1])} {fmt(mids[i][0])} {fmt(mids[i][1])}")
    parts.append("Z")
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    cx = sum(xs) / n
    cy = sum(ys) / n
    return " ".join(parts), (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)), (cx, cy)


def bbox_of_pts(pts: List[Tuple[float, float]]) -> Tuple[float, float, float, float]:
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(4.0, max(xs) - min(xs)), max(4.0, max(ys) - min(ys)))


def _orient_basis(x1: float, y1: float, x2: float, y2: float, lateral_sign: float):
    """Returns unit axial vector (ux, uy) from p1->p2 and unit LATERAL vector (lx, ly)
    pointing away from midline (x = 200)."""
    dx, dy = x2 - x1, y2 - y1
    length = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / length, dy / length
    # Two normals: (-uy, ux) and (uy, -ux). Pick the one pointing in lateral_sign along X.
    nx, ny = -uy, ux
    if nx * lateral_sign < 0:
        nx, ny = -nx, -ny
    return length, ux, uy, nx, ny


def _pt(x1: float, y1: float, ux: float, uy: float, lx: float, ly: float, t: float, length: float, lat: float) -> Tuple[float, float]:
    return (x1 + ux * (t * length) + lx * lat, y1 + uy * (t * length) + ly * lat)


def anatomical_longbone_path(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    width: float,
    structure_id: str = "",
    lateral_sign: float = 1.0,
) -> Tuple[str, Tuple[float, float, float, float], Tuple[float, float]]:
    """Constructs anatomically distinctive long-bone silhouettes with true epiphyses,
    necks, trochanters, diaphyseal curvature, and condyles."""
    length, ux, uy, lx, ly = _orient_basis(x1, y1, x2, y2, lateral_sign)
    mx, my = (x1 + x2) * 0.5, (y1 + y2) * 0.5
    p = lambda t, lat: _pt(x1, y1, ux, uy, lx, ly, t, length, lat)

    if structure_id == "femur":
        # Femur: medial spherical head + angled neck + lateral greater trochanter + medial lesser trochanter + distal condyles
        pts = [
            p(-0.02, -width * 0.88),   # femoral head superior-medial
            p(0.03, -width * 1.12),    # femoral head apex (in acetabulum)
            p(0.09, -width * 0.92),    # femoral head inferior
            p(0.11, -width * 0.50),    # inferior femoral neck
            p(0.16, -width * 0.58),    # lesser trochanter bulge
            p(0.22, -width * 0.34),    # medial proximal shaft
            p(0.50, -width * 0.30),    # medial mid-diaphysis
            p(0.84, -width * 0.36),    # medial supracondylar flare
            p(0.96, -width * 0.68),    # medial condyle
            p(1.03, -width * 0.44),    # medial condyle bottom
            p(0.99, 0.0),              # intercondylar fossa
            p(1.03, width * 0.44),     # lateral condyle bottom
            p(0.95, width * 0.66),     # lateral condyle
            p(0.84, width * 0.35),     # lateral supracondylar
            p(0.50, width * 0.34),     # lateral bowed mid-shaft
            p(0.18, width * 0.44),     # subtrochanteric lateral shaft
            p(0.06, width * 0.72),     # greater trochanter lateral prominence
            p(-0.03, width * 0.46),    # greater trochanter apex
            p(0.04, width * 0.08),     # superior neck saddle
            p(-0.01, -width * 0.42),   # superior head-neck junction
        ]
        d, bb, _ = closed_smooth_poly(pts)
        return d, bb, (mx, my)

    elif structure_id == "humerus":
        # Humerus: medial spherical humeral head, lateral greater tubercle, deltoid tuberosity, distal epicondyles
        pts = [
            p(-0.02, -width * 0.65),   # humeral head top-medial
            p(0.05, -width * 0.85),    # humeral head medial arc
            p(0.12, -width * 0.48),    # surgical neck medial
            p(0.45, -width * 0.30),    # medial shaft
            p(0.84, -width * 0.36),    # medial supracondylar ridge
            p(0.94, -width * 0.72),    # prominent medial epicondyle
            p(1.02, -width * 0.32),    # trochlea
            p(0.99, 0.05),             # capitulo-trochlear groove
            p(1.02, width * 0.38),     # capitulum
            p(0.93, width * 0.62),     # lateral epicondyle
            p(0.82, width * 0.34),     # lateral supracondylar
            p(0.42, width * 0.42),     # deltoid tuberosity subtle bulge
            p(0.14, width * 0.42),     # lateral proximal shaft
            p(0.03, width * 0.64),     # greater tubercle
            p(-0.03, width * 0.24),    # anatomical neck top
        ]
        d, bb, _ = closed_smooth_poly(pts)
        return d, bb, (mx, my)

    elif structure_id == "tibia":
        # Tibia: broad flat tibial plateau, sturdy anterior-medial shaft, prominent medial malleolus
        pts = [
            p(-0.02, -width * 0.82),   # medial tibial plateau
            p(0.05, -width * 0.85),    # medial condyle
            p(0.14, -width * 0.44),    # medial metaphysis
            p(0.52, -width * 0.34),    # medial shaft
            p(0.88, -width * 0.38),    # distal medial flare
            p(1.04, -width * 0.62),    # medial malleolus projection
            p(1.00, -width * 0.16),    # tibial plafond
            p(1.00, width * 0.42),     # fibular notch
            p(0.86, width * 0.34),     # distal lateral shaft
            p(0.50, width * 0.32),     # lateral mid-shaft
            p(0.14, width * 0.44),     # lateral metaphysis
            p(0.04, width * 0.82),     # lateral tibial condyle
            p(-0.02, width * 0.76),    # lateral plateau
            p(-0.03, 0.0),             # intercondylar eminence
        ]
        d, bb, _ = closed_smooth_poly(pts)
        return d, bb, (mx, my)

    elif structure_id == "fibula":
        # Fibula: slender shaft, rounded proximal head, pointed distal lateral malleolus
        pts = [
            p(0.00, -width * 0.52),
            p(0.06, -width * 0.56),
            p(0.13, -width * 0.26),
            p(0.52, -width * 0.22),
            p(0.88, -width * 0.28),
            p(1.03, -width * 0.14),
            p(1.05, width * 0.32),     # lateral malleolus tip
            p(0.92, width * 0.58),     # lateral malleolus bulge
            p(0.82, width * 0.26),
            p(0.50, width * 0.24),
            p(0.12, width * 0.28),
            p(0.04, width * 0.58),     # fibular head
            p(-0.02, width * 0.10),
        ]
        d, bb, _ = closed_smooth_poly(pts)
        return d, bb, (mx, my)

    elif structure_id == "radius":
        # Radius: disc-like proximal radial head, narrow neck, gently bowed shaft, broad distal styloid end
        pts = [
            p(-0.02, -width * 0.48),
            p(0.05, -width * 0.50),    # radial head medial
            p(0.11, -width * 0.26),    # radial neck
            p(0.18, -width * 0.44),    # radial tuberosity
            p(0.52, -width * 0.28),    # medial interosseous border
            p(0.88, -width * 0.46),    # ulnar notch flare
            p(1.00, -width * 0.54),    # distal articular surface medial
            p(1.03, width * 0.68),     # radial styloid process
            p(0.90, width * 0.66),     # broad distal radius
            p(0.52, width * 0.42),     # subtle lateral radial bow
            p(0.12, width * 0.28),
            p(0.04, width * 0.52),     # radial head lateral
            p(-0.02, width * 0.44),
        ]
        d, bb, _ = closed_smooth_poly(pts)
        return d, bb, (mx, my)

    elif structure_id == "ulna":
        # Ulna: broad proximal olecranon, tapering shaft, small rounded distal ulnar head
        pts = [
            p(-0.03, -width * 0.58),   # olecranon medial
            p(0.07, -width * 0.72),    # coronoid/olecranon mass
            p(0.18, -width * 0.42),    # proximal shaft
            p(0.55, -width * 0.30),    # mid-shaft
            p(0.88, -width * 0.26),    # distal neck
            p(0.98, -width * 0.44),    # ulnar styloid
            p(1.02, 0.0),              # ulnar head
            p(0.96, width * 0.38),
            p(0.86, width * 0.24),
            p(0.52, width * 0.30),
            p(0.16, width * 0.44),
            p(0.05, width * 0.58),
            p(-0.03, width * 0.48),
        ]
        d, bb, _ = closed_smooth_poly(pts)
        return d, bb, (mx, my)

    else:
        # Generic refined anatomical long bone (phalanges, metacarpals, lateral views)
        pts = [
            p(-0.02, -width * 0.58),
            p(0.06, -width * 0.68),
            p(0.16, -width * 0.34),
            p(0.50, -width * 0.30),
            p(0.84, -width * 0.34),
            p(0.94, -width * 0.64),
            p(1.02, -width * 0.36),
            p(0.99, 0.0),
            p(1.02, width * 0.36),
            p(0.94, width * 0.64),
            p(0.84, width * 0.34),
            p(0.50, width * 0.30),
            p(0.16, width * 0.34),
            p(0.06, width * 0.68),
            p(-0.02, width * 0.58),
            p(0.01, 0.0),
        ]
        d, bb, _ = closed_smooth_poly(pts)
        return d, bb, (mx, my)


def anatomical_muscle_belly_path(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    width: float,
    structure_id: str = "",
    lateral_sign: float = 1.0,
) -> Tuple[str, Tuple[float, float, float, float], Tuple[float, float]]:
    """Constructs realistic fusiform, pennate, or multi-headed muscle belly silhouettes."""
    length, ux, uy, lx, ly = _orient_basis(x1, y1, x2, y2, lateral_sign)
    mx, my = (x1 + x2) * 0.5, (y1 + y2) * 0.5
    p = lambda t, lat: _pt(x1, y1, ux, uy, lx, ly, t, length, lat)

    if structure_id == "m_biceps_brachii":
        # Distinct twin proximal heads (caput longum lateral, caput breve medial) merging into fusiform belly
        pts = [
            p(0.00, -width * 0.48),    # short head tendon (medial)
            p(0.18, -width * 0.72),    # short head upper belly
            p(0.48, -width * 0.96),    # medial peak belly
            p(0.76, -width * 0.56),    # tapering distal medial
            p(1.00, -width * 0.14),    # distal bicipital tendon
            p(1.00, width * 0.14),
            p(0.76, width * 0.58),     # tapering distal lateral
            p(0.46, width * 1.02),     # long head fuller lateral belly
            p(0.16, width * 0.76),     # long head upper belly
            p(-0.02, width * 0.52),    # long head tendon (lateral)
            p(0.15, width * 0.04),     # inter-head cleft between long & short head!
        ]
        d, bb, _ = closed_smooth_poly(pts)
        return d, bb, (mx, my)

    elif structure_id == "m_triceps_brachii":
        # Classic horseshoe silhouette showing long (medial), lateral, and distal medial heads
        pts = [
            p(0.00, -width * 0.56),    # long head origin (medial)
            p(0.24, -width * 0.95),    # long head belly
            p(0.58, -width * 0.84),    # medial head distal bulge
            p(0.84, -width * 0.42),    # olecranon tendon medial
            p(1.00, 0.0),              # olecranon insertion
            p(0.84, width * 0.42),
            p(0.56, width * 0.96),     # lateral head horseshoe curve
            p(0.24, width * 0.98),     # lateral head peak
            p(0.04, width * 0.52),     # lateral head origin
            p(0.18, 0.0),              # cleft between long & lateral head
        ]
        d, bb, _ = closed_smooth_poly(pts)
        return d, bb, (mx, my)

    elif structure_id == "m_quadriceps_femoris":
        # Multi-headed anterior thigh: sweeping vastus lateralis + central rectus femoris + teardrop vastus medialis
        pts = [
            p(0.00, -width * 0.32),    # rectus femoris proximal tendon
            p(0.20, -width * 0.68),    # upper medial contour
            p(0.55, -width * 0.88),    # medial thigh
            p(0.82, -width * 1.02),    # vastus medialis obliquus (VMO teardrop!)
            p(0.95, -width * 0.52),    # medial patellar retinaculum
            p(1.02, 0.0),              # quadriceps tendon over patella
            p(0.93, width * 0.58),     # lateral suprapatellar taper
            p(0.62, width * 1.05),     # sweeping vastus lateralis convexity
            p(0.28, width * 1.02),     # proximal vastus lateralis sweep
            p(0.06, width * 0.58),
        ]
        d, bb, _ = closed_smooth_poly(pts)
        return d, bb, (mx, my)

    elif structure_id == "m_biceps_femoris":
        # Two-headed lateral hamstring: long head high + short head lower lateral bulge
        pts = [
            p(0.00, -width * 0.34),
            p(0.24, -width * 0.72),    # long head upper belly
            p(0.56, -width * 0.66),
            p(0.84, -width * 0.28),
            p(1.00, 0.0),              # fibular head insertion
            p(0.82, width * 0.42),
            p(0.62, width * 0.96),     # short head lateral addition
            p(0.32, width * 0.84),     # long head lateral curve
            p(0.08, width * 0.42),
        ]
        d, bb, _ = closed_smooth_poly(pts)
        return d, bb, (mx, my)

    elif structure_id == "m_sternocleidomastoideus":
        # Twin inferior heads (sternal medial + clavicular lateral) rising to mastoid
        pts = [
            p(0.00, width * 0.24),     # mastoid insertion
            p(0.32, width * 0.68),
            p(0.76, width * 0.88),     # clavicular head lateral border
            p(1.00, width * 0.72),     # clavicular head attachment
            p(0.84, width * 0.10),     # minor supraclavicular fossa cleft
            p(1.00, -width * 0.52),    # sternal head tendon
            p(0.68, -width * 0.66),    # sternal belly
            p(0.28, -width * 0.44),
            p(0.00, -width * 0.18),
        ]
        d, bb, _ = closed_smooth_poly(pts)
        return d, bb, (mx, my)

    else:
        # Anatomically tapered fusiform belly: fuller proximal-mid 40%, slender tendinous ends
        pts = [
            p(0.00, 0.0),
            p(0.12, -width * 0.56),
            p(0.36, -width * 0.96),
            p(0.66, -width * 0.74),
            p(0.88, -width * 0.32),
            p(1.00, 0.0),
            p(0.88, width * 0.32),
            p(0.66, width * 0.76),
            p(0.36, width * 0.98),
            p(0.12, width * 0.58),
        ]
        d, bb, _ = closed_smooth_poly(pts)
        return d, bb, (mx, my)


def smooth_curve_path(pts: List[Tuple[float, float]]) -> Tuple[str, Tuple[float, float, float, float], Tuple[float, float]]:
    if len(pts) < 2:
        p = pts[0] if pts else (200.0, 200.0)
        return f"M {fmt(p[0])} {fmt(p[1])} L {fmt(p[0]+1)} {fmt(p[1]+1)}", (p[0]-4, p[1]-4, 8, 8), p
    parts = [f"M {fmt(pts[0][0])} {fmt(pts[0][1])}"]
    if len(pts) == 2:
        mx = (pts[0][0] + pts[1][0]) * 0.5
        my = (pts[0][1] + pts[1][1]) * 0.5
        parts.append(f"Q {fmt(mx)} {fmt(my)} {fmt(pts[1][0])} {fmt(pts[1][1])}")
    else:
        for i in range(1, len(pts) - 1):
            xc = (pts[i][0] + pts[i + 1][0]) * 0.5
            yc = (pts[i][1] + pts[i + 1][1]) * 0.5
            parts.append(f"Q {fmt(pts[i][0])} {fmt(pts[i][1])} {fmt(xc)} {fmt(yc)}")
        parts.append(f"L {fmt(pts[-1][0])} {fmt(pts[-1][1])}")
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    pad = 6.0
    bbox = (min(xs) - pad, min(ys) - pad, max(12.0, max(xs) - min(xs) + pad * 2), max(12.0, max(ys) - min(ys) + pad * 2))
    mid = pts[len(pts) // 2]
    return " ".join(parts), bbox, mid


def mirror_x(x: float, axis: float = 200.0) -> float:
    return 2.0 * axis - x


def side_for_x(x: float, axis: float, perspective: str) -> str:
    """Subject-perspective anatomical laterality."""
    if perspective in ("posterior", "superior", "horizontal_section"):
        return "left" if x < axis else "right"
    return "right" if x < axis else "left"


def _skull_anterior_compound(cx: float, cy: float, rx: float, ry: float) -> str:
    """Anatomically sculpted anterior skull with cranial dome, zygomatic arches,
    mandible chin, bilateral orbital sockets, and central piriform nasal aperture (even-odd)."""
    outer = (
        f"M {fmt(cx)} {fmt(cy - ry)} "
        f"C {fmt(cx + rx * 0.72)} {fmt(cy - ry)} {fmt(cx + rx * 1.04)} {fmt(cy - ry * 0.62)} {fmt(cx + rx * 0.98)} {fmt(cy - ry * 0.14)} "
        f"C {fmt(cx + rx * 0.94)} {fmt(cy + ry * 0.04)} {fmt(cx + rx * 1.02)} {fmt(cy + ry * 0.18)} {fmt(cx + rx * 0.88)} {fmt(cy + ry * 0.34)} "
        f"C {fmt(cx + rx * 0.76)} {fmt(cy + ry * 0.50)} {fmt(cx + rx * 0.72)} {fmt(cy + ry * 0.72)} {fmt(cx + rx * 0.56)} {fmt(cy + ry * 0.86)} "
        f"C {fmt(cx + rx * 0.34)} {fmt(cy + ry * 1.02)} {fmt(cx + rx * 0.18)} {fmt(cy + ry * 1.02)} {fmt(cx)} {fmt(cy + ry * 1.02)} "
        f"C {fmt(cx - rx * 0.18)} {fmt(cy + ry * 1.02)} {fmt(cx - rx * 0.34)} {fmt(cy + ry * 1.02)} {fmt(cx - rx * 0.56)} {fmt(cy + ry * 0.86)} "
        f"C {fmt(cx - rx * 0.72)} {fmt(cy + ry * 0.72)} {fmt(cx - rx * 0.76)} {fmt(cy + ry * 0.50)} {fmt(cx - rx * 0.88)} {fmt(cy + ry * 0.34)} "
        f"C {fmt(cx - rx * 1.02)} {fmt(cy + ry * 0.18)} {fmt(cx - rx * 0.94)} {fmt(cy + ry * 0.04)} {fmt(cx - rx * 0.98)} {fmt(cy - ry * 0.14)} "
        f"C {fmt(cx - rx * 1.04)} {fmt(cy - ry * 0.62)} {fmt(cx - rx * 0.72)} {fmt(cy - ry)} {fmt(cx)} {fmt(cy - ry)} Z"
    )
    # Bilateral rounded-quadrangular orbits
    orb_y = cy + ry * 0.04
    orb_dx = rx * 0.38
    orb_rx = rx * 0.24
    orb_ry = ry * 0.18
    orbit_l = ellipse_path(cx - orb_dx, orb_y, orb_rx, orb_ry)
    orbit_r = ellipse_path(cx + orb_dx, orb_y, orb_rx, orb_ry)
    # Piriform nasal aperture (inverted pear)
    ny = cy + ry * 0.34
    nw = rx * 0.15
    nh = ry * 0.20
    nasal = (
        f"M {fmt(cx)} {fmt(ny - nh)} "
        f"C {fmt(cx + nw * 0.75)} {fmt(ny - nh * 0.25)} {fmt(cx + nw * 1.15)} {fmt(ny + nh * 0.45)} {fmt(cx + nw * 0.65)} {fmt(ny + nh * 0.85)} "
        f"Q {fmt(cx)} {fmt(ny + nh * 0.55)} {fmt(cx - nw * 0.65)} {fmt(ny + nh * 0.85)} "
        f"C {fmt(cx - nw * 1.15)} {fmt(ny + nh * 0.45)} {fmt(cx - nw * 0.75)} {fmt(ny - nh * 0.25)} {fmt(cx)} {fmt(ny - nh)} Z"
    )
    return f"{outer} {orbit_l} {orbit_r} {nasal}"


def _skull_lateral_compound(cx: float, cy: float, rx: float, ry: float) -> str:
    """True lateral profile skull (facing left): glabella, high vault, occipital curve,
    mastoid, nasal bridge, maxilla, L-shaped mandible + lateral orbit opening."""
    outer = (
        f"M {fmt(cx - rx * 0.76)} {fmt(cy - ry * 0.08)} "
        f"C {fmt(cx - rx * 0.84)} {fmt(cy - ry * 0.74)} {fmt(cx - rx * 0.25)} {fmt(cy - ry * 1.02)} {fmt(cx + rx * 0.32)} {fmt(cy - ry * 0.95)} "
        f"C {fmt(cx + rx * 0.94)} {fmt(cy - ry * 0.84)} {fmt(cx + rx * 1.08)} {fmt(cy - ry * 0.12)} {fmt(cx + rx * 0.90)} {fmt(cy + ry * 0.34)} "
        f"C {fmt(cx + rx * 0.72)} {fmt(cy + ry * 0.64)} {fmt(cx + rx * 0.36)} {fmt(cy + ry * 0.68)} {fmt(cx + rx * 0.14)} {fmt(cy + ry * 0.64)} "
        f"L {fmt(cx + rx * 0.02)} {fmt(cy + ry * 0.90)} "
        f"C {fmt(cx - rx * 0.28)} {fmt(cy + ry * 1.02)} {fmt(cx - rx * 0.68)} {fmt(cy + ry * 0.96)} {fmt(cx - rx * 0.80)} {fmt(cy + ry * 0.82)} "
        f"L {fmt(cx - rx * 0.84)} {fmt(cy + ry * 0.56)} "
        f"L {fmt(cx - rx * 0.70)} {fmt(cy + ry * 0.50)} "
        f"L {fmt(cx - rx * 0.88)} {fmt(cy + ry * 0.36)} "
        f"L {fmt(cx - rx * 0.84)} {fmt(cy + ry * 0.12)} "
        f"L {fmt(cx - rx * 0.96)} {fmt(cy + ry * 0.06)} Z"
    )
    orbit = ellipse_path(cx - rx * 0.56, cy + ry * 0.04, rx * 0.16, ry * 0.16)
    meatus = ellipse_path(cx + rx * 0.14, cy + ry * 0.22, rx * 0.08, ry * 0.08)
    return f"{outer} {orbit} {meatus}"


def _pelvis_anterior_compound(cx: float, cy: float, w: float, h: float) -> str:
    """Anatomical pelvic girdle with flaring iliac wings, ASIS, acetabular notches,
    pelvic inlet, bilateral obturator foramina, ischial tuberosities, and pubic arch."""
    hw, hh = w * 0.5, h * 0.5
    outer = (
        f"M {fmt(cx)} {fmt(cy - hh * 0.44)} "
        f"C {fmt(cx + hw * 0.26)} {fmt(cy - hh * 0.72)} {fmt(cx + hw * 0.58)} {fmt(cy - hh * 1.06)} {fmt(cx + hw * 0.88)} {fmt(cy - hh * 0.84)} "
        f"C {fmt(cx + hw * 1.06)} {fmt(cy - hh * 0.58)} {fmt(cx + hw * 1.02)} {fmt(cy - hh * 0.10)} {fmt(cx + hw * 0.82)} {fmt(cy + hh * 0.12)} "
        f"C {fmt(cx + hw * 0.86)} {fmt(cy + hh * 0.34)} {fmt(cx + hw * 0.80)} {fmt(cy + hh * 0.78)} {fmt(cx + hw * 0.54)} {fmt(cy + hh * 0.96)} "
        f"C {fmt(cx + hw * 0.28)} {fmt(cy + hh * 1.02)} {fmt(cx + hw * 0.14)} {fmt(cy + hh * 0.78)} {fmt(cx)} {fmt(cy + hh * 0.72)} "
        f"C {fmt(cx - hw * 0.14)} {fmt(cy + hh * 0.78)} {fmt(cx - hw * 0.28)} {fmt(cy + hh * 1.02)} {fmt(cx - hw * 0.54)} {fmt(cy + hh * 0.96)} "
        f"C {fmt(cx - hw * 0.80)} {fmt(cy + hh * 0.78)} {fmt(cx - hw * 0.86)} {fmt(cy + hh * 0.34)} {fmt(cx - hw * 0.82)} {fmt(cy + hh * 0.12)} "
        f"C {fmt(cx - hw * 1.02)} {fmt(cy - hh * 0.10)} {fmt(cx - hw * 1.06)} {fmt(cy - hh * 0.58)} {fmt(cx - hw * 0.88)} {fmt(cy - hh * 0.84)} "
        f"C {fmt(cx - hw * 0.58)} {fmt(cy - hh * 1.06)} {fmt(cx - hw * 0.26)} {fmt(cy - hh * 0.72)} {fmt(cx)} {fmt(cy - hh * 0.44)} Z"
    )
    inlet = ellipse_path(cx, cy + hh * 0.04, hw * 0.34, hh * 0.30)
    obt_l = ellipse_path(cx - hw * 0.42, cy + hh * 0.54, hw * 0.15, hh * 0.18)
    obt_r = ellipse_path(cx + hw * 0.42, cy + hh * 0.54, hw * 0.15, hh * 0.18)
    return f"{outer} {inlet} {obt_l} {obt_r}"


def _serpentine_coils(cx: float, cy: float, w: float, h: float, rows: int = 4) -> str:
    """Generates anatomically wavy folded intestinal loop silhouette instead of a flat box."""
    hw, hh = w * 0.5, h * 0.5
    pts: List[Tuple[float, float]] = []
    # Top wavy border left->right
    steps = 7
    for i in range(steps + 1):
        t = i / steps
        x = cx - hw + w * t
        y = cy - hh + math.sin(t * math.pi * 3.0) * (hh * 0.16)
        pts.append((x, y))
    # Right convoluted loops top->bottom
    for j in range(1, rows + 1):
        t = j / rows
        y = cy - hh + h * t
        bulge = hw * (0.08 if j % 2 == 0 else -0.10)
        pts.append((cx + hw + bulge, y))
    # Bottom wavy border right->left
    for i in range(steps, -1, -1):
        t = i / steps
        x = cx - hw + w * t
        y = cy + hh + math.cos(t * math.pi * 3.0) * (hh * 0.16)
        pts.append((x, y))
    # Left convoluted loops bottom->top
    for j in range(rows - 1, 0, -1):
        t = j / rows
        y = cy - hh + h * t
        bulge = hw * (-0.08 if j % 2 == 0 else 0.10)
        pts.append((cx - hw + bulge, y))
    d, _, _ = closed_smooth_poly(pts)
    return d


def build_elements_for_spec(
    structure_id: str,
    plate_id: str,
    layer: str,
    kind: str,
    spec: tuple,
    laterality: str,
    z_index: int,
    module_id: str,
    perspective: str,
) -> List[Dict]:
    """Synthesizes 1 (midline/unilateral) or 2 (bilateral mirrored) IllustrationElement dicts."""
    fill_hex, stroke_hex = STRUCTURE_COLOR_OVERRIDES.get(
        structure_id,
        (MODULE_PALETTE[module_id]["fill"], MODULE_PALETTE[module_id]["stroke"]),
    )
    if kind in ("vessel_stroke", "nerve_stroke"):
        fill_hex_out = None
        stroke_w = 4.2 if structure_id in ("aorta", "aorta_abdominalis", "aorta_thoracica", "v_cava_inferior", "v_cava_superior", "medulla_spinalis", "n_ischiadicus") else 2.8
        hit_w = 18.0
    elif kind == "node_cluster":
        fill_hex_out = fill_hex
        stroke_w = 1.5
        hit_w = 16.0
    else:
        fill_hex_out = fill_hex
        stroke_w = 1.45
        hit_w = 0.0

    raw_items: List[Tuple[str, str, Tuple[float, float, float, float], Tuple[float, float], str]] = []

    def add_single(d: str, bbox: Tuple[float, float, float, float], anchor: Tuple[float, float], side_override: str = None, fr: str = "non_zero"):
        s = side_override
        if s is None:
            if laterality == "left_only":
                s = "left"
            elif laterality == "right_only":
                s = "right"
            elif laterality == "bilateral":
                s = "left" if perspective == "lateral_left" else "right"
            else:
                s = "midline"
        raw_items.append((s, d, bbox, anchor, fr))

    def add_bilateral(fn_for_sign, axis: float = 200.0, fr: str = "non_zero"):
        for sign in (-1.0, 1.0):
            d, bbox, anchor = fn_for_sign(sign)
            side = side_for_x(anchor[0], axis, perspective)
            raw_items.append((side, d, bbox, anchor, fr))

    shape_type = spec[0]

    if shape_type == "oval":
        _, cx, cy, rx, ry = spec
        if structure_id == "patella":
            # Triangular-rounded anatomical kneecap (base up, apex down)
            pts = [(cx, cy - ry), (cx + rx, cy - ry * 0.35), (cx + rx * 0.72, cy + ry * 0.45), (cx, cy + ry), (cx - rx * 0.72, cy + ry * 0.45), (cx - rx, cy - ry * 0.35)]
            d, bb, anc = closed_smooth_poly(pts)
            add_single(d, bb, anc)
        elif structure_id == "splen":
            # Curved crescentic spleen
            pts = [(cx - rx * 0.3, cy - ry), (cx + rx * 0.85, cy - ry * 0.55), (cx + rx, cy + ry * 0.35), (cx + rx * 0.3, cy + ry), (cx - rx * 0.75, cy + ry * 0.55), (cx - rx * 0.5, cy - ry * 0.1)]
            d, bb, anc = closed_smooth_poly(pts)
            add_single(d, bb, anc)
        elif structure_id == "vesica_biliaris":
            # Pear-shaped gallbladder
            pts = [(cx - rx * 0.25, cy - ry), (cx + rx * 0.45, cy - ry * 0.7), (cx + rx, cy + ry * 0.2), (cx + rx * 0.5, cy + ry), (cx - rx * 0.55, cy + ry * 0.85), (cx - rx * 0.85, cy + ry * 0.1)]
            d, bb, anc = closed_smooth_poly(pts)
            add_single(d, bb, anc)
        else:
            add_single(ellipse_path(cx, cy, rx, ry), (cx - rx, cy - ry, rx * 2, ry * 2), (cx, cy))

    elif shape_type == "bilat_oval":
        _, axis, cy, offset, rx, ry = spec
        if structure_id == "patella":
            def make_patella(s):
                cx = axis + s * offset
                pts = [(cx, cy - ry), (cx + rx, cy - ry * 0.32), (cx + rx * 0.72, cy + ry * 0.48), (cx, cy + ry), (cx - rx * 0.72, cy + ry * 0.48), (cx - rx, cy - ry * 0.32)]
                return closed_smooth_poly(pts)
            add_bilateral(make_patella, axis=axis)
        else:
            add_bilateral(
                lambda s: (
                    ellipse_path(axis + s * offset, cy, rx, ry),
                    (axis + s * offset - rx, cy - ry, rx * 2, ry * 2),
                    (axis + s * offset, cy),
                ),
                axis=axis,
            )

    elif shape_type == "bilat_ring":
        _, axis, cy, offset, rx, ry = spec
        add_bilateral(
            lambda s: (
                ring_path(axis + s * offset, cy, rx, ry, 0.56),
                (axis + s * offset - rx, cy - ry, rx * 2, ry * 2),
                (axis + s * offset, cy),
            ),
            axis=axis,
            fr="even_odd",
        )

    elif shape_type == "capsule":
        _, cx, cy, w, h = spec
        if structure_id == "trachea":
            # Windpipe with slight cartilage-ring scallops
            hw, hh = w * 0.5, h * 0.5
            pts = [(cx - hw, cy - hh), (cx + hw, cy - hh), (cx + hw * 0.92, cy - hh * 0.5), (cx + hw * 1.04, cy), (cx + hw * 0.92, cy + hh * 0.5), (cx + hw, cy + hh), (cx - hw, cy + hh), (cx - hw * 0.92, cy + hh * 0.5), (cx - hw * 1.04, cy), (cx - hw * 0.92, cy - hh * 0.5)]
            d, bb, anc = closed_smooth_poly(pts)
            add_single(d, bb, anc)
        elif structure_id in ("colon_ascendens", "colon_transversum", "colon_descendens"):
            # Haustrated colonic segment
            d = _serpentine_coils(cx, cy, w, h, rows=4)
            add_single(d, (cx - w * 0.55, cy - h * 0.55, w * 1.1, h * 1.1), (cx, cy))
        else:
            add_single(capsule_path(cx, cy, w, h), (cx - w * 0.5, cy - h * 0.5, w, h), (cx, cy))

    elif shape_type == "bilat_capsule":
        _, axis, cy, offset, w, h = spec
        def make_bilat_cap(s):
            cx = axis + s * offset
            if structure_id in ("ossa_carpi", "ossa_tarsi"):
                # Cluster of irregular carpal/tarsal pebble bones
                hw, hh = w * 0.5, h * 0.5
                p1 = ellipse_path(cx - hw * 0.42, cy - hh * 0.28, hw * 0.48, hh * 0.44)
                p2 = ellipse_path(cx + hw * 0.42, cy - hh * 0.24, hw * 0.46, hh * 0.42)
                p3 = ellipse_path(cx - hw * 0.36, cy + hh * 0.30, hw * 0.46, hh * 0.42)
                p4 = ellipse_path(cx + hw * 0.38, cy + hh * 0.28, hw * 0.48, hh * 0.44)
                return f"{p1} {p2} {p3} {p4}", (cx - hw, cy - hh, w, h), (cx, cy)
            elif structure_id in ("ossa_metacarpi", "ossa_metatarsi", "phalanges_manus", "phalanges_pedis"):
                # 4-5 slender fanned mini long bones
                hw, hh = w * 0.5, h * 0.5
                paths = []
                n = 5 if "meta" in structure_id or "phalanges_manus" in structure_id else 4
                for i in range(n):
                    frac = (i / max(1, n - 1)) - 0.5
                    bx1 = cx + frac * w * 0.72
                    bx2 = cx + frac * w * 0.92
                    bh = hh * (0.76 if i in (0, n - 1) else 0.98)
                    paths.append(anatomical_longbone_path(bx1, cy - bh, bx2, cy + bh, max(3.6, w / (n * 1.45)))[0])
                return " ".join(paths), (cx - hw, cy - hh, w, h), (cx, cy)
            else:
                return capsule_path(cx, cy, w, h), (cx - w * 0.5, cy - h * 0.5, w, h), (cx, cy)
        add_bilateral(make_bilat_cap, axis=axis)

    elif shape_type == "longbone":
        _, x1, y1, x2, y2, w = spec
        d, bb, anc = anatomical_longbone_path(x1, y1, x2, y2, w, structure_id=structure_id, lateral_sign=1.0)
        add_single(d, bb, anc)

    elif shape_type == "bilat_longbone":
        _, axis, y1, y2, off1, off2, w = spec
        add_bilateral(
            lambda s: anatomical_longbone_path(
                axis + s * off1, y1, axis + s * off2, y2, w,
                structure_id=structure_id,
                lateral_sign=s,
            ),
            axis=axis,
        )

    elif shape_type in ("bilat_muscle_belly", "bilat_diag"):
        _, axis, y1, y2, off1, off2, w = spec
        add_bilateral(
            lambda s: anatomical_muscle_belly_path(
                axis + s * off1, y1, axis + s * off2, y2, w,
                structure_id=structure_id,
                lateral_sign=s,
            ),
            axis=axis,
        )

    elif shape_type in ("bilat_bar", "bilat_strip"):
        _, axis, cy, offset, w, h = spec
        def make_strip(s):
            cx = axis + s * offset
            hw, hh = w * 0.5, h * 0.5
            # Subtle anatomically tapered tendon/band
            pts = [
                (cx - hw * 0.75, cy - hh),
                (cx + hw * 0.75, cy - hh),
                (cx + hw, cy - hh * 0.25),
                (cx + hw * 0.85, cy + hh * 0.4),
                (cx + hw * 0.55, cy + hh),
                (cx - hw * 0.55, cy + hh),
                (cx - hw * 0.85, cy + hh * 0.4),
                (cx - hw, cy - hh * 0.25),
            ]
            return closed_smooth_poly(pts)
        add_bilateral(make_strip, axis=axis)

    elif shape_type == "curve":
        _, pts = spec
        d, bb, anc = smooth_curve_path(pts)
        add_single(d, bb, anc)

    elif shape_type == "bilat_curve":
        _, pts = spec
        add_bilateral(
            lambda s: smooth_curve_path(pts if s < 0 else [(mirror_x(x, 200.0), y) for (x, y) in pts]),
            axis=200.0,
        )

    elif shape_type == "bilat_line":
        _, axis, y1, y2, off1, off2 = spec
        add_bilateral(
            lambda s: smooth_curve_path([
                (axis + s * off1, y1),
                (axis + s * ((off1 + off2) * 0.5 + (3.2 if y2 > y1 else -3.2)), y1 + (y2 - y1) * 0.35),
                (axis + s * ((off1 + off2) * 0.5 + (1.4 if y2 > y1 else -1.4)), y1 + (y2 - y1) * 0.70),
                (axis + s * off2, y2),
            ]),
            axis=axis,
        )

    elif shape_type == "bilat_ribs_vessels":
        _, axis, y0, y1, span, count = spec
        def make_ribs(s):
            paths = []
            for i in range(count):
                t = i / max(1, count - 1)
                y = y0 + (y1 - y0) * t
                w_cur = span * (0.76 + 0.24 * math.sin(t * math.pi * 0.85))
                p1 = (axis + s * 10, y)
                p2 = (axis + s * (w_cur * 0.62), y + 4)
                p3 = (axis + s * w_cur, y + 11)
                paths.append(smooth_curve_path([p1, p2, p3])[0])
            x_min = min(axis + s * 10, axis + s * span)
            return " ".join(paths), (x_min, y0 - 4, span, y1 - y0 + 18), (axis + s * (span * 0.6), (y0 + y1) * 0.5)
        add_bilateral(make_ribs, axis=axis)

    elif shape_type == "bilat_cluster":
        _, axis, cy, offset, count = spec
        def make_cluster(s):
            cx = axis + s * offset
            paths = []
            r = 5.0
            for i in range(count):
                ang = (2.0 * math.pi * i) / max(1, count)
                px = cx + math.cos(ang) * 7.2
                py = cy + math.sin(ang) * 8.2
                paths.append(ellipse_path(px, py, r, r * 0.78))
            return " ".join(paths), (cx - 16, cy - 16, 32, 32), (cx, cy)
        add_bilateral(make_cluster, axis=axis)

    elif shape_type == "mid_cluster":
        _, cx, cy, count = spec
        paths = []
        for i in range(count):
            ang = (2.0 * math.pi * i) / max(1, count)
            px = cx + math.cos(ang) * 9.5
            py = cy + math.sin(ang) * 11.5
            paths.append(ellipse_path(px, py, 5.2, 4.4))
        add_single(" ".join(paths), (cx - 18, cy - 18, 36, 36), (cx, cy))

    elif shape_type in ("triangle_down", "triangle_up", "triangle_right"):
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        if shape_type == "triangle_down":
            d = f"M {fmt(cx - hw)} {fmt(cy - hh)} Q {fmt(cx)} {fmt(cy - hh * 1.1)} {fmt(cx + hw)} {fmt(cy - hh)} Q {fmt(cx + hw * 0.4)} {fmt(cy + hh * 0.3)} {fmt(cx)} {fmt(cy + hh)} Q {fmt(cx - hw * 0.4)} {fmt(cy + hh * 0.3)} {fmt(cx - hw)} {fmt(cy - hh)} Z"
        elif shape_type == "triangle_up":
            d = f"M {fmt(cx)} {fmt(cy - hh)} Q {fmt(cx + hw * 0.6)} {fmt(cy + hh * 0.2)} {fmt(cx + hw)} {fmt(cy + hh)} Q {fmt(cx)} {fmt(cy + hh * 0.7)} {fmt(cx - hw)} {fmt(cy + hh)} Q {fmt(cx - hw * 0.6)} {fmt(cy + hh * 0.2)} {fmt(cx)} {fmt(cy - hh)} Z"
        else:
            d = f"M {fmt(cx - hw)} {fmt(cy - hh)} L {fmt(cx + hw)} {fmt(cy)} L {fmt(cx - hw)} {fmt(cy + hh)} Z"
        add_single(d, (cx - hw, cy - hh, w, h), (cx, cy))

    elif shape_type == "trapezoid":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        d = (
            f"M {fmt(cx - hw)} {fmt(cy - hh)} Q {fmt(cx)} {fmt(cy - hh + 5)} {fmt(cx + hw)} {fmt(cy - hh)} "
            f"L {fmt(cx + hw * 0.65)} {fmt(cy + hh)} L {fmt(cx - hw * 0.65)} {fmt(cy + hh)} Z"
        )
        add_single(d, (cx - hw, cy - hh, w, h), (cx, cy))

    elif shape_type == "u_arc":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        d = (
            f"M {fmt(cx - hw)} {fmt(cy - hh)} "
            f"C {fmt(cx - hw)} {fmt(cy + hh)} {fmt(cx + hw)} {fmt(cy + hh)} {fmt(cx + hw)} {fmt(cy - hh)} "
            f"L {fmt(cx + hw * 0.72)} {fmt(cy - hh)} "
            f"C {fmt(cx + hw * 0.72)} {fmt(cy + hh * 0.45)} {fmt(cx - hw * 0.72)} {fmt(cy + hh * 0.45)} {fmt(cx - hw * 0.72)} {fmt(cy - hh)} Z"
        )
        add_single(d, (cx - hw, cy - hh, w, h * 1.4), (cx, cy))

    elif shape_type == "dome_arch":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        # True bi-domed diaphragm (right dome slightly higher for liver!)
        d = (
            f"M {fmt(cx - hw)} {fmt(cy + hh)} "
            f"C {fmt(cx - hw * 0.72)} {fmt(cy - hh * 1.65)} {fmt(cx - hw * 0.20)} {fmt(cy - hh * 1.40)} {fmt(cx)} {fmt(cy - hh * 0.95)} "
            f"C {fmt(cx + hw * 0.22)} {fmt(cy - hh * 1.25)} {fmt(cx + hw * 0.72)} {fmt(cy - hh * 1.42)} {fmt(cx + hw)} {fmt(cy + hh)} "
            f"C {fmt(cx + hw * 0.52)} {fmt(cy - hh * 0.15)} {fmt(cx + hw * 0.15)} {fmt(cy - hh * 0.25)} {fmt(cx)} {fmt(cy - hh * 0.15)} "
            f"C {fmt(cx - hw * 0.15)} {fmt(cy - hh * 0.25)} {fmt(cx - hw * 0.52)} {fmt(cy - hh * 0.25)} {fmt(cx - hw)} {fmt(cy + hh)} Z"
        )
        add_single(d, (cx - hw, cy - hh * 1.5, w, h * 2.5), (cx, cy - hh * 0.4))

    elif shape_type == "butterfly":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        d = (
            f"M {fmt(cx)} {fmt(cy - hh * 0.25)} "
            f"C {fmt(cx + hw * 0.35)} {fmt(cy - hh)} {fmt(cx + hw)} {fmt(cy - hh * 0.7)} {fmt(cx + hw)} {fmt(cy)} "
            f"C {fmt(cx + hw)} {fmt(cy + hh * 0.8)} {fmt(cx + hw * 0.35)} {fmt(cy + hh)} {fmt(cx)} {fmt(cy + hh * 0.35)} "
            f"C {fmt(cx - hw * 0.35)} {fmt(cy + hh)} {fmt(cx - hw)} {fmt(cy + hh * 0.8)} {fmt(cx - hw)} {fmt(cy)} "
            f"C {fmt(cx - hw)} {fmt(cy - hh * 0.7)} {fmt(cx - hw * 0.35)} {fmt(cy - hh)} {fmt(cx)} {fmt(cy - hh * 0.25)} Z"
        )
        add_single(d, (cx - hw, cy - hh, w, h), (cx, cy))

    # --- SPECIALIZED ANATOMICAL SKULL CONTOURS ---
    elif shape_type == "skull_whole":
        _, cx, cy, rx, ry = spec
        if perspective == "posterior":
            # Posterior cranium: smooth rounded occipital vault + mastoid processes + slight nuchal taper
            d = (
                f"M {fmt(cx)} {fmt(cy - ry)} "
                f"C {fmt(cx + rx * 0.86)} {fmt(cy - ry)} {fmt(cx + rx * 1.06)} {fmt(cy - ry * 0.40)} {fmt(cx + rx * 0.96)} {fmt(cy + ry * 0.22)} "
                f"C {fmt(cx + rx * 0.86)} {fmt(cy + ry * 0.68)} {fmt(cx + rx * 0.52)} {fmt(cy + ry * 0.94)} {fmt(cx)} {fmt(cy + ry * 0.96)} "
                f"C {fmt(cx - rx * 0.52)} {fmt(cy + ry * 0.94)} {fmt(cx - rx * 0.86)} {fmt(cy + ry * 0.68)} {fmt(cx - rx * 0.96)} {fmt(cy + ry * 0.22)} "
                f"C {fmt(cx - rx * 1.06)} {fmt(cy - ry * 0.40)} {fmt(cx - rx * 0.86)} {fmt(cy - ry)} {fmt(cx)} {fmt(cy - ry)} Z"
            )
            add_single(d, (cx - rx, cy - ry, rx * 2, ry * 2), (cx, cy))
        else:
            d = _skull_anterior_compound(cx, cy, rx, ry)
            add_single(d, (cx - rx, cy - ry, rx * 2, ry * 2), (cx, cy), fr="even_odd")

    elif shape_type == "skull_side_whole":
        _, cx, cy, rx, ry = spec
        d = _skull_lateral_compound(cx, cy, rx, ry)
        add_single(d, (cx - rx, cy - ry, rx * 2, ry * 2), (cx, cy), fr="even_odd")

    elif shape_type == "frontal_ant":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        # Sculpted os frontale with supraorbital arches and central glabella notch
        d = (
            f"M {fmt(cx - hw)} {fmt(cy + hh * 0.65)} "
            f"C {fmt(cx - hw * 1.02)} {fmt(cy - hh * 0.45)} {fmt(cx - hw * 0.64)} {fmt(cy - hh * 1.05)} {fmt(cx)} {fmt(cy - hh * 1.05)} "
            f"C {fmt(cx + hw * 0.64)} {fmt(cy - hh * 1.05)} {fmt(cx + hw * 1.02)} {fmt(cy - hh * 0.45)} {fmt(cx + hw)} {fmt(cy + hh * 0.65)} "
            f"Q {fmt(cx + hw * 0.52)} {fmt(cy + hh * 0.25)} {fmt(cx + hw * 0.14)} {fmt(cy + hh * 0.72)} "
            f"L {fmt(cx)} {fmt(cy + hh * 0.92)} "
            f"L {fmt(cx - hw * 0.14)} {fmt(cy + hh * 0.72)} "
            f"Q {fmt(cx - hw * 0.52)} {fmt(cy + hh * 0.25)} {fmt(cx - hw)} {fmt(cy + hh * 0.65)} Z"
        )
        add_single(d, (cx - hw, cy - hh, w, h), (cx, cy - hh * 0.1))

    elif shape_type == "parietal_ant":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        add_bilateral(
            lambda s: (
                f"M {fmt(cx)} {fmt(cy - hh)} C {fmt(cx + s * hw * 0.68)} {fmt(cy - hh)} {fmt(cx + s * hw)} {fmt(cy - hh * 0.22)} {fmt(cx + s * hw)} {fmt(cy + hh)} Q {fmt(cx + s * hw * 0.52)} {fmt(cy + hh * 0.25)} {fmt(cx)} {fmt(cy + hh * 0.16)} Z",
                (min(cx, cx + s * hw), cy - hh, hw, h),
                (cx + s * hw * 0.5, cy),
            ),
            axis=cx,
        )

    elif shape_type in ("frontal_lat", "parietal_lat", "occipital_lat", "temporal_lat", "sphenoid_lat", "maxilla_lat", "zygomatic_lat", "mandible_lat", "mandible_ant"):
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        if shape_type == "mandible_ant":
            # Crisp anatomical jawbone with rami, gonial angles, and squared chin (mental protuberance)
            d = (
                f"M {fmt(cx - hw)} {fmt(cy - hh * 0.78)} "
                f"L {fmt(cx - hw * 0.90)} {fmt(cy + hh * 0.42)} "
                f"Q {fmt(cx - hw * 0.52)} {fmt(cy + hh * 0.96)} {fmt(cx - hw * 0.22)} {fmt(cy + hh)} "
                f"L {fmt(cx + hw * 0.22)} {fmt(cy + hh)} "
                f"Q {fmt(cx + hw * 0.52)} {fmt(cy + hh * 0.96)} {fmt(cx + hw * 0.90)} {fmt(cy + hh * 0.42)} "
                f"L {fmt(cx + hw)} {fmt(cy - hh * 0.78)} "
                f"L {fmt(cx + hw * 0.74)} {fmt(cy - hh * 0.55)} "
                f"L {fmt(cx + hw * 0.64)} {fmt(cy + hh * 0.22)} "
                f"Q {fmt(cx)} {fmt(cy + hh * 0.58)} {fmt(cx - hw * 0.64)} {fmt(cy + hh * 0.22)} "
                f"L {fmt(cx - hw * 0.74)} {fmt(cy - hh * 0.55)} Z"
            )
        elif shape_type == "mandible_lat":
            # True lateral mandible with condylar + coronoid processes, mandibular notch, angle, chin
            d = (
                f"M {fmt(cx + hw * 0.36)} {fmt(cy - hh * 0.88)} "
                f"Q {fmt(cx + hw * 0.62)} {fmt(cy - hh * 0.48)} {fmt(cx + hw * 0.88)} {fmt(cy - hh * 0.92)} "
                f"L {fmt(cx + hw * 0.98)} {fmt(cy - hh * 0.78)} "
                f"L {fmt(cx + hw * 0.78)} {fmt(cy + hh * 0.48)} "
                f"Q {fmt(cx + hw * 0.54)} {fmt(cy + hh * 0.92)} {fmt(cx - hw * 0.78)} {fmt(cy + hh * 0.80)} "
                f"Q {fmt(cx - hw * 0.98)} {fmt(cy + hh * 0.66)} {fmt(cx - hw * 0.92)} {fmt(cy + hh * 0.16)} "
                f"L {fmt(cx + hw * 0.30)} {fmt(cy + hh * 0.22)} Z"
            )
        elif shape_type == "frontal_lat":
            pts = [(cx - hw * 0.92, cy + hh * 0.75), (cx - hw * 0.96, cy - hh * 0.35), (cx - hw * 0.35, cy - hh * 0.98), (cx + hw * 0.85, cy - hh * 0.88), (cx + hw * 0.95, cy + hh * 0.22), (cx + hw * 0.22, cy + hh * 0.88)]
            d, _, _ = closed_smooth_poly(pts)
        elif shape_type == "parietal_lat":
            pts = [(cx - hw * 0.94, cy - hh * 0.55), (cx - hw * 0.12, cy - hh * 1.02), (cx + hw * 0.86, cy - hh * 0.68), (cx + hw * 0.98, cy + hh * 0.55), (cx + hw * 0.10, cy + hh * 0.96), (cx - hw * 0.88, cy + hh * 0.76)]
            d, _, _ = closed_smooth_poly(pts)
        elif shape_type == "occipital_lat":
            pts = [(cx - hw * 0.65, cy - hh * 0.92), (cx + hw * 0.58, cy - hh * 0.76), (cx + hw * 0.98, cy + hh * 0.12), (cx + hw * 0.48, cy + hh * 0.94), (cx - hw * 0.82, cy + hh * 0.82), (cx - hw * 0.92, cy - hh * 0.10)]
            d, _, _ = closed_smooth_poly(pts)
        elif shape_type == "temporal_lat":
            # Squamous arch + downward mastoid process
            pts = [(cx - hw * 0.92, cy + hh * 0.18), (cx - hw * 0.48, cy - hh * 0.94), (cx + hw * 0.42, cy - hh * 0.88), (cx + hw * 0.96, cy - hh * 0.12), (cx + hw * 0.72, cy + hh * 0.98), (cx + hw * 0.08, cy + hh * 0.68), (cx - hw * 0.68, cy + hh * 0.62)]
            d, _, _ = closed_smooth_poly(pts)
        elif shape_type == "sphenoid_lat":
            pts = [(cx - hw * 0.75, cy - hh * 0.92), (cx + hw * 0.85, cy - hh * 0.78), (cx + hw * 0.92, cy + hh * 0.45), (cx + hw * 0.15, cy + hh * 0.98), (cx - hw * 0.88, cy + hh * 0.65)]
            d, _, _ = closed_smooth_poly(pts)
        elif shape_type == "maxilla_lat":
            pts = [(cx - hw * 0.92, cy - hh * 0.78), (cx + hw * 0.72, cy - hh * 0.62), (cx + hw * 0.94, cy + hh * 0.86), (cx - hw * 0.82, cy + hh * 0.94), (cx - hw * 0.96, cy + hh * 0.18)]
            d, _, _ = closed_smooth_poly(pts)
        else:  # zygomatic_lat
            pts = [(cx - hw * 0.85, cy - hh * 0.88), (cx + hw * 0.25, cy - hh * 0.55), (cx + hw * 0.96, cy + hh * 0.10), (cx + hw * 0.72, cy + hh * 0.75), (cx - hw * 0.62, cy + hh * 0.92), (cx - hw * 0.96, cy + hh * 0.18)]
            d, _, _ = closed_smooth_poly(pts)
        add_single(d, (cx - hw, cy - hh, w, h), (cx, cy))

    elif shape_type == "bilat_maxilla":
        _, axis, cy, offset, w, h = spec
        def make_max(s):
            cx = axis + s * offset
            hw, hh = w * 0.5, h * 0.5
            pts = [
                (cx - s * hw * 0.92, cy - hh * 0.75),
                (cx + s * hw * 0.82, cy - hh * 0.92),
                (cx + s * hw * 0.98, cy + hh * 0.35),
                (cx + s * hw * 0.58, cy + hh * 0.96),
                (cx - s * hw * 0.88, cy + hh * 0.92),
                (cx - s * hw * 0.65, cy + hh * 0.10),
            ]
            return closed_smooth_poly(pts)
        add_bilateral(make_max, axis=axis)

    elif shape_type == "sternum_shape":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        # Classic dagger sternum: hexagonal manubrium + jugular notch + scalloped corpus + xiphoid tip
        d = (
            f"M {fmt(cx - hw * 1.24)} {fmt(cy - hh * 0.96)} "
            f"Q {fmt(cx)} {fmt(cy - hh * 0.74)} {fmt(cx + hw * 1.24)} {fmt(cy - hh * 0.96)} "
            f"L {fmt(cx + hw * 1.02)} {fmt(cy - hh * 0.54)} "
            f"L {fmt(cx + hw * 0.68)} {fmt(cy - hh * 0.38)} "
            f"C {fmt(cx + hw * 0.90)} {fmt(cy - hh * 0.05)} {fmt(cx + hw * 0.88)} {fmt(cy + hh * 0.36)} {fmt(cx + hw * 0.62)} {fmt(cy + hh * 0.68)} "
            f"L {fmt(cx + hw * 0.26)} {fmt(cy + hh * 0.76)} "
            f"L {fmt(cx)} {fmt(cy + hh * 1.04)} "
            f"L {fmt(cx - hw * 0.26)} {fmt(cy + hh * 0.76)} "
            f"L {fmt(cx - hw * 0.62)} {fmt(cy + hh * 0.68)} "
            f"C {fmt(cx - hw * 0.88)} {fmt(cy + hh * 0.36)} {fmt(cx - hw * 0.90)} {fmt(cy - hh * 0.05)} {fmt(cx - hw * 0.68)} {fmt(cy - hh * 0.38)} "
            f"L {fmt(cx - hw * 1.02)} {fmt(cy - hh * 0.54)} Z"
        )
        add_single(d, (cx - hw * 1.25, cy - hh, w * 1.25, h), (cx, cy))

    elif shape_type == "bilat_clavicle":
        _, axis, cy, span, thick = spec
        def make_clav(s):
            x0, x1 = axis + s * 10, axis + s * (10 + span)
            xm = (x0 + x1) * 0.5
            # S-shaped anatomical clavicle with sternal & acromial flares
            d = (
                f"M {fmt(x0)} {fmt(cy - thick * 0.65)} "
                f"C {fmt(x0 + s * span * 0.36)} {fmt(cy - thick * 1.65)} {fmt(x0 + s * span * 0.72)} {fmt(cy + thick * 0.60)} {fmt(x1)} {fmt(cy - thick * 0.55)} "
                f"Q {fmt(x1 + s * 4)} {fmt(cy + thick * 0.05)} {fmt(x1)} {fmt(cy + thick * 0.65)} "
                f"C {fmt(x0 + s * span * 0.70)} {fmt(cy + thick * 1.55)} {fmt(x0 + s * span * 0.34)} {fmt(cy - thick * 0.45)} {fmt(x0)} {fmt(cy + thick * 0.65)} "
                f"Q {fmt(x0 - s * 3)} {fmt(cy)} {fmt(x0)} {fmt(cy - thick * 0.65)} Z"
            )
            return d, (min(x0, x1), cy - thick, abs(x1 - x0), thick * 2), (xm, cy)
        add_bilateral(make_clav, axis=axis)

    elif shape_type in ("bilat_scapula", "bilat_scapula_peek"):
        _, axis, cy, offset, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        def make_scap(s):
            cx = axis + s * offset
            # Triangular shoulder blade with superior angle, acromial/glenoid lateral flare, and tapered inferior angle
            d = (
                f"M {fmt(cx - s * hw * 0.78)} {fmt(cy - hh * 0.96)} "
                f"Q {fmt(cx + s * hw * 0.15)} {fmt(cy - hh * 0.94)} {fmt(cx + s * hw * 1.06)} {fmt(cy - hh * 0.68)} "
                f"Q {fmt(cx + s * hw * 0.98)} {fmt(cy - hh * 0.30)} {fmt(cx + s * hw * 0.70)} {fmt(cy - hh * 0.12)} "
                f"C {fmt(cx + s * hw * 0.42)} {fmt(cy + hh * 0.36)} {fmt(cx + s * hw * 0.02)} {fmt(cy + hh * 0.82)} {fmt(cx - s * hw * 0.28)} {fmt(cy + hh)} "
                f"C {fmt(cx - s * hw * 0.68)} {fmt(cy + hh * 0.68)} {fmt(cx - s * hw * 0.90)} {fmt(cy - hh * 0.14)} {fmt(cx - s * hw * 0.78)} {fmt(cy - hh * 0.96)} Z"
            )
            return d, (cx - hw, cy - hh, w, h), (cx, cy)
        add_bilateral(make_scap, axis=axis)

    elif shape_type in ("ribcage_bilat", "rib_group"):
        if shape_type == "ribcage_bilat":
            _, axis, cy, span, h = spec
            y0, y1, count = cy - h * 0.5, cy + h * 0.5, 9
        else:
            _, axis, y0, y1, span, count = spec
        def make_ribs_filled(s):
            paths = []
            for i in range(count):
                t = i / max(1, count - 1)
                y = y0 + (y1 - y0) * t
                # Anatomical barrel ribcage envelope: narrow 1st rib, widest around ribs 6-8, tapering costal arch
                barrel = 0.58 + 0.42 * math.sin(min(1.0, t * 1.05 + 0.12) * math.pi * 0.88)
                w_cur = span * barrel
                # Lower false/floating ribs curve inward/upward at anterior end
                x_in = axis + s * (12 + (t * t * 14 if t > 0.65 else 0))
                x_mid = axis + s * (12 + w_cur * 0.68)
                x_out = axis + s * (12 + w_cur)
                drop = 6.0 + t * 5.0
                thick = 4.6 if count >= 7 else 5.2
                paths.append(
                    f"M {fmt(x_in)} {fmt(y - thick * 0.45)} "
                    f"C {fmt(x_mid)} {fmt(y - thick * 0.85)} {fmt(x_out)} {fmt(y - 1.5)} {fmt(x_out)} {fmt(y + drop * 0.55)} "
                    f"C {fmt(x_out)} {fmt(y + drop + thick * 0.4)} {fmt(x_mid)} {fmt(y + drop * 0.7 + thick * 0.5)} {fmt(x_in)} {fmt(y + thick * 0.55)} Z"
                )
            x_min = min(axis + s * 12, axis + s * (12 + span))
            return " ".join(paths), (x_min, y0 - 5, span, y1 - y0 + 20), (axis + s * (12 + span * 0.55), (y0 + y1) * 0.5)
        add_bilateral(make_ribs_filled, axis=axis)

    elif shape_type == "ribcage_lat":
        _, cx, cy, w, h = spec
        paths = []
        n = 9
        for i in range(n):
            t = i / float(n - 1)
            y = cy - h * 0.46 + t * h * 0.90
            rw = w * (0.64 + 0.36 * math.sin(min(1.0, t + 0.12) * math.pi * 0.88))
            x_post = cx + rw * 0.45
            x_ant = cx - rw * 0.48
            # Posterior-to-anterior downward sweeping lateral rib arch
            paths.append(
                f"M {fmt(x_post)} {fmt(y - 4)} "
                f"Q {fmt(cx)} {fmt(y + 10)} {fmt(x_ant)} {fmt(y + 12)} "
                f"L {fmt(x_ant)} {fmt(y + 17.5)} "
                f"Q {fmt(cx)} {fmt(y + 16)} {fmt(x_post)} {fmt(y + 2)} Z"
            )
        add_single(" ".join(paths), (cx - w * 0.5, cy - h * 0.5, w, h), (cx, cy))

    elif shape_type == "bilat_costal_cart":
        _, axis, cy, off, w, h = spec
        def make_cart(s):
            cx = axis + s * off
            hw, hh = w * 0.5, h * 0.5
            # Curved costal arch cartilages sweeping upward to sternum
            paths = []
            for i in range(5):
                t = i / 4.0
                y = cy - hh + h * t
                paths.append(
                    f"M {fmt(cx - s * hw)} {fmt(y - 2)} "
                    f"Q {fmt(cx)} {fmt(y + 5)} {fmt(cx + s * hw)} {fmt(y + 8)} "
                    f"L {fmt(cx + s * hw)} {fmt(y + 12)} "
                    f"Q {fmt(cx)} {fmt(y + 9)} {fmt(cx - s * hw)} {fmt(y + 2.5)} Z"
                )
            return " ".join(paths), (cx - hw, cy - hh, w, h + 12), (cx, cy)
        add_bilateral(make_cart, axis=axis)

    elif shape_type in ("spine_col", "spine_seg"):
        _, x1, y1, x2, y2, w = spec
        count = max(3, int(abs(y2 - y1) / 15))
        paths = []
        for i in range(count):
            t = i / max(1, count - 1)
            px = x1 + (x2 - x1) * t
            py = y1 + (y2 - y1) * t
            vw = w * (0.86 + 0.24 * t)  # vertebrae widen inferiorly from cervical -> lumbar
            hw = vw * 0.5
            # Vertebral body + bilateral transverse process wings
            paths.append(
                f"M {fmt(px - hw * 0.72)} {fmt(py - 5.2)} L {fmt(px + hw * 0.72)} {fmt(py - 5.2)} "
                f"L {fmt(px + hw * 0.76)} {fmt(py - 2.0)} L {fmt(px + hw * 1.12)} {fmt(py - 1.2)} "
                f"L {fmt(px + hw * 1.12)} {fmt(py + 1.8)} L {fmt(px + hw * 0.76)} {fmt(py + 2.4)} "
                f"L {fmt(px + hw * 0.72)} {fmt(py + 5.2)} L {fmt(px - hw * 0.72)} {fmt(py + 5.2)} "
                f"L {fmt(px - hw * 0.76)} {fmt(py + 2.4)} L {fmt(px - hw * 1.12)} {fmt(py + 1.8)} "
                f"L {fmt(px - hw * 1.12)} {fmt(py - 1.2)} L {fmt(px - hw * 0.76)} {fmt(py - 2.0)} Z"
            )
        add_single(" ".join(paths), (min(x1, x2) - w * 0.6, min(y1, y2) - 8, abs(x2 - x1) + w * 1.2, abs(y2 - y1) + 16), ((x1 + x2) * 0.5, (y1 + y2) * 0.5))

    elif shape_type == "spine_s_curve":
        _, cx, y0, y1, w = spec
        paths = []
        n = 22
        for i in range(n):
            t = i / float(n - 1)
            py = y0 + (y1 - y0) * t
            # Realistic physiological S-curve: cervical lordosis (anterior), thoracic kyphosis (posterior), lumbar lordosis (anterior)
            px = cx + math.sin(t * math.pi * 2.45 - 0.3) * 16.0
            vw = w * (0.72 + 0.38 * t)
            hw = vw * 0.5
            # Vertebral body + angled dorsal spinous process
            paths.append(
                f"M {fmt(px - hw * 0.65)} {fmt(py - 6.0)} L {fmt(px + hw * 0.55)} {fmt(py - 5.5)} "
                f"L {fmt(px + hw * 1.25)} {fmt(py + 1.5)} L {fmt(px + hw * 1.10)} {fmt(py + 5.0)} "
                f"L {fmt(px + hw * 0.50)} {fmt(py + 5.8)} L {fmt(px - hw * 0.65)} {fmt(py + 6.0)} Z"
            )
        add_single(" ".join(paths), (cx - w - 18, y0 - 10, w * 2.4 + 34, y1 - y0 + 20), (cx, (y0 + y1) * 0.5))

    elif shape_type in ("disc_stack", "spine_processes"):
        _, cx, y0, count, step = spec
        paths = []
        for i in range(count):
            py = y0 + i * step
            if shape_type == "disc_stack":
                paths.append(capsule_path(cx, py, 24, 5.5))
            else:
                # Downward-sloping spinous processes
                paths.append(f"M {fmt(cx - 10)} {fmt(py - 3)} L {fmt(cx + 12)} {fmt(py + 4)} L {fmt(cx + 9)} {fmt(py + 8)} L {fmt(cx - 10)} {fmt(py + 3)} Z")
        add_single(" ".join(paths), (cx - 14, y0 - 6, 28, count * step + 10), (cx, y0 + count * step * 0.5))

    elif shape_type in ("pelvis_whole", "pelvis_lat"):
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        if shape_type == "pelvis_whole":
            d = _pelvis_anterior_compound(cx, cy, w, h)
            add_single(d, (cx - hw, cy - hh, w, h), (cx, cy), fr="even_odd")
        else:
            # Lateral os coxae silhouette: broad iliac fan above, acetabulum center, ischium/pubis ring below
            pts = [
                (cx - hw * 0.85, cy - hh * 0.52),
                (cx - hw * 0.15, cy - hh * 1.02),
                (cx + hw * 0.90, cy - hh * 0.68),
                (cx + hw * 0.72, cy + hh * 0.12),
                (cx + hw * 0.84, cy + hh * 0.84),
                (cx + hw * 0.10, cy + hh * 0.98),
                (cx - hw * 0.76, cy + hh * 0.65),
                (cx - hw * 0.45, cy + hh * 0.04),
            ]
            d, _, _ = closed_smooth_poly(pts)
            obt = ellipse_path(cx + hw * 0.08, cy + hh * 0.52, hw * 0.24, hh * 0.22)
            add_single(f"{d} {obt}", (cx - hw, cy - hh, w, h), (cx, cy), fr="even_odd")

    elif shape_type in ("sacrum_shape", "sacrum_lat"):
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        if shape_type == "sacrum_shape":
            outer = (
                f"M {fmt(cx - hw)} {fmt(cy - hh * 0.92)} "
                f"Q {fmt(cx)} {fmt(cy - hh * 0.72)} {fmt(cx + hw)} {fmt(cy - hh * 0.92)} "
                f"C {fmt(cx + hw * 0.92)} {fmt(cy - hh * 0.15)} {fmt(cx + hw * 0.52)} {fmt(cy + hh * 0.65)} {fmt(cx)} {fmt(cy + hh)} "
                f"C {fmt(cx - hw * 0.52)} {fmt(cy + hh * 0.65)} {fmt(cx - hw * 0.92)} {fmt(cy - hh * 0.15)} {fmt(cx - hw)} {fmt(cy - hh * 0.92)} Z"
            )
            # 4 pairs of pelvic/dorsal sacral foramina (even-odd)
            holes = []
            for row in range(4):
                fy = cy - hh * 0.46 + row * (hh * 0.34)
                fx_off = hw * (0.42 - row * 0.07)
                fr = max(1.8, hw * 0.09)
                holes.append(ellipse_path(cx - fx_off, fy, fr, fr * 0.85))
                holes.append(ellipse_path(cx + fx_off, fy, fr, fr * 0.85))
            add_single(f"{outer} {' '.join(holes)}", (cx - hw, cy - hh, w, h), (cx, cy), fr="even_odd")
        else:
            # Curved lateral sacrum (anterior concavity)
            d = (
                f"M {fmt(cx - hw * 0.4)} {fmt(cy - hh)} "
                f"Q {fmt(cx + hw * 1.1)} {fmt(cy - hh * 0.15)} {fmt(cx + hw * 0.2)} {fmt(cy + hh)} "
                f"L {fmt(cx - hw * 0.3)} {fmt(cy + hh * 0.88)} "
                f"Q {fmt(cx + hw * 0.35)} {fmt(cy - hh * 0.05)} {fmt(cx - hw * 0.85)} {fmt(cy - hh * 0.75)} Z"
            )
            add_single(d, (cx - hw, cy - hh, w, h), (cx, cy))

    elif shape_type in ("bilat_ilium", "bilat_ischium", "bilat_pubis", "bilat_crest"):
        _, axis, cy, offset, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        def make_pelvic_part(s):
            cx = axis + s * offset
            if shape_type == "bilat_ilium":
                pts = [
                    (cx - s * hw * 0.82, cy - hh * 0.35),
                    (cx - s * hw * 0.15, cy - hh * 1.02),
                    (cx + s * hw * 0.92, cy - hh * 0.72),
                    (cx + s * hw * 0.98, cy + hh * 0.15),
                    (cx + s * hw * 0.38, cy + hh * 0.98),
                    (cx - s * hw * 0.45, cy + hh * 0.75),
                ]
            elif shape_type == "bilat_crest":
                d = (
                    f"M {fmt(cx - s * hw * 0.95)} {fmt(cy + hh * 0.6)} "
                    f"C {fmt(cx - s * hw * 0.25)} {fmt(cy - hh * 1.2)} {fmt(cx + s * hw * 0.55)} {fmt(cy - hh * 1.05)} {fmt(cx + s * hw * 0.95)} {fmt(cy + hh * 0.4)} "
                    f"L {fmt(cx + s * hw * 0.78)} {fmt(cy + hh * 0.95)} "
                    f"C {fmt(cx + s * hw * 0.42)} {fmt(cy - hh * 0.25)} {fmt(cx - s * hw * 0.22)} {fmt(cy - hh * 0.35)} {fmt(cx - s * hw * 0.75)} {fmt(cy + hh * 0.95)} Z"
                )
                return d, (cx - hw, cy - hh, w, h), (cx, cy)
            elif shape_type == "bilat_ischium":
                pts = [
                    (cx + s * hw * 0.52, cy - hh * 0.95),
                    (cx + s * hw * 0.95, cy + hh * 0.15),
                    (cx + s * hw * 0.58, cy + hh * 0.98),
                    (cx - s * hw * 0.88, cy + hh * 0.72),
                    (cx - s * hw * 0.58, cy + hh * 0.25),
                    (cx + s * hw * 0.10, cy + hh * 0.15),
                ]
            else:  # bilat_pubis
                pts = [
                    (cx - s * hw * 0.92, cy - hh * 0.45),
                    (cx + s * hw * 0.95, cy - hh * 0.95),
                    (cx + s * hw * 0.82, cy - hh * 0.15),
                    (cx - s * hw * 0.12, cy + hh * 0.98),
                    (cx - s * hw * 0.96, cy + hh * 0.78),
                ]
            return closed_smooth_poly(pts)
        add_bilateral(make_pelvic_part, axis=axis)

    elif shape_type in ("hand_metacarpals", "hand_phalanges", "foot_metatarsals", "foot_phalanges", "finger_row"):
        if shape_type == "finger_row":
            _, cx, cy, h = spec
            # 4 anatomical fingers with realistic lengths (index, middle longest, ring, pinky shortest)
            lengths = [0.88, 1.0, 0.92, 0.72]
            xs_off = [-54, -18, 18, 52]
            paths = []
            for xoff, scale in zip(xs_off, lengths):
                bh = h * scale * 0.5
                paths.append(anatomical_longbone_path(cx + xoff, cy - bh, cx + xoff * 1.04, cy + bh, 12.5)[0])
            add_single(" ".join(paths), (cx - 72, cy - h * 0.6, 144, h * 1.2), (cx, cy))
        else:
            _, cx, cy, w, h = spec
            paths = []
            if "hand" in shape_type:
                # 5 fanned rays: angled thumb (ray 1) + index, middle (longest), ring, pinky
                ray_specs = [
                    (-w * 0.44, cy + h * 0.36, -w * 0.54, cy - h * 0.18, 13.0),
                    (-w * 0.20, cy + h * 0.48, -w * 0.24, cy - h * 0.42, 11.5),
                    (0.0,       cy + h * 0.48, 0.0,       cy - h * 0.50, 11.8),
                    (w * 0.20,  cy + h * 0.48, w * 0.22,  cy - h * 0.44, 11.2),
                    (w * 0.38,  cy + h * 0.46, w * 0.44,  cy - h * 0.32, 10.2),
                ]
            else:
                # Foot: stout medial 1st ray (hallux) + tapering lateral 2nd–5th rays
                ray_specs = [
                    (-w * 0.36, cy + h * 0.44, -w * 0.40, cy - h * 0.46, 16.5),
                    (-w * 0.14, cy + h * 0.48, -w * 0.16, cy - h * 0.50, 11.5),
                    (w * 0.06,  cy + h * 0.48, w * 0.07,  cy - h * 0.44, 10.8),
                    (w * 0.24,  cy + h * 0.46, w * 0.28,  cy - h * 0.36, 10.2),
                    (w * 0.40,  cy + h * 0.42, w * 0.46,  cy - h * 0.26, 9.8),
                ]
            for x1r, y1r, x2r, y2r, bw in ray_specs:
                paths.append(anatomical_longbone_path(cx + x1r, y1r, cx + x2r, y2r, bw)[0])
            add_single(" ".join(paths), (cx - w * 0.58, cy - h * 0.54, w * 1.16, h * 1.08), (cx, cy))

    # --- ORGANS SPECIAL SHAPES ---
    elif shape_type in ("heart_shape", "heart_outer", "heart_pericardium"):
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        # True obliquely tilted anatomical heart (apex pointing inferiorly & to subject's left / viewer's right)
        d = (
            f"M {fmt(cx - hw * 0.18)} {fmt(cy - hh * 0.86)} "
            f"C {fmt(cx + hw * 0.42)} {fmt(cy - hh * 1.06)} {fmt(cx + hw * 1.02)} {fmt(cy - hh * 0.42)} {fmt(cx + hw * 0.94)} {fmt(cy + hh * 0.24)} "
            f"C {fmt(cx + hw * 0.86)} {fmt(cy + hh * 0.78)} {fmt(cx + hw * 0.52)} {fmt(cy + hh * 1.04)} {fmt(cx + hw * 0.26)} {fmt(cy + hh * 1.02)} "
            f"C {fmt(cx - hw * 0.34)} {fmt(cy + hh * 0.90)} {fmt(cx - hw * 0.92)} {fmt(cy + hh * 0.44)} {fmt(cx - hw * 0.98)} {fmt(cy - hh * 0.14)} "
            f"C {fmt(cx - hw * 1.02)} {fmt(cy - hh * 0.68)} {fmt(cx - hw * 0.58)} {fmt(cy - hh * 0.96)} {fmt(cx - hw * 0.18)} {fmt(cy - hh * 0.86)} Z"
        )
        add_single(d, (cx - hw, cy - hh, w, h), (cx, cy))

    elif shape_type in ("ventricle_r", "ventricle_l"):
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        d = f"M {fmt(cx - hw)} {fmt(cy - hh * 0.8)} Q {fmt(cx)} {fmt(cy - hh)} {fmt(cx + hw)} {fmt(cy - hh * 0.7)} Q {fmt(cx + hw * 0.7)} {fmt(cy + hh)} {fmt(cx + (hw * 0.15 if shape_type == 'ventricle_l' else -hw * 0.1))} {fmt(cy + hh)} Q {fmt(cx - hw * 0.8)} {fmt(cy + hh * 0.5)} {fmt(cx - hw)} {fmt(cy - hh * 0.8)} Z"
        add_single(d, (cx - hw, cy - hh, w, h), (cx, cy))

    elif shape_type == "lung_r":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        # Right lung (viewer's left on anterior): domed apex, full lateral curve, concave diaphragmatic base, subtle fissure notch
        d = (
            f"M {fmt(cx + hw * 0.18)} {fmt(cy - hh)} "
            f"C {fmt(cx + hw * 0.78)} {fmt(cy - hh * 0.72)} {fmt(cx + hw * 0.94)} {fmt(cy - hh * 0.08)} {fmt(cx + hw * 0.84)} {fmt(cy + hh * 0.48)} "
            f"C {fmt(cx + hw * 0.78)} {fmt(cy + hh * 0.78)} {fmt(cx + hw * 0.68)} {fmt(cy + hh * 0.92)} {fmt(cx + hw * 0.48)} {fmt(cy + hh * 0.90)} "
            f"Q {fmt(cx - hw * 0.10)} {fmt(cy + hh * 0.72)} {fmt(cx - hw * 0.86)} {fmt(cy + hh)} "
            f"C {fmt(cx - hw * 1.04)} {fmt(cy + hh * 0.42)} {fmt(cx - hw * 0.98)} {fmt(cy - hh * 0.12)} {fmt(cx - hw * 0.86)} {fmt(cy - hh * 0.34)} "
            f"C {fmt(cx - hw * 0.72)} {fmt(cy - hh * 0.76)} {fmt(cx - hw * 0.32)} {fmt(cy - hh)} {fmt(cx + hw * 0.18)} {fmt(cy - hh)} Z"
        )
        add_single(d, (cx - hw, cy - hh, w, h), (cx, cy))

    elif shape_type == "lung_l":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        # Left lung (viewer's right on anterior): distinct medial cardiac notch curving around heart + lingula!
        d = (
            f"M {fmt(cx - hw * 0.18)} {fmt(cy - hh)} "
            f"C {fmt(cx + hw * 0.36)} {fmt(cy - hh)} {fmt(cx + hw * 0.86)} {fmt(cy - hh * 0.68)} {fmt(cx + hw * 0.96)} {fmt(cy - hh * 0.10)} "
            f"C {fmt(cx + hw * 1.04)} {fmt(cy + hh * 0.44)} {fmt(cx + hw * 0.98)} {fmt(cy + hh * 0.84)} {fmt(cx + hw * 0.84)} {fmt(cy + hh)} "
            f"Q {fmt(cx + hw * 0.18)} {fmt(cy + hh * 0.76)} {fmt(cx - hw * 0.42)} {fmt(cy + hh * 0.96)} "
            f"C {fmt(cx - hw * 0.24)} {fmt(cy + hh * 0.74)} {fmt(cx - hw * 0.10)} {fmt(cy + hh * 0.50)} {fmt(cx - hw * 0.22)} {fmt(cy + hh * 0.28)} "
            f"C {fmt(cx - hw * 0.48)} {fmt(cy + hh * 0.12)} {fmt(cx - hw * 0.84)} {fmt(cy + hh * 0.02)} {fmt(cx - hw * 0.84)} {fmt(cy - hh * 0.26)} "
            f"C {fmt(cx - hw * 0.84)} {fmt(cy - hh * 0.72)} {fmt(cx - hw * 0.54)} {fmt(cy - hh)} {fmt(cx - hw * 0.18)} {fmt(cy - hh)} Z"
        )
        add_single(d, (cx - hw, cy - hh, w, h), (cx, cy))

    elif shape_type == "bronchi_tree":
        _, cx, cy, span, drop = spec
        def make_bronchus(s):
            p1 = smooth_curve_path([(cx, cy), (cx + s * span * 0.48, cy + drop * 0.48), (cx + s * span, cy + drop)])[0]
            p2 = smooth_curve_path([(cx + s * span * 0.52, cy + drop * 0.52), (cx + s * span * 0.86, cy + drop * 0.24)])[0]
            p3 = smooth_curve_path([(cx + s * span * 0.64, cy + drop * 0.66), (cx + s * span * 0.80, cy + drop * 1.18)])[0]
            x_min = min(cx, cx + s * span)
            return f"{p1} {p2} {p3}", (x_min - 4, cy - 4, span + 8, drop * 1.25 + 8), (cx + s * span * 0.55, cy + drop * 0.55)
        add_bilateral(make_bronchus, axis=cx)

    elif shape_type == "liver_shape":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        # Anatomical wedge liver: high domed right lobe + acute inferior border + tapered left lobe across midline
        d = (
            f"M {fmt(cx - hw * 0.96)} {fmt(cy + hh * 0.84)} "
            f"C {fmt(cx - hw * 1.06)} {fmt(cy + hh * 0.12)} {fmt(cx - hw * 0.96)} {fmt(cy - hh * 0.86)} {fmt(cx - hw * 0.38)} {fmt(cy - hh * 0.98)} "
            f"C {fmt(cx + hw * 0.06)} {fmt(cy - hh * 1.02)} {fmt(cx + hw * 0.58)} {fmt(cy - hh * 0.72)} {fmt(cx + hw)} {fmt(cy - hh * 0.46)} "
            f"C {fmt(cx + hw * 0.78)} {fmt(cy - hh * 0.10)} {fmt(cx + hw * 0.24)} {fmt(cy + hh * 0.14)} {fmt(cx - hw * 0.12)} {fmt(cy + hh * 0.42)} "
            f"C {fmt(cx - hw * 0.36)} {fmt(cy + hh * 0.64)} {fmt(cx - hw * 0.72)} {fmt(cy + hh * 0.98)} {fmt(cx - hw * 0.96)} {fmt(cy + hh * 0.84)} Z"
        )
        add_single(d, (cx - hw, cy - hh, w, h), (cx - hw * 0.18, cy - hh * 0.1))

    elif shape_type == "stomach_shape":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        # True J-shaped stomach: domed fundus, greater curvature, lesser curvature, pyloric antrum
        d = (
            f"M {fmt(cx - hw * 0.28)} {fmt(cy - hh * 0.88)} "
            f"C {fmt(cx + hw * 0.15)} {fmt(cy - hh * 1.12)} {fmt(cx + hw * 0.92)} {fmt(cy - hh * 0.86)} {fmt(cx + hw * 0.96)} {fmt(cy - hh * 0.10)} "
            f"C {fmt(cx + hw * 1.00)} {fmt(cy + hh * 0.64)} {fmt(cx + hw * 0.44)} {fmt(cy + hh * 1.06)} {fmt(cx - hw * 0.22)} {fmt(cy + hh * 0.96)} "
            f"C {fmt(cx - hw * 0.74)} {fmt(cy + hh * 0.88)} {fmt(cx - hw * 1.02)} {fmt(cy + hh * 0.48)} {fmt(cx - hw * 0.84)} {fmt(cy + hh * 0.18)} "
            f"C {fmt(cx - hw * 0.66)} {fmt(cy + hh * 0.04)} {fmt(cx - hw * 0.24)} {fmt(cy + hh * 0.32)} {fmt(cx - hw * 0.06)} {fmt(cy + hh * 0.04)} "
            f"C {fmt(cx + hw * 0.08)} {fmt(cy - hh * 0.20)} {fmt(cx - hw * 0.38)} {fmt(cy - hh * 0.56)} {fmt(cx - hw * 0.28)} {fmt(cy - hh * 0.88)} Z"
        )
        add_single(d, (cx - hw, cy - hh, w, h), (cx + hw * 0.1, cy + hh * 0.1))

    elif shape_type == "pancreas_shape":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        # Bulbous head on right, tapered body and tail rising toward spleen on left
        d = (
            f"M {fmt(cx - hw)} {fmt(cy + hh * 0.44)} "
            f"C {fmt(cx - hw * 1.02)} {fmt(cy - hh * 0.64)} {fmt(cx - hw * 0.52)} {fmt(cy - hh * 0.96)} {fmt(cx - hw * 0.16)} {fmt(cy - hh * 0.62)} "
            f"C {fmt(cx + hw * 0.28)} {fmt(cy - hh * 0.54)} {fmt(cx + hw * 0.72)} {fmt(cy - hh * 0.92)} {fmt(cx + hw)} {fmt(cy - hh * 0.56)} "
            f"C {fmt(cx + hw * 0.84)} {fmt(cy - hh * 0.05)} {fmt(cx + hw * 0.24)} {fmt(cy + hh * 0.42)} {fmt(cx - hw * 0.22)} {fmt(cy + hh * 0.78)} "
            f"C {fmt(cx - hw * 0.60)} {fmt(cy + hh * 1.04)} {fmt(cx - hw * 0.98)} {fmt(cy + hh * 0.92)} {fmt(cx - hw)} {fmt(cy + hh * 0.44)} Z"
        )
        add_single(d, (cx - hw, cy - hh, w, h), (cx, cy))

    elif shape_type == "duodenum_c":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        d = f"M {fmt(cx + hw * 0.4)} {fmt(cy - hh)} C {fmt(cx - hw)} {fmt(cy - hh)} {fmt(cx - hw)} {fmt(cy + hh)} {fmt(cx + hw * 0.5)} {fmt(cy + hh)} L {fmt(cx + hw * 0.5)} {fmt(cy + hh * 0.45)} C {fmt(cx - hw * 0.25)} {fmt(cy + hh * 0.45)} {fmt(cx - hw * 0.25)} {fmt(cy - hh * 0.45)} {fmt(cx + hw * 0.4)} {fmt(cy - hh * 0.45)} Z"
        add_single(d, (cx - hw, cy - hh, w, h), (cx, cy))

    elif shape_type in ("coils_upper", "coils_lower"):
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        d = _serpentine_coils(cx, cy, w, h, rows=4)
        add_single(d, (cx - hw, cy - hh, w, h), (cx, cy))

    elif shape_type == "s_loop":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        # True S-shaped sigmoid colon loop
        pts = [
            (cx + hw * 0.86, cy - hh * 0.82),
            (cx + hw * 0.96, cy - hh * 0.10),
            (cx + hw * 0.26, cy + hh * 0.16),
            (cx - hw * 0.24, cy + hh * 0.92),
            (cx - hw * 0.88, cy + hh * 0.72),
            (cx - hw * 0.92, cy + hh * 0.08),
            (cx - hw * 0.22, cy - hh * 0.24),
            (cx + hw * 0.28, cy - hh * 0.92),
        ]
        d, bb, anc = closed_smooth_poly(pts)
        add_single(d, bb, anc)

    elif shape_type == "bilat_kidney":
        _, axis, cy, offset, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        def make_kidney(s):
            cx = axis + s * offset
            # True bean-shaped kidney with medial hilum indentation facing midline
            d = (
                f"M {fmt(cx - s * hw * 0.42)} {fmt(cy - hh * 0.30)} "
                f"C {fmt(cx - s * hw * 0.88)} {fmt(cy - hh)} {fmt(cx + s * hw * 0.92)} {fmt(cy - hh * 1.05)} {fmt(cx + s * hw)} {fmt(cy)} "
                f"C {fmt(cx + s * hw * 0.92)} {fmt(cy + hh * 1.05)} {fmt(cx - s * hw * 0.88)} {fmt(cy + hh)} {fmt(cx - s * hw * 0.42)} {fmt(cy + hh * 0.30)} "
                f"Q {fmt(cx - s * hw * 0.10)} {fmt(cy)} {fmt(cx - s * hw * 0.42)} {fmt(cy - hh * 0.30)} Z"
            )
            return d, (cx - hw, cy - hh, w, h), (cx, cy)
        add_bilateral(make_kidney, axis=axis)

    elif shape_type == "bilat_cap":
        _, axis, cy, offset, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        def make_adrenal(s):
            cx = axis + s * offset
            # Crescentic/pyramidal suprarenal cap sitting on kidney superior pole
            d = (
                f"M {fmt(cx - s * hw * 0.86)} {fmt(cy + hh * 0.76)} "
                f"Q {fmt(cx - s * hw * 0.10)} {fmt(cy - hh * 1.15)} {fmt(cx + s * hw * 0.92)} {fmt(cy + hh * 0.72)} "
                f"Q {fmt(cx)} {fmt(cy + hh * 0.18)} {fmt(cx - s * hw * 0.86)} {fmt(cy + hh * 0.76)} Z"
            )
            return d, (cx - hw, cy - hh, w, h), (cx, cy)
        add_bilateral(make_adrenal, axis=axis)

    elif shape_type in ("kidney_outer", "kidney_cortex"):
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        d = (
            f"M {fmt(cx + hw * 0.35)} {fmt(cy - hh * 0.3)} "
            f"C {fmt(cx + hw * 0.9)} {fmt(cy - hh)} {fmt(cx - hw * 0.95)} {fmt(cy - hh * 1.05)} {fmt(cx - hw)} {fmt(cy)} "
            f"C {fmt(cx - hw * 0.95)} {fmt(cy + hh * 1.05)} {fmt(cx + hw * 0.9)} {fmt(cy + hh)} {fmt(cx + hw * 0.35)} {fmt(cy + hh * 0.3)} "
            f"Q {fmt(cx + hw * 0.1)} {fmt(cy)} {fmt(cx + hw * 0.35)} {fmt(cy - hh * 0.3)} Z"
        )
        add_single(d, (cx - hw, cy - hh, w, h), (cx - hw * 0.25, cy))

    elif shape_type == "kidney_pyramids":
        _, cx, cy, w, h = spec
        paths = []
        # 6 radial triangular renal pyramids (bases outward toward cortex, papillae pointing to renal pelvis)
        for i in range(6):
            ang = -1.25 + i * 0.50
            ca, sa = math.cos(ang + math.pi), math.sin(ang + math.pi)
            na, nb = -sa, ca
            bx = cx + ca * (w * 0.52)
            by = cy + sa * (h * 0.52)
            tx = cx + ca * (w * 0.20)
            ty = cy + sa * (h * 0.20)
            p1 = (bx + na * 13, by + nb * 13)
            p2 = (bx - na * 13, by - nb * 13)
            paths.append(f"M {fmt(tx)} {fmt(ty)} L {fmt(p1[0])} {fmt(p1[1])} Q {fmt(bx + ca * 8)} {fmt(by + sa * 8)} {fmt(p2[0])} {fmt(p2[1])} Z")
        add_single(" ".join(paths), (cx - w * 0.65, cy - h * 0.58, w * 1.3, h * 1.16), (cx, cy))

    elif shape_type in ("bilat_ureter", "bilat_vas", "bilat_tube"):
        if shape_type == "bilat_tube":
            _, axis, cy, off1, off2 = spec
            add_bilateral(lambda s: smooth_curve_path([(axis + s * off1, cy), (axis + s * ((off1 + off2) * 0.5), cy - 9), (axis + s * off2, cy + 7)]), axis=axis)
        else:
            _, axis, y1, y2, off1, off2 = spec
            add_bilateral(lambda s: smooth_curve_path([(axis + s * off1, y1), (axis + s * ((off1 + off2) * 0.5 + 4), (y1 + y2) * 0.5), (axis + s * off2, y2)]), axis=axis)

    elif shape_type == "uterus_shape":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        d = (
            f"M {fmt(cx - hw)} {fmt(cy - hh * 0.52)} "
            f"C {fmt(cx - hw * 0.65)} {fmt(cy - hh * 1.15)} {fmt(cx + hw * 0.65)} {fmt(cy - hh * 1.15)} {fmt(cx + hw)} {fmt(cy - hh * 0.52)} "
            f"C {fmt(cx + hw * 0.78)} {fmt(cy + hh * 0.12)} {fmt(cx + hw * 0.42)} {fmt(cy + hh * 0.52)} {fmt(cx + hw * 0.36)} {fmt(cy + hh)} "
            f"L {fmt(cx - hw * 0.36)} {fmt(cy + hh)} "
            f"C {fmt(cx - hw * 0.42)} {fmt(cy + hh * 0.52)} {fmt(cx - hw * 0.78)} {fmt(cy + hh * 0.12)} {fmt(cx - hw)} {fmt(cy - hh * 0.52)} Z"
        )
        add_single(d, (cx - hw, cy - hh, w, h), (cx, cy))

    # --- INTERLOCKING ANATOMICAL BRAIN LOBES & CEREBELLUM ---
    elif shape_type in ("brain_lobe_front_lat", "brain_lobe_front_sag", "brain_lobe_par_lat", "brain_lobe_par_sag", "brain_lobe_temp_lat", "brain_lobe_occ_lat", "brain_lobe_occ_sag", "cerebellum_shape"):
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        if shape_type in ("brain_lobe_front_lat", "brain_lobe_front_sag"):
            # Anterior frontal pole curving over superior margin down central sulcus & orbital floor
            pts = [
                (cx - hw * 0.96, cy + hh * 0.36),
                (cx - hw * 0.92, cy - hh * 0.38),
                (cx - hw * 0.34, cy - hh * 0.96),
                (cx + hw * 0.56, cy - hh * 0.98),
                (cx + hw * 0.96, cy - hh * 0.56),
                (cx + hw * 0.74, cy + hh * 0.52),
                (cx + hw * 0.12, cy + hh * 0.92),
                (cx - hw * 0.62, cy + hh * 0.86),
            ]
        elif shape_type in ("brain_lobe_par_lat", "brain_lobe_par_sag"):
            # Superior-posterior dome bounded by central sulcus anteriorly & parieto-occipital posteriorly
            pts = [
                (cx - hw * 0.86, cy - hh * 0.82),
                (cx - hw * 0.08, cy - hh * 1.02),
                (cx + hw * 0.78, cy - hh * 0.76),
                (cx + hw * 0.98, cy + hh * 0.18),
                (cx + hw * 0.38, cy + hh * 0.96),
                (cx - hw * 0.68, cy + hh * 0.88),
                (cx - hw * 0.98, cy + hh * 0.12),
            ]
        elif shape_type == "brain_lobe_temp_lat":
            # Thumb-like temporal lobe curving below Sylvian fissure
            pts = [
                (cx - hw * 0.96, cy + hh * 0.08),
                (cx - hw * 0.44, cy - hh * 0.72),
                (cx + hw * 0.58, cy - hh * 0.96),
                (cx + hw * 0.98, cy - hh * 0.32),
                (cx + hw * 0.86, cy + hh * 0.68),
                (cx + hw * 0.06, cy + hh * 0.98),
                (cx - hw * 0.78, cy + hh * 0.78),
            ]
        elif shape_type in ("brain_lobe_occ_lat", "brain_lobe_occ_sag"):
            # Posterior tapered occipital pole resting over cerebellar tentorium
            pts = [
                (cx - hw * 0.72, cy - hh * 0.96),
                (cx + hw * 0.34, cy - hh * 0.88),
                (cx + hw * 0.98, cy - hh * 0.10),
                (cx + hw * 0.88, cy + hh * 0.72),
                (cx + hw * 0.04, cy + hh * 0.98),
                (cx - hw * 0.92, cy + hh * 0.52),
                (cx - hw * 0.96, cy - hh * 0.24),
            ]
        else:  # cerebellum_shape — compact striated posterior-inferior bulge
            pts = [
                (cx - hw * 0.88, cy - hh * 0.44),
                (cx - hw * 0.12, cy - hh * 0.98),
                (cx + hw * 0.78, cy - hh * 0.72),
                (cx + hw * 1.00, cy + hh * 0.04),
                (cx + hw * 0.68, cy + hh * 0.86),
                (cx - hw * 0.18, cy + hh * 0.98),
                (cx - hw * 0.88, cy + hh * 0.56),
            ]
        d, bb, anc = closed_smooth_poly(pts)
        add_single(d, bb, anc)

    elif shape_type in ("bilat_brain_top_front", "bilat_brain_top_par", "bilat_brain_inf_temp", "bilat_ventricle"):
        _, axis, cy, offset, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        def make_hemisphere_part(s):
            cx = axis + s * offset
            if shape_type == "bilat_ventricle":
                # C-shaped crescent lateral ventricle horn
                pts = [
                    (cx - s * hw * 0.55, cy - hh * 0.95),
                    (cx + s * hw * 0.45, cy - hh * 0.72),
                    (cx + s * hw * 0.95, cy + hh * 0.15),
                    (cx + s * hw * 0.55, cy + hh * 0.98),
                    (cx - s * hw * 0.18, cy + hh * 0.78),
                    (cx + s * hw * 0.25, cy + hh * 0.05),
                    (cx - s * hw * 0.65, cy - hh * 0.35),
                ]
            else:
                # Flat medial longitudinal fissure edge + convex gyral lateral border
                pts = [
                    (cx - s * hw * 0.88, cy - hh * 0.92),
                    (cx + s * hw * 0.22, cy - hh * 0.98),
                    (cx + s * hw * 0.96, cy - hh * 0.38),
                    (cx + s * hw * 0.98, cy + hh * 0.38),
                    (cx + s * hw * 0.32, cy + hh * 0.98),
                    (cx - s * hw * 0.88, cy + hh * 0.90),
                ]
            return closed_smooth_poly(pts)
        add_bilateral(make_hemisphere_part, axis=axis)

    elif shape_type in ("arch_thick", "callosum_arch"):
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        # Classic corpus callosum: curved rostrum/genu anteriorly, arching trunk, bulbous splenium posteriorly
        d = (
            f"M {fmt(cx - hw)} {fmt(cy + hh * 0.68)} "
            f"C {fmt(cx - hw * 1.06)} {fmt(cy - hh * 1.25)} {fmt(cx + hw * 1.02)} {fmt(cy - hh * 1.25)} {fmt(cx + hw)} {fmt(cy + hh * 0.58)} "
            f"C {fmt(cx + hw * 0.96)} {fmt(cy + hh * 0.92)} {fmt(cx + hw * 0.66)} {fmt(cy + hh * 0.94)} {fmt(cx + hw * 0.62)} {fmt(cy + hh * 0.54)} "
            f"C {fmt(cx + hw * 0.54)} {fmt(cy - hh * 0.35)} {fmt(cx - hw * 0.58)} {fmt(cy - hh * 0.35)} {fmt(cx - hw * 0.68)} {fmt(cy + hh * 0.58)} "
            f"C {fmt(cx - hw * 0.72)} {fmt(cy + hh * 0.92)} {fmt(cx - hw * 0.96)} {fmt(cy + hh * 0.92)} {fmt(cx - hw)} {fmt(cy + hh * 0.68)} Z"
        )
        add_single(d, (cx - hw, cy - hh, w, h * 1.5), (cx, cy - hh * 0.2))

    elif shape_type == "bilat_v_band":
        _, axis, cy, offset, w, h = spec
        add_bilateral(
            lambda s: (
                f"M {fmt(axis + s * (offset + w * 0.6))} {fmt(cy - h * 0.5)} L {fmt(axis + s * offset)} {fmt(cy)} L {fmt(axis + s * (offset + w * 0.6))} {fmt(cy + h * 0.5)} L {fmt(axis + s * (offset + w))} {fmt(cy + h * 0.4)} L {fmt(axis + s * (offset + w * 0.4))} {fmt(cy)} L {fmt(axis + s * (offset + w))} {fmt(cy - h * 0.4)} Z",
                (min(axis + s * offset, axis + s * (offset + w)), cy - h * 0.5, w, h),
                (axis + s * (offset + w * 0.4), cy),
            ),
            axis=axis,
        )

    elif shape_type == "x_cross":
        _, cx, cy, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        d = f"M {fmt(cx - hw)} {fmt(cy - hh)} L {fmt(cx - hw * 0.4)} {fmt(cy - hh)} L {fmt(cx)} {fmt(cy - hh * 0.3)} L {fmt(cx + hw * 0.4)} {fmt(cy - hh)} L {fmt(cx + hw)} {fmt(cy - hh)} L {fmt(cx + hw * 0.35)} {fmt(cy)} L {fmt(cx + hw)} {fmt(cy + hh)} L {fmt(cx + hw * 0.4)} {fmt(cy + hh)} L {fmt(cx)} {fmt(cy + hh * 0.3)} L {fmt(cx - hw * 0.4)} {fmt(cy + hh)} L {fmt(cx - hw)} {fmt(cy + hh)} L {fmt(cx - hw * 0.35)} {fmt(cy)} Z"
        add_single(d, (cx - hw, cy - hh, w, h), (cx, cy))

    elif shape_type == "willis_ring":
        _, cx, cy, rx, ry = spec
        # Heptagonal arterial Circle of Willis (ACom, ACA, ICA, PCom, PCA)
        pts = [
            (cx, cy - ry),
            (cx + rx * 0.78, cy - ry * 0.52),
            (cx + rx * 0.96, cy + ry * 0.22),
            (cx + rx * 0.56, cy + ry * 0.88),
            (cx, cy + ry),
            (cx - rx * 0.56, cy + ry * 0.88),
            (cx - rx * 0.96, cy + ry * 0.22),
            (cx - rx * 0.78, cy - ry * 0.52),
        ]
        d, bb, anc = closed_smooth_poly(pts)
        add_single(d, bb, anc)

    elif shape_type == "bilat_trigeminal":
        _, axis, cy, off1, off2 = spec
        def make_trig(s):
            p1 = smooth_curve_path([(axis + s * off1, cy), (axis + s * off2, cy - 24)])[0]
            p2 = smooth_curve_path([(axis + s * off1, cy), (axis + s * (off2 + 6), cy)])[0]
            p3 = smooth_curve_path([(axis + s * off1, cy), (axis + s * off2, cy + 24)])[0]
            x_min = min(axis + s * off1, axis + s * (off2 + 6))
            return f"{p1} {p2} {p3}", (x_min - 4, cy - 28, abs(off2 - off1) + 14, 56), (axis + s * ((off1 + off2) * 0.5), cy)
        add_bilateral(make_trig, axis=axis)

    elif shape_type == "cauda_fan":
        _, cx, y0, y1, spread = spec
        paths = [smooth_curve_path([(cx, y0), (cx + dx * 0.5, (y0 + y1) * 0.5), (cx + dx, y1)])[0] for dx in (-spread, -spread * 0.5, 0, spread * 0.5, spread)]
        add_single(" ".join(paths), (cx - spread - 6, y0 - 4, spread * 2 + 12, y1 - y0 + 8), (cx, (y0 + y1) * 0.5))

    # --- ANATOMICALLY SCULPTED MUSCLE CONTOURS ---
    elif shape_type == "bilat_pec":
        _, axis, cy, offset, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        def make_pec(s):
            cx = axis + s * offset
            # Fan-shaped pectoralis major: broad medial sternoclavicular origin converging laterally to humeral insertion
            pts = [
                (cx - s * hw * 0.92, cy - hh * 0.96),   # clavicular head medial
                (cx + s * hw * 0.25, cy - hh * 0.98),   # clavicular border
                (cx + s * hw * 1.08, cy - hh * 0.30),   # humeral tendon insertion
                (cx + s * hw * 0.96, cy + hh * 0.14),   # anterior axillary fold
                (cx + s * hw * 0.34, cy + hh * 0.94),   # lower lateral pectoral sweep
                (cx - s * hw * 0.86, cy + hh * 0.96),   # sternocostal / abdominal medial border
                (cx - s * hw * 0.98, cy + hh * 0.04),   # sternal edge
            ]
            return closed_smooth_poly(pts)
        add_bilateral(make_pec, axis=axis)

    elif shape_type == "bilat_deltoid":
        _, axis, cy, offset, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        def make_deltoid(s):
            cx = axis + s * offset
            # Inverted-teardrop deltoid cap wrapping the glenohumeral joint down to deltoid tuberosity
            pts = [
                (cx - s * hw * 0.84, cy - hh * 0.76),   # clavicular/acromial origin
                (cx + s * hw * 0.28, cy - hh * 1.02),   # acromial dome
                (cx + s * hw * 0.98, cy - hh * 0.38),   # lateral shoulder sweep
                (cx + s * hw * 0.82, cy + hh * 0.34),
                (cx + s * hw * 0.16, cy + hh * 1.04),   # deltoid tuberosity apex
                (cx - s * hw * 0.42, cy + hh * 0.36),
                (cx - s * hw * 0.92, cy - hh * 0.20),
            ]
            return closed_smooth_poly(pts)
        add_bilateral(make_deltoid, axis=axis)

    elif shape_type == "bilat_glute":
        _, axis, cy, offset, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        def make_glute(s):
            cx = axis + s * offset
            # Sculpted oblique gluteus maximus contour
            pts = [
                (cx - s * hw * 0.88, cy - hh * 0.82),   # sacral/iliac origin
                (cx + s * hw * 0.26, cy - hh * 1.02),   # iliac crest sweep
                (cx + s * hw * 0.98, cy - hh * 0.32),   # greater trochanter lateral curve
                (cx + s * hw * 0.96, cy + hh * 0.56),   # IT band insertion
                (cx + s * hw * 0.24, cy + hh * 1.02),   # infragluteal fold
                (cx - s * hw * 0.84, cy + hh * 0.86),   # natal cleft inferior
                (cx - s * hw * 0.94, cy + hh * 0.02),
            ]
            return closed_smooth_poly(pts)
        add_bilateral(make_glute, axis=axis)

    elif shape_type == "bilat_calf":
        _, axis, cy, offset, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        def make_gastroc(s):
            cx = axis + s * offset
            # True twin-headed gastrocnemius silhouette: fuller/lower caput mediale + slightly higher caput laterale
            pts = [
                (cx - s * hw * 0.58, cy - hh * 0.96),   # medial head origin
                (cx - s * hw * 0.02, cy - hh * 0.66),   # popliteal cleft between heads!
                (cx + s * hw * 0.56, cy - hh * 0.92),   # lateral head origin
                (cx + s * hw * 0.98, cy - hh * 0.26),   # lateral head belly
                (cx + s * hw * 0.78, cy + hh * 0.40),   # lateral head lower curve
                (cx + s * hw * 0.16, cy + hh * 1.02),   # Achilles aponeurosis taper
                (cx - s * hw * 0.26, cy + hh * 1.02),
                (cx - s * hw * 0.88, cy + hh * 0.56),   # medial head fuller/lower curve
                (cx - s * hw * 0.98, cy - hh * 0.14),   # medial head belly
            ]
            return closed_smooth_poly(pts)
        add_bilateral(make_gastroc, axis=axis)

    elif shape_type == "bilat_abs":
        _, axis, cy, offset, w, h = spec
        hw, hh = w * 0.5, h * 0.5
        def make_rectus_abdominis(s):
            cx = axis + s * offset
            # Classic 4-segment rectus abdominis separated by tendinous intersections, tapering inferiorly to pubis
            paths = []
            seg_h = h * 0.21
            gap = h * 0.04
            y_start = cy - hh
            for i in range(4):
                sy = y_start + i * (seg_h + gap) + seg_h * 0.5
                taper = 1.0 - (0.34 if i == 3 else i * 0.06)
                sw = w * taper
                sh = seg_h * (1.28 if i == 3 else 1.0)
                paths.append(capsule_path(cx, sy, sw, sh))
            return " ".join(paths), (cx - hw, cy - hh, w, h), (cx, cy)
        add_bilateral(make_rectus_abdominis, axis=axis)

    elif shape_type in ("bilat_trapezius", "bilat_latissimus"):
        _, axis, cy, span, h = spec
        hh = h * 0.5
        def make_back(s):
            if shape_type == "bilat_trapezius":
                # Smooth sculpted trapezius (occiput -> acromion -> T12)
                pts = [
                    (axis + s * 4, cy - hh),
                    (axis + s * (span * 0.38), cy - hh * 0.62),
                    (axis + s * span, cy - hh * 0.14),
                    (axis + s * (span * 0.72), cy + hh * 0.22),
                    (axis + s * 4, cy + hh),
                ]
            else:
                # Sweeping latissimus dorsi fan from thoracolumbar fascia up into axilla
                pts = [
                    (axis + s * 8, cy - hh * 0.36),
                    (axis + s * (span * 0.72), cy - hh * 0.68),
                    (axis + s * (span + 16), cy - hh),
                    (axis + s * (span + 10), cy - hh * 0.12),
                    (axis + s * (span * 0.78), cy + hh * 0.68),
                    (axis + s * 8, cy + hh),
                ]
            return closed_smooth_poly(pts)
        add_bilateral(make_back, axis=axis)

    elif shape_type == "bilat_rib_muscles":
        _, axis, cy, off, h = spec
        def make_serratus(s):
            cx = axis + s * off
            # Serrated sawtooth digitations along lateral ribs
            paths = []
            count = 5
            for i in range(count):
                t = i / float(count - 1)
                py = cy - h * 0.44 + t * h * 0.88
                paths.append(
                    f"M {fmt(cx - s * 13)} {fmt(py - 4)} "
                    f"Q {fmt(cx)} {fmt(py - 1)} {fmt(cx + s * 13)} {fmt(py + 6)} "
                    f"L {fmt(cx + s * 11)} {fmt(py + 12)} "
                    f"Q {fmt(cx - s * 2)} {fmt(py + 5)} {fmt(cx - s * 13)} {fmt(py + 3)} Z"
                )
            return " ".join(paths), (cx - 14, cy - h * 0.5, 28, h + 10), (cx, cy)
        add_bilateral(make_serratus, axis=axis)

    else:
        raise ValueError(f"Unknown shape type: {shape_type} for {structure_id}")

    elements: List[Dict] = []
    for side_tag, d, bb, anc, fr in raw_items:
        el_id = f"{structure_id}_{side_tag}_{plate_id}"
        elements.append({
            "id": el_id,
            "structureId": structure_id,
            "side": side_tag,
            "kind": kind,
            "svgPath": d,
            "fillHex": fill_hex_out,
            "strokeHex": stroke_hex,
            "strokeWidth": stroke_w,
            "hitWidth": hit_w,
            "fillRule": fr,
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
        })
    return elements


def context_paths_for_plate(plate_id: str, region_id: str, perspective: str, viewbox: Tuple[int, int, int, int]) -> List[Dict]:
    """Subtle muted anatomical silhouette / framing context (never interactive)."""
    _, _, vw, vh = viewbox
    if region_id == "whole_body" and vh >= 800:
        if perspective == "lateral_left":
            body = (
                "M 200 26 C 234 26 244 68 232 106 L 222 138 C 246 164 252 246 242 336 "
                "C 254 388 256 446 238 504 L 234 612 C 240 666 238 724 228 764 L 236 806 "
                "L 172 808 L 186 764 L 184 612 L 176 472 C 166 404 168 320 174 234 "
                "C 170 184 176 144 184 126 L 174 104 C 162 70 168 26 200 26 Z"
            )
        else:
            # Refined proportional anatomical position silhouette (deltoid curve, tapered waist, thighs, calves, ankles)
            body = (
                "M 200 24 C 228 24 242 54 236 92 C 232 110 222 122 218 132 L 222 154 "
                "C 256 160 288 176 298 214 C 304 238 302 276 308 324 L 320 442 "
                "C 324 476 318 506 300 508 C 288 508 282 486 284 456 L 274 342 "
                "L 266 254 C 258 292 254 328 256 356 C 268 402 272 454 264 516 "
                "C 260 554 256 588 252 618 C 258 666 256 716 248 764 L 260 806 "
                "L 224 812 L 216 764 C 214 714 214 666 216 618 C 212 564 210 510 206 462 "
                "L 194 462 C 190 510 188 564 184 618 C 186 666 186 714 184 764 L 176 812 "
                "L 140 806 L 152 764 C 144 716 142 666 148 618 C 144 588 140 554 136 516 "
                "C 128 454 132 402 144 356 C 146 328 142 292 134 254 L 126 342 L 116 456 "
                "C 118 486 112 508 100 508 C 82 506 76 476 80 442 L 92 324 "
                "C 98 276 96 238 102 214 C 112 176 144 160 178 154 L 182 132 "
                "C 178 122 168 110 164 92 C 158 54 172 24 200 24 Z"
            )
        return [{
            "id": f"ctx_body_{plate_id}",
            "svgPath": body,
            "fillHex": "#94A3B8",
            "strokeHex": "#64748B",
            "strokeWidth": 1.5,
            "opacity": 0.13,
        }]
    elif region_id == "whole_body" and vh < 650:
        torso = (
            "M 200 68 C 228 68 232 100 222 130 C 266 146 296 176 294 232 "
            "L 282 368 C 288 424 282 484 256 538 L 144 538 C 118 484 112 424 118 368 "
            "L 106 232 C 104 176 134 146 178 130 C 168 100 172 68 200 68 Z"
        )
        return [{
            "id": f"ctx_torso_{plate_id}",
            "svgPath": torso,
            "fillHex": "#94A3B8",
            "strokeHex": "#64748B",
            "strokeWidth": 1.5,
            "opacity": 0.13,
        }]
    elif plate_id == "brain_lateral" or plate_id == "brain_sagittal":
        # True lateral cerebral + cerebellar silhouette
        brain_lat = (
            "M 46 226 C 42 126 112 58 214 58 C 304 58 358 118 356 208 "
            "C 356 254 334 288 308 302 C 312 340 280 374 238 368 "
            "C 214 364 198 346 190 326 L 182 376 L 154 374 L 158 312 "
            "C 104 306 50 282 46 226 Z"
        )
        return [{
            "id": f"ctx_brain_{plate_id}",
            "svgPath": brain_lat,
            "fillHex": "#94A3B8",
            "strokeHex": "#64748B",
            "strokeWidth": 1.5,
            "opacity": 0.12,
        }]
    elif plate_id.startswith("brain_") or plate_id in ("arteries_cerebral", "nerves_cranial"):
        # Axial/coronal ovoid cerebral hemisphere silhouette with midline cleft
        cx, cy = vw * 0.5, vh * 0.48
        rx, ry = vw * 0.42, vh * 0.42
        brain_oval = (
            f"M {fmt(cx)} {fmt(cy - ry * 0.92)} "
            f"C {fmt(cx + rx * 0.65)} {fmt(cy - ry * 1.04)} {fmt(cx + rx)} {fmt(cy - ry * 0.50)} {fmt(cx + rx)} {fmt(cy)} "
            f"C {fmt(cx + rx)} {fmt(cy + ry * 0.62)} {fmt(cx + rx * 0.62)} {fmt(cy + ry * 1.04)} {fmt(cx)} {fmt(cy + ry * 0.90)} "
            f"C {fmt(cx - rx * 0.62)} {fmt(cy + ry * 1.04)} {fmt(cx - rx)} {fmt(cy + ry * 0.62)} {fmt(cx - rx)} {fmt(cy)} "
            f"C {fmt(cx - rx)} {fmt(cy - ry * 0.50)} {fmt(cx - rx * 0.65)} {fmt(cy - ry * 1.04)} {fmt(cx)} {fmt(cy - ry * 0.92)} Z"
        )
        return [{
            "id": f"ctx_brain_{plate_id}",
            "svgPath": brain_oval,
            "fillHex": "#94A3B8",
            "strokeHex": "#64748B",
            "strokeWidth": 1.5,
            "opacity": 0.12,
        }]
    elif plate_id == "arteries_coronary":
        heart_bg = (
            "M 186 142 C 254 106 318 182 296 276 C 274 358 228 406 206 416 "
            "C 144 384 96 306 106 218 C 114 148 158 124 186 142 Z"
        )
        return [{
            "id": f"ctx_heart_{plate_id}",
            "svgPath": heart_bg,
            "fillHex": "#B83846",
            "strokeHex": "#6E1D27",
            "strokeWidth": 1.8,
            "opacity": 0.22,
        }]
    elif plate_id == "veins_portal":
        liver_bg = "M 64 214 C 60 132 146 116 214 146 C 178 192 124 226 64 214 Z"
        spleen_bg = ellipse_path(334, 268, 28, 40)
        return [
            {"id": "ctx_portal_liver", "svgPath": liver_bg, "fillHex": "#8C3B2B", "strokeHex": "#4F1E14", "strokeWidth": 1.5, "opacity": 0.18},
            {"id": "ctx_portal_spleen", "svgPath": spleen_bg, "fillHex": "#7A3554", "strokeHex": "#471B2F", "strokeWidth": 1.5, "opacity": 0.18},
        ]
    elif plate_id == "skeleton_hand_anterior":
        hand_bg = (
            "M 140 468 L 132 362 C 98 336 62 280 56 230 C 54 206 76 202 88 226 "
            "L 116 286 L 122 104 C 122 80 148 80 150 104 L 158 226 L 176 62 "
            "C 178 38 206 38 208 62 L 214 222 L 232 82 C 234 58 260 58 260 82 "
            "L 256 234 L 278 134 C 282 110 306 114 304 138 L 284 316 "
            "C 280 356 266 386 254 468 Z"
        )
        return [{
            "id": f"ctx_hand_{plate_id}",
            "svgPath": hand_bg,
            "fillHex": "#94A3B8",
            "strokeHex": "#64748B",
            "strokeWidth": 1.4,
            "opacity": 0.11,
        }]
    elif plate_id == "skeleton_foot_superior":
        foot_bg = (
            "M 152 528 C 126 496 112 426 114 334 C 116 242 96 154 114 78 "
            "C 122 46 158 46 168 78 L 174 118 C 184 62 214 56 220 92 "
            "C 234 72 258 78 260 112 C 276 96 296 110 292 144 "
            "C 306 144 314 170 302 206 C 288 286 284 378 266 468 "
            "C 256 516 228 538 194 538 C 174 538 162 534 152 528 Z"
        )
        return [{
            "id": f"ctx_foot_{plate_id}",
            "svgPath": foot_bg,
            "fillHex": "#94A3B8",
            "strokeHex": "#64748B",
            "strokeWidth": 1.4,
            "opacity": 0.11,
        }]
    else:
        frame = capsule_path(vw * 0.5, vh * 0.5, vw * 0.88, vh * 0.90)
        return [{
            "id": f"ctx_frame_{plate_id}",
            "svgPath": frame,
            "fillHex": "#94A3B8",
            "strokeHex": "#64748B",
            "strokeWidth": 1.1,
            "opacity": 0.07,
        }]
