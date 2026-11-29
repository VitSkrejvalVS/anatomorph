#!/usr/bin/env python3
"""High-detail medical-atlas vector geometry for Anatomorf's Muscular System (5 plates).

Replaces small disconnected ovals with sweeping, anatomically proportioned,
origin-to-insertion sculpted muscle silhouettes across all 5 views:
  - muscles_anterior_superficial
  - muscles_anterior_deep
  - muscles_posterior_superficial
  - muscles_posterior_deep
  - muscles_lateral
Adds subtle skeletal/fascial background context and striated muscle fiber
direction lines + pale ivory aponeuroses in foreground overlays.
"""

import math
from typing import Dict, List, Optional, Tuple

from vector_geometry import (
    bbox_of_pts,
    capsule_path,
    closed_smooth_poly,
    ellipse_path,
    fmt,
)

MUSCLE_CUSTOM_PLATE_IDS = {
    "muscles_anterior_superficial",
    "muscles_anterior_deep",
    "muscles_posterior_superficial",
    "muscles_posterior_deep",
    "muscles_lateral",
}

# Rich anatomical myology palette (distinct muscular tone variations for clear boundary readability)
M_PRIMARY = "#B84C3D"
M_DEEP = "#A33F32"
M_BRIGHT = "#C65A49"
M_WARM = "#B04637"
M_STROKE = "#612018"
TENDON_FILL = "#E8E1D3"
TENDON_STROKE = "#8A806E"
FIBER_STROKE = "#F6CFC5"

BODY_FRONT_BACK = (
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

BODY_LATERAL = (
    "M 200 26 C 234 26 244 68 232 106 L 222 138 C 246 164 252 246 242 336 "
    "C 254 388 256 446 238 504 L 234 612 C 240 666 238 724 228 764 L 236 806 "
    "L 172 808 L 186 764 L 184 612 L 176 472 C 166 404 168 320 174 234 "
    "C 170 184 176 144 184 126 L 174 104 C 162 70 168 26 200 26 Z"
)


def _ctx(
    cid: str,
    svg_path: str,
    fill_hex: Optional[str] = None,
    stroke_hex: Optional[str] = "#64748B",
    stroke_width: float = 1.2,
    opacity: float = 0.45,
    above: bool = True,
) -> Dict:
    return {
        "id": cid,
        "svgPath": svg_path,
        "fillHex": fill_hex,
        "strokeHex": stroke_hex,
        "strokeWidth": stroke_width,
        "opacity": opacity,
        "aboveElements": above,
    }


def _mirror(pts: List[Tuple[float, float]], cx: float = 200.0) -> List[Tuple[float, float]]:
    return [(2.0 * cx - x, y) for x, y in pts]


def _el(
    plate_id: str,
    structure_id: str,
    side: str,
    layer: str,
    svg_path: str,
    bb: Tuple[float, float, float, float],
    anc: Tuple[float, float],
    z_index: int,
    fill_hex: str = M_PRIMARY,
    stroke_hex: str = M_STROKE,
    stroke_width: float = 1.15,
    fill_rule: str = "non_zero",
    hit_priority: int = 12,
    opacity: float = 0.93,
) -> Dict:
    x, y, w, h = bb
    return {
        "id": f"{structure_id}_{side}_{plate_id}",
        "structureId": structure_id,
        "side": side,
        "kind": "filled_region",
        "svgPath": svg_path,
        "fillHex": fill_hex,
        "strokeHex": stroke_hex,
        "strokeWidth": stroke_width,
        "opacity": opacity,
        "zIndex": z_index,
        "layer": layer,
        "boundingBox": {"x": round(x, 1), "y": round(y, 1), "width": round(max(4.0, w), 1), "height": round(max(4.0, h), 1)},
        "labelAnchor": {"x": round(anc[0], 1), "y": round(anc[1], 1)},
        "hitPriority": hit_priority,
        "hitWidth": 0.0,
        "fillRule": fill_rule,
        "transform": None,
    }


def _add_bilat(
    els: List[Dict],
    plate_id: str,
    perspective: str,
    layer: str,
    structure_id: str,
    left_viewer_pts: List[Tuple[float, float]],
    z_index: int,
    fill_hex: str = M_PRIMARY,
    stroke_hex: str = M_STROKE,
    hit_priority: int = 12,
    anchor_override: Optional[Tuple[float, float]] = None,
) -> None:
    """Adds a bilateral pair from viewer-left points (x < 200) and mirrored viewer-right points.
    Anterior: viewer-left = patient's RIGHT, viewer-right = patient's LEFT.
    Posterior: viewer-left = patient's LEFT, viewer-right = patient's RIGHT."""
    pair = (
        ("right", left_viewer_pts),
        ("left", _mirror(left_viewer_pts)),
    ) if perspective == "anterior" else (
        ("left", left_viewer_pts),
        ("right", _mirror(left_viewer_pts)),
    )
    for idx, (side, pts) in enumerate(pair):
        d, bb, anc = closed_smooth_poly(pts)
        if anchor_override is not None:
            ax, ay = anchor_override
            anc = (ax, ay) if idx == 0 else (400.0 - ax, ay)
        els.append(_el(plate_id, structure_id, side, layer, d, bb, anc, z_index, fill_hex, stroke_hex, hit_priority=hit_priority))


def _belly_pts(
    x1: float, y1: float, x2: float, y2: float,
    w_mid: float, t_peak: float = 0.42, w_ends: float = 0.28, bulge_bias: float = 0.0
) -> List[Tuple[float, float]]:
    """Sculpted fusiform/pennate muscle belly from origin (x1,y1) to insertion (x2,y2)."""
    dx, dy = x2 - x1, y2 - y1
    L = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux

    def pt(t: float, lat: float) -> Tuple[float, float]:
        return (x1 + ux * t * L + nx * lat, y1 + uy * t * L + ny * lat)

    hw = w_mid * 0.5
    he = hw * w_ends
    b = hw * bulge_bias
    return [
        pt(0.00, 0.0),
        pt(0.08, -he),
        pt(t_peak * 0.65, -hw * 0.85 + b),
        pt(t_peak, -hw + b),
        pt(min(0.82, t_peak + 0.30), -hw * 0.72 + b * 0.6),
        pt(0.92, -he),
        pt(1.00, 0.0),
        pt(0.92, he),
        pt(min(0.82, t_peak + 0.30), hw * 0.72 + b * 0.6),
        pt(t_peak, hw + b),
        pt(t_peak * 0.65, hw * 0.85 + b),
        pt(0.08, he),
    ]


def _fiber_bundle(p1: Tuple[float, float], p2: Tuple[float, float], n: int = 3, spread: float = 5.0, mirror: bool = True) -> str:
    """Generates clean parallel/fanning muscle striation lines (stroke-only, fill_hex=None)."""
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    L = max(1.0, math.hypot(dx, dy))
    nx, ny = -dy / L, dx / L
    lines: List[str] = []
    for i in range(n):
        off = (i - (n - 1) * 0.5) * spread
        ax, ay = x1 + nx * off * 0.75, y1 + ny * off * 0.75
        bx, by = x2 + nx * off * 0.55, y2 + ny * off * 0.55
        mx, my = (ax + bx) * 0.5 + nx * off * 0.25, (ay + by) * 0.5 + ny * off * 0.25
        lines.append(f"M {fmt(ax)} {fmt(ay)} Q {fmt(mx)} {fmt(my)} {fmt(bx)} {fmt(by)}")
        if mirror:
            lines.append(f"M {fmt(400 - ax)} {fmt(ay)} Q {fmt(400 - mx)} {fmt(my)} {fmt(400 - bx)} {fmt(by)}")
    return " ".join(lines)


# ============================================================================
# 1. MUSCLES ANTERIOR SUPERFICIAL (31 structures / 60 elements)
# ============================================================================
def _build_anterior_superficial() -> Tuple[List[Dict], List[Dict]]:
    pid, persp, layer = "muscles_anterior_superficial", "anterior", "superficial"
    ctx: List[Dict] = []
    els: List[Dict] = []

    ctx.append(_ctx("ctx_body_musc_ant_sup", BODY_FRONT_BACK, "#94A3B8", "#64748B", 1.5, 0.13, above=False))

    # Subtle skeletal & aponeurotic background landmarks (clavicles, sternum, linea alba, iliac crests, patellae, shins)
    aponeurosis_bg = (
        capsule_path(200, 177, 112, 8) + " "      # clavicles
        + capsule_path(200, 214, 14, 62) + " "    # sternum
        + capsule_path(200, 326, 6, 134) + " "    # linea alba
        + ellipse_path(164, 598, 11, 13) + " " + ellipse_path(236, 598, 11, 13) + " "  # patellae
        + capsule_path(168, 690, 9, 128) + " " + capsule_path(232, 690, 9, 128)        # anterior tibial crests
    )
    ctx.append(_ctx("ctx_ant_sup_landmarks", aponeurosis_bg, TENDON_FILL, TENDON_STROKE, 0.9, 0.34, above=False))

    # --- HEAD & NECK ---
    # Occipitofrontalis (broad bilobed forehead frontalis sheet)
    front_pts = [(174, 48), (196, 44), (200, 52), (204, 44), (226, 48), (230, 64), (200, 66), (170, 64)]
    d, bb, anc = closed_smooth_poly(front_pts)
    els.append(_el(pid, "m_occipitofrontalis", "midline", layer, d, bb, (200, 55), 14, M_BRIGHT))

    # Orbicularis oculi (concentric eye sphincter rings)
    for side, ox in (("right", 186.0), ("left", 214.0)):
        d = f"{ellipse_path(ox, 74, 10.5, 6.8)} {ellipse_path(ox, 74, 5.2, 3.2)}"
        els.append(_el(pid, "m_orbicularis_oculi", side, layer, d, (ox - 11, 67, 22, 14), (ox, 74), 18, M_PRIMARY, fill_rule="even_odd", hit_priority=20))

    # Orbicularis oris (concentric mouth sphincter ring)
    oris_d = f"{ellipse_path(200, 100, 13.5, 7.0)} {ellipse_path(200, 100, 7.5, 2.2)}"
    els.append(_el(pid, "m_orbicularis_oris", "midline", layer, oris_d, (186, 93, 28, 14), (200, 100), 18, M_BRIGHT, fill_rule="even_odd", hit_priority=18))

    # Masseter (quadrilateral chewing muscle at jaw angle)
    _add_bilat(els, pid, persp, layer, "m_masseter", [(170, 86), (180, 88), (182, 108), (171, 106)], 15, M_DEEP, hit_priority=18)

    # Zygomaticus major (oblique cheek-to-mouth strap)
    _add_bilat(els, pid, persp, layer, "m_zygomaticus_major", [(175, 83), (180, 81), (192, 95), (188, 98)], 19, M_BRIGHT, hit_priority=20)

    # Trapezius (upper neck-to-acromion slope visible anteriorly)
    _add_bilat(els, pid, persp, layer, "m_trapezius", [(184, 136), (174, 152), (144, 166), (138, 174), (168, 172), (186, 154)], 10, M_DEEP)

    # Sternocleidomastoideus (prominent V-shaped neck strap from mastoid to manubrium/clavicle)
    _add_bilat(els, pid, persp, layer, "m_sternocleidomastoideus", [(174, 114), (181, 116), (197, 172), (190, 174), (178, 146)], 16, M_BRIGHT, hit_priority=18)

    # --- TORSO ---
    # Serratus anterior (finger-like sawtooth digitations along lateral ribs 5-9)
    _add_bilat(els, pid, persp, layer, "m_serratus_anterior", [
        (140, 236), (154, 240), (148, 250), (158, 256), (150, 266),
        (160, 274), (150, 286), (142, 294), (134, 278), (134, 252),
    ], 12, M_DEEP, hit_priority=16)

    # Pectoralis major (broad sweeping triangular fan from sternum + medial clavicle to humerus!)
    _add_bilat(els, pid, persp, layer, "m_pectoralis_major", [
        (196, 180), (170, 178), (144, 188), (122, 206), (124, 222),
        (146, 242), (172, 254), (196, 248), (196, 212),
    ], 16, M_PRIMARY, hit_priority=14)

    # Obliquus externus abdominis (sweeping flank sheet from lower ribs to iliac crest & inguinal line!)
    _add_bilat(els, pid, persp, layer, "m_obliquus_externus_abdominis", [
        (140, 264), (164, 274), (168, 336), (174, 386), (162, 404),
        (138, 392), (134, 346), (136, 296),
    ], 13, M_WARM, hit_priority=14)

    # Rectus abdominis (iconic 4-tiered segmented 6-pack columns flanking linea alba!)
    for side, sx in (("right", 182.0), ("left", 218.0)):
        segs = [
            capsule_path(sx, 274, 24, 24),
            capsule_path(sx, 304, 25, 25),
            capsule_path(sx, 334, 24, 25),
            f"M {fmt(sx - 11)} 352 L {fmt(sx + 11)} 352 L {fmt(sx + 7)} 406 L {fmt(sx - 7)} 406 Z",
        ]
        d = " ".join(segs)
        els.append(_el(pid, "m_rectus_abdominis", side, layer, d, (sx - 13, 260, 26, 148), (sx, 326), 17, M_BRIGHT, hit_priority=16))

    # Iliopsoas (deep hip flexor peeking in femoral triangle below inguinal crease)
    _add_bilat(els, pid, persp, layer, "m_iliopsoas", [(152, 408), (170, 416), (166, 444), (154, 442), (148, 422)], 12, M_DEEP, hit_priority=18)

    # --- UPPER LIMB ---
    # Deltoideus (sculpted triangular shoulder cap from lateral clavicle/acromion to mid-humerus!)
    _add_bilat(els, pid, persp, layer, "m_deltoideus", [
        (140, 174), (120, 178), (104, 198), (100, 224), (108, 252),
        (118, 250), (132, 224), (138, 196),
    ], 20, M_BRIGHT, hit_priority=16)

    # Biceps brachii (bulging double-headed anterior arm belly)
    _add_bilat(els, pid, persp, layer, "m_biceps_brachii", _belly_pts(126, 226, 114, 326, 24, 0.48, 0.34), 16, M_PRIMARY, hit_priority=15)

    # Brachioradialis (sweeping lateral forearm contour from distal humerus to radial styloid!)
    _add_bilat(els, pid, persp, layer, "m_brachioradialis", _belly_pts(108, 314, 90, 434, 16, 0.34, 0.25), 18, M_BRIGHT, hit_priority=16)

    # Pronator teres (oblique band crossing upper cubital fossa)
    _add_bilat(els, pid, persp, layer, "m_pronator_teres", [(124, 330), (130, 334), (112, 372), (104, 366)], 19, M_DEEP, hit_priority=18)

    # Anterior forearm flexors (contiguous sculpted triad tapering cleanly toward wrist!)
    _add_bilat(els, pid, persp, layer, "m_flexor_carpi_radialis", _belly_pts(122, 338, 102, 444, 11, 0.34, 0.22), 16, M_PRIMARY, hit_priority=17)
    _add_bilat(els, pid, persp, layer, "m_palmaris_longus", _belly_pts(126, 342, 110, 446, 7.5, 0.30, 0.18), 17, M_WARM, hit_priority=19)
    _add_bilat(els, pid, persp, layer, "m_flexor_carpi_ulnaris", _belly_pts(130, 344, 118, 446, 11, 0.36, 0.24), 15, M_DEEP, hit_priority=17)

    # Thenar eminence (thumb-base muscular pad on radial palm)
    _add_bilat(els, pid, persp, layer, "thenar", [(92, 456), (104, 458), (106, 480), (94, 488), (86, 474)], 18, M_BRIGHT, hit_priority=20)

    # --- LOWER LIMB ---
    # Tensor fasciae latae (anterolateral hip belly feeding IT band)
    _add_bilat(els, pid, persp, layer, "m_tensor_fasciae_latae", [(138, 404), (150, 412), (146, 476), (134, 472), (132, 432)], 15, M_WARM, hit_priority=16)

    # Vastus lateralis (massive bowed lateral thigh contour!)
    _add_bilat(els, pid, persp, layer, "m_vastus_lateralis", [
        (146, 442), (134, 466), (132, 514), (138, 560), (152, 590),
        (160, 586), (156, 536), (154, 478),
    ], 14, M_DEEP, hit_priority=14)

    # Rectus femoris (central bipennate feather-shaped anterior thigh!)
    _add_bilat(els, pid, persp, layer, "m_rectus_femoris", _belly_pts(154, 430, 164, 592, 23, 0.42, 0.32), 17, M_BRIGHT, hit_priority=15)

    # Vastus medialis (classic VMO teardrop flanking medial knee!)
    _add_bilat(els, pid, persp, layer, "m_vastus_medialis", [
        (170, 504), (182, 518), (186, 558), (180, 588), (168, 590), (166, 548),
    ], 16, M_PRIMARY, hit_priority=16)

    # Adductor longus (broad triangular medial groin muscle)
    _add_bilat(els, pid, persp, layer, "m_adductor_longus", [(188, 430), (170, 436), (174, 526), (186, 518), (192, 462)], 13, M_DEEP, hit_priority=16)

    # Gracilis (slender vertical inner-thigh strap from pubis to medial knee)
    _add_bilat(els, pid, persp, layer, "m_gracilis", _belly_pts(192, 444, 184, 598, 10, 0.34, 0.34), 14, M_WARM, hit_priority=17)

    # Sartorius (iconic oblique tailor's ribbon sweeping across entire thigh from ASIS to medial knee!)
    _add_bilat(els, pid, persp, layer, "m_sartorius", [
        (140, 408), (149, 412), (168, 482), (186, 578), (186, 604),
        (178, 604), (176, 574), (158, 488), (138, 418),
    ], 21, M_BRIGHT, hit_priority=19)

    # Anterior & lateral leg (contiguous shin trio!)
    _add_bilat(els, pid, persp, layer, "m_tibialis_anterior", _belly_pts(164, 616, 174, 756, 15, 0.34, 0.24), 17, M_BRIGHT, hit_priority=16)
    _add_bilat(els, pid, persp, layer, "m_extensor_digitorum_longus", _belly_pts(156, 622, 162, 758, 11, 0.38, 0.22), 15, M_PRIMARY, hit_priority=16)
    _add_bilat(els, pid, persp, layer, "m_fibularis_longus", _belly_pts(148, 620, 152, 756, 11, 0.32, 0.22), 14, M_DEEP, hit_priority=16)

    # Extensor digitorum brevis (dorsal foot muscular cushion)
    _add_bilat(els, pid, persp, layer, "m_extensor_digitorum_brevis", [(152, 778), (168, 778), (172, 796), (148, 794)], 16, M_BRIGHT, hit_priority=20)

    # Foreground fiber striations + rectus tendinous intersections + quad/patellar tendon highlight!
    fibers = " ".join([
        _fiber_bundle((192, 192), (128, 212), 4, 9.0),     # pectoralis major converging fan
        _fiber_bundle((122, 184), (112, 242), 3, 5.5),     # deltoid fibers
        _fiber_bundle((124, 242), (116, 314), 2, 5.0),     # biceps fibers
        _fiber_bundle((142, 290), (166, 376), 4, 8.0),     # external oblique diagonal
        _fiber_bundle((154, 448), (162, 578), 3, 5.5),     # rectus femoris
        _fiber_bundle((142, 474), (150, 574), 2, 5.0),     # vastus lateralis
        _fiber_bundle((162, 634), (170, 742), 2, 4.5),     # tibialis anterior
    ])
    ctx.append(_ctx("ctx_ant_sup_fibers", fibers, None, FIBER_STROKE, 0.85, 0.42, above=True))

    tendons = (
        "M 170 288 L 194 288 M 206 288 L 230 288 "   # rectus abdominis tendinous intersections
        "M 170 318 L 194 318 M 206 318 L 230 318 "
        "M 170 348 L 194 348 M 206 348 L 230 348 "
        "M 164 590 L 164 616 M 236 590 L 236 616"    # patellar ligaments
    )
    ctx.append(_ctx("ctx_ant_sup_tendons", tendons, None, TENDON_FILL, 2.0, 0.72, above=True))
    return ctx, els


# ============================================================================
# 2. MUSCLES ANTERIOR DEEP (19 structures / 37 elements)
# ============================================================================
def _build_anterior_deep() -> Tuple[List[Dict], List[Dict]]:
    pid, persp, layer = "muscles_anterior_deep", "anterior", "deep"
    ctx: List[Dict] = []
    els: List[Dict] = []

    ctx.append(_ctx("ctx_body_musc_ant_deep", BODY_FRONT_BACK, "#94A3B8", "#64748B", 1.5, 0.13, above=False))

    # Ghosted deep skeletal backdrop (ribcage, sternum, clavicles, lumbar spine, pelvis, femora, humeri, tibiae)
    ribs_bg = " ".join(
        f"M 192 {186 + i * 14} C 166 {184 + i * 14} 142 {194 + i * 14} 144 {204 + i * 14} "
        f"M 208 {186 + i * 14} C 234 {184 + i * 14} 258 {194 + i * 14} 256 {204 + i * 14}"
        for i in range(7)
    )
    bones_bg = (
        capsule_path(200, 218, 16, 76) + " "
        + capsule_path(200, 174, 134, 8) + " "
        + capsule_path(200, 342, 20, 96) + " "
        + ellipse_path(164, 412, 26, 30) + " " + ellipse_path(236, 412, 26, 30) + " "
        + capsule_path(120, 266, 11, 114) + " " + capsule_path(280, 266, 11, 114) + " "
        + capsule_path(162, 524, 13, 148) + " " + capsule_path(238, 524, 13, 148) + " "
        + capsule_path(168, 690, 11, 138) + " " + capsule_path(232, 690, 11, 138)
    )
    ctx.append(_ctx("ctx_ant_deep_skeleton", bones_bg, TENDON_FILL, TENDON_STROKE, 0.9, 0.30, above=False))
    ctx.append(_ctx("ctx_ant_deep_ribs", ribs_bg, None, TENDON_FILL, 3.2, 0.32, above=False))

    # Neck & thoracic deep muscles
    _add_bilat(els, pid, persp, layer, "m_sternohyoideus", [(191, 126), (197, 126), (198, 170), (191, 170)], 16, M_BRIGHT, hit_priority=18)
    _add_bilat(els, pid, persp, layer, "mm_scaleni", [(184, 124), (190, 126), (176, 170), (160, 172), (174, 142)], 14, M_PRIMARY, hit_priority=17)
    _add_bilat(els, pid, persp, layer, "m_subclavius", [(144, 176), (186, 180), (184, 188), (144, 184)], 18, M_BRIGHT, hit_priority=20)

    # Intercostales externi (slanted intercostal bands filling rib spaces)
    for side, sx in (("right", -1.0), ("left", 1.0)):
        bands = []
        for i in range(6):
            y = 192 + i * 13.5
            x0, x1 = 200 + sx * 16, 200 + sx * (50 + (i if i < 4 else 6 - i) * 2.5)
            bands.append(f"M {fmt(x0)} {fmt(y)} L {fmt(x1)} {fmt(y + 5)} L {fmt(x1)} {fmt(y + 12)} L {fmt(x0)} {fmt(y + 7)} Z")
        d = " ".join(bands)
        bb = (140, 190, 48, 86) if sx < 0 else (212, 190, 48, 86)
        els.append(_el(pid, "mm_intercostales_externi", side, layer, d, bb, (200 + sx * 36, 232), 11, M_DEEP, hit_priority=13))

    # Pectoralis minor (3-slip fan from ribs 3–5 converging upward to coracoid process!)
    _add_bilat(els, pid, persp, layer, "m_pectoralis_minor", [
        (140, 192), (146, 192), (176, 224), (172, 234), (160, 240), (148, 222),
    ], 17, M_BRIGHT, hit_priority=18)

    # Diaphragma (double-domed thoracic-abdominal partition, right dome slightly higher over liver!)
    dia_pts = [
        (140, 286), (146, 268), (168, 256), (190, 264), (200, 266),
        (214, 260), (236, 262), (254, 272), (260, 286), (234, 278),
        (200, 280), (166, 276),
    ]
    d, bb, anc = closed_smooth_poly(dia_pts)
    els.append(_el(pid, "diaphragma", "midline", layer, d, bb, (200, 270), 19, "#C85B4C", hit_priority=18))

    # Subscapularis (filling anterior costal surface of scapula)
    _add_bilat(els, pid, persp, layer, "m_subscapularis", [(138, 196), (154, 200), (152, 234), (134, 226), (130, 206)], 12, M_WARM, hit_priority=18)

    # Deep abdomen: Transversus abdominis (horizontal corset) + Obliquus internus (fanning upward/medially)
    _add_bilat(els, pid, persp, layer, "m_transversus_abdominis", [(194, 290), (166, 292), (164, 376), (194, 378)], 12, M_DEEP, hit_priority=14)
    _add_bilat(els, pid, persp, layer, "m_obliquus_internus_abdominis", [(140, 288), (166, 294), (164, 380), (138, 396), (134, 344)], 15, M_PRIMARY, hit_priority=15)

    # Deep posterior abdominal/pelvic wall: Psoas major + Iliacus (converging onto lesser trochanter!)
    _add_bilat(els, pid, persp, layer, "m_psoas_major", [(186, 306), (176, 308), (162, 412), (156, 444), (166, 446), (182, 384)], 18, M_BRIGHT, hit_priority=17)
    _add_bilat(els, pid, persp, layer, "m_iliacus", [(140, 382), (164, 386), (164, 434), (152, 438), (138, 414)], 16, M_WARM, hit_priority=17)

    # Deep upper limb
    _add_bilat(els, pid, persp, layer, "m_coracobrachialis", _belly_pts(138, 198, 126, 276, 12, 0.44, 0.30), 15, M_BRIGHT, hit_priority=17)
    _add_bilat(els, pid, persp, layer, "m_brachialis", _belly_pts(120, 256, 112, 336, 19, 0.52, 0.34), 16, M_PRIMARY, hit_priority=16)
    _add_bilat(els, pid, persp, layer, "m_flexor_digitorum_superficialis", _belly_pts(116, 344, 102, 452, 16, 0.36, 0.24), 15, M_PRIMARY, hit_priority=16)

    # Deep lower limb
    _add_bilat(els, pid, persp, layer, "m_pectineus", [(184, 434), (166, 438), (162, 464), (178, 462)], 17, M_BRIGHT, hit_priority=19)
    _add_bilat(els, pid, persp, layer, "m_vastus_intermedius", _belly_pts(156, 456, 164, 590, 24, 0.45, 0.32), 16, M_PRIMARY, hit_priority=15)
    _add_bilat(els, pid, persp, layer, "m_adductor_magnus", [(188, 446), (170, 462), (168, 578), (182, 574), (192, 496)], 14, M_DEEP, hit_priority=15)
    _add_bilat(els, pid, persp, layer, "m_extensor_hallucis_longus", _belly_pts(164, 652, 170, 766, 11, 0.40, 0.22), 16, M_BRIGHT, hit_priority=17)
    _add_bilat(els, pid, persp, layer, "m_fibularis_brevis", _belly_pts(152, 668, 154, 762, 10, 0.42, 0.24), 15, M_WARM, hit_priority=17)

    fibers = " ".join([
        _fiber_bundle((170, 306), (192, 306), 4, 18.0),   # transversus horizontal fibers
        _fiber_bundle((140, 378), (162, 314), 3, 10.0),   # internal oblique ascending fibers
        _fiber_bundle((180, 326), (162, 436), 2, 5.0),    # psoas fibers
        _fiber_bundle((156, 470), (162, 574), 3, 5.5),    # vastus intermedius
    ])
    ctx.append(_ctx("ctx_ant_deep_fibers", fibers, None, FIBER_STROKE, 0.85, 0.40, above=True))
    return ctx, els


# ============================================================================
# 3. MUSCLES POSTERIOR SUPERFICIAL (18 structures / 36 elements)
# ============================================================================
def _build_posterior_superficial() -> Tuple[List[Dict], List[Dict]]:
    pid, persp, layer = "muscles_posterior_superficial", "posterior", "superficial"
    ctx: List[Dict] = []
    els: List[Dict] = []

    ctx.append(_ctx("ctx_body_musc_post_sup", BODY_FRONT_BACK, "#94A3B8", "#64748B", 1.5, 0.13, above=False))

    # Iconic pale ivory thoracolumbar diamond fascia + nuchal ligament + scapular spine lines!
    fascia_bg = (
        "M 200 286 L 236 336 L 218 394 L 200 402 L 182 394 L 164 336 Z "  # thoracolumbar aponeurosis
        + capsule_path(200, 148, 5, 58)
    )
    ctx.append(_ctx("ctx_post_sup_fascia", fascia_bg, TENDON_FILL, TENDON_STROKE, 1.0, 0.65, above=False))

    # Trapezius (grand sweeping kite-shaped sheet from occiput & C7–T12 out to acromion/scapular spine!)
    _add_bilat(els, pid, persp, layer, "m_trapezius", [
        (198, 114), (186, 116), (176, 152), (138, 174), (134, 188),
        (158, 206), (178, 248), (198, 294),
    ], 18, M_BRIGHT, hit_priority=14)

    # Infraspinatus & Teres major peeking in posterior scapular triangle between trapezius, deltoid & latissimus!
    _add_bilat(els, pid, persp, layer, "m_infraspinatus", [(142, 198), (168, 206), (164, 232), (138, 224)], 14, M_PRIMARY, hit_priority=16)
    _add_bilat(els, pid, persp, layer, "m_teres_major", [(160, 230), (136, 224), (130, 240), (156, 248)], 15, M_DEEP, hit_priority=17)

    # Latissimus dorsi (broad sweeping triangular wing from thoracolumbar fascia & lower ribs to axilla!)
    _add_bilat(els, pid, persp, layer, "m_latissimus_dorsi", [
        (134, 240), (164, 250), (194, 294), (182, 344), (156, 374),
        (140, 358), (134, 304),
    ], 16, M_WARM, hit_priority=14)

    # Deltoideus (posterior shoulder cap wrapping spine of scapula to deltoid tuberosity)
    _add_bilat(els, pid, persp, layer, "m_deltoideus", [
        (140, 178), (118, 182), (102, 204), (102, 232), (112, 252),
        (124, 244), (138, 214),
    ], 20, M_BRIGHT, hit_priority=16)

    # Triceps brachii (broad horseshoe 3-headed posterior upper arm!)
    _add_bilat(els, pid, persp, layer, "m_triceps_brachii", _belly_pts(124, 226, 114, 330, 26, 0.44, 0.36), 16, M_PRIMARY, hit_priority=15)

    # Anconeus (small triangular elbow stabilizer)
    _add_bilat(els, pid, persp, layer, "m_anconeus", [(110, 326), (118, 328), (116, 348), (104, 342)], 19, M_DEEP, hit_priority=20)

    # Posterior forearm extensors (contiguous sculpted triad!)
    _add_bilat(els, pid, persp, layer, "m_extensor_carpi_radialis_longus", _belly_pts(104, 332, 92, 444, 11, 0.32, 0.24), 16, M_BRIGHT, hit_priority=17)
    _add_bilat(els, pid, persp, layer, "m_extensor_digitorum", _belly_pts(112, 338, 104, 448, 13, 0.36, 0.24), 17, M_PRIMARY, hit_priority=16)
    _add_bilat(els, pid, persp, layer, "m_extensor_carpi_ulnaris", _belly_pts(120, 342, 114, 450, 11, 0.36, 0.24), 15, M_DEEP, hit_priority=17)

    # Gluteus medius (upper lateral hip fan above gluteus maximus!)
    _add_bilat(els, pid, persp, layer, "m_gluteus_medius", [(144, 372), (176, 374), (168, 398), (138, 404), (134, 386)], 15, M_WARM, hit_priority=16)

    # Gluteus maximus (large, rounded oblique buttock mass sweeping from sacrum/iliac crest to femur/IT band!)
    _add_bilat(els, pid, persp, layer, "m_gluteus_maximus", [
        (196, 392), (172, 388), (140, 402), (132, 434), (140, 466),
        (174, 472), (196, 456),
    ], 18, M_PRIMARY, hit_priority=14)

    # Hamstrings: Biceps femoris (lateral posterior thigh) + Semitendinosus (medial posterior thigh)
    _add_bilat(els, pid, persp, layer, "m_biceps_femoris", _belly_pts(156, 462, 148, 600, 23, 0.42, 0.32), 16, M_BRIGHT, hit_priority=15)
    _add_bilat(els, pid, persp, layer, "m_semitendinosus", _belly_pts(178, 462, 180, 600, 21, 0.38, 0.26), 16, M_DEEP, hit_priority=15)

    # Calf: bilobed Gastrocnemius (medial & lateral heads!) + underlying Soleus + pale Achilles tendon + Plantar fascia!
    _add_bilat(els, pid, persp, layer, "m_gastrocnemius", [
        (154, 618), (164, 628), (174, 616), (184, 646), (182, 686),
        (168, 706), (164, 706), (148, 682), (146, 644),
    ], 18, M_BRIGHT, hit_priority=15)
    _add_bilat(els, pid, persp, layer, "m_soleus", [
        (148, 684), (182, 686), (178, 738), (166, 744), (154, 738),
    ], 14, M_DEEP, hit_priority=16)
    _add_bilat(els, pid, persp, layer, "tendo_calcaneus", [(160, 712), (172, 712), (170, 774), (162, 774)], 20, TENDON_FILL, TENDON_STROKE, hit_priority=19)
    _add_bilat(els, pid, persp, layer, "aponeurosis_plantaris", [(152, 782), (176, 782), (178, 804), (146, 804)], 18, TENDON_FILL, TENDON_STROKE, hit_priority=19)

    fibers = " ".join([
        _fiber_bundle((194, 144), (142, 182), 3, 7.0),    # upper trapezius
        _fiber_bundle((194, 246), (156, 198), 3, 9.0),    # lower trapezius
        _fiber_bundle((176, 336), (138, 246), 4, 8.5),    # latissimus dorsi
        _fiber_bundle((190, 412), (142, 444), 4, 9.5),    # gluteus maximus
        _fiber_bundle((156, 480), (150, 580), 2, 5.5),    # biceps femoris
        _fiber_bundle((176, 480), (178, 580), 2, 5.5),    # semitendinosus
        _fiber_bundle((156, 636), (164, 696), 2, 4.5),    # gastrocnemius lateral
        _fiber_bundle((174, 636), (168, 696), 2, 4.5),    # gastrocnemius medial
    ])
    ctx.append(_ctx("ctx_post_sup_fibers", fibers, None, FIBER_STROKE, 0.85, 0.42, above=True))
    return ctx, els


# ============================================================================
# 4. MUSCLES POSTERIOR DEEP (24 structures / 48 elements)
# ============================================================================
def _build_posterior_deep() -> Tuple[List[Dict], List[Dict]]:
    pid, persp, layer = "muscles_posterior_deep", "posterior", "deep"
    ctx: List[Dict] = []
    els: List[Dict] = []

    ctx.append(_ctx("ctx_body_musc_post_deep", BODY_FRONT_BACK, "#94A3B8", "#64748B", 1.5, 0.13, above=False))

    # Ghosted posterior skeletal landmarks (spine, scapulae, posterior ribs, sacrum/pelvis, femora/tibiae)
    scap_l = "M 136 184 L 172 192 L 164 246 L 140 226 Z"
    scap_r = "M 264 184 L 228 192 L 236 246 L 260 226 Z"
    bones_bg = (
        capsule_path(200, 268, 12, 260) + " "     # vertebral column
        + f"{scap_l} {scap_r} "                   # scapulae
        + "M 184 378 L 216 378 L 208 424 L 200 434 L 192 424 Z "  # sacrum
        + ellipse_path(160, 404, 24, 28) + " " + ellipse_path(240, 404, 24, 28) + " "  # ilia
        + capsule_path(162, 526, 13, 146) + " " + capsule_path(238, 526, 13, 146) + " "
        + capsule_path(166, 692, 11, 138) + " " + capsule_path(234, 692, 11, 138)
    )
    ctx.append(_ctx("ctx_post_deep_skeleton", bones_bg, TENDON_FILL, TENDON_STROKE, 0.9, 0.30, above=False))

    # Neck & upper back deep
    _add_bilat(els, pid, persp, layer, "m_splenius_capitis", [(180, 114), (190, 116), (196, 166), (188, 168), (176, 134)], 15, M_BRIGHT, hit_priority=17)
    _add_bilat(els, pid, persp, layer, "m_levator_scapulae", [(178, 132), (186, 134), (172, 184), (160, 184)], 16, M_WARM, hit_priority=17)
    _add_bilat(els, pid, persp, layer, "m_rhomboideus_minor", [(194, 176), (194, 190), (166, 200), (168, 186)], 17, M_BRIGHT, hit_priority=18)
    _add_bilat(els, pid, persp, layer, "m_rhomboideus_major", [(194, 194), (194, 236), (162, 246), (166, 204)], 16, M_PRIMARY, hit_priority=16)

    # Rotator cuff triad on posterior scapula!
    _add_bilat(els, pid, persp, layer, "m_supraspinatus", [(168, 182), (138, 184), (136, 196), (168, 196)], 18, M_BRIGHT, hit_priority=18)
    _add_bilat(els, pid, persp, layer, "m_infraspinatus", [(166, 202), (138, 200), (138, 224), (162, 234)], 17, M_PRIMARY, hit_priority=17)
    _add_bilat(els, pid, persp, layer, "m_teres_minor", [(158, 230), (134, 222), (132, 234), (154, 242)], 18, M_DEEP, hit_priority=19)

    # Intercostales interni (posterior rib spaces)
    for side, sx in (("left", -1.0), ("right", 1.0)):
        bands = []
        for i in range(5):
            y = 226 + i * 13.0
            x0, x1 = 200 + sx * 22, 200 + sx * 54
            bands.append(f"M {fmt(x0)} {fmt(y + 4)} L {fmt(x1)} {fmt(y)} L {fmt(x1)} {fmt(y + 7)} L {fmt(x0)} {fmt(y + 11)} Z")
        bb = (144, 224, 36, 72) if sx < 0 else (220, 224, 36, 72)
        els.append(_el(pid, "mm_intercostales_interni", side, layer, " ".join(bands), bb, (200 + sx * 38, 256), 10, M_DEEP, hit_priority=13))

    # Paraspinal & lumbar deep
    _add_bilat(els, pid, persp, layer, "m_erector_spinae", [(180, 196), (192, 196), (190, 386), (176, 384)], 14, M_PRIMARY, hit_priority=14)
    _add_bilat(els, pid, persp, layer, "m_multifidus", [(191, 304), (198, 304), (197, 396), (189, 394)], 17, M_BRIGHT, hit_priority=18)
    _add_bilat(els, pid, persp, layer, "m_serratus_posterior_inferior", [(192, 300), (192, 326), (146, 306), (148, 286)], 18, M_WARM, hit_priority=17)
    _add_bilat(els, pid, persp, layer, "m_quadratus_lumborum", [(176, 314), (154, 316), (150, 372), (178, 374)], 13, M_DEEP, hit_priority=16)

    # Forearm supinator
    _add_bilat(els, pid, persp, layer, "m_supinator", [(110, 342), (120, 346), (116, 374), (104, 368)], 16, M_BRIGHT, hit_priority=19)

    # Deep gluteal & rotator region
    _add_bilat(els, pid, persp, layer, "m_gluteus_medius", [(140, 372), (178, 374), (174, 404), (138, 412), (132, 390)], 14, M_PRIMARY, hit_priority=15)
    _add_bilat(els, pid, persp, layer, "m_gluteus_minimus", [(144, 394), (170, 396), (166, 422), (140, 422)], 17, M_BRIGHT, hit_priority=18)
    _add_bilat(els, pid, persp, layer, "m_piriformis", [(186, 408), (186, 424), (146, 434), (146, 422)], 19, "#D0604E", hit_priority=20)

    # Deep posterior thigh & popliteal
    _add_bilat(els, pid, persp, layer, "m_adductor_magnus", [(190, 444), (172, 456), (170, 582), (184, 578), (192, 494)], 14, M_DEEP, hit_priority=15)
    _add_bilat(els, pid, persp, layer, "m_semimembranosus", _belly_pts(172, 458, 176, 600, 19, 0.56, 0.28), 16, M_PRIMARY, hit_priority=15)
    _add_bilat(els, pid, persp, layer, "m_popliteus", [(154, 594), (162, 592), (180, 622), (172, 626)], 19, M_BRIGHT, hit_priority=20)
    _add_bilat(els, pid, persp, layer, "m_plantaris", _belly_pts(154, 598, 166, 646, 8, 0.35, 0.25), 18, M_WARM, hit_priority=20)

    # Deep posterior leg
    _add_bilat(els, pid, persp, layer, "m_soleus", _belly_pts(164, 628, 166, 754, 28, 0.38, 0.30), 13, M_WARM, hit_priority=13)
    _add_bilat(els, pid, persp, layer, "m_tibialis_posterior", _belly_pts(166, 640, 174, 756, 12, 0.40, 0.22), 16, M_BRIGHT, hit_priority=17)
    _add_bilat(els, pid, persp, layer, "m_flexor_digitorum_longus", _belly_pts(176, 650, 180, 760, 10, 0.42, 0.22), 17, M_DEEP, hit_priority=17)
    _add_bilat(els, pid, persp, layer, "m_flexor_hallucis_longus", _belly_pts(154, 654, 162, 762, 11, 0.44, 0.22), 17, M_PRIMARY, hit_priority=17)

    fibers = " ".join([
        _fiber_bundle((192, 204), (166, 224), 3, 8.0),    # rhomboid major
        _fiber_bundle((184, 214), (182, 376), 2, 5.0),    # erector spinae vertical
        _fiber_bundle((174, 384), (144, 412), 3, 6.0),    # gluteus medius fan
        _fiber_bundle((164, 646), (166, 740), 3, 6.0),    # soleus
    ])
    ctx.append(_ctx("ctx_post_deep_fibers", fibers, None, FIBER_STROKE, 0.85, 0.40, above=True))
    return ctx, els


# ============================================================================
# 5. MUSCLES LATERAL (22 structures / 22 elements — left profile facing left)
# ============================================================================
def _build_lateral() -> Tuple[List[Dict], List[Dict]]:
    pid, layer = "muscles_lateral", "superficial"
    ctx: List[Dict] = []
    els: List[Dict] = []

    ctx.append(_ctx("ctx_body_musc_lat", BODY_LATERAL, "#94A3B8", "#64748B", 1.5, 0.13, above=False))

    # Helper to add single left-side lateral polygon
    def add_lat(sid: str, pts: List[Tuple[float, float]], zi: int, fill: str = M_PRIMARY, stroke: str = M_STROKE, hp: int = 14) -> None:
        d, bb, anc = closed_smooth_poly(pts)
        els.append(_el(pid, sid, "left", layer, d, bb, anc, zi, fill, stroke, hit_priority=hp))

    # Head & neck
    add_lat("m_temporalis", [(190, 56), (218, 52), (232, 68), (222, 86), (196, 86), (188, 72)], 14, M_PRIMARY)
    add_lat("m_masseter", [(184, 86), (202, 86), (204, 108), (186, 110)], 16, M_BRIGHT)
    add_lat("platysma", [(178, 116), (192, 118), (190, 166), (174, 164)], 13, M_WARM)
    add_lat("m_sternocleidomastoideus", [(212, 108), (222, 112), (196, 170), (186, 166)], 18, M_BRIGHT, hp=17)

    # Trunk
    add_lat("m_serratus_anterior", [(182, 224), (208, 232), (202, 246), (212, 254), (202, 266), (210, 278), (198, 294), (178, 278)], 14, M_BRIGHT, hp=16)
    add_lat("m_latissimus_dorsi", [(212, 228), (238, 234), (242, 304), (226, 356), (208, 330), (208, 268)], 15, M_DEEP)
    add_lat("m_obliquus_externus_abdominis", [(178, 286), (212, 296), (216, 374), (198, 392), (174, 372), (172, 324)], 16, M_PRIMARY)

    # Arm (overlying lateral thorax)
    add_lat("m_deltoideus", [(186, 172), (222, 172), (232, 204), (214, 244), (198, 244), (182, 210)], 22, M_BRIGHT, hp=16)
    add_lat("m_biceps_brachii", _belly_pts(194, 238, 190, 326, 20, 0.48, 0.34), 19, M_PRIMARY, hp=16)
    add_lat("m_brachialis", _belly_pts(200, 276, 196, 336, 14, 0.52, 0.34), 20, M_DEEP, hp=18)
    add_lat("m_triceps_brachii", _belly_pts(218, 238, 214, 332, 22, 0.42, 0.32), 19, M_WARM, hp=16)
    add_lat("m_brachioradialis", _belly_pts(198, 326, 188, 424, 16, 0.36, 0.28), 20, M_BRIGHT, hp=17)

    # Hip & thigh
    add_lat("m_gluteus_medius", [(188, 368), (226, 366), (230, 404), (194, 412), (184, 392)], 15, M_WARM)
    add_lat("m_gluteus_maximus", [(212, 396), (244, 402), (250, 444), (236, 482), (208, 474), (206, 434)], 17, M_PRIMARY)
    add_lat("m_tensor_fasciae_latae", [(178, 396), (196, 400), (198, 472), (180, 466), (174, 430)], 18, M_BRIGHT, hp=17)
    add_lat("m_quadriceps_femoris", [(178, 462), (196, 466), (198, 594), (186, 596), (174, 540), (172, 492)], 15, M_PRIMARY)
    add_lat("m_biceps_femoris", [(210, 474), (234, 480), (232, 544), (222, 602), (208, 598), (206, 534)], 15, M_DEEP)
    # Iconic pale ivory iliotibial band running down center of lateral thigh!
    add_lat("tractus_iliotibialis", [(194, 456), (208, 456), (208, 608), (196, 608)], 21, TENDON_FILL, TENDON_STROKE, hp=18)

    # Lower leg
    add_lat("m_tibialis_anterior", _belly_pts(188, 622, 186, 756, 15, 0.36, 0.24), 16, M_BRIGHT, hp=16)
    add_lat("m_fibularis_longus", _belly_pts(204, 622, 204, 758, 14, 0.34, 0.24), 17, M_PRIMARY, hp=16)
    add_lat("m_gastrocnemius", [(212, 616), (232, 626), (238, 672), (226, 718), (212, 712), (208, 662)], 17, M_DEEP, hp=15)
    add_lat("tendo_calcaneus", [(216, 712), (226, 714), (224, 782), (214, 782)], 20, TENDON_FILL, TENDON_STROKE, hp=19)

    fibers = " ".join([
        _fiber_bundle((204, 180), (206, 236), 3, 7.0, mirror=False),
        _fiber_bundle((224, 410), (234, 468), 3, 7.0, mirror=False),
        _fiber_bundle((184, 480), (188, 582), 2, 5.0, mirror=False),
        _fiber_bundle((220, 492), (218, 588), 2, 5.0, mirror=False),
        _fiber_bundle((222, 632), (222, 704), 2, 5.5, mirror=False),
    ])
    ctx.append(_ctx("ctx_lat_fibers", fibers, None, FIBER_STROKE, 0.85, 0.42, above=True))
    return ctx, els


def build_muscle_plate_data(plate_id: str) -> Tuple[List[Dict], List[Dict]]:
    if plate_id == "muscles_anterior_superficial":
        return _build_anterior_superficial()
    if plate_id == "muscles_anterior_deep":
        return _build_anterior_deep()
    if plate_id == "muscles_posterior_superficial":
        return _build_posterior_superficial()
    if plate_id == "muscles_posterior_deep":
        return _build_posterior_deep()
    if plate_id == "muscles_lateral":
        return _build_lateral()
    raise ValueError(f"Unsupported custom muscle plate: {plate_id}")
