#!/usr/bin/env python3
"""High-detail medical-atlas vector geometry for Anatomorf's Internal Organs (5 non-heart plates).

Upgrades:
  - organs_anterior_male
  - organs_anterior_female
  - organs_posterior
  - organs_kidney_section
  - organs_digestive_section
(The 6 heart views are built by heart_atlas_geometry.py.)

Replaces blocky rectangles, detached colon corners, and lollipop renal pelvis
with anatomically continuous visceral organs, lobar lung fissures, tracheal C-rings,
coronary/great-vessel cardiac hints, haustrated colon, coiled small bowel loops,
radial medullary pyramids + calyceal renal pelvis, and renal hilum vasculature.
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

ORGANS_CUSTOM_PLATE_IDS = {
    "organs_anterior_male",
    "organs_anterior_female",
    "organs_posterior",
    "organs_kidney_section",
    "organs_digestive_section",
}

TORSO_SILHOUETTE = (
    "M 200 68 C 228 68 232 100 222 130 C 266 146 296 176 294 232 "
    "L 282 368 C 288 424 282 484 256 538 L 144 538 C 118 484 112 424 118 368 "
    "L 106 232 C 104 176 134 146 178 130 C 168 100 172 68 200 68 Z"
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


def _el(
    plate_id: str,
    structure_id: str,
    side: str,
    layer: str,
    svg_path: str,
    bb: Tuple[float, float, float, float],
    anc: Tuple[float, float],
    z_index: int,
    fill_hex: Optional[str],
    stroke_hex: str,
    stroke_width: float = 1.35,
    kind: str = "filled_region",
    fill_rule: str = "non_zero",
    hit_priority: int = 12,
    opacity: float = 0.94,
) -> Dict:
    x, y, w, h = bb
    return {
        "id": f"{structure_id}_{side}_{plate_id}",
        "structureId": structure_id,
        "side": side,
        "kind": kind,
        "svgPath": svg_path,
        "fillHex": None if kind != "filled_region" else fill_hex,
        "strokeHex": stroke_hex,
        "strokeWidth": stroke_width,
        "opacity": opacity,
        "zIndex": z_index,
        "layer": layer,
        "boundingBox": {"x": round(x, 1), "y": round(y, 1), "width": round(max(4.0, w), 1), "height": round(max(4.0, h), 1)},
        "labelAnchor": {"x": round(anc[0], 1), "y": round(anc[1], 1)},
        "hitPriority": hit_priority,
        "hitWidth": 16.0 if kind != "filled_region" else 0.0,
        "fillRule": fill_rule,
        "transform": None,
    }


def _haustrated_tube(
    pts: List[Tuple[float, float]],
    half_w: float,
    lobes: int = 6,
    bulge: float = 0.24,
) -> Tuple[str, Tuple[float, float, float, float], Tuple[float, float]]:
    """Builds a scalloped haustrated colon segment following a curved centerline."""
    # Sample dense centerline
    dense: List[Tuple[float, float]] = []
    segs = len(pts) - 1
    samples_per = max(4, (lobes * 4) // max(1, segs))
    for i in range(segs):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        for s in range(samples_per):
            t = s / samples_per
            dense.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    dense.append(pts[-1])

    left_side: List[Tuple[float, float]] = []
    right_side: List[Tuple[float, float]] = []
    total = len(dense) - 1
    for i, (x, y) in enumerate(dense):
        p_prev = dense[max(0, i - 1)]
        p_next = dense[min(total, i + 1)]
        dx, dy = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
        L = max(1.0, math.hypot(dx, dy))
        nx, ny = -dy / L, dx / L
        t = i / max(1, total)
        scallop = 1.0 + bulge * abs(math.sin(t * lobes * math.pi))
        if i == 0 or i == total:
            scallop = 0.78
        w = half_w * scallop
        left_side.append((x + nx * w, y + ny * w))
        right_side.append((x - nx * w, y - ny * w))

    poly = left_side + list(reversed(right_side))
    return closed_smooth_poly(poly)


def _bowel_coils_mass(
    cx: float, cy: float, w: float, h: float, rows: int = 3, seed_phase: float = 0.0
) -> Tuple[str, str, Tuple[float, float, float, float], Tuple[float, float]]:
    """Returns (outer sculpted mass SVG, internal serpentine fold lines SVG, bbox, anchor)."""
    hw, hh = w * 0.5, h * 0.5
    pts: List[Tuple[float, float]] = []
    # Scalloped organic intestinal loop perimeter
    n_perim = 18
    for i in range(n_perim):
        ang = i * (2.0 * math.pi / n_perim)
        lob = 1.0 + 0.08 * math.sin(ang * 6.0 + seed_phase)
        pts.append((cx + math.cos(ang) * hw * lob, cy + math.sin(ang) * hh * lob))
    d, bb, anc = closed_smooth_poly(pts)

    # Internal continuous serpentine coil lines!
    lines: List[str] = []
    for r in range(rows):
        ry = cy - hh * 0.62 + r * (h * 0.62 / max(1, rows - 1))
        x0, x1 = cx - hw * 0.76, cx + hw * 0.76
        mid1 = cx - hw * 0.28
        mid2 = cx + hw * 0.28
        amp = 4.8 if (r % 2 == 0) else -4.8
        lines.append(
            f"M {fmt(x0)} {fmt(ry)} Q {fmt(mid1)} {fmt(ry - amp)} {fmt(cx)} {fmt(ry)} "
            f"Q {fmt(mid2)} {fmt(ry + amp)} {fmt(x1)} {fmt(ry)}"
        )
        # U-turn loop connector at alternating ends
        if r < rows - 1:
            ny = cy - hh * 0.62 + (r + 1) * (h * 0.62 / max(1, rows - 1))
            if r % 2 == 0:
                lines.append(f"M {fmt(x1)} {fmt(ry)} Q {fmt(x1 + 7)} {fmt((ry + ny) * 0.5)} {fmt(x1)} {fmt(ny)}")
            else:
                lines.append(f"M {fmt(x0)} {fmt(ry)} Q {fmt(x0 - 7)} {fmt((ry + ny) * 0.5)} {fmt(x0)} {fmt(ny)}")
    return d, " ".join(lines), bb, anc


def _lung_right_pts(cx: float, cy: float, w: float, h: float) -> List[Tuple[float, float]]:
    """Patient's RIGHT lung (viewer LEFT on anterior view): broader, shorter over liver dome."""
    hw, hh = w * 0.5, h * 0.5
    return [
        (cx + hw * 0.34, cy - hh * 0.98),   # apex
        (cx + hw * 0.78, cy - hh * 0.62),   # medial upper border
        (cx + hw * 0.90, cy - hh * 0.04),   # hilum recess
        (cx + hw * 0.86, cy + hh * 0.66),   # medial lower border
        (cx + hw * 0.44, cy + hh * 0.86),   # diaphragmatic dome medial
        (cx - hw * 0.32, cy + hh * 0.80),   # diaphragmatic arch
        (cx - hw * 0.96, cy + hh * 0.98),   # sharp costodiaphragmatic recess!
        (cx - hw * 1.00, cy + hh * 0.22),   # lateral costal surface
        (cx - hw * 0.72, cy - hh * 0.52),   # upper lateral curve
        (cx - hw * 0.14, cy - hh * 0.94),
    ]


def _lung_left_pts(cx: float, cy: float, w: float, h: float) -> List[Tuple[float, float]]:
    """Patient's LEFT lung (viewer RIGHT on anterior view): authentic cardiac notch + lingula!"""
    hw, hh = w * 0.5, h * 0.5
    return [
        (cx - hw * 0.34, cy - hh * 0.98),   # apex
        (cx + hw * 0.14, cy - hh * 0.94),
        (cx + hw * 0.72, cy - hh * 0.52),
        (cx + hw * 1.00, cy + hh * 0.22),
        (cx + hw * 0.96, cy + hh * 0.98),   # sharp lateral costodiaphragmatic angle
        (cx + hw * 0.24, cy + hh * 0.84),   # diaphragmatic base
        (cx - hw * 0.36, cy + hh * 0.86),   # lingula tip!
        (cx - hw * 0.18, cy + hh * 0.50),   # deep cardiac notch!
        (cx - hw * 0.42, cy + hh * 0.08),   # upper cardiac notch
        (cx - hw * 0.82, cy - hh * 0.26),   # mediastinal border
        (cx - hw * 0.76, cy - hh * 0.68),
    ]


# ============================================================================
# 1 & 2. ORGANS ANTERIOR MALE & FEMALE — 400 x 580
# ============================================================================
def _build_organs_anterior(sex: str) -> Tuple[List[Dict], List[Dict]]:
    pid = "organs_anterior_male" if sex == "male" else "organs_anterior_female"
    layer = "external"
    ctx: List[Dict] = []
    els: List[Dict] = []

    ctx.append(_ctx(f"ctx_torso_{pid}", TORSO_SILHOUETTE, "#94A3B8", "#64748B", 1.5, 0.13, above=False))

    # Subtle ghosted thoracic ribcage + clavicles + pelvic brim context
    ribs_bg = " ".join(
        f"M 192 {168 + i * 16} C 154 {166 + i * 16} 124 {180 + i * 16} 128 {194 + i * 16} "
        f"M 208 {168 + i * 16} C 246 {166 + i * 16} 276 {180 + i * 16} 272 {194 + i * 16}"
        for i in range(6)
    )
    pelvis_bg = "M 134 416 Q 152 478 200 488 Q 248 478 266 416"
    ctx.append(_ctx(f"ctx_ribs_{pid}", f"{ribs_bg} {pelvis_bg}", None, "#CBD5E1", 2.0, 0.14, above=False))

    # --- NECK & THORAX ---
    # Larynx (shield-shaped thyroid cartilage with laryngeal notch + cricoid ring)
    lar_pts = [(190, 102), (200, 106), (210, 102), (211, 118), (206, 124), (194, 124), (189, 118)]
    d, bb, anc = closed_smooth_poly(lar_pts)
    els.append(_el(pid, "larynx", "midline", layer, d, bb, anc, 14, "#BCCAD6", "#5E7284", hit_priority=18))

    # Trachea (cylindrical tube extending to carina T4)
    tr_d = capsule_path(200, 150, 14, 56)
    els.append(_el(pid, "trachea", "midline", layer, tr_d, (193, 122, 14, 56), (200, 150), 12, "#B4C6D4", "#5E7284", hit_priority=16))

    # Thyroid gland (classic H/butterfly two lateral lobes + central isthmus hugging upper trachea)
    thy_pts = [
        (184, 122), (194, 130), (200, 132), (206, 130), (216, 122),
        (220, 136), (212, 146), (204, 140), (196, 140), (188, 146), (180, 136),
    ]
    d, bb, anc = closed_smooth_poly(thy_pts)
    els.append(_el(pid, "glandula_thyroidea", "midline", layer, d, bb, (200, 134), 18, "#CE6D6B", "#783534", hit_priority=20))

    # Bronchi (bifurcating primary + lobar bronchial tree entering each hilum!)
    br_r = "M 200 174 L 178 188 L 166 184 M 178 188 L 166 198"
    br_l = "M 200 174 L 224 190 L 236 184 M 224 190 L 236 202"
    els.append(_el(pid, "bronchi", "right", layer, br_r, (164, 172, 38, 28), (178, 188), 13, None, "#7FA1BA", 4.0, kind="vessel_stroke", hit_priority=18))
    els.append(_el(pid, "bronchi", "left", layer, br_l, (198, 172, 40, 32), (224, 190), 13, None, "#7FA1BA", 4.0, kind="vessel_stroke", hit_priority=18))

    # Lungs (right trilobed + left bilobed with deep cardiac notch!)
    lr_d, lr_bb, lr_anc = closed_smooth_poly(_lung_right_pts(154, 206, 56, 102))
    ll_d, ll_bb, ll_anc = closed_smooth_poly(_lung_left_pts(246, 206, 54, 100))
    els.append(_el(pid, "pulmo_dexter", "right", layer, lr_d, lr_bb, (152, 206), 11, "#DC9297", "#8A4A50", hit_priority=11))
    els.append(_el(pid, "pulmo_sinister", "left", layer, ll_d, ll_bb, (248, 206), 11, "#DC9297", "#8A4A50", hit_priority=11))

    # Thymus (lobulated bilobed anterior mediastinal organ superior to heart)
    thy_m_pts = [(191, 162), (200, 168), (209, 162), (213, 176), (206, 186), (200, 180), (194, 186), (187, 176)]
    d, bb, anc = closed_smooth_poly(thy_m_pts)
    els.append(_el(pid, "thymus", "midline", layer, d, bb, (200, 174), 19, "#9BC286", "#4E6F3D", hit_priority=20))

    # Heart (anatomically tilted oblique cardiac silhouette nestled into left cardiac notch!)
    heart_pts = [
        (194, 196), (214, 194), (228, 208), (236, 232), (228, 254),
        (216, 258), (196, 250), (184, 234), (184, 212),
    ]
    d, bb, anc = closed_smooth_poly(heart_pts)
    els.append(_el(pid, "cor", "midline", layer, d, bb, (210, 228), 16, "#BA3B48", "#6B1B24", hit_priority=16))

    # Diaphragm (double-domed musculotendinous arch, right dome higher over liver!)
    dia_pts = [
        (126, 272), (144, 254), (174, 252), (200, 260), (228, 256),
        (258, 260), (274, 274), (254, 270), (200, 272), (146, 268),
    ]
    d, bb, anc = closed_smooth_poly(dia_pts)
    els.append(_el(pid, "diaphragma", "midline", layer, d, bb, (200, 263), 17, "#C8675B", "#7A3229", hit_priority=16))

    # --- UPPER ABDOMEN ---
    # Liver (classic wedge-shaped right & left lobes tucked under right diaphragm!)
    liv_pts = [
        (134, 276), (168, 266), (208, 270), (222, 278), (206, 290),
        (178, 304), (144, 322), (132, 314), (130, 292),
    ]
    d, bb, anc = closed_smooth_poly(liv_pts)
    els.append(_el(pid, "hepar", "right", layer, d, bb, (166, 288), 15, "#8E3C2D", "#4D1B12", hit_priority=14))

    if sex == "male":
        # Pear-shaped emerald gallbladder peeking cleanly from inferior liver border!
        gb_pts = [(158, 314), (168, 310), (174, 322), (166, 330), (156, 324)]
        d, bb, anc = closed_smooth_poly(gb_pts)
        els.append(_el(pid, "vesica_biliaris", "right", layer, d, bb, anc, 19, "#489448", "#224E22", hit_priority=22))

    # Spleen (bean/crescent organ tucked laterally in left upper quadrant behind stomach fundus!)
    spl_pts = [(250, 278), (266, 286), (270, 308), (260, 326), (246, 316), (244, 294)]
    d, bb, anc = closed_smooth_poly(spl_pts)
    els.append(_el(pid, "splen", "left", layer, d, bb, (258, 302), 13, "#7E3556", "#45192E", hit_priority=18))

    # Stomach (authentic J-shaped organ: fundus under left diaphragm -> body -> pyloric antrum!)
    gast_pts = [
        (210, 278), (226, 270), (244, 280), (252, 302), (246, 328),
        (224, 340), (196, 336), (188, 324), (204, 316), (214, 300),
    ]
    d, bb, anc = closed_smooth_poly(gast_pts)
    els.append(_el(pid, "gaster", "left", layer, d, bb, (226, 310), 14, "#D67E6C", "#854033", hit_priority=15))

    # --- INTESTINES (Continuous Haustrated Colon Frame + Serpentine Small Bowel!) ---
    asc_d, asc_bb, asc_anc = _haustrated_tube([(146, 424), (144, 384), (148, 348)], 11.5, lobes=5)
    tr_d, tr_bb, tr_anc = _haustrated_tube([(146, 346), (174, 354), (200, 358), (228, 352), (254, 342)], 11.0, lobes=7)
    desc_d, desc_bb, desc_anc = _haustrated_tube([(254, 344), (256, 386), (252, 424)], 11.0, lobes=5)
    els.append(_el(pid, "colon_ascendens", "right", layer, asc_d, asc_bb, (146, 386), 14, "#C57E6B", "#734032", hit_priority=15))
    els.append(_el(pid, "colon_descendens", "left", layer, desc_d, desc_bb, (254, 386), 14, "#C57E6B", "#734032", hit_priority=15))
    els.append(_el(pid, "colon_transversum", "midline", layer, tr_d, tr_bb, (200, 355), 16, "#CA8470", "#734032", hit_priority=16))

    jej_d, jej_lines, jej_bb, jej_anc = _bowel_coils_mass(198, 386, 78, 36, rows=3, seed_phase=0.3)
    ile_d, ile_lines, ile_bb, ile_anc = _bowel_coils_mass(200, 418, 76, 34, rows=3, seed_phase=1.4)
    els.append(_el(pid, "jejunum", "midline", layer, jej_d, jej_bb, (198, 386), 12, "#DFA18C", "#8A5645", hit_priority=14))
    els.append(_el(pid, "ileum", "midline", layer, ile_d, ile_bb, (200, 418), 13, "#D69480", "#824D3E", hit_priority=14))

    # --- PELVIS & REPRODUCTIVE ---
    if sex == "male":
        bl_pts = [(182, 456), (200, 444), (218, 456), (214, 474), (200, 480), (186, 474)]
        d, bb, anc = closed_smooth_poly(bl_pts)
        els.append(_el(pid, "vesica_urinaria", "midline", layer, d, bb, (200, 462), 16, "#D9AA74", "#825E36", hit_priority=16))

        pr_pts = [(190, 478), (210, 478), (208, 492), (200, 496), (192, 492)]
        d, bb, anc = closed_smooth_poly(pr_pts)
        els.append(_el(pid, "prostata", "midline", layer, d, bb, (200, 486), 18, "#C27C6E", "#733D32", hit_priority=20))

        for side, tx in (("right", 186.0), ("left", 214.0)):
            els.append(_el(pid, "testis", side, layer, ellipse_path(tx, 516, 9.5, 13.5), (tx - 10, 502, 20, 28), (tx, 516), 17, "#D49B82", "#7E503D", hit_priority=18))
            sx = -1.0 if side == "right" else 1.0
            vd = f"M {fmt(tx)} 504 C {fmt(tx + sx * 16)} 490 {fmt(tx + sx * 18)} 468 {fmt(200 + sx * 6)} 482"
            els.append(_el(pid, "ductus_deferens", side, layer, vd, (min(tx, 200) - 16, 468, 36, 38), (tx + sx * 12, 486), 15, None, "#D4B678", 2.8, kind="vessel_stroke", hit_priority=20))
    else:
        # Female: pear-shaped anteverted uterus peeking above bladder + curving Fallopian tubes + almond ovaries
        ut_pts = [(186, 434), (200, 426), (214, 434), (208, 456), (204, 470), (196, 470), (192, 456)]
        d, bb, anc = closed_smooth_poly(ut_pts)
        els.append(_el(pid, "uterus", "midline", layer, d, bb, (200, 446), 15, "#C86872", "#78323B", hit_priority=17))

        bl_pts = [(182, 464), (200, 454), (218, 464), (214, 482), (200, 488), (186, 482)]
        d, bb, anc = closed_smooth_poly(bl_pts)
        els.append(_el(pid, "vesica_urinaria", "midline", layer, d, bb, (200, 472), 18, "#D9AA74", "#825E36", hit_priority=18))

        for side, sx in (("right", -1.0), ("left", 1.0)):
            ox = 200 + sx * 36
            td = f"M {fmt(200 + sx * 12)} 434 C {fmt(200 + sx * 28)} 424 {fmt(200 + sx * 42)} 432 {fmt(ox)} 442"
            els.append(_el(pid, "tuba_uterina", side, layer, td, (min(200, ox) - 4, 424, 44, 22), (200 + sx * 28, 430), 16, None, "#CF7A84", 3.2, kind="vessel_stroke", hit_priority=20))
            els.append(_el(pid, "ovarium", side, layer, ellipse_path(ox, 448, 10.5, 7.0), (ox - 11, 441, 22, 14), (ox, 448), 18, "#E0A48C", "#8A5644", hit_priority=22))

    # --- FOREGROUND VISCERAL DETAILS (aboveElements=True, stroke-only!) ---
    trachea_rings = " ".join(f"M 194 {128 + i * 6} Q 200 {130 + i * 6} 206 {128 + i * 6}" for i in range(8))
    lung_fissures = (
        "M 129 224 Q 154 218 176 238 M 132 198 L 176 200 "   # Right lung: oblique + horizontal fissure!
        "M 271 224 Q 248 214 234 244 "                        # Left lung: oblique fissure!
        "M 196 202 Q 206 184 218 196 M 204 208 Q 214 228 220 250 "  # Aortic arch & LAD hint on heart
        "M 184 270 L 182 302 "                                # Falciform ligament dividing liver lobes!
        "M 218 286 Q 230 306 218 328 M 226 284 Q 238 308 226 330"   # Gastric rugae!
    )
    ctx.append(_ctx(f"ctx_visc_details_{pid}", f"{trachea_rings} {lung_fissures} {jej_lines} {ile_lines}", None, "#4A1D1A", 1.0, 0.45, above=True))
    return ctx, els


# ============================================================================
# 3. ORGANS POSTERIOR — 400 x 580 (9 structures / 12 elements)
# ============================================================================
def _build_organs_posterior() -> Tuple[List[Dict], List[Dict]]:
    pid, layer = "organs_posterior", "external"
    ctx: List[Dict] = []
    els: List[Dict] = []

    ctx.append(_ctx("ctx_torso_org_post", TORSO_SILHOUETTE, "#94A3B8", "#64748B", 1.5, 0.13, above=False))

    # Ghosted posterior ribcage + vertebral column + iliac crests!
    spine_bg = capsule_path(200, 286, 16, 300)
    ribs_bg = " ".join(
        f"M 192 {166 + i * 16} C 154 {166 + i * 16} 126 {180 + i * 16} 128 {194 + i * 16} "
        f"M 208 {166 + i * 16} C 246 {166 + i * 16} 274 {180 + i * 16} 272 {194 + i * 16}"
        for i in range(7)
    )
    ctx.append(_ctx("ctx_post_spine_bg", spine_bg, "#CBD5E1", "#64748B", 0.9, 0.14, above=False))
    ctx.append(_ctx("ctx_post_ribs_bg", ribs_bg, None, "#CBD5E1", 2.0, 0.15, above=False))

    # Posterior lungs (patient's LEFT on viewer LEFT, patient's RIGHT on viewer RIGHT!)
    ll_d, ll_bb, _ = closed_smooth_poly(_lung_right_pts(154, 206, 56, 102))
    lr_d, lr_bb, _ = closed_smooth_poly(_lung_left_pts(246, 206, 56, 102))
    els.append(_el(pid, "pulmo_sinister", "left", layer, ll_d, ll_bb, (152, 206), 11, "#DC9297", "#8A4A50", hit_priority=12))
    els.append(_el(pid, "pulmo_dexter", "right", layer, lr_d, lr_bb, (248, 206), 11, "#DC9297", "#8A4A50", hit_priority=12))

    # Esophagus descending posterior mediastinum
    eso_d = capsule_path(200, 186, 13, 102)
    els.append(_el(pid, "oesophagus", "midline", layer, eso_d, (193, 135, 14, 102), (200, 186), 13, "#C87373", "#783838", hit_priority=15))

    # Spleen (posterior-left lateral under ribs 9–11)
    spl_pts = [(134, 278), (154, 274), (160, 298), (148, 322), (132, 310), (128, 292)]
    d, bb, anc = closed_smooth_poly(spl_pts)
    els.append(_el(pid, "splen", "left", layer, d, bb, (144, 298), 14, "#7E3556", "#45192E", hit_priority=16))

    # Pancreas (retroperitoneal crossing L1–L2 from left tail to right head)
    pan_pts = [(154, 304), (186, 300), (222, 296), (234, 308), (226, 324), (208, 322), (176, 316), (150, 312)]
    d, bb, anc = closed_smooth_poly(pan_pts)
    els.append(_el(pid, "pancreas", "midline", layer, d, bb, (198, 310), 13, "#E3BB6D", "#8A6A2A", hit_priority=16))

    # Kidneys (AUTHENTIC ASYMMETRY: left kidney higher at y=330, right kidney lower at y=342 under liver!)
    for side, kx, ky, inward in (("left", 162.0, 330.0, 1.0), ("right", 238.0, 342.0, -1.0)):
        k_pts = [
            (kx, ky - 24), (kx + inward * 14, ky - 20), (kx + inward * 10, ky - 6),
            (kx + inward * 8, ky + 6), (kx + inward * 14, ky + 20), (kx, ky + 24),
            (kx - inward * 15, ky + 16), (kx - inward * 18, ky), (kx - inward * 15, ky - 16),
        ]
        d, bb, anc = closed_smooth_poly(k_pts)
        els.append(_el(pid, "ren", side, layer, d, bb, (kx, ky), 16, "#A2463D", "#581F19", hit_priority=16))

        # Adrenal cap sitting snugly atop each superior pole!
        ad_pts = [(kx - 12, ky - 22), (kx, ky - 36), (kx + 12, ky - 22), (kx, ky - 20)]
        ad_d, ad_bb, ad_anc = closed_smooth_poly(ad_pts)
        els.append(_el(pid, "glandula_suprarenalis", side, layer, ad_d, ad_bb, (kx, ky - 27), 18, "#E5B855", "#8C6921", hit_priority=20))

        # Retroperitoneal ureter curving gently down to pelvis
        ux0 = kx + inward * 10
        ux1 = 200 - inward * 12
        ud = f"M {fmt(ux0)} {fmt(ky + 2)} C {fmt(ux0 + inward * 4)} {fmt(ky + 44)} {fmt(ux1 - inward * 4)} {fmt(ky + 86)} {fmt(ux1)} 458"
        els.append(_el(pid, "ureter", side, layer, ud, (min(ux0, ux1) - 4, ky, abs(ux1 - ux0) + 12, 460 - ky), ((ux0 + ux1) * 0.5, 404), 15, None, "#DEC488", 3.2, kind="vessel_stroke", hit_priority=19))

    # Rectum (midline lower pelvis with haustral slight S-curve)
    rec_d, rec_bb, rec_anc = _haustrated_tube([(200, 434), (204, 462), (200, 492)], 11.0, lobes=3, bulge=0.14)
    els.append(_el(pid, "rectum", "midline", layer, rec_d, rec_bb, (200, 464), 16, "#BA705F", "#6B362A", hit_priority=17))

    # Foreground posterior lung oblique fissures + renal hilum details
    post_lines = "M 130 206 Q 154 222 178 232 M 270 206 Q 246 222 222 232"
    ctx.append(_ctx("ctx_post_fissures", post_lines, None, "#6B2A30", 1.1, 0.50, above=True))
    return ctx, els


# ============================================================================
# 4. ORGANS KIDNEY SECTION (Coronal Cross-Section) — 400 x 520 (6 structures)
# ============================================================================
def _build_kidney_section() -> Tuple[List[Dict], List[Dict]]:
    pid, layer = "organs_kidney_section", "internal"
    ctx: List[Dict] = []
    els: List[Dict] = []

    ctx.append(_ctx("ctx_kidney_frame", capsule_path(200, 260, 356, 476), "#94A3B8", "#64748B", 1.1, 0.07, above=False))

    # 1. Ren (full bean-shaped outer fibrous capsule & parenchyma contour with medial hilum!)
    ren_pts = [
        (184, 152), (222, 154), (254, 178), (262, 212),
        (244, 240), (236, 268), (240, 304), (258, 336),  # authentic medial renal hilum indentation!
        (254, 382), (226, 412), (186, 416), (140, 404),
        (106, 366), (92, 308), (94, 246), (112, 192), (144, 160),
    ]
    d, bb, anc = closed_smooth_poly(ren_pts)
    els.append(_el(pid, "ren", "right", layer, d, bb, (164, 286), 8, "#8F3C34", "#4F1A15", 2.0, hit_priority=8))

    # 2. Cortex renalis (outer cortical zone dipping inward as Columns of Bertin!)
    cort_pts = [
        (184, 162), (218, 164), (246, 186), (250, 214),
        (232, 240), (224, 268), (228, 304), (246, 336),
        (244, 376), (220, 402), (184, 404), (146, 394),
        (116, 358), (104, 306), (106, 250), (122, 200), (150, 170),
    ]
    d, bb, anc = closed_smooth_poly(cort_pts)
    els.append(_el(pid, "cortex_renalis", "right", layer, d, bb, (124, 236), 10, "#C97264", "#7A342B", 1.3, hit_priority=12))

    # 3. Medulla renalis (7 distinct radially arranged triangular renal pyramids with rounded bases & papillae!)
    pyr_specs = [
        (218, 198, -1.05),
        (178, 196, -1.52),
        (140, 218, -2.18),
        (124, 264, -2.85),
        (126, 316, 2.75),
        (148, 362, 2.15),
        (194, 378, 1.48),
    ]
    pyr_paths: List[str] = []
    pyr_striations: List[str] = []
    papilla_pts: List[Tuple[float, float]] = []
    for bx, by, ang in pyr_specs:
        # Outward unit vector from center toward cortex
        ox, oy = math.cos(ang), math.sin(ang)
        tx, ty = -oy, ox
        # Base is outer (closer to cortex), apex (renal papilla) points inward toward sinus!
        b1 = (bx + tx * 16 + ox * 8, by + ty * 16 + oy * 8)
        b2 = (bx - tx * 16 + ox * 8, by - ty * 16 + oy * 8)
        bm = (bx + ox * 15, by + oy * 15)
        ap = (bx - ox * 24, by - oy * 24)
        papilla_pts.append(ap)
        pyr_paths.append(
            f"M {fmt(ap[0])} {fmt(ap[1])} L {fmt(b1[0])} {fmt(b1[1])} "
            f"Q {fmt(bm[0])} {fmt(bm[1])} {fmt(b2[0])} {fmt(b2[1])} Z"
        )
        # Fine medullary collecting-duct striations radiating from papilla to pyramid base!
        for k in (-0.45, 0.0, 0.45):
            sx = bx + tx * (14 * k) + ox * 10
            sy = by + ty * (14 * k) + oy * 10
            pyr_striations.append(f"M {fmt(ap[0] + ox * 4)} {fmt(ap[1] + oy * 4)} L {fmt(sx)} {fmt(sy)}")

    els.append(_el(pid, "medulla_renalis", "right", layer, " ".join(pyr_paths), (108, 178, 124, 218), (154, 282), 14, "#8E342D", "#4D1712", 1.25, hit_priority=16))

    # 4. Pelvis renalis (authentic branching minor calyces -> 3 major calyces -> smooth funnel pelvis!)
    # Build continuous unified calyceal tree + funnel pelvis inside renal sinus!
    pelvis_funnel = [
        (194, 246), (218, 250), (246, 266), (274, 294), (274, 318),
        (242, 314), (214, 324), (192, 318), (200, 286),
    ]
    pf_d, pf_bb, _ = closed_smooth_poly(pelvis_funnel)
    calyx_arms: List[str] = [pf_d]
    sinus_cx, sinus_cy = 216.0, 286.0
    for px, py in papilla_pts:
        dx, dy = px - sinus_cx, py - sinus_cy
        L = max(1.0, math.hypot(dx, dy))
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        # Flared chalice cup embracing each renal papilla leading cleanly into renal pelvis
        calyx_arms.append(
            f"M {fmt(sinus_cx + nx * 4.5)} {fmt(sinus_cy + ny * 4.5)} "
            f"L {fmt(px - ux * 6 + nx * 7.5)} {fmt(py - uy * 6 + ny * 7.5)} "
            f"Q {fmt(px - ux * 1)} {fmt(py - uy * 1)} {fmt(px - ux * 6 - nx * 7.5)} {fmt(py - uy * 6 - ny * 7.5)} "
            f"L {fmt(sinus_cx - nx * 4.5)} {fmt(sinus_cy - ny * 4.5)} Z"
        )
    els.append(_el(pid, "pelvis_renalis", "right", layer, " ".join(calyx_arms), (154, 210, 122, 160), (222, 288), 16, "#E7D19A", "#8F7744", 1.2, hit_priority=18))

    # 5. Ureter (smoothly curving muscular ureter descending from renal pelvis funnel!)
    ur_pts = [
        (256, 294), (276, 304), (284, 344), (282, 412), (280, 480),
        (264, 480), (264, 412), (266, 346), (254, 314),
    ]
    d, bb, anc = closed_smooth_poly(ur_pts)
    els.append(_el(pid, "ureter", "right", layer, d, bb, (274, 404), 15, "#DEC588", "#87703D", 1.3, hit_priority=18))

    # 6. Glandula suprarenalis (sculpted triangular cap seated SNUGLY right atop the superior pole!)
    ad_pts = [(134, 160), (168, 126), (192, 106), (224, 134), (242, 160), (206, 152), (164, 154)]
    d, bb, anc = closed_smooth_poly(ad_pts)
    els.append(_el(pid, "glandula_suprarenalis", "right", layer, d, bb, (188, 138), 18, "#E8BA54", "#8F6A1E", 1.4, hit_priority=20))

    # Foreground medical details: medullary rays + adrenal medulla core + red renal artery & blue renal vein entering hilum!
    ctx.append(_ctx("ctx_kidney_striations", " ".join(pyr_striations), None, "#F7C6BC", 0.9, 0.45, above=True))
    adrenal_med = "M 164 146 L 190 124 L 216 146 Q 190 142 164 146 Z"
    ctx.append(_ctx("ctx_adrenal_medulla", adrenal_med, "#B45309", "#78350F", 0.9, 0.45, above=True))

    # Renal artery (crimson branching into hilum) & Renal vein (cobalt emerging from hilum)
    ren_art = "M 340 248 L 266 254 L 234 242 M 266 254 L 236 270"
    ren_vein = "M 340 274 L 270 276 L 236 266 M 270 276 L 240 296"
    ctx.append(_ctx("ctx_renal_artery", ren_art, None, "#DC2626", 5.5, 0.86, above=True))
    ctx.append(_ctx("ctx_renal_vein", ren_vein, None, "#2563EB", 6.2, 0.82, above=True))
    return ctx, els


# ============================================================================
# 5. ORGANS DIGESTIVE SECTION — 400 x 590 (16 structures / 16 elements)
# ============================================================================
def _build_digestive_section() -> Tuple[List[Dict], List[Dict]]:
    pid, layer = "organs_digestive_section", "internal"
    ctx: List[Dict] = []
    els: List[Dict] = []

    ctx.append(_ctx("ctx_dig_frame", capsule_path(200, 295, 360, 548), "#94A3B8", "#64748B", 1.1, 0.07, above=False))

    # 1. Pharynx (muscular funnel throat at top)
    ph_pts = [(182, 46), (218, 46), (214, 82), (208, 96), (192, 96), (186, 82)]
    d, bb, anc = closed_smooth_poly(ph_pts)
    els.append(_el(pid, "pharynx", "midline", layer, d, bb, (200, 70), 12, "#C97575", "#7A3939", hit_priority=16))

    # 2. Oesophagus (smooth muscular tube descending to gastroesophageal cardia!)
    eso_pts = [(192, 94), (208, 94), (208, 174), (214, 214), (200, 218), (192, 176)]
    d, bb, anc = closed_smooth_poly(eso_pts)
    els.append(_el(pid, "oesophagus", "midline", layer, d, bb, (200, 152), 11, "#C46E6E", "#753636", hit_priority=15))

    # 3. Hepar (sculpted anatomical right & left liver lobes cleanly overlapping upper right quadrant!)
    liv_pts = [
        (78, 224), (112, 190), (176, 186), (218, 200), (214, 214),
        (178, 232), (138, 258), (94, 272), (76, 256),
    ]
    d, bb, anc = closed_smooth_poly(liv_pts)
    els.append(_el(pid, "hepar", "right", layer, d, bb, (132, 224), 15, "#8E3C2D", "#4D1B12", hit_priority=14))

    # 4. Vesica biliaris (pear-shaped emerald gallbladder tucked neatly under inferior liver edge!)
    gb_pts = [(126, 254), (146, 250), (154, 266), (142, 278), (124, 270)]
    d, bb, anc = closed_smooth_poly(gb_pts)
    els.append(_el(pid, "vesica_biliaris", "right", layer, d, bb, (139, 264), 19, "#469447", "#214F22", hit_priority=22))

    # 5. Gaster (true J-shaped stomach: fundus -> body -> pyloric antrum connecting into duodenum!)
    gast_pts = [
        (206, 210), (232, 198), (266, 210), (282, 242), (274, 278),
        (246, 298), (204, 294), (186, 280), (204, 268), (222, 252), (214, 228),
    ]
    d, bb, anc = closed_smooth_poly(gast_pts)
    els.append(_el(pid, "gaster", "left", layer, d, bb, (242, 254), 16, "#D67E6C", "#854033", hit_priority=15))

    # 6. Duodenum (true C-shaped loop starting from pylorus & hugging the head of the pancreas!)
    duo_pts = [
        (194, 278), (168, 282), (156, 304), (162, 336), (186, 348),
        (204, 344), (202, 330), (182, 328), (174, 310), (182, 296), (196, 292),
    ]
    d, bb, anc = closed_smooth_poly(duo_pts)
    els.append(_el(pid, "duodenum", "midline", layer, d, bb, (172, 314), 14, "#DC977D", "#874F3B", hit_priority=18))

    # 7. Pancreas (lobulated head nestled directly INSIDE duodenal C-loop, tapering leftward to tail!)
    pan_pts = [
        (178, 302), (198, 296), (234, 298), (272, 292), (280, 302),
        (264, 314), (224, 322), (198, 332), (176, 324),
    ]
    d, bb, anc = closed_smooth_poly(pan_pts)
    els.append(_el(pid, "pancreas", "midline", layer, d, bb, (226, 310), 17, "#E5BD6E", "#8A6A2A", hit_priority=18))

    # 8–9. Jejunum & Ileum (densely coiled continuous small intestine framed inside the colon!)
    jej_d, jej_lines, jej_bb, _ = _bowel_coils_mass(198, 398, 128, 60, rows=4, seed_phase=0.2)
    ile_d, ile_lines, ile_bb, _ = _bowel_coils_mass(200, 444, 126, 56, rows=4, seed_phase=1.6)
    els.append(_el(pid, "jejunum", "midline", layer, jej_d, jej_bb, (198, 396), 12, "#E0A28D", "#8A5646", hit_priority=14))
    els.append(_el(pid, "ileum", "midline", layer, ile_d, ile_bb, (200, 444), 13, "#D69480", "#824D3E", hit_priority=14))

    # 10–16. Continuous Haustrated Large Intestine + Cecum + Appendix + Sigmoid + Rectum!
    # Cecum (saccular pouch in right lower quadrant)
    caec_pts = [(104, 448), (132, 448), (136, 476), (122, 496), (102, 490), (96, 468)]
    d, bb, anc = closed_smooth_poly(caec_pts)
    els.append(_el(pid, "caecum", "right", layer, d, bb, (116, 472), 16, "#CA8470", "#754233", hit_priority=18))

    # Vermiform appendix (curved worm-like tube off cecum)
    app_d = "M 118 492 C 130 504 134 520 116 532 C 108 536 104 532 108 526"
    els.append(_el(pid, "appendix_vermiformis", "right", layer, app_d, (104, 490, 32, 46), (124, 514), 18, None, "#B87260", 5.0, kind="vessel_stroke", hit_priority=22))

    # Ascending, Transverse, Descending, Sigmoid Colon — seamlessly connected corners!
    asc_d, asc_bb, _ = _haustrated_tube([(114, 456), (110, 404), (114, 354)], 14.5, lobes=6)
    tr_d, tr_bb, _ = _haustrated_tube([(114, 352), (156, 360), (200, 364), (244, 356), (288, 346)], 14.0, lobes=9)
    desc_d, desc_bb, _ = _haustrated_tube([(288, 348), (292, 404), (286, 458)], 14.0, lobes=6)
    sig_d, sig_bb, _ = _haustrated_tube([(286, 458), (272, 488), (242, 480), (218, 492), (202, 506)], 12.5, lobes=5)
    rec_d, rec_bb, _ = _haustrated_tube([(200, 502), (202, 534), (200, 566)], 13.0, lobes=3, bulge=0.14)

    els.append(_el(pid, "colon_ascendens", "right", layer, asc_d, asc_bb, (112, 404), 14, "#C57E6B", "#734032", hit_priority=15))
    els.append(_el(pid, "colon_descendens", "left", layer, desc_d, desc_bb, (290, 404), 14, "#C57E6B", "#734032", hit_priority=15))
    els.append(_el(pid, "colon_transversum", "midline", layer, tr_d, tr_bb, (200, 360), 17, "#CC8672", "#734032", hit_priority=16))
    els.append(_el(pid, "colon_sigmoideum", "left", layer, sig_d, sig_bb, (254, 484), 15, "#C17A68", "#6E3C2E", hit_priority=17))
    els.append(_el(pid, "rectum", "midline", layer, rec_d, rec_bb, (200, 534), 16, "#B96F5E", "#69362A", hit_priority=17))

    # Foreground GI anatomical details: gastric rugae, pancreatic duct, biliary tree, falciform ligament, taenia coli, small bowel folds!
    gi_details = (
        "M 156 190 L 154 242 "                                             # liver falciform ligament
        "M 148 260 Q 164 268 176 306 "                                     # cystic + common bile duct to duodenum!
        "M 270 300 Q 228 310 182 312 "                                     # main pancreatic duct of Wirsung!
        "M 228 214 Q 248 242 232 276 M 242 214 Q 262 246 244 280 "         # gastric rugae
        "M 112 448 L 112 360 M 122 356 Q 200 368 282 350 M 290 356 L 288 452 "  # taenia coli band
        + f" {jej_lines} {ile_lines}"
    )
    ctx.append(_ctx("ctx_dig_internal_details", gi_details, None, "#4A1D1A", 1.0, 0.44, above=True))
    return ctx, els


def build_organ_plate_data(plate_id: str) -> Tuple[List[Dict], List[Dict]]:
    if plate_id == "organs_anterior_male":
        return _build_organs_anterior("male")
    if plate_id == "organs_anterior_female":
        return _build_organs_anterior("female")
    if plate_id == "organs_posterior":
        return _build_organs_posterior()
    if plate_id == "organs_kidney_section":
        return _build_kidney_section()
    if plate_id == "organs_digestive_section":
        return _build_digestive_section()
    raise ValueError(f"Unsupported custom organ plate: {plate_id}")
