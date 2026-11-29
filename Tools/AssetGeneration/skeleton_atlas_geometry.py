#!/usr/bin/env python3
"""High-detail medical-atlas vector geometry for Anatomorf's Skeletal System (9 plates).

Replaces generic ovals/rectangles on regional skeletal views with interlocking,
anatomically accurate osteology (anterior & lateral skull with sutures and dentition,
S-curved lateral vertebral column, sculpted carpal/metacarpal/phalangeal hand,
sculpted tarsal/metatarsal/phalangeal foot, and interlocking anterior pelvic girdle),
and adds osteological relief/context overlays to the 3 whole-body skeleton plates.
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

# Plates completely built by this module (interlocking anatomical osteology)
SKELETON_CUSTOM_PLATE_IDS = {
    "skeleton_skull_anterior",
    "skeleton_skull_lateral",
    "skeleton_spine_lateral",
    "skeleton_hand_anterior",
    "skeleton_foot_superior",
    "skeleton_pelvis_anterior",
}

BONE_FILL = "#EDE5D2"
BONE_FILL_ALT = "#E6DCC6"
BONE_FILL_LIGHT = "#F2ECDC"
BONE_FILL_DEEP = "#DFD4BA"
BONE_STROKE = "#6E5F47"
CARTILAGE_FILL = "#C5DBE8"
CARTILAGE_STROKE = "#5E7B8F"
SUTURE_STROKE = "#7A6A52"
SHADE_STROKE = "#8B795E"


def _ctx(
    cid: str,
    svg_path: str,
    fill_hex: Optional[str] = None,
    stroke_hex: Optional[str] = "#64748B",
    stroke_width: float = 1.2,
    opacity: float = 0.55,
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
    svg_path: str,
    bb: Tuple[float, float, float, float],
    anc: Tuple[float, float],
    z_index: int,
    fill_hex: Optional[str] = BONE_FILL,
    stroke_hex: str = BONE_STROKE,
    stroke_width: float = 1.35,
    kind: str = "filled_region",
    fill_rule: str = "non_zero",
    hit_priority: int = 10,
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
        "layer": "superficial",
        "boundingBox": {"x": round(x, 1), "y": round(y, 1), "width": round(max(4.0, w), 1), "height": round(max(4.0, h), 1)},
        "labelAnchor": {"x": round(anc[0], 1), "y": round(anc[1], 1)},
        "hitPriority": hit_priority,
        "hitWidth": 16.0 if kind != "filled_region" else 0.0,
        "fillRule": fill_rule,
        "transform": None,
    }


def _mirror_pts(pts: List[Tuple[float, float]], cx: float = 200.0) -> List[Tuple[float, float]]:
    return [(2.0 * cx - x, y) for x, y in pts]


def _poly(pts: List[Tuple[float, float]]) -> Tuple[str, Tuple[float, float, float, float], Tuple[float, float]]:
    return closed_smooth_poly(pts)


def _sharp_poly(pts: List[Tuple[float, float]]) -> Tuple[str, Tuple[float, float, float, float], Tuple[float, float]]:
    d = "M " + " L ".join(f"{fmt(x)} {fmt(y)}" for x, y in pts) + " Z"
    bb = bbox_of_pts(pts)
    anc = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    return d, bb, anc


def _phalanx_bone(
    x1: float, y1: float, x2: float, y2: float,
    w_base: float, w_shaft: float, w_head: float,
    tuft_tip: bool = False,
) -> Tuple[str, Tuple[float, float, float, float], Tuple[float, float]]:
    """Sculpted phalanx/metacarpal/metatarsal with flared base, waisted shaft, and bicondylar head."""
    dx, dy = x2 - x1, y2 - y1
    L = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux

    def pt(t: float, lat: float) -> Tuple[float, float]:
        return (x1 + ux * t * L + nx * lat, y1 + uy * t * L + ny * lat)

    if tuft_tip:
        pts = [
            pt(0.0, -w_base * 0.50),
            pt(0.14, -w_base * 0.56),
            pt(0.32, -w_shaft * 0.44),
            pt(0.68, -w_shaft * 0.36),
            pt(0.86, -w_head * 0.58),
            pt(1.00, -w_head * 0.30),
            pt(1.03, 0.0),
            pt(1.00, w_head * 0.30),
            pt(0.86, w_head * 0.58),
            pt(0.68, w_shaft * 0.36),
            pt(0.32, w_shaft * 0.44),
            pt(0.14, w_base * 0.56),
            pt(0.0, w_base * 0.50),
            pt(-0.03, 0.0),
        ]
    else:
        pts = [
            pt(0.02, -w_base * 0.44),
            pt(0.10, -w_base * 0.56),
            pt(0.24, -w_shaft * 0.48),
            pt(0.50, -w_shaft * 0.42),
            pt(0.78, -w_shaft * 0.46),
            pt(0.90, -w_head * 0.58),
            pt(1.00, -w_head * 0.42),
            pt(0.98, 0.0),
            pt(1.00, w_head * 0.42),
            pt(0.90, w_head * 0.58),
            pt(0.78, w_shaft * 0.46),
            pt(0.50, w_shaft * 0.42),
            pt(0.24, w_shaft * 0.48),
            pt(0.10, w_base * 0.56),
            pt(0.02, w_base * 0.44),
            pt(-0.02, 0.0),
        ]
    d, bb, anc = closed_smooth_poly(pts)
    return d, bb, anc


def _serrated_curve(pts: List[Tuple[float, float]], amp: float = 2.0, steps: int = 10) -> str:
    """Builds a fine zigzag cranial suture polyline following control points."""
    out_pts: List[Tuple[float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dx, dy = x1 - x0, y1 - y0
        L = max(1.0, math.hypot(dx, dy))
        nx, ny = -dy / L, dx / L
        seg_steps = max(2, steps // max(1, len(pts) - 1))
        for s in range(seg_steps):
            t = s / seg_steps
            zig = amp if (s % 2 == 1) else -amp * 0.65
            if i == 0 and s == 0:
                zig = 0.0
            out_pts.append((x0 + dx * t + nx * zig, y0 + dy * t + ny * zig))
    out_pts.append(pts[-1])
    return "M " + " L ".join(f"{fmt(x)} {fmt(y)}" for x, y in out_pts)


# ============================================================================
# 1. SKULL ANTERIOR (Norma frontalis) — 400 x 440
# ============================================================================
def _build_skull_anterior() -> Tuple[List[Dict], List[Dict]]:
    pid = "skeleton_skull_anterior"
    ctx: List[Dict] = []
    els: List[Dict] = []

    # Subtle cranium backing shadow so orbital & piriform cavities read deeply dark
    cavity_bg = (
        f"{ellipse_path(156, 200, 32, 26)} {ellipse_path(244, 200, 32, 26)} "
        "M 200 208 C 212 226 218 248 212 262 Q 200 256 188 262 C 182 248 188 226 200 208 Z"
    )
    ctx.append(_ctx("ctx_skull_ant_frame", capsule_path(200, 220, 356, 396), "#94A3B8", "#64748B", 1.1, 0.07, above=False))
    ctx.append(_ctx("ctx_skull_ant_cavities", cavity_bg, "#1E293B", "#0F172A", 1.2, 0.88, above=False))

    # Parietal bones (superior lateral cranial vault peaking behind frontal along coronal suture)
    par_r_pts = [(198, 44), (154, 48), (114, 72), (96, 114), (96, 152), (112, 134), (138, 96), (170, 74), (198, 66)]
    for side, pts in (("right", par_r_pts), ("left", _mirror_pts(par_r_pts))):
        d, bb, anc = _poly(pts)
        els.append(_el(pid, "os_parietale", side, d, bb, anc, z_index=10, fill_hex=BONE_FILL_ALT))

    # Temporal bones (lateral lower cranial wall + mastoid tips descending behind zygoma)
    temp_r_pts = [(100, 148), (88, 178), (88, 220), (96, 254), (110, 268), (118, 248), (114, 206), (114, 166)]
    for side, pts in (("right", temp_r_pts), ("left", _mirror_pts(temp_r_pts))):
        d, bb, anc = _poly(pts)
        els.append(_el(pid, "os_temporale", side, d, bb, anc, z_index=12, fill_hex=BONE_FILL_DEEP))

    # Frontal bone (domed forehead + glabella + supraorbital rims + zygomatic processes)
    front_pts = [
        (200, 56), (242, 62), (278, 86), (294, 126), (292, 168), (284, 186),
        (268, 174), (244, 170), (222, 174), (210, 188),
        (200, 190),
        (190, 188), (178, 174), (156, 170), (132, 174), (116, 186),
        (108, 168), (106, 126), (122, 86), (158, 62),
    ]
    d, bb, anc = _poly(front_pts)
    els.append(_el(pid, "os_frontale", "midline", d, bb, (200, 118), z_index=16, fill_hex=BONE_FILL_LIGHT))

    # Sphenoid greater wings visible in lateral orbital wall + temple (pterion)
    sph_r_pts = [(118, 174), (138, 178), (150, 198), (144, 218), (122, 216), (110, 196)]
    for side, pts in (("right", sph_r_pts), ("left", _mirror_pts(sph_r_pts))):
        d, bb, anc = _poly(pts)
        els.append(_el(pid, "os_sphenoidale", side, d, bb, anc, z_index=18, fill_hex="#D9CCA8", hit_priority=16))

    # Ethmoid bone (perpendicular plate + orbital lamina in upper nasal bridge/medial orbit)
    eth_pts = [(192, 192), (208, 192), (210, 224), (200, 232), (190, 224)]
    d, bb, anc = _poly(eth_pts)
    els.append(_el(pid, "os_ethmoidale", "midline", d, bb, anc, z_index=19, fill_hex="#D5C8A4", hit_priority=18))

    # Lacrimal bones (small thin plates along medial orbital wall)
    lac_r_pts = [(174, 192), (186, 192), (186, 214), (174, 214)]
    for side, pts in (("right", lac_r_pts), ("left", _mirror_pts(lac_r_pts))):
        d, bb, anc = _poly(pts)
        els.append(_el(pid, "os_lacrimale", side, d, bb, anc, z_index=21, fill_hex="#DDD0AE", hit_priority=20))

    # Zygomatic bones (sculpted malar cheek prominences + frontal/maxillary/temporal processes)
    zyg_r_pts = [
        (118, 184), (128, 184), (130, 212), (146, 224), (156, 234),
        (146, 254), (122, 256), (104, 240), (102, 216), (110, 196),
    ]
    for side, pts in (("right", zyg_r_pts), ("left", _mirror_pts(zyg_r_pts))):
        d, bb, anc = _poly(pts)
        els.append(_el(pid, "os_zygomaticum", side, d, bb, anc, z_index=24, fill_hex=BONE_FILL, hit_priority=16))

    # Maxillae (paired upper jaw framing piriform aperture + infraorbital margin + upper alveolar arch)
    max_r_pts = [
        (188, 192), (192, 212), (182, 238), (184, 262), (199, 266),
        (199, 296), (170, 296), (148, 286), (142, 262), (146, 244),
        (158, 228), (178, 222), (182, 202),
    ]
    for side, pts in (("right", max_r_pts), ("left", _mirror_pts(max_r_pts))):
        d, bb, anc = _poly(pts)
        els.append(_el(pid, "maxilla", side, d, bb, anc, z_index=26, fill_hex=BONE_FILL_LIGHT, hit_priority=14))

    # Nasal bones (paired bridge of nose interlocking between frontal & maxilla)
    nas_r_pts = [(199, 188), (189, 190), (185, 214), (192, 220), (199, 218)]
    for side, pts in (("right", nas_r_pts), ("left", _mirror_pts(nas_r_pts))):
        d, bb, anc = _poly(pts)
        els.append(_el(pid, "os_nasale", side, d, bb, anc, z_index=28, fill_hex=BONE_FILL_LIGHT, hit_priority=22))

    # Vomer (midline lower nasal septum dividing piriform aperture)
    vom_pts = [(197, 226), (203, 226), (204, 260), (200, 264), (196, 260)]
    d, bb, anc = _sharp_poly(vom_pts)
    els.append(_el(pid, "vomer", "midline", d, bb, anc, z_index=29, fill_hex="#D5C8A6", hit_priority=24))

    # Inferior nasal conchae (curved scroll bones projecting inside piriform aperture)
    con_r_pts = [(184, 236), (195, 240), (194, 255), (184, 253)]
    for side, pts in (("right", con_r_pts), ("left", _mirror_pts(con_r_pts))):
        d, bb, anc = _poly(pts)
        els.append(_el(pid, "concha_nasalis_inferior", side, d, bb, anc, z_index=29, fill_hex="#DFD2B2", hit_priority=24))

    # Orbital rims (compound even-odd ring framing each eye socket cleanly)
    for side, ox in (("right", 156.0), ("left", 244.0)):
        outer = ellipse_path(ox, 200, 28, 22)
        inner = ellipse_path(ox, 200, 20, 15)
        d = f"{outer} {inner}"
        els.append(_el(
            pid, "orbita", side, d,
            (ox - 28, 178, 56, 44), (ox, 200),
            z_index=30, fill_hex="#E5DAC0", fill_rule="even_odd", hit_priority=20, opacity=0.92,
        ))

    # Mandible (U-shaped lower jaw with ascending rami, gonial angles, mental protuberance, alveolar arch)
    mand_pts = [
        (126, 272), (138, 272), (144, 314), (166, 326), (200, 328),
        (234, 326), (256, 314), (262, 272), (274, 272), (272, 324),
        (260, 356), (228, 384), (200, 390), (172, 384), (140, 356), (128, 324),
    ]
    d, bb, anc = _poly(mand_pts)
    els.append(_el(pid, "mandibula", "midline", d, bb, (200, 362), z_index=32, fill_hex=BONE_FILL_LIGHT, hit_priority=12))

    # Foreground osteological details: teeth rows, cranial sutures, foramina, mental trigone!
    teeth_upper = " ".join(capsule_path(161 + i * 11.1, 303, 9.2, 14) for i in range(8))
    teeth_lower = " ".join(capsule_path(164 + i * 10.3, 318, 8.6, 13) for i in range(8))
    ctx.append(_ctx("ctx_skull_ant_teeth", f"{teeth_upper} {teeth_lower}", "#FAF6EE", "#8A7B64", 0.9, 0.96, above=True))

    sutures = (
        _serrated_curve([(112, 132), (140, 92), (174, 70), (200, 64), (226, 70), (260, 92), (288, 132)], 1.6, 18) + " "
        + _serrated_curve([(200, 44), (200, 64)], 1.2, 4) + " "
        + "M 192 188 L 208 188 M 200 188 L 200 218 "  # nasofrontal + internasal suture
        + "M 150 228 L 154 252 M 250 228 L 246 252 "  # zygomaticomaxillary sutures
        + "M 184 374 Q 200 382 216 374"  # mental protuberance ridge
    )
    ctx.append(_ctx("ctx_skull_ant_sutures", sutures, None, SUTURE_STROKE, 1.0, 0.72, above=True))

    foramina = (
        f"{ellipse_path(150, 174, 2.5, 2.0)} {ellipse_path(250, 174, 2.5, 2.0)} "  # supraorbital foramina
        f"{ellipse_path(162, 236, 3.0, 2.5)} {ellipse_path(238, 236, 3.0, 2.5)} "  # infraorbital foramina
        f"{ellipse_path(168, 358, 3.2, 2.5)} {ellipse_path(232, 358, 3.2, 2.5)}"   # mental foramina
    )
    ctx.append(_ctx("ctx_skull_ant_foramina", foramina, "#334155", "#475569", 0.7, 0.78, above=True))
    return ctx, els


# ============================================================================
# 2. SKULL LATERAL (Norma lateralis — left profile facing viewer left) — 400 x 440
# ============================================================================
def _build_skull_lateral() -> Tuple[List[Dict], List[Dict]]:
    pid = "skeleton_skull_lateral"
    ctx: List[Dict] = []
    els: List[Dict] = []

    ctx.append(_ctx("ctx_skull_lat_frame", capsule_path(200, 220, 356, 396), "#94A3B8", "#64748B", 1.1, 0.07, above=False))

    # 1. Frontal bone (forehead + supraorbital ridge + glabella)
    front_pts = [
        (178, 62), (138, 72), (106, 102), (94, 144), (96, 174),
        (106, 186), (118, 178), (134, 184), (154, 186), (170, 176),
        (182, 134), (186, 86),
    ]
    d, bb, anc = _poly(front_pts)
    els.append(_el(pid, "os_frontale", "midline", d, bb, (140, 126), z_index=12, fill_hex=BONE_FILL_LIGHT))

    # 2. Parietal bone (broad curved vault between coronal & lambdoid sutures)
    par_pts = [
        (178, 62), (226, 56), (278, 68), (316, 102), (326, 148),
        (314, 186), (282, 188), (242, 174), (198, 176), (174, 174),
        (184, 128), (186, 84),
    ]
    d, bb, anc = _poly(par_pts)
    els.append(_el(pid, "os_parietale", "left", d, bb, (250, 120), z_index=11, fill_hex=BONE_FILL))

    # 3. Occipital bone (posterior base + external occipital protuberance + nuchal curve, flush at lambdoid suture!)
    occ_pts = [
        (318, 146), (336, 186), (334, 226), (318, 256), (288, 274),
        (260, 274), (262, 242), (278, 206), (304, 178),
    ]
    d, bb, anc = _poly(occ_pts)
    els.append(_el(pid, "os_occipitale", "midline", d, bb, (308, 218), z_index=12, fill_hex=BONE_FILL_ALT))

    # 4. Temporal bone (squamous part + mandibular fossa + tympanic ring)
    temp_pts = [
        (194, 178), (236, 172), (278, 184), (288, 212), (274, 246),
        (252, 256), (222, 250), (206, 236), (194, 214),
    ]
    d, bb, anc = _poly(temp_pts)
    els.append(_el(pid, "os_temporale", "left", d, bb, (240, 212), z_index=14, fill_hex=BONE_FILL_DEEP))

    # 5. Sphenoid greater wing (interlocking at pterion between frontal, parietal, temporal, zygoma)
    sph_pts = [(164, 174), (196, 176), (196, 228), (170, 232), (154, 206)]
    d, bb, anc = _poly(sph_pts)
    els.append(_el(pid, "os_sphenoidale", "midline", d, bb, (176, 200), z_index=15, fill_hex="#D9CCA8", hit_priority=16))

    # 6. Nasal bone (bridging anterior nose profile)
    nas_pts = [(104, 180), (114, 184), (110, 214), (92, 216), (98, 196)]
    d, bb, anc = _poly(nas_pts)
    els.append(_el(pid, "os_nasale", "left", d, bb, anc, z_index=20, fill_hex=BONE_FILL_LIGHT, hit_priority=22))

    # 7. Lacrimal bone (medial orbital wall behind nasal/frontal process of maxilla)
    lac_pts = [(118, 186), (132, 188), (132, 214), (118, 214)]
    d, bb, anc = _poly(lac_pts)
    els.append(_el(pid, "os_lacrimale", "left", d, bb, anc, z_index=18, fill_hex="#DDD0AE", hit_priority=22))

    # 8. Maxilla (anterior facial pillar, piriform notch, alveolar process holding upper teeth)
    max_pts = [
        (110, 198), (124, 214), (144, 230), (160, 254), (158, 284),
        (106, 286), (96, 272), (102, 248), (94, 236), (104, 222),
    ]
    d, bb, anc = _poly(max_pts)
    els.append(_el(pid, "maxilla", "left", d, bb, (124, 258), z_index=20, fill_hex=BONE_FILL_LIGHT, hit_priority=15))

    # 9. Palatine bone (deep posterior hard palate / pterygopalatine region behind maxilla)
    pal_pts = [(154, 256), (176, 254), (176, 274), (154, 276)]
    d, bb, anc = _poly(pal_pts)
    els.append(_el(pid, "os_palatinum", "left", d, bb, anc, z_index=19, fill_hex="#D5C8A6", hit_priority=20))

    # 10. Zygomatic bone (cheekbone lateral orbital rim + malar prominence)
    zyg_pts = [(134, 184), (154, 184), (166, 214), (170, 242), (142, 248), (126, 232), (136, 214)]
    d, bb, anc = _poly(zyg_pts)
    els.append(_el(pid, "os_zygomaticum", "left", d, bb, (148, 222), z_index=24, fill_hex=BONE_FILL, hit_priority=18))

    # 11. Zygomatic arch (horizontal bridge from zygomatic bone to temporal bone above TMJ)
    arch_pts = [(164, 228), (222, 226), (226, 238), (164, 242)]
    d, bb, anc = _poly(arch_pts)
    els.append(_el(pid, "arcus_zygomaticus", "left", d, bb, (196, 234), z_index=26, fill_hex=BONE_FILL_LIGHT, hit_priority=22))

    # 12. Mastoid process (conical projection behind external acoustic meatus)
    mast_pts = [(250, 240), (274, 242), (278, 268), (264, 286), (248, 276), (246, 254)]
    d, bb, anc = _poly(mast_pts)
    els.append(_el(pid, "processus_mastoideus", "left", d, bb, (262, 264), z_index=24, fill_hex=BONE_FILL_ALT, hit_priority=22))

    # 13. Mandible (body + mental protuberance + gonial angle + coronoid & condylar processes)
    mand_pts = [
        (106, 306), (178, 306), (186, 254), (196, 254), (200, 274),  # coronoid process + mandibular notch
        (214, 272), (218, 246), (230, 246), (232, 266),              # condylar process into TMJ!
        (224, 316), (212, 344), (174, 354), (112, 354), (98, 342), (102, 322),
    ]
    d, bb, anc = _poly(mand_pts)
    els.append(_el(pid, "mandibula", "midline", d, bb, (152, 332), z_index=22, fill_hex=BONE_FILL_LIGHT, hit_priority=12))

    # 14. Ramus mandibulae (highlighted ascending mandibular branch with condylar/coronoid top)
    ram_pts = [(186, 256), (196, 256), (202, 274), (214, 272), (218, 248), (230, 248), (224, 322), (210, 342), (184, 336)]
    d, bb, anc = _poly(ram_pts)
    els.append(_el(pid, "ramus_mandibulae", "left", d, bb, (208, 302), z_index=25, fill_hex=BONE_FILL, hit_priority=20))

    # 15. Hyoid bone (U-shaped bone suspended below mandible in anterior neck)
    hyoid_d = "M 134 380 Q 158 394 188 380 L 184 388 Q 158 400 132 388 Z"
    els.append(_el(pid, "os_hyoideum", "midline", hyoid_d, (132, 378, 56, 22), (160, 388), z_index=24, fill_hex=BONE_FILL_LIGHT, hit_priority=20))

    # 16. Foramen magnum (inferior cranial base aperture landmark)
    fm_d = ellipse_path(274, 278, 18, 7)
    els.append(_el(pid, "foramen_magnum", "midline", fm_d, (256, 271, 36, 14), (274, 278), z_index=26, fill_hex="#475569", stroke_hex="#94A3B8", hit_priority=24, opacity=0.88))

    # 17. Sella turcica (projected deep sphenoid saddle landmark)
    st_d = "M 188 202 Q 196 196 202 204 Q 208 212 216 204 L 214 214 Q 202 220 188 212 Z"
    els.append(_el(pid, "sella_turcica", "midline", st_d, (186, 196, 32, 24), (202, 208), z_index=27, fill_hex="#C8B48A", stroke_hex="#6E5F47", hit_priority=24, opacity=0.85))

    # 18. Sutura coronalis (serrated selectable suture line between frontal and parietal!)
    cor_d = _serrated_curve([(178, 62), (186, 98), (182, 138), (170, 176)], 2.2, 14)
    els.append(_el(pid, "sutura_coronalis", "midline", cor_d, (166, 60, 24, 118), (180, 118), z_index=32, kind="nerve_stroke", fill_hex=None, stroke_hex="#6E5F47", stroke_width=2.6, hit_priority=26))

    # Foreground details: lateral orbit shadow, external acoustic meatus, styloid process, teeth, lambdoid/squamous sutures!
    orbit_eam = f"{ellipse_path(124, 202, 12, 15)} {ellipse_path(238, 244, 7, 8)}"
    ctx.append(_ctx("ctx_skull_lat_openings", orbit_eam, "#1E293B", "#475569", 1.1, 0.86, above=True))

    teeth_u = " ".join(capsule_path(110 + i * 9.0, 293, 7.6, 14) for i in range(6))
    teeth_l = " ".join(capsule_path(112 + i * 8.8, 305, 7.4, 13) for i in range(6))
    ctx.append(_ctx("ctx_skull_lat_teeth", f"{teeth_u} {teeth_l}", "#FAF6EE", "#8A7B64", 0.9, 0.96, above=True))

    other_sutures = (
        _serrated_curve([(324, 148), (308, 186), (284, 214), (266, 246)], 2.0, 12) + " "  # lambdoid suture
        + _serrated_curve([(194, 178), (236, 172), (278, 184)], 1.6, 10) + " "           # squamous suture
        + "M 238 254 L 228 282 "                                                         # styloid process
        + ellipse_path(132, 336, 3.0, 2.5)                                               # mental foramen
    )
    ctx.append(_ctx("ctx_skull_lat_sutures", other_sutures, None, SUTURE_STROKE, 1.1, 0.78, above=True))
    return ctx, els


# ============================================================================
# 3. SPINE LATERAL (True Anatomical S-Curve, facing left) — 400 x 620
# ============================================================================
def _spine_center_x(y: float) -> float:
    """Authentic lateral S-curve centerline (anterior faces left, posterior faces right):
    Cervical lordosis (anterior bow left), thoracic kyphosis (posterior bow right),
    lumbar lordosis (anterior bow left), sacral kyphosis (posterior bow right)."""
    if y < 185:  # Cervical (y=58..185): bows gently anterior (left) to x~184
        t = (y - 58.0) / 127.0
        return 194.0 - 12.0 * math.sin(t * math.pi)
    elif y < 372:  # Thoracic (y=185..372): strong posterior kyphosis right to x~224
        t = (y - 185.0) / 187.0
        return 194.0 + 30.0 * math.sin(t * math.pi)
    elif y < 500:  # Lumbar (y=372..500): anterior lordosis left to x~178
        t = (y - 372.0) / 128.0
        return 194.0 - 18.0 * math.sin(t * math.pi)
    else:  # Sacral curve (y=500..594): swings posterior right
        t = min(1.0, (y - 500.0) / 94.0)
        return 194.0 + 36.0 * math.sin(t * math.pi * 0.72)


def _vert_block(cx: float, cy: float, bw: float, bh: float, sp_len: float, sp_drop: float) -> str:
    """One lateral vertebra: anterior waisted vertebral body + posterior pedicle/arch + angled spinous process."""
    x0, x1 = cx - bw * 0.5, cx + bw * 0.5
    y0, y1 = cy - bh * 0.48, cy + bh * 0.48
    # Slightly concave anterior & posterior waist on vertebral body + posterior neural arch & spinous process
    body = (
        f"M {fmt(x0)} {fmt(y0)} L {fmt(x1)} {fmt(y0)} "
        f"L {fmt(x1 + 6)} {fmt(y0 + bh * 0.16)} "
        f"L {fmt(x1 + sp_len)} {fmt(cy + sp_drop - 2.5)} "
        f"L {fmt(x1 + sp_len - 2)} {fmt(cy + sp_drop + 3.5)} "
        f"L {fmt(x1 + 5)} {fmt(y1 - bh * 0.12)} "
        f"L {fmt(x1)} {fmt(y1)} L {fmt(x0)} {fmt(y1)} "
        f"Q {fmt(x0 + 3.0)} {fmt(cy)} {fmt(x0)} {fmt(y0)} Z"
    )
    return body


def _build_spine_lateral() -> Tuple[List[Dict], List[Dict]]:
    pid = "skeleton_spine_lateral"
    ctx: List[Dict] = []
    els: List[Dict] = []

    ctx.append(_ctx("ctx_spine_lat_frame", capsule_path(200, 310, 340, 560), "#94A3B8", "#64748B", 1.1, 0.07, above=False))

    # Build individual vertebral positions along the S-curve:
    # C1(62), C2(80), C3(98), C4(115), C5(132), C6(149), C7(167)
    # T1..T12 (y=186..366, step 16.4)
    # L1..L5 (y=388..484, step 24.0)
    c_ys = [62, 80, 98, 115, 132, 149, 167]
    t_ys = [186 + i * 16.4 for i in range(12)]
    l_ys = [388 + i * 24.0 for i in range(5)]

    all_vert_paths: List[str] = []
    disc_paths: List[str] = []
    foramen_dots: List[str] = []

    # C1..C7
    cerv_mid_paths: List[str] = []
    for idx, y in enumerate(c_ys):
        cx = _spine_center_x(y)
        if idx == 0:
            # C1 Atlas: slender horizontal ring without body
            atlas_d = capsule_path(cx + 4, y, 42, 10.5)
            all_vert_paths.append(atlas_d)
        elif idx == 1:
            # C2 Axis: body with upward dens (odontoid process) + bifid posterior arch
            axis_d = (
                f"M {fmt(cx - 10)} {fmt(y - 13)} Q {fmt(cx - 5)} {fmt(y - 18)} {fmt(cx)} {fmt(y - 13)} "
                f"L {fmt(cx + 2)} {fmt(y - 5)} L {fmt(cx + 24)} {fmt(y - 2)} L {fmt(cx + 22)} {fmt(y + 5)} "
                f"L {fmt(cx + 6)} {fmt(y + 6)} L {fmt(cx - 12)} {fmt(y + 6)} Z"
            )
            all_vert_paths.append(axis_d)
        elif idx == 6:
            # C7 Vertebra prominens: iconic long horizontal spinous process!
            c7_d = _vert_block(cx, y, 22, 12.5, 32, 3)
            all_vert_paths.append(c7_d)
        else:
            vp = _vert_block(cx, y, 20, 11.5, 19 + idx * 1.2, 2.5)
            cerv_mid_paths.append(vp)
            all_vert_paths.append(vp)
        if idx >= 1:
            dy = (y + (c_ys[idx + 1] if idx + 1 < len(c_ys) else t_ys[0])) * 0.5
            dcx = _spine_center_x(dy)
            disc_paths.append(capsule_path(dcx, dy, 20, 4.2))
            foramen_dots.append(ellipse_path(dcx + 12, dy, 2.6, 3.0))

    # T1..T12 (progressively larger bodies, steeply downward-sloping spinous processes!)
    thor_paths: List[str] = []
    thor_spinous_paths: List[str] = []
    for idx, y in enumerate(t_ys):
        cx = _spine_center_x(y)
        bw = 23 + idx * 0.7
        bh = 12.5 + idx * 0.28
        sp_len = 25 + (3 if 3 <= idx <= 8 else 0)
        sp_drop = 12.0 if 2 <= idx <= 9 else 8.0
        vp = _vert_block(cx, y, bw, bh, sp_len, sp_drop)
        thor_paths.append(vp)
        all_vert_paths.append(vp)
        if 2 <= idx <= 9:
            x1 = cx + bw * 0.5
            thor_spinous_paths.append(
                f"M {fmt(x1 + 5)} {fmt(y - 3)} L {fmt(x1 + sp_len)} {fmt(y + sp_drop - 2.5)} "
                f"L {fmt(x1 + sp_len - 2)} {fmt(y + sp_drop + 3.5)} L {fmt(x1 + 4)} {fmt(y + 4)} Z"
            )
        ny = t_ys[idx + 1] if idx + 1 < len(t_ys) else l_ys[0]
        dy = (y + ny) * 0.5
        dcx = _spine_center_x(dy)
        disc_paths.append(capsule_path(dcx, dy, bw - 1, 4.4))
        foramen_dots.append(ellipse_path(dcx + bw * 0.5 + 3, dy, 3.0, 3.4))

    # L1..L5 (massive weight-bearing bodies, thick wedge discs, stout horizontal hatchet spinous processes!)
    lumb_paths: List[str] = []
    l3_body_d = ""
    l3_cx, l3_y = 0.0, 0.0
    for idx, y in enumerate(l_ys):
        cx = _spine_center_x(y)
        bw = 34 + idx * 1.0
        bh = 17.5 + idx * 0.35
        vp = _vert_block(cx, y, bw, bh, 26, 2.0)
        lumb_paths.append(vp)
        all_vert_paths.append(vp)
        if idx == 2:
            l3_cx, l3_y = cx, y
            l3_body_d = capsule_path(cx, y, bw, bh)
        if idx + 1 < len(l_ys):
            dy = (y + l_ys[idx + 1]) * 0.5
            dcx = _spine_center_x(dy)
            disc_paths.append(capsule_path(dcx, dy, bw - 1, 6.2))
            foramen_dots.append(ellipse_path(dcx + bw * 0.5 + 4, dy, 3.6, 4.2))
        else:
            # L5–S1 lumbosacral wedge disc
            disc_paths.append(capsule_path(cx + 2, y + 13, bw - 2, 6.5))

    # Sacrum (curved wedge with anterior pelvic concavity & posterior median crest)
    sac_pts = [
        (178, 502), (212, 496), (232, 514), (240, 540), (236, 566),
        (220, 574), (218, 550), (206, 526), (186, 514),
    ]
    sac_d, sac_bb, sac_anc = _poly(sac_pts)
    all_vert_paths.append(sac_d)

    # Coccyx (4 tiny fused curved tail segments)
    coc_pts = [(220, 576), (233, 574), (228, 594), (214, 602), (210, 592)]
    coc_d, coc_bb, coc_anc = _poly(coc_pts)
    all_vert_paths.append(coc_d)

    # Emit all 12 selectable structures (exact IDs & sides preserved!)
    els.append(_el(pid, "columna_vertebralis", "midline", " ".join(all_vert_paths), (156, 52, 110, 554), (200, 310), z_index=8, fill_hex=BONE_FILL_ALT, hit_priority=6))
    els.append(_el(pid, "vertebrae_cervicales", "midline", " ".join(cerv_mid_paths), (168, 92, 58, 66), (192, 124), z_index=14, fill_hex=BONE_FILL, hit_priority=14))
    els.append(_el(pid, "atlas", "midline", all_vert_paths[0], (174, 56, 44, 12), (198, 62), z_index=18, fill_hex=BONE_FILL_LIGHT, hit_priority=20))
    els.append(_el(pid, "axis", "midline", all_vert_paths[1], (174, 66, 48, 22), (196, 80), z_index=18, fill_hex=BONE_FILL_LIGHT, hit_priority=20))
    els.append(_el(pid, "vertebra_prominens", "midline", all_vert_paths[6], (176, 160, 62, 16), (206, 168), z_index=18, fill_hex=BONE_FILL_LIGHT, hit_priority=20))
    els.append(_el(pid, "vertebrae_thoracicae", "midline", " ".join(thor_paths), (182, 178, 86, 198), (222, 276), z_index=14, fill_hex=BONE_FILL, hit_priority=12))
    els.append(_el(pid, "vertebrae_lumbales", "midline", " ".join(lumb_paths), (158, 378, 76, 118), (188, 436), z_index=14, fill_hex=BONE_FILL, hit_priority=12))
    els.append(_el(pid, "disci_intervertebrales", "midline", " ".join(disc_paths), (162, 70, 72, 434), (186, 424), z_index=20, fill_hex=CARTILAGE_FILL, stroke_hex=CARTILAGE_STROKE, stroke_width=1.0, hit_priority=22))
    els.append(_el(pid, "os_sacrum", "midline", sac_d, sac_bb, sac_anc, z_index=16, fill_hex=BONE_FILL_LIGHT, hit_priority=16))
    els.append(_el(pid, "os_coccygis", "midline", coc_d, coc_bb, coc_anc, z_index=18, fill_hex=BONE_FILL_LIGHT, hit_priority=20))
    els.append(_el(pid, "processus_spinosus", "midline", " ".join(thor_spinous_paths), (234, 212, 34, 134), (254, 276), z_index=22, fill_hex="#F4EFE0", stroke_hex="#6E5F47", hit_priority=24))
    els.append(_el(pid, "corpus_vertebrae", "midline", l3_body_d, (l3_cx - 18, l3_y - 10, 36, 20), (l3_cx, l3_y), z_index=24, fill_hex="#F5EFE2", stroke_hex="#6E5F47", hit_priority=24))

    # Foreground osteological details: intervertebral foramina + sacral foramina + anterior longitudinal ligament guide
    sac_for = " ".join(ellipse_path(216 + i * 3, 514 + i * 13, 3.2, 2.6) for i in range(4))
    ctx.append(_ctx("ctx_spine_foramina", " ".join(foramen_dots) + " " + sac_for, "#334155", "#64748B", 0.7, 0.72, above=True))
    return ctx, els


# ============================================================================
# 4. HAND ANTERIOR (Palmar view — right hand) — 400 x 500
# ============================================================================
def _build_hand_anterior() -> Tuple[List[Dict], List[Dict]]:
    pid = "skeleton_hand_anterior"
    ctx: List[Dict] = []
    els: List[Dict] = []

    hand_bg = (
        "M 136 474 L 128 366 C 92 338 56 282 48 230 C 46 204 70 200 84 226 "
        "L 114 284 L 120 104 C 120 78 148 78 150 104 L 158 224 L 176 58 "
        "C 178 34 208 34 210 58 L 214 220 L 234 78 C 236 54 264 54 264 78 "
        "L 258 232 L 282 132 C 286 108 312 112 310 138 L 288 316 "
        "C 284 358 268 390 256 474 Z"
    )
    ctx.append(_ctx("ctx_hand_silhouette", hand_bg, "#94A3B8", "#64748B", 1.4, 0.12, above=False))

    # Distal radius & ulna context shafts beneath wrist
    rad_shaft = "M 122 486 L 126 446 C 142 436 176 436 192 444 L 188 486 Z"
    uln_shaft = "M 206 486 L 204 448 C 218 440 242 442 254 450 L 250 486 Z"
    ctx.append(_ctx("ctx_hand_forearm", f"{rad_shaft} {uln_shaft}", BONE_FILL_DEEP, BONE_STROKE, 1.2, 0.50, above=False))

    # Styloid processes of radius (lateral/thumb side) & ulna (medial/pinky side)
    rad_sty_pts = [(120, 440), (138, 438), (138, 456), (118, 464), (114, 450)]
    d, bb, anc = _poly(rad_sty_pts)
    els.append(_el(pid, "processus_styloideus_radii", "right", d, bb, anc, z_index=14, fill_hex=BONE_FILL_LIGHT, hit_priority=20))

    uln_sty_pts = [(240, 442), (258, 444), (262, 462), (244, 460)]
    d, bb, anc = _poly(uln_sty_pts)
    els.append(_el(pid, "processus_styloideus_ulnae", "right", d, bb, anc, z_index=14, fill_hex=BONE_FILL_LIGHT, hit_priority=20))

    # 8 sculpted interlocking carpal bones (proximal row + distal row)
    carpals = [
        ("os_scaphoideum", [(128, 404), (156, 394), (168, 412), (160, 432), (132, 434), (122, 420)], 16, BONE_FILL),
        ("os_lunatum", [(170, 404), (198, 402), (206, 420), (196, 436), (172, 434), (166, 418)], 16, BONE_FILL_ALT),
        ("os_triquetrum", [(208, 404), (240, 406), (246, 424), (232, 436), (208, 432)], 16, BONE_FILL),
        ("os_pisiforme", [(234, 414), (252, 412), (258, 424), (248, 436), (232, 430)], 22, BONE_FILL_LIGHT),
        ("os_trapezium", [(110, 366), (140, 362), (146, 386), (134, 398), (108, 392)], 18, BONE_FILL_LIGHT),
        ("os_trapezoideum", [(148, 366), (172, 364), (174, 390), (150, 392)], 18, BONE_FILL_ALT),
        ("os_capitatum", [(176, 356), (208, 356), (212, 396), (194, 402), (176, 396)], 18, BONE_FILL_LIGHT),
        ("os_hamatum", [(214, 360), (248, 366), (250, 396), (222, 400), (212, 386)], 18, BONE_FILL),
    ]
    for sid, pts, zi, col in carpals:
        d, bb, anc = _poly(pts)
        els.append(_el(pid, sid, "right", d, bb, anc, z_index=zi, fill_hex=col, hit_priority=22))

    # 5 radiating metacarpals: Thumb (I) + Index (II) + Middle (III) + Ring (IV) + Pinky (V)
    mc_specs = [
        (114, 360, 82, 300, 16, 11, 15),   # MC I (thumb)
        (158, 356, 140, 260, 15, 9, 14),   # MC II
        (194, 352, 192, 250, 15, 9, 14),   # MC III
        (222, 356, 236, 260, 13, 8, 13),   # MC IV
        (244, 362, 270, 276, 13, 8, 13),   # MC V
    ]
    mc_paths = [_phalanx_bone(*sp)[0] for sp in mc_specs]
    els.append(_el(pid, "ossa_metacarpi", "right", " ".join(mc_paths), (68, 244, 212, 124), (192, 306), z_index=12, fill_hex=BONE_FILL, hit_priority=12))
    mc1_d, mc1_bb, mc1_anc = _phalanx_bone(*mc_specs[0])
    els.append(_el(pid, "os_metacarpi_i", "right", mc1_d, mc1_bb, mc1_anc, z_index=20, fill_hex=BONE_FILL_LIGHT, hit_priority=22))

    # Proximal, middle, and distal phalanges cleanly radiating inside the 5 fingers!
    prox_specs = [
        (78, 294, 66, 254, 13, 9, 12, False),   # Thumb prox (centered in thumb silhouette)
        (140, 252, 136, 192, 13, 8.5, 11, False),
        (192, 242, 192, 174, 13.5, 9, 11.5, False),
        (236, 252, 244, 190, 12.5, 8, 10.5, False),
        (270, 268, 282, 216, 11.5, 7.5, 10, False),
    ]
    mid_specs = [
        (136, 186, 135, 142, 10.5, 7.5, 9.5, False),
        (192, 168, 192, 118, 11, 8, 10, False),
        (244, 184, 248, 136, 10, 7.5, 9, False),
        (282, 210, 290, 172, 9.5, 6.8, 8.5, False),
    ]
    dist_specs = [
        (64, 248, 60, 218, 11, 7.5, 10.5, True),  # Thumb dist (centered in thumb silhouette)
        (135, 136, 134, 102, 9, 6.2, 8.5, True),
        (192, 112, 192, 72, 9.5, 6.5, 9, True),
        (248, 130, 250, 92, 8.8, 6.0, 8.2, True),
        (290, 166, 296, 136, 8.0, 5.5, 7.5, True),
    ]
    prox_paths = [_phalanx_bone(*sp)[0] for sp in prox_specs]
    mid_paths = [_phalanx_bone(*sp)[0] for sp in mid_specs]
    dist_paths = [_phalanx_bone(*sp)[0] for sp in dist_specs]

    els.append(_el(pid, "phalanges_manus", "right", " ".join(prox_paths + mid_paths + dist_paths), (44, 68, 260, 232), (192, 162), z_index=10, fill_hex=BONE_FILL_ALT, hit_priority=8))
    els.append(_el(pid, "phalanx_proximalis_manus", "right", " ".join(prox_paths), (50, 170, 240, 128), (192, 212), z_index=18, fill_hex=BONE_FILL, hit_priority=18))
    els.append(_el(pid, "phalanx_media_manus", "right", " ".join(mid_paths), (126, 114, 172, 100), (192, 146), z_index=18, fill_hex=BONE_FILL_LIGHT, hit_priority=18))
    els.append(_el(pid, "phalanx_distalis_manus", "right", " ".join(dist_paths), (44, 68, 260, 184), (192, 94), z_index=18, fill_hex=BONE_FILL, hit_priority=18))

    # Foreground palmar osteology accents: hook of hamate, scaphoid tubercle, sesamoids at thumb MCP
    accents = f"{ellipse_path(228, 382, 4.5, 4.0)} {ellipse_path(72, 298, 3.2, 2.8)} {ellipse_path(82, 294, 3.2, 2.8)}"
    ctx.append(_ctx("ctx_hand_accents", accents, "#FAF6EE", BONE_STROKE, 0.9, 0.85, above=True))
    return ctx, els


# ============================================================================
# 5. FOOT SUPERIOR (Dorsal view — right foot) — 400 x 560
# ============================================================================
def _build_foot_superior() -> Tuple[List[Dict], List[Dict]]:
    pid = "skeleton_foot_superior"
    ctx: List[Dict] = []
    els: List[Dict] = []

    foot_bg = (
        "M 152 534 C 126 502 112 430 114 338 C 116 244 96 154 114 78 "
        "C 122 46 160 46 168 78 L 176 118 C 186 60 216 54 222 92 "
        "C 236 72 260 78 262 112 C 278 96 298 110 294 146 "
        "C 308 146 316 172 304 208 C 290 290 286 382 268 474 "
        "C 258 522 230 544 196 544 C 176 544 162 540 152 534 Z"
    )
    ctx.append(_ctx("ctx_foot_silhouette", foot_bg, "#94A3B8", "#64748B", 1.4, 0.12, above=False))

    # 1. Calcaneus (large heel bone projecting posteriorly beneath talus)
    calc_pts = [(164, 412), (242, 404), (254, 456), (244, 514), (206, 534), (168, 520), (156, 466)]
    d, bb, anc = _poly(calc_pts)
    els.append(_el(pid, "calcaneus", "right", d, bb, (204, 468), z_index=12, fill_hex=BONE_FILL_ALT, hit_priority=12))

    # 2. Tuber calcanei (posterior heel tuberosity)
    tub_pts = [(170, 504), (240, 502), (236, 526), (204, 536), (172, 524)]
    d, bb, anc = _poly(tub_pts)
    els.append(_el(pid, "tuber_calcanei", "right", d, bb, (204, 518), z_index=18, fill_hex=BONE_FILL_LIGHT, hit_priority=22))

    # 3. Talus (trochlea dome + neck + rounded head overlapping anterior calcaneus)
    tal_pts = [(168, 362), (208, 356), (232, 394), (230, 444), (192, 454), (162, 434), (158, 394)]
    d, bb, anc = _poly(tal_pts)
    els.append(_el(pid, "talus", "right", d, bb, (194, 406), z_index=16, fill_hex=BONE_FILL_LIGHT, hit_priority=18))

    # 4. Navicular (curved boat-shaped medial bone articulating with talar head & 3 cuneiforms)
    nav_pts = [(134, 344), (170, 326), (212, 330), (214, 356), (174, 362), (136, 362)]
    d, bb, anc = _poly(nav_pts)
    els.append(_el(pid, "os_naviculare", "right", d, bb, (174, 344), z_index=16, fill_hex=BONE_FILL, hit_priority=20))

    # 5. Cuboid (blocky lateral tarsal articulating with calcaneus & MT IV–V)
    cub_pts = [(216, 316), (266, 318), (274, 366), (246, 396), (218, 386), (214, 346)]
    d, bb, anc = _poly(cub_pts)
    els.append(_el(pid, "os_cuboideum", "right", d, bb, (244, 354), z_index=16, fill_hex=BONE_FILL_ALT, hit_priority=20))

    # 6–8. Three wedge-shaped cuneiforms interlocking between navicular & MT I–III
    cuneiforms = [
        ("os_cuneiforme_mediale", [(124, 286), (160, 284), (162, 334), (130, 340), (122, 314)], BONE_FILL_LIGHT),
        ("os_cuneiforme_intermedium", [(162, 294), (188, 292), (188, 330), (164, 332)], BONE_FILL),
        ("os_cuneiforme_laterale", [(190, 290), (216, 294), (216, 332), (190, 330)], BONE_FILL_ALT),
    ]
    for sid, pts, col in cuneiforms:
        d, bb, anc = _poly(pts)
        els.append(_el(pid, sid, "right", d, bb, anc, z_index=18, fill_hex=col, hit_priority=22))

    # 9. Five sculpted metatarsals (stout hallux MT I + slender MT II–IV + lateral-base MT V!)
    mt_specs = [
        (142, 282, 138, 178, 24, 15, 22),   # MT I (robust hallux metatarsal)
        (176, 288, 184, 168, 14, 8.5, 13),  # MT II (longest!)
        (204, 288, 220, 176, 13.5, 8, 12.5),
        (230, 310, 252, 192, 13, 8, 12),
        (258, 316, 282, 214, 17, 8, 12),    # MT V (flared styloid tuberosity at base)
    ]
    mt_paths = [_phalanx_bone(*sp)[0] for sp in mt_specs]
    els.append(_el(pid, "ossa_metatarsi", "right", " ".join(mt_paths), (124, 162, 168, 162), (206, 236), z_index=14, fill_hex=BONE_FILL, hit_priority=12))
    mt1_d, mt1_bb, mt1_anc = _phalanx_bone(*mt_specs[0])
    els.append(_el(pid, "os_metatarsi_i", "right", mt1_d, mt1_bb, mt1_anc, z_index=20, fill_hex=BONE_FILL_LIGHT, hit_priority=22))

    # 10. Toe phalanges (stout 2-phalanx hallux + 3-phalanx toes II–V aligned inside silhouette!)
    toe_specs = [
        # Hallux (proximal + distal)
        (138, 170, 136, 120, 19, 13, 17, False),
        (136, 114, 135, 76, 16, 11, 15, True),
        # Toe II
        (184, 160, 188, 124, 11, 7, 10, False),
        (188, 118, 190, 96, 9, 6.2, 8.5, False),
        (190, 92, 192, 74, 8, 5.5, 7.5, True),
        # Toe III
        (220, 168, 226, 134, 10.5, 6.8, 9.5, False),
        (226, 128, 230, 108, 8.8, 6.0, 8.0, False),
        (230, 104, 232, 88, 7.8, 5.2, 7.2, True),
        # Toe IV
        (252, 184, 260, 152, 10, 6.5, 9, False),
        (260, 146, 264, 128, 8.2, 5.6, 7.5, False),
        (264, 124, 268, 110, 7.2, 4.8, 6.8, True),
        # Toe V
        (282, 206, 290, 180, 9.2, 6.0, 8.2, False),
        (290, 174, 294, 160, 7.5, 5.0, 7.0, False),
        (294, 156, 296, 144, 6.8, 4.5, 6.2, True),
    ]
    toe_paths = [_phalanx_bone(*sp)[0] for sp in toe_specs]
    els.append(_el(pid, "phalanges_pedis", "right", " ".join(toe_paths), (124, 70, 180, 140), (206, 128), z_index=18, fill_hex=BONE_FILL_LIGHT, hit_priority=16))

    # Foreground talar trochlea facet lines & hallux sesamoids
    troch = "M 176 392 Q 198 386 218 394 M 174 426 Q 198 420 220 426 M 176 392 L 174 426 M 218 394 L 220 426"
    ctx.append(_ctx("ctx_foot_trochlea", troch, None, SHADE_STROKE, 1.1, 0.72, above=True))
    return ctx, els


# ============================================================================
# 6. PELVIS ANTERIOR (Interlocking Pelvic Girdle) — 400 x 380
# ============================================================================
def _build_pelvis_anterior() -> Tuple[List[Dict], List[Dict]]:
    pid = "skeleton_pelvis_anterior"
    ctx: List[Dict] = []
    els: List[Dict] = []

    ctx.append(_ctx("ctx_pelvis_frame", capsule_path(200, 190, 356, 344), "#94A3B8", "#64748B", 1.1, 0.07, above=False))

    # 1. Sacrum (curved keystone wedge with alae + 4 pairs of pelvic sacral foramina!)
    sac_outer = (
        "M 152 104 Q 200 90 248 104 "
        "C 246 138 238 176 226 206 "
        "L 200 226 L 174 206 "
        "C 162 176 154 138 152 104 Z"
    )
    sac_holes = " ".join(
        f"{ellipse_path(200 - dx, y, 5.2, 4.2)} {ellipse_path(200 + dx, y, 5.2, 4.2)}"
        for dx, y in [(20, 130), (17, 154), (14, 178), (11, 198)]
    )
    els.append(_el(pid, "os_sacrum", "midline", f"{sac_outer} {sac_holes}", (152, 92, 96, 134), (200, 162), z_index=14, fill_hex=BONE_FILL_ALT, fill_rule="even_odd", hit_priority=12))

    # 2. Promontorium (anterior projecting upper lip of S1 vertebral body)
    prom_pts = [(174, 96), (226, 96), (220, 114), (200, 118), (180, 114)]
    d, bb, anc = _poly(prom_pts)
    els.append(_el(pid, "promontorium", "midline", d, bb, (200, 106), z_index=20, fill_hex=BONE_FILL_LIGHT, hit_priority=22))

    # 3. Coccyx (tapered terminal segments below sacral apex)
    coc_pts = [(186, 224), (214, 224), (208, 250), (200, 264), (192, 250)]
    d, bb, anc = _poly(coc_pts)
    els.append(_el(pid, "os_coccygis", "midline", d, bb, (200, 242), z_index=16, fill_hex=BONE_FILL, hit_priority=20))

    # 4. Ilium (broad flared iliac wing interlocking at SI joint, framing pelvic brim down to acetabulum!)
    ilium_r_pts = [
        (152, 108), (126, 76), (82, 74), (48, 106), (48, 154),
        (68, 182), (82, 214), (108, 232), (128, 218), (136, 184),
        (154, 152),
    ]
    for side, pts in (("right", ilium_r_pts), ("left", _mirror_pts(ilium_r_pts))):
        d, bb, anc = _poly(pts)
        els.append(_el(pid, "os_ilium", side, d, bb, anc, z_index=12, fill_hex=BONE_FILL, hit_priority=10))

    # 5. Crista iliaca (thickened superior arched rim of ilium)
    crest_r_pts = [
        (146, 100), (122, 68), (78, 66), (46, 96), (44, 126),
        (56, 124), (66, 96), (92, 82), (124, 88), (144, 110),
    ]
    for side, pts in (("right", crest_r_pts), ("left", _mirror_pts(crest_r_pts))):
        d, bb, anc = _poly(pts)
        els.append(_el(pid, "crista_iliaca", side, d, bb, anc, z_index=18, fill_hex=BONE_FILL_LIGHT, hit_priority=20))

    # 6. ASIS (Spina iliaca anterior superior — sharp anterolateral landmark)
    asis_r_pts = [(42, 146), (62, 144), (66, 166), (46, 168)]
    for side, pts in (("right", asis_r_pts), ("left", _mirror_pts(asis_r_pts))):
        d, bb, anc = _poly(pts)
        els.append(_el(pid, "spina_iliaca_anterior_superior", side, d, bb, anc, z_index=22, fill_hex=BONE_FILL_LIGHT, hit_priority=24))

    # 7. Ischium (lower-posterior loop from acetabulum through ischial spine/body/tuberosity/ramus)
    isch_r_pts = [
        (96, 236), (124, 240), (128, 266), (118, 294), (138, 306),
        (164, 294), (166, 314), (136, 330), (104, 326), (92, 294),
    ]
    for side, pts in (("right", isch_r_pts), ("left", _mirror_pts(isch_r_pts))):
        d, bb, anc = _poly(pts)
        els.append(_el(pid, "os_ischii", side, d, bb, anc, z_index=14, fill_hex=BONE_FILL_ALT, hit_priority=14))

    # 8. Pubis (superior & inferior pubic rami + pubic body meeting symphysis!)
    pub_r_pts = [
        (120, 224), (154, 244), (194, 256), (194, 298), (166, 312),
        (158, 296), (174, 282), (168, 264), (126, 248),
    ]
    for side, pts in (("right", pub_r_pts), ("left", _mirror_pts(pub_r_pts))):
        d, bb, anc = _poly(pts)
        els.append(_el(pid, "os_pubis", side, d, bb, anc, z_index=16, fill_hex=BONE_FILL, hit_priority=16))

    # 9. Symphysis pubica (midline fibrocartilage disc uniting left & right pubic bodies)
    sym_d = capsule_path(200, 278, 12, 42)
    els.append(_el(pid, "symphysis_pubica", "midline", sym_d, (194, 257, 12, 42), (200, 278), z_index=24, fill_hex=CARTILAGE_FILL, stroke_hex=CARTILAGE_STROKE, hit_priority=24))

    # 10. Acetabulum (deep horseshoe hip-joint socket at junction of ilium, ischium, pubis)
    for side, ax in (("right", 96.0), ("left", 304.0)):
        ac_d = f"{ellipse_path(ax, 232, 24, 26)} {ellipse_path(ax + (-4 if side == 'right' else 4), 234, 12, 14)}"
        els.append(_el(pid, "acetabulum", side, ac_d, (ax - 24, 206, 48, 52), (ax, 232), z_index=22, fill_hex="#D5C8A6", fill_rule="even_odd", hit_priority=22))

    # 11. Foramen obturatum (true ring opening framed by pubic & ischial rami)
    for side, ox in (("right", 144.0), ("left", 256.0)):
        obt_d = f"{ellipse_path(ox, 280, 22, 18)} {ellipse_path(ox, 280, 14, 11)}"
        els.append(_el(pid, "foramen_obturatum", side, obt_d, (ox - 22, 262, 44, 36), (ox, 280), z_index=20, fill_hex="#D9CEB4", fill_rule="even_odd", hit_priority=20, opacity=0.86))

    # 12. Tuber ischiadicum (thickened sit-bone prominence on inferior ischium)
    tub_r_pts = [(98, 306), (126, 308), (138, 324), (118, 336), (98, 326)]
    for side, pts in (("right", tub_r_pts), ("left", _mirror_pts(tub_r_pts))):
        d, bb, anc = _poly(pts)
        els.append(_el(pid, "tuber_ischiadicum", side, d, bb, anc, z_index=22, fill_hex=BONE_FILL_LIGHT, hit_priority=24))

    # Foreground osteology lines: iliac fossa contour, arcuate pelvic brim line, sacral transverse ridges
    relief = (
        "M 76 112 Q 96 150 128 164 M 324 112 Q 304 150 272 164 "
        "M 180 140 L 220 140 M 182 164 L 218 164 M 186 186 L 214 186 "
        "M 152 108 L 154 152 M 248 108 L 246 152"  # SI joint seams
    )
    ctx.append(_ctx("ctx_pelvis_relief", relief, None, SHADE_STROKE, 1.1, 0.72, above=True))
    return ctx, els


# ============================================================================
# DISPATCHERS
# ============================================================================
def build_skeleton_plate_data(plate_id: str) -> Tuple[List[Dict], List[Dict]]:
    if plate_id == "skeleton_skull_anterior":
        return _build_skull_anterior()
    if plate_id == "skeleton_skull_lateral":
        return _build_skull_lateral()
    if plate_id == "skeleton_spine_lateral":
        return _build_spine_lateral()
    if plate_id == "skeleton_hand_anterior":
        return _build_hand_anterior()
    if plate_id == "skeleton_foot_superior":
        return _build_foot_superior()
    if plate_id == "skeleton_pelvis_anterior":
        return _build_pelvis_anterior()
    raise ValueError(f"Unsupported custom skeleton plate: {plate_id}")


def skeleton_whole_body_overlays(plate_id: str) -> List[Dict]:
    """Rich osteological context + surface relief overlays for whole-body skeleton plates
    (skeleton_anterior, skeleton_posterior, skeleton_lateral)."""
    out: List[Dict] = []
    if plate_id == "skeleton_anterior":
        # Foreground osteology details: cranial sutures, dental line, sternal angle, costal cartilage sheen, iliac crest & patellar lines
        relief = (
            "M 176 48 Q 200 40 224 48 "                   # coronal suture
            "M 186 106 L 214 106 M 192 103 L 192 109 M 200 103 L 200 109 M 208 103 L 208 109 "  # teeth
            "M 188 196 L 212 196 M 192 222 L 208 222 M 194 244 L 206 244 "  # sternal angle & sternebrae
            "M 154 388 Q 170 408 184 416 M 246 388 Q 230 408 216 416 "      # pelvic brim relief
            "M 146 434 L 160 426 M 254 434 L 240 426"                        # intertrochanteric line
        )
        out.append(_ctx("ctx_skel_ant_relief", relief, None, SHADE_STROKE, 1.0, 0.72, above=True))

    elif plate_id == "skeleton_posterior":
        # Fix posterior cranium detail: sagittal & lambdoid sutures + nuchal line + vertebral spinous ridge!
        relief = (
            "M 200 30 L 200 66 M 200 66 L 172 90 M 200 66 L 228 90 "  # sagittal & lambdoid sutures
            "M 176 96 Q 200 90 224 96 "                               # superior nuchal line
            + " ".join(f"M 197 {138 + i * 11} L 203 {138 + i * 11}" for i in range(21))  # spinous process ticks
        )
        out.append(_ctx("ctx_skel_post_relief", relief, None, SHADE_STROKE, 1.1, 0.78, above=True))

    elif plate_id == "skeleton_lateral":
        # Complete anatomical lateral skeleton context behind the 8 selectable lateral bones
        # (S-curved spine, lateral sternum/clavicle, scapula, radius/ulna/hand, calcaneus/foot!)
        spine_pts = [(208, 128), (206, 164), (220, 212), (222, 268), (210, 326), (206, 368), (220, 412)]
        spine_d = "M " + " L ".join(f"{fmt(x)} {fmt(y)}" for x, y in spine_pts)
        bones_ctx = (
            # S-curved lateral vertebral bodies + spinous ridges
            " ".join(capsule_path(x, y, 12, 16) for x, y in [(208, 134), (206, 156), (214, 182), (220, 208), (222, 236), (220, 264), (214, 294), (208, 324), (206, 354), (216, 388)])
            + " " + capsule_path(184, 224, 8, 72)                     # lateral sternum
            + " " + capsule_path(216, 206, 16, 46)                    # lateral scapula
            + " " + capsule_path(202, 388, 9, 108)                    # lateral forearm (radius/ulna)
            + " " + capsule_path(200, 468, 12, 46)                    # lateral hand
            + " " + "M 218 762 L 222 796 L 172 802 L 178 784 L 198 762 Z"  # lateral foot (talus/calcaneus/metatarsals)
        )
        out.append(_ctx("ctx_skel_lat_support", bones_ctx, BONE_FILL_DEEP, BONE_STROKE, 1.1, 0.42, above=False))
        out.append(_ctx("ctx_skel_lat_spine_line", spine_d, None, BONE_STROKE, 1.4, 0.55, above=False))
    return out


def refine_whole_body_skeleton_element(plate_id: str, el: Dict) -> Dict:
    """Upgrades specific schematic elements on whole-body skeleton plates (e.g., posterior
    cranial vault bones) so they interlock cleanly with the cranium silhouette."""
    if plate_id == "skeleton_posterior":
        sid = el["structureId"]
        side = el["side"]
        if sid == "os_parietale":
            pts = [(199, 30), (174, 34), (162, 54), (164, 76), (186, 72), (199, 64)]
            if side == "right":
                pts = _mirror_pts(pts)
            d, bb, anc = _poly(pts)
            return {
                **el,
                "svgPath": d,
                "fillHex": BONE_FILL_LIGHT,
                "boundingBox": {"x": round(bb[0], 1), "y": round(bb[1], 1), "width": round(bb[2], 1), "height": round(bb[3], 1)},
                "labelAnchor": {"x": round(anc[0], 1), "y": round(anc[1], 1)},
            }
        if sid == "os_occipitale":
            pts = [(200, 64), (228, 76), (232, 98), (218, 114), (200, 118), (182, 114), (168, 98), (172, 76)]
            d, bb, anc = _poly(pts)
            return {
                **el,
                "svgPath": d,
                "fillHex": BONE_FILL_ALT,
                "boundingBox": {"x": round(bb[0], 1), "y": round(bb[1], 1), "width": round(bb[2], 1), "height": round(bb[3], 1)},
                "labelAnchor": {"x": round(anc[0], 1), "y": round(anc[1], 1)},
            }
    return el

