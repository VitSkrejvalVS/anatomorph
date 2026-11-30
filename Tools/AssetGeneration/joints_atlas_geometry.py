#!/usr/bin/env python3
"""High-detail medical-atlas vector geometry for Anatomorf's Articular System
(Klouby a vazy / Systema articulare) — 13 interactive plates.

Plates:
  1.  joints_overview_anterior  (400x840) — Full human body with ghosted skeleton & 14 highlighted major joints
  2.  joints_synovial_section   (440x480) — Longitudinal coronal section of a synovial joint (bone, cartilage, synovium, capsule, disc, bursa)
  3.  joints_knee_anterior      (440x480) — Right knee anterior view (ACL, PCL, MCL, LCL, menisci, transverse lig.)
  4.  joints_knee_sagittal      (440x480) — Right knee sagittal section (quadriceps tendon, patella, patellar lig., Hoffa fat pad, suprapatellar bursa, cruciates, cartilage)
  5.  joints_shoulder_anterior  (440x480) — Right shoulder anterior view (AC, CC, CA, glenohumeral ligs, supraspinatus & long biceps tendons)
  6.  joints_shoulder_coronal   (440x480) — Right shoulder coronal section (humeral head seating, glenoid labrum, subacromial bursa, supraspinatus, biceps tendon, capsule)
  7.  joints_hip_anterior       (440x480) — Right hip anterior view (iliofemoral Y-ligament, pubofemoral, ischiofemoral, capsule)
  8.  joints_hip_coronal        (440x480) — Right hip coronal section (deep acetabular seating, acetabular labrum, transverse acetabular lig., lig. capitis femoris, cartilage, capsule)
  9.  joints_elbow_anterior     (440x480) — Right elbow anterior view (humeral trochlea/capitulum, annular lig., UCL, RCL, interosseous membrane)
  10. joints_ankle_lateral      (440x480) — Right ankle lateral view (ATFL, CFL, PTFL, tibiofibular syndesmosis, Achilles tendon, plantar fascia)
  11. joints_ankle_medial       (440x480) — Right ankle medial view (deltoid ligament 4-band fan, spring ligament, Achilles tendon, plantar fascia)
  12. joints_wrist_anterior     (440x480) — Right wrist palmar view (8 carpal bones, flexor retinaculum / carpal tunnel, TFCC, radial & ulnar collateral ligs)
  13. joints_spine_ligaments    (440x480) — Lumbar spine sagittal cutaway (ALL, PLL, lig. flavum, interspinous lig., facet joints, anulus fibrosus & nucleus pulposus)
"""

import math
from typing import Dict, List, Optional, Tuple

from vector_geometry import (
    bbox_of_pts,
    closed_smooth_poly,
    ellipse_path,
    fmt,
)

JOINT_DETAIL_VB = (0, 0, 440, 480)
JOINT_OVERVIEW_VB = (0, 0, 400, 840)

JOINTS_PLATE_DEFINITIONS = [
    ("joints_overview_anterior", "Klouby těla – přehled zepředu", "joints", "Joints", "anterior", ["superficial"], "superficial", "whole_body", "neutral", JOINT_OVERVIEW_VB),
    ("joints_synovial_section", "Stavba synoviálního kloubu – řez", "joints", "Joints", "coronal_section", ["internal"], "internal", "lower_limb", "neutral", JOINT_DETAIL_VB),
    ("joints_knee_anterior", "Kolenní kloub – zepředu", "joints", "Joints", "anterior", ["superficial"], "superficial", "lower_limb", "neutral", JOINT_DETAIL_VB),
    ("joints_knee_sagittal", "Kolenní kloub – sagitální řez", "joints", "Joints", "sagittal_section", ["internal"], "internal", "lower_limb", "neutral", JOINT_DETAIL_VB),
    ("joints_shoulder_anterior", "Ramenní kloub – zepředu", "joints", "Joints", "anterior", ["superficial"], "superficial", "upper_limb", "neutral", JOINT_DETAIL_VB),
    ("joints_shoulder_coronal", "Ramenní kloub – frontální řez", "joints", "Joints", "coronal_section", ["internal"], "internal", "upper_limb", "neutral", JOINT_DETAIL_VB),
    ("joints_hip_anterior", "Kyčelní kloub – zepředu", "joints", "Joints", "anterior", ["superficial"], "superficial", "pelvis", "neutral", JOINT_DETAIL_VB),
    ("joints_hip_coronal", "Kyčelní kloub – frontální řez", "joints", "Joints", "coronal_section", ["internal"], "internal", "pelvis", "neutral", JOINT_DETAIL_VB),
    ("joints_elbow_anterior", "Loketní kloub – zepředu", "joints", "Joints", "anterior", ["superficial"], "superficial", "upper_limb", "neutral", JOINT_DETAIL_VB),
    ("joints_ankle_lateral", "Hlezenní kloub – zevní pohled", "joints", "Joints", "lateral_right", ["superficial"], "superficial", "foot", "neutral", JOINT_DETAIL_VB),
    ("joints_ankle_medial", "Hlezenní kloub – vnitřní pohled", "joints", "Joints", "lateral_left", ["superficial"], "superficial", "foot", "neutral", JOINT_DETAIL_VB),
    ("joints_wrist_anterior", "Zápěstní kloub a karpální tunel", "joints", "Joints", "anterior", ["superficial"], "superficial", "hand", "neutral", JOINT_DETAIL_VB),
    ("joints_spine_ligaments", "Vazy páteře a meziobratlové ploténky", "joints", "Joints", "sagittal_section", ["internal"], "internal", "spine", "neutral", JOINT_DETAIL_VB),
]

JOINTS_CUSTOM_PLATE_IDS = {p[0] for p in JOINTS_PLATE_DEFINITIONS}

# Medical-atlas articular palette (harmonious with Clinical Lightbox Workbench)
BONE_FILL = "#EDE4CE"
BONE_FILL_LIGHT = "#F4EEE0"
BONE_FILL_DEEP = "#DFD3B8"
BONE_STROKE = "#6E5F47"
SPONGIOSA_STROKE = "#A69477"

CARTILAGE_FILL = "#A6D4E6"
CARTILAGE_STROKE = "#3F7A94"
FIBROCART_FILL = "#7AB5CC"
FIBROCART_STROKE = "#2F667E"

LIGAMENT_FILL = "#DCE9E6"
LIGAMENT_FILL_WARM = "#E5E0CE"
LIGAMENT_FILL_DEEP = "#B8D6D1"
LIGAMENT_STROKE = "#2C6B6E"

TENDON_FILL = "#E6E9ED"
TENDON_STROKE = "#54687A"
MUSCLE_CTX_FILL = "#B84F45"
MUSCLE_CTX_STROKE = "#752A24"

CAPSULE_FILL = "#CFE6E8"
CAPSULE_STROKE = "#2E7880"
SYNOVIUM_FILL = "#D96B6B"
SYNOVIUM_STROKE = "#8F3136"
CAVITY_FILL = "#D6EFF5"
CAVITY_STROKE = "#4C9AB0"

BURSA_FILL = "#90CFE3"
BURSA_STROKE = "#2D7791"
FAT_FILL = "#F2D27A"
FAT_STROKE = "#A8832A"
ELASTIC_LIG_FILL = "#EED27B"
ELASTIC_LIG_STROKE = "#997A22"

JOINT_HIGHLIGHT_FILL = "#2A9D9D"
JOINT_HIGHLIGHT_STROKE = "#175C5E"
JOINT_HIGHLIGHT_SOFT = "#56B4B4"

FIBER_STROKE = "#4A8082"
TENDON_FIBER_STROKE = "#7A8C9C"


def _ctx(
    cid: str,
    svg_path: str,
    fill_hex: Optional[str] = None,
    stroke_hex: Optional[str] = "#64748B",
    stroke_width: float = 1.2,
    opacity: float = 0.85,
    above: bool = False,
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
    fill_hex: Optional[str] = LIGAMENT_FILL,
    stroke_hex: str = LIGAMENT_STROKE,
    stroke_width: float = 1.35,
    kind: str = "filled_region",
    layer: str = "superficial",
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
        "layer": layer,
        "boundingBox": {
            "x": round(x, 1),
            "y": round(y, 1),
            "width": round(max(6.0, w), 1),
            "height": round(max(6.0, h), 1),
        },
        "labelAnchor": {"x": round(anc[0], 1), "y": round(anc[1], 1)},
        "hitPriority": hit_priority,
        "hitWidth": 16.0 if kind != "filled_region" else 0.0,
        "fillRule": fill_rule,
        "transform": None,
    }


def _poly(pts: List[Tuple[float, float]]) -> Tuple[str, Tuple[float, float, float, float], Tuple[float, float]]:
    return closed_smooth_poly(pts)


def _mirror_pts(pts: List[Tuple[float, float]], cx: float = 200.0) -> List[Tuple[float, float]]:
    return [(2.0 * cx - x, y) for x, y in pts]


def _band(
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    w1: float,
    w2: float,
    bend: float = 0.0,
) -> Tuple[str, Tuple[float, float, float, float], Tuple[float, float]]:
    """Sculpted ligament/tendon band between p1 and p2 with flared insertions and optional curve."""
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    L = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux

    def pt(t: float, lat: float) -> Tuple[float, float]:
        arch = math.sin(math.pi * t) * bend
        return (
            x1 + ux * t * L + nx * (lat + arch),
            y1 + uy * t * L + ny * (lat + arch),
        )

    wm = 0.42 * (w1 + w2) * 0.85
    pts = [
        pt(0.0, -w1 * 0.50),
        pt(0.25, -wm * 0.52),
        pt(0.50, -wm * 0.48),
        pt(0.75, -wm * 0.52),
        pt(1.0, -w2 * 0.50),
        pt(1.0, w2 * 0.50),
        pt(0.75, wm * 0.52),
        pt(0.50, wm * 0.48),
        pt(0.25, wm * 0.52),
        pt(0.0, w1 * 0.50),
    ]
    return closed_smooth_poly(pts)


def _fiber_lines(
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    w1: float,
    w2: float,
    count: int = 3,
    bend: float = 0.0,
) -> str:
    """Open parallel collagen fiber striation strokes along a ligament/tendon band (never filled!)."""
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    L = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    parts: List[str] = []
    for i in range(count):
        frac = -0.28 + 0.56 * (i / max(1, count - 1)) if count > 1 else 0.0
        s = (x1 + ux * L * 0.10 + nx * (w1 * frac), y1 + uy * L * 0.10 + ny * (w1 * frac))
        m = (x1 + ux * L * 0.50 + nx * (0.5 * (w1 + w2) * frac * 0.8 + bend), y1 + uy * L * 0.50 + ny * (0.5 * (w1 + w2) * frac * 0.8 + bend))
        e = (x1 + ux * L * 0.90 + nx * (w2 * frac), y1 + uy * L * 0.90 + ny * (w2 * frac))
        parts.append(f"M {fmt(s[0])} {fmt(s[1])} Q {fmt(m[0])} {fmt(m[1])} {fmt(e[0])} {fmt(e[1])}")
    return " ".join(parts)


def _combine(items: List[Tuple[str, Tuple[float, float, float, float], Tuple[float, float]]]) -> Tuple[str, Tuple[float, float, float, float], Tuple[float, float]]:
    d = " ".join(it[0] for it in items)
    min_x = min(it[1][0] for it in items)
    min_y = min(it[1][1] for it in items)
    max_x = max(it[1][0] + it[1][2] for it in items)
    max_y = max(it[1][1] + it[1][3] for it in items)
    anc = (
        sum(it[2][0] for it in items) / len(items),
        sum(it[2][1] for it in items) / len(items),
    )
    return d, (min_x, min_y, max_x - min_x, max_y - min_y), anc


# =============================================================================
# 1. OVERVIEW — FULL BODY WITH GHOSTED SKELETON & 14 HIGHLIGHTED MAJOR JOINTS
# =============================================================================
def _build_overview_anterior() -> Tuple[List[Dict], List[Dict]]:
    pid = "joints_overview_anterior"
    ctx: List[Dict] = []
    els: List[Dict] = []

    # Refined anatomical body silhouette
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
    ctx.append(_ctx("ctx_body_joints_overview", body, "#94A3B8", "#64748B", 1.4, 0.14, above=False))

    # Ghosted high-detail anterior skeleton (non-interactive osteology bed so joint seating is crystal clear)
    def add_bone_ctx(cid: str, pts: List[Tuple[float, float]], fill: str = BONE_FILL, op: float = 0.72) -> None:
        d, _, _ = _poly(pts)
        ctx.append(_ctx(cid, d, fill, BONE_STROKE, 1.0, op, above=False))

    # Cranium + mandible
    cranium_pts = [
        (200, 32), (222, 36), (233, 55), (232, 82), (222, 98),
        (214, 114), (200, 120), (186, 114), (178, 98), (168, 82),
        (167, 55), (178, 36),
    ]
    add_bone_ctx("ctx_skull", cranium_pts, BONE_FILL_LIGHT, 0.78)
    # Orbits & nasal cavity subtle shadow
    ctx.append(_ctx("ctx_orbits", ellipse_path(188, 72, 8.5, 6.5) + " " + ellipse_path(212, 72, 8.5, 6.5), "#9A8B74", None, 0.0, 0.28, above=False))
    # Cervical, thoracic, lumbar vertebral column
    spine_pts = [(194, 122), (206, 122), (208, 260), (210, 368), (200, 384), (190, 368), (192, 260)]
    add_bone_ctx("ctx_spine", spine_pts, BONE_FILL_DEEP, 0.70)
    # Ribcage + sternum
    sternum_pts = [(192, 174), (208, 174), (206, 200), (204, 272), (200, 286), (196, 272), (194, 200)]
    add_bone_ctx("ctx_sternum", sternum_pts, BONE_FILL_LIGHT, 0.78)
    rib_strokes: List[str] = []
    for i in range(9):
        ry = 182 + i * 14.5
        span = 42 + math.sin(i / 8.0 * math.pi) * 20
        dip = 8 + i * 1.4
        rib_strokes.append(f"M 193 {fmt(ry)} C {fmt(193 - span * 0.6)} {fmt(ry - 4)} {fmt(200 - span)} {fmt(ry + dip * 0.5)} {fmt(200 - span * 0.85)} {fmt(ry + dip)}")
        rib_strokes.append(f"M 207 {fmt(ry)} C {fmt(207 + span * 0.6)} {fmt(ry - 4)} {fmt(200 + span)} {fmt(ry + dip * 0.5)} {fmt(200 + span * 0.85)} {fmt(ry + dip)}")
    ctx.append(_ctx("ctx_ribs", " ".join(rib_strokes), None, BONE_STROKE, 2.2, 0.45, above=False))

    # Pelvis (iliac wings + pubis + ischium + sacrum)
    pelvis_r = [
        (190, 364), (170, 344), (144, 348), (138, 376), (148, 412),
        (164, 434), (186, 436), (196, 422), (192, 396),
    ]
    add_bone_ctx("ctx_pelvis_r", pelvis_r, BONE_FILL, 0.76)
    add_bone_ctx("ctx_pelvis_l", _mirror_pts(pelvis_r), BONE_FILL, 0.76)
    add_bone_ctx("ctx_sacrum", [(186, 362), (214, 362), (209, 398), (200, 414), (191, 398)], BONE_FILL_DEEP, 0.78)

    # Bilateral long bones (clavicle, scapula ghost, humerus, radius, ulna, hand, femur, patella, tibia, fibula, foot)
    clav_r = [(192, 174), (168, 166), (142, 168), (126, 176), (128, 183), (146, 176), (172, 174), (192, 181)]
    scap_r = [(134, 184), (164, 186), (160, 244), (142, 232)]
    hum_r = [(126, 192), (114, 198), (110, 224), (108, 286), (104, 314), (122, 316), (122, 286), (124, 226), (132, 206)]
    rad_r = [(106, 326), (98, 330), (92, 386), (86, 434), (97, 436), (102, 386), (110, 336)]
    uln_r = [(119, 322), (111, 328), (108, 384), (103, 432), (111, 433), (116, 382), (122, 334)]
    hand_r = [(86, 444), (110, 444), (113, 474), (106, 502), (96, 504), (84, 492), (80, 466)]
    fem_r = [(154, 414), (140, 422), (138, 444), (148, 514), (154, 578), (150, 594), (174, 594), (172, 572), (164, 508), (162, 438), (168, 424)]
    pat_r = [(156, 588), (168, 588), (170, 600), (162, 606), (154, 600)]
    tib_r = [(152, 610), (176, 610), (172, 636), (171, 718), (174, 756), (158, 758), (158, 716), (156, 638)]
    fib_r = [(146, 618), (152, 620), (151, 714), (153, 760), (147, 760), (144, 712)]
    foot_r = [(150, 768), (174, 768), (178, 796), (168, 808), (146, 804), (142, 788)]

    for name, pts, op in [
        ("clav", clav_r, 0.80), ("scap", scap_r, 0.45), ("hum", hum_r, 0.78),
        ("rad", rad_r, 0.78), ("uln", uln_r, 0.76), ("hand", hand_r, 0.72),
        ("fem", fem_r, 0.80), ("pat", pat_r, 0.82), ("tib", tib_r, 0.80),
        ("fib", fib_r, 0.74), ("foot", foot_r, 0.72),
    ]:
        add_bone_ctx(f"ctx_{name}_r", pts, BONE_FILL, op)
        add_bone_ctx(f"ctx_{name}_l", _mirror_pts(pts), BONE_FILL, op)

    # Interactive highlighted major joints — glowing teal articular capsules with crisp rings
    def add_bilat_joint(
        sid: str,
        cx_r: float,
        cy: float,
        rx: float,
        ry: float,
        z: int,
        fill: str = JOINT_HIGHLIGHT_FILL,
        stroke: str = JOINT_HIGHLIGHT_STROKE,
    ) -> None:
        # Viewer-left = anatomical right ("right"); Viewer-right = anatomical left ("left")
        for side, cx in [("right", cx_r), ("left", 400.0 - cx_r)]:
            d = ellipse_path(cx, cy, rx, ry)
            bb = (cx - rx, cy - ry, rx * 2, ry * 2)
            els.append(_el(pid, sid, side, d, bb, (cx, cy), z, fill, stroke, 1.5, opacity=0.86))
            # Subtle inner specular articular highlight ring (non-interactive overlay)
            inner = ellipse_path(cx, cy, rx * 0.56, ry * 0.56)
            ctx.append(_ctx(f"ctx_ring_{sid}_{side}", inner, "#E0F7F7", "#FFFFFF", 0.9, 0.55, above=True))

    # 1. TMJ (Čelistní kloub)
    add_bilat_joint("articulatio_temporomandibularis", 173, 92, 7.5, 7.5, 30)
    # 2. SC (Hrudně-klíční kloub)
    add_bilat_joint("articulatio_sternoclavicularis", 188, 177, 7.5, 6.5, 32)
    # 3. AC (Nadpažkově-klíční kloub)
    add_bilat_joint("articulatio_acromioclavicularis", 128, 176, 8.5, 6.5, 34)
    # 4. Shoulder (Ramenní kloub)
    add_bilat_joint("articulatio_humeri", 124, 198, 14.0, 14.5, 36)
    # 5. Elbow (Loketní kloub)
    add_bilat_joint("articulatio_cubiti", 112, 320, 13.5, 11.5, 38)
    # 6. Wrist (Zápěstní kloub)
    add_bilat_joint("articulatio_radiocarpea", 98, 439, 13.0, 8.5, 40)
    # 7. Hand joints (Klouby ruky — MCP/IP cluster band)
    for side, s in [("right", -1.0), ("left", 1.0)]:
        pts = [
            (200 + s * 116, 466), (200 + s * 88, 464), (200 + s * 86, 484), (200 + s * 114, 488),
        ]
        d, bb, anc = _poly(pts)
        els.append(_el(pid, "articulationes_manus", side, d, bb, anc, 42, JOINT_HIGHLIGHT_SOFT, JOINT_HIGHLIGHT_STROKE, 1.35, opacity=0.84))
    # 8. Intervertebral facet joints (Meziobratlové klouby — midline chain along spine)
    iv_parts = []
    for iy in [142, 162, 206, 232, 258, 286, 314, 342]:
        iv_parts.append(ellipse_path(200, iy, 9.5, 4.8))
    els.append(_el(pid, "articulationes_intervertebrales", "midline", " ".join(iv_parts), (190, 137, 20, 210), (200, 298), 28, JOINT_HIGHLIGHT_SOFT, JOINT_HIGHLIGHT_STROKE, 1.2, opacity=0.84))
    # 9. Sacroiliac (Křížokyčelní kloub)
    add_bilat_joint("articulatio_sacroiliaca", 184, 378, 7.5, 16.0, 44, JOINT_HIGHLIGHT_SOFT)
    # 10. Pubic symphysis (Stydká spona — shared with skeletal)
    d_sym = ellipse_path(200, 430, 8.5, 10.5)
    els.append(_el(pid, "symphysis_pubica", "midline", d_sym, (191.5, 419.5, 17, 21), (200, 430), 46, CARTILAGE_FILL, CARTILAGE_STROKE, 1.4, opacity=0.92))
    # 11. Hip (Kyčelní kloub)
    add_bilat_joint("articulatio_coxae", 156, 414, 15.5, 15.5, 48)
    # 12. Knee (Kolenní kloub)
    add_bilat_joint("articulatio_genus", 162, 600, 17.5, 15.0, 50)
    # 13. Ankle (Hlezenní kloub)
    add_bilat_joint("articulatio_talocruralis", 162, 762, 14.5, 10.5, 52)
    # 14. Foot joints (Klouby nohy)
    add_bilat_joint("articulationes_pedis", 159, 792, 16.0, 8.5, 54, JOINT_HIGHLIGHT_SOFT)

    return ctx, els


# =============================================================================
# 2. SYNOVIAL JOINT — GENERAL CORONAL CROSS-SECTION
# =============================================================================
def _build_synovial_section() -> Tuple[List[Dict], List[Dict]]:
    pid = "joints_synovial_section"
    ctx: List[Dict] = []
    els: List[Dict] = []

    # Proximal bone epiphysis (non-interactive osteology with trabeculae)
    upper_bone = [
        (168, 22), (272, 22), (274, 96), (294, 142), (304, 184),
        (288, 206), (220, 214), (152, 206), (136, 184), (146, 142), (166, 96),
    ]
    d_ub, _, _ = _poly(upper_bone)
    ctx.append(_ctx("ctx_upper_bone", d_ub, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))
    # Upper bone cancellous trabeculae & medullary cavity shading
    ctx.append(_ctx(
        "ctx_upper_trabeculae",
        "M 186 24 L 186 96 C 186 130 254 130 254 96 L 254 24 "
        "M 176 116 Q 220 156 264 116 M 162 146 Q 220 186 278 146 "
        "M 178 192 Q 204 150 220 120 M 262 192 Q 236 150 220 120",
        None, SPONGIOSA_STROKE, 1.1, 0.48, above=False,
    ))

    # Distal bone epiphysis
    lower_bone = [
        (134, 282), (154, 266), (220, 272), (286, 266), (306, 282),
        (296, 336), (274, 384), (272, 458), (168, 458), (166, 384), (144, 336),
    ]
    d_lb, _, _ = _poly(lower_bone)
    ctx.append(_ctx("ctx_lower_bone", d_lb, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))
    ctx.append(_ctx(
        "ctx_lower_trabeculae",
        "M 186 456 L 186 382 C 186 350 254 350 254 382 L 254 456 "
        "M 164 316 Q 220 286 276 316 M 176 346 Q 220 318 264 346 "
        "M 176 286 Q 204 334 220 364 M 264 286 Q 236 334 220 364",
        None, SPONGIOSA_STROKE, 1.1, 0.48, above=False,
    ))

    # Gliding tendon passing over the right side of the joint (context for bursa!)
    tendon_ctx = [(336, 46), (360, 46), (370, 178), (376, 248), (366, 344), (344, 344), (350, 248), (344, 178)]
    d_tctx, _, _ = _poly(tendon_ctx)
    ctx.append(_ctx("ctx_gliding_tendon", d_tctx, TENDON_FILL, TENDON_STROKE, 1.2, 0.85, above=False))

    # 1. Joint capsule outer envelope (capsula_articularis) — backdrop band bridging both bones
    cap_left = [(134, 146), (112, 186), (104, 240), (112, 294), (136, 326), (148, 316), (128, 282), (124, 240), (128, 198), (146, 156)]
    cap_right = [(306, 146), (328, 186), (336, 240), (328, 294), (304, 326), (292, 316), (312, 282), (316, 240), (312, 198), (294, 156)]
    d_cap, bb_cap, _ = _combine([_poly(cap_left), _poly(cap_right)])
    els.append(_el(pid, "capsula_articularis", "midline", d_cap, bb_cap, (116, 240), 12, CAPSULE_FILL, CAPSULE_STROKE, 1.5, layer="internal"))

    # 2. Fibrous layer of capsule (membrana_fibrosa) — dense outer fibrous band on left wall
    mf_pts = [(132, 136), (102, 182), (94, 240), (102, 298), (134, 336), (142, 328), (114, 292), (106, 240), (114, 188), (140, 144)]
    d_mf, bb_mf, anc_mf = _poly(mf_pts)
    els.append(_el(pid, "membrana_fibrosa", "midline", d_mf, bb_mf, (104, 240), 18, LIGAMENT_FILL_WARM, LIGAMENT_STROKE, 1.4, layer="internal"))

    # 3. Periosteum (periosteum) — clinging sleeve on upper & lower shafts continuous with membrana fibrosa
    per_l1 = [(161, 24), (168, 24), (166, 98), (146, 144), (138, 140), (158, 96)]
    per_r1 = [(272, 24), (279, 24), (282, 96), (302, 140), (294, 144), (274, 98)]
    per_l2 = [(138, 332), (146, 328), (166, 382), (168, 456), (161, 456), (158, 384)]
    per_r2 = [(294, 328), (302, 332), (282, 384), (279, 456), (272, 456), (274, 382)]
    d_per, bb_per, _ = _combine([_poly(per_l1), _poly(per_r1), _poly(per_l2), _poly(per_r2)])
    els.append(_el(pid, "periosteum", "midline", d_per, bb_per, (158, 86), 20, "#D8C89E", "#7A653A", 1.2, layer="internal"))

    # 4. Articular cavity filled with synovial fluid (cavitas_articularis)
    cav_pts = [
        (134, 198), (158, 218), (220, 224), (282, 218), (306, 198),
        (312, 240), (306, 274), (284, 258), (220, 264), (156, 258),
        (134, 274), (128, 240),
    ]
    d_cav, bb_cav, anc_cav = _poly(cav_pts)
    els.append(_el(pid, "cavitas_articularis", "midline", d_cav, bb_cav, (220, 242), 22, CAVITY_FILL, CAVITY_STROKE, 1.1, layer="internal", opacity=0.90))

    # 5. Synovial membrane (membrana_synovialis) — vascular crimson inner lining with synovial folds
    syn_l = [(140, 174), (126, 200), (122, 240), (126, 280), (140, 304), (148, 296), (136, 274), (132, 240), (136, 206), (148, 182)]
    syn_r = [(300, 174), (314, 200), (318, 240), (314, 280), (300, 304), (292, 296), (304, 274), (308, 240), (304, 206), (292, 182)]
    d_syn, bb_syn, _ = _combine([_poly(syn_l), _poly(syn_r)])
    els.append(_el(pid, "membrana_synovialis", "midline", d_syn, bb_syn, (306, 204), 26, SYNOVIUM_FILL, SYNOVIUM_STROKE, 1.3, layer="internal"))

    # 6. Hyaline articular cartilage caps (cartilago_articularis) — upper & lower glossy ice-blue caps
    cart_up = [(138, 182), (154, 204), (220, 212), (286, 204), (302, 182), (304, 198), (286, 220), (220, 228), (154, 220), (136, 198)]
    cart_lo = [(136, 276), (156, 256), (220, 262), (284, 256), (304, 276), (300, 290), (282, 270), (220, 276), (158, 270), (140, 290)]
    d_cart, bb_cart, _ = _combine([_poly(cart_up), _poly(cart_lo)])
    els.append(_el(pid, "cartilago_articularis", "midline", d_cart, bb_cart, (220, 218), 30, CARTILAGE_FILL, CARTILAGE_STROKE, 1.4, layer="internal"))

    # 7. Fibrocartilaginous articular disc (discus_articularis) — biconcave wedge across joint space
    disc_pts = [(134, 232), (178, 236), (220, 238), (262, 236), (306, 232), (306, 252), (262, 246), (220, 244), (178, 246), (134, 252)]
    d_disc, bb_disc, anc_disc = _poly(disc_pts)
    els.append(_el(pid, "discus_articularis", "midline", d_disc, bb_disc, (220, 242), 34, FIBROCART_FILL, FIBROCART_STROKE, 1.35, layer="internal"))

    # 8. Synovial bursa (bursa_synovialis) — fluid cushion between right joint capsule and gliding tendon
    bursa_pts = [(334, 184), (350, 182), (358, 232), (352, 286), (336, 292), (328, 244)]
    d_bur, bb_bur, anc_bur = _poly(bursa_pts)
    els.append(_el(pid, "bursa_synovialis", "midline", d_bur, bb_bur, anc_bur, 36, BURSA_FILL, BURSA_STROKE, 1.4, layer="internal"))

    # Subtle foreground cartilage sheen & fibrous capsule striations
    ctx.append(_ctx(
        "ctx_synovial_sheen",
        "M 164 214 Q 220 222 276 214 M 164 268 Q 220 272 276 268 "
        "M 102 204 Q 98 240 102 276 M 108 198 Q 104 240 108 282",
        None, "#FFFFFF", 1.1, 0.55, above=True,
    ))

    return ctx, els


# =============================================================================
# 3. KNEE JOINT — ANTERIOR FLEXED VIEW (RIGHT KNEE: MEDIAL ON RIGHT, LATERAL ON LEFT)
# =============================================================================
def _build_knee_anterior() -> Tuple[List[Dict], List[Dict]]:
    pid = "joints_knee_anterior"
    ctx: List[Dict] = []
    els: List[Dict] = []

    # Distal femur (anatomical right knee viewed anteriorly: lateral condyle x~152, medial condyle x~284)
    femur_pts = [
        (164, 18), (272, 18), (278, 96), (308, 140), (322, 188), (314, 232),
        (286, 250), (254, 244), (236, 212), (218, 206), (200, 212),
        (182, 244), (150, 250), (122, 232), (114, 188), (128, 140), (158, 96),
    ]
    d_fem, _, _ = _poly(femur_pts)
    ctx.append(_ctx("ctx_knee_femur", d_fem, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))
    # Femoral condyle hyaline cartilage caps (visual context)
    fem_cart = (
        "M 122 222 C 134 252 176 254 196 226 C 210 208 228 208 242 226 "
        "C 262 254 304 252 316 222 C 306 244 268 258 244 238 "
        "C 228 222 210 222 194 238 C 170 258 132 244 122 222 Z"
    )
    ctx.append(_ctx("ctx_knee_fem_cart", fem_cart, CARTILAGE_FILL, CARTILAGE_STROKE, 1.1, 0.88, above=False))

    # Proximal tibia (medial plateau right x~282, lateral plateau left x~156, tibial tuberosity x~218, y~358)
    tibia_pts = [
        (124, 286), (174, 280), (210, 274), (228, 274), (264, 280), (314, 286),
        (318, 314), (294, 344), (274, 386), (266, 462), (176, 462), (168, 386),
        (146, 344), (120, 314),
    ]
    d_tib, _, _ = _poly(tibia_pts)
    ctx.append(_ctx("ctx_knee_tibia", d_tib, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))

    # Proximal fibula (lateral = left side of viewer for right knee!)
    fibula_pts = [
        (96, 318), (118, 306), (132, 326), (128, 356), (122, 462), (96, 462), (100, 366), (88, 342),
    ]
    d_fib, _, _ = _poly(fibula_pts)
    ctx.append(_ctx("ctx_knee_fibula", d_fib, BONE_FILL_DEEP, BONE_STROKE, 1.5, 0.94, above=False))

    # 1. Articulatio genus — translucent joint space / capsule frame behind ligaments
    jspace = [(126, 232), (312, 232), (316, 288), (122, 288)]
    d_js, bb_js, _ = _poly(jspace)
    els.append(_el(pid, "articulatio_genus", "right", d_js, bb_js, (220, 260), 10, CAPSULE_FILL, CAPSULE_STROKE, 1.1, opacity=0.42))

    # 2. Posterior cruciate ligament (PCL) — runs from posterior tibial notch upward & medially to medial femoral condyle
    d_pcl, bb_pcl, anc_pcl = _band((206, 278), (242, 212), 18.0, 20.0, bend=-4.0)
    els.append(_el(pid, "lig_cruciatum_posterius", "right", d_pcl, bb_pcl, (232, 232), 20, LIGAMENT_FILL_DEEP, LIGAMENT_STROKE, 1.4))

    # 3. Anterior cruciate ligament (ACL) — crosses in front of PCL from anterior tibia upward & laterally to lateral femoral condyle
    d_acl, bb_acl, anc_acl = _band((228, 282), (192, 216), 17.0, 18.0, bend=4.0)
    els.append(_el(pid, "lig_cruciatum_anterius", "right", d_acl, bb_acl, (206, 250), 26, LIGAMENT_FILL, LIGAMENT_STROKE, 1.45))

    # 4. Lateral meniscus (O-shaped crescent on lateral/left plateau)
    mlat_pts = [
        (122, 266), (148, 254), (186, 260), (202, 274),
        (184, 286), (144, 286), (120, 278),
    ]
    d_mlat, bb_mlat, anc_mlat = _poly(mlat_pts)
    els.append(_el(pid, "meniscus_lateralis", "right", d_mlat, bb_mlat, (158, 272), 30, FIBROCART_FILL, FIBROCART_STROKE, 1.4))

    # 5. Medial meniscus (wider C-shaped crescent on medial/right plateau)
    mmed_pts = [
        (236, 274), (254, 260), (294, 254), (318, 266),
        (318, 280), (292, 288), (252, 286),
    ]
    d_mmed, bb_mmed, anc_mmed = _poly(mmed_pts)
    els.append(_el(pid, "meniscus_medialis", "right", d_mmed, bb_mmed, (280, 272), 30, FIBROCART_FILL, FIBROCART_STROKE, 1.4))

    # 6. Transverse ligament of knee — bridges anterior horns of both menisci
    d_tr, bb_tr, anc_tr = _band((176, 278), (262, 278), 7.5, 7.5, bend=4.0)
    els.append(_el(pid, "lig_transversum_genus", "right", d_tr, bb_tr, (219, 282), 34, LIGAMENT_FILL_WARM, LIGAMENT_STROKE, 1.25))

    # 7. Medial (tibial) collateral ligament (MCL) — broad flat strap on medial (right) side fusing with medial meniscus
    d_mcl, bb_mcl, anc_mcl = _band((322, 188), (296, 366), 24.0, 20.0, bend=-10.0)
    els.append(_el(pid, "lig_collaterale_tibiale", "right", d_mcl, bb_mcl, anc_mcl, 36, LIGAMENT_FILL, LIGAMENT_STROKE, 1.45))

    # 8. Lateral (fibular) collateral ligament (LCL) — distinct cord from lateral epicondyle to fibular head
    d_lcl, bb_lcl, anc_lcl = _band((116, 192), (104, 326), 14.0, 15.0, bend=8.0)
    els.append(_el(pid, "lig_collaterale_fibulare", "right", d_lcl, bb_lcl, anc_lcl, 36, LIGAMENT_FILL, LIGAMENT_STROKE, 1.45))

    # Foreground collagen striations + bone contour shading
    fibers = " ".join([
        _fiber_lines((228, 282), (192, 216), 15.0, 16.0, 3, 4.0),
        _fiber_lines((206, 278), (242, 212), 16.0, 18.0, 3, -4.0),
        _fiber_lines((322, 188), (296, 366), 22.0, 18.0, 4, -10.0),
        _fiber_lines((116, 192), (104, 326), 12.0, 13.0, 3, 8.0),
    ])
    ctx.append(_ctx("ctx_knee_ant_fibers", fibers, None, FIBER_STROKE, 0.9, 0.50, above=True))
    ctx.append(_ctx(
        "ctx_knee_bone_relief",
        "M 192 146 Q 218 164 244 146 M 196 346 Q 218 366 240 346",
        None, BONE_STROKE, 1.1, 0.45, above=True,
    ))

    return ctx, els


# =============================================================================
# 4. KNEE JOINT — SAGITTAL SECTION (ANTERIOR ON LEFT, POSTERIOR ON RIGHT)
# =============================================================================
def _build_knee_sagittal() -> Tuple[List[Dict], List[Dict]]:
    pid = "joints_knee_sagittal"
    ctx: List[Dict] = []
    els: List[Dict] = []

    # Quadriceps muscle belly tapering smoothly into tendon at top-left (context)
    quad_m = [
        (114, 14), (148, 12), (182, 14), (180, 44), (174, 72),
        (166, 94), (146, 100), (126, 94), (120, 66), (115, 38),
    ]
    d_qm, _, _ = _poly(quad_m)
    ctx.append(_ctx("ctx_quad_muscle", d_qm, MUSCLE_CTX_FILL, MUSCLE_CTX_STROKE, 1.35, 0.88, above=False))
    ctx.append(_ctx(
        "ctx_quad_fibers",
        "M 130 22 Q 134 56 138 88 M 148 20 Q 150 56 148 92 M 166 22 Q 162 56 158 88",
        None, "#7E2B24", 0.9, 0.45, above=False,
    ))

    # Femur sagittal profile (shaft descending to large posteriorly projecting condyle)
    fem_sag = [
        (206, 14), (240, 12), (274, 14), (274, 72), (274, 132), (308, 164), (324, 208),
        (312, 248), (272, 266), (218, 266), (186, 242), (182, 192), (196, 138), (202, 74),
    ]
    d_fs, _, _ = _poly(fem_sag)
    ctx.append(_ctx("ctx_fem_sag", d_fs, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))
    ctx.append(_ctx(
        "ctx_fem_sag_trab",
        "M 222 18 L 222 136 C 222 162 258 162 258 136 L 258 18 "
        "M 206 202 Q 252 184 294 218 M 216 238 Q 258 214 298 238",
        None, SPONGIOSA_STROKE, 1.1, 0.45, above=False,
    ))

    # Patella (sesamoid bone sitting in front of femoral trochlea)
    pat_sag = [(114, 168), (144, 164), (158, 196), (150, 232), (126, 242), (108, 212)]
    d_ps, _, _ = _poly(pat_sag)
    ctx.append(_ctx("ctx_pat_sag", d_ps, BONE_FILL_LIGHT, BONE_STROKE, 1.5, 0.96, above=False))

    # Tibia sagittal profile (anterior tibial tuberosity at x~164, y~354)
    tib_sag = [
        (178, 286), (296, 286), (312, 304), (294, 344), (278, 392),
        (274, 464), (238, 466), (200, 464), (196, 388), (168, 358), (170, 326), (166, 298),
    ]
    d_ts, _, _ = _poly(tib_sag)
    ctx.append(_ctx("ctx_tib_sag", d_ts, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))

    # 1. Posterior joint capsule (capsula_articularis)
    cap_post = [(306, 158), (336, 194), (344, 248), (330, 304), (312, 318), (304, 304), (322, 248), (320, 202), (298, 168)]
    d_cp, bb_cp, anc_cp = _poly(cap_post)
    els.append(_el(pid, "capsula_articularis", "midline", d_cp, bb_cp, (330, 248), 16, CAPSULE_FILL, CAPSULE_STROKE, 1.4, layer="internal"))

    # 2. Suprapatellar bursa (bursa_suprapatellaris) — synovial pouch between quad tendon and anterior femur
    bur_pts = [(164, 96), (186, 102), (190, 158), (174, 184), (156, 174), (158, 134)]
    d_bur, bb_bur, anc_bur = _poly(bur_pts)
    els.append(_el(pid, "bursa_suprapatellaris", "right", d_bur, bb_bur, anc_bur, 22, BURSA_FILL, BURSA_STROKE, 1.4, layer="internal"))

    # 3. Quadriceps tendon (tendo_m_quadricipitis)
    qt_pts = [(126, 86), (168, 86), (156, 166), (118, 170)]
    d_qt, bb_qt, anc_qt = _poly(qt_pts)
    els.append(_el(pid, "tendo_m_quadricipitis", "right", d_qt, bb_qt, anc_qt, 26, TENDON_FILL, TENDON_STROKE, 1.4, layer="internal"))

    # 4. Patellar ligament (lig_patellae) — from apex of patella to tibial tuberosity
    d_pl, bb_pl, anc_pl = _band((128, 236), (166, 354), 22.0, 20.0, bend=-5.0)
    els.append(_el(pid, "lig_patellae", "right", d_pl, bb_pl, (142, 296), 28, LIGAMENT_FILL, LIGAMENT_STROKE, 1.45, layer="internal"))

    # 5. Hoffa's infrapatellar fat pad (corpus_adiposum_infrapatellare)
    fat_pts = [(146, 244), (186, 250), (196, 274), (178, 292), (164, 304), (144, 276)]
    d_fat, bb_fat, anc_fat = _poly(fat_pts)
    els.append(_el(pid, "corpus_adiposum_infrapatellare", "right", d_fat, bb_fat, anc_fat, 24, FAT_FILL, FAT_STROKE, 1.35, layer="internal"))

    # 6. Articular cartilage (cartilago_articularis) — patellar, femoral trochlea/condyle, tibial plateau
    c_pat = [(148, 172), (164, 196), (156, 230), (146, 228), (154, 196), (142, 174)]
    c_fem = [(174, 186), (186, 242), (218, 266), (274, 266), (314, 244), (320, 252), (276, 276), (214, 276), (178, 248), (168, 188)]
    c_tib = [(180, 278), (294, 278), (294, 288), (180, 288)]
    d_cs, bb_cs, _ = _combine([_poly(c_pat), _poly(c_fem), _poly(c_tib)])
    els.append(_el(pid, "cartilago_articularis", "midline", d_cs, bb_cs, (246, 272), 30, CARTILAGE_FILL, CARTILAGE_STROKE, 1.3, layer="internal"))

    # 7. Meniscus medialis anterior & posterior triangular wedges
    m_ant = [(186, 264), (210, 276), (184, 280)]
    m_post = [(296, 260), (268, 276), (298, 280)]
    d_mw, bb_mw, _ = _combine([_poly(m_ant), _poly(m_post)])
    els.append(_el(pid, "meniscus_medialis", "right", d_mw, bb_mw, (286, 274), 32, FIBROCART_FILL, FIBROCART_STROKE, 1.35, layer="internal"))

    # 8. PCL & ACL visible inside intercondylar notch
    d_pcl, bb_pcl, _ = _band((284, 282), (234, 214), 14.0, 15.0, bend=4.0)
    els.append(_el(pid, "lig_cruciatum_posterius", "right", d_pcl, bb_pcl, (266, 244), 34, LIGAMENT_FILL_DEEP, LIGAMENT_STROKE, 1.35, layer="internal"))

    d_acl, bb_acl, _ = _band((214, 278), (272, 224), 13.0, 14.0, bend=-3.0)
    els.append(_el(pid, "lig_cruciatum_anterius", "right", d_acl, bb_acl, (238, 254), 36, LIGAMENT_FILL, LIGAMENT_STROKE, 1.4, layer="internal"))

    # Tendon & ligament striations
    ctx.append(_ctx(
        "ctx_knee_sag_fibers",
        _fiber_lines((128, 236), (166, 354), 18.0, 16.0, 3, -5.0) + " " +
        _fiber_lines((147, 88), (138, 166), 24.0, 22.0, 3, 0.0),
        None, TENDON_FIBER_STROKE, 0.9, 0.50, above=True,
    ))

    return ctx, els


# =============================================================================
# 5. SHOULDER JOINT — ANTERIOR VIEW (RIGHT SHOULDER: MEDIAL ON RIGHT, HUMERUS ON LEFT)
# =============================================================================
def _build_shoulder_anterior() -> Tuple[List[Dict], List[Dict]]:
    pid = "joints_shoulder_anterior"
    ctx: List[Dict] = []
    els: List[Dict] = []

    # Scapula body + glenoid neck + coracoid process + acromion
    scap_body = [
        (244, 154), (356, 134), (394, 158), (376, 308), (326, 398),
        (286, 376), (254, 294), (240, 232),
    ]
    d_sb, _, _ = _poly(scap_body)
    ctx.append(_ctx("ctx_scap_body", d_sb, BONE_FILL_DEEP, BONE_STROKE, 1.5, 0.92, above=False))

    # Acromion overhanging superior-laterally (left side)
    acrom_pts = [(118, 126), (176, 108), (232, 122), (242, 144), (192, 146), (132, 150)]
    d_ac, _, _ = _poly(acrom_pts)
    ctx.append(_ctx("ctx_acromion", d_ac, BONE_FILL_LIGHT, BONE_STROKE, 1.5, 0.96, above=False))

    # Clavicle S-curve arriving from medial (right) to AC joint (left)
    clav_pts = [(186, 98), (258, 86), (344, 96), (416, 106), (416, 132), (342, 124), (258, 114), (186, 122)]
    d_cl, _, _ = _poly(clav_pts)
    ctx.append(_ctx("ctx_clavicle", d_cl, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))

    # Coracoid process hooking anteriorly/laterally
    cor_pts = [(232, 154), (266, 152), (274, 178), (244, 186), (222, 176)]
    d_cor, _, _ = _poly(cor_pts)
    ctx.append(_ctx("ctx_coracoid", d_cor, BONE_FILL_LIGHT, BONE_STROKE, 1.5, 0.96, above=False))

    # Proximal humerus (head seated in glenoid, greater tubercle lateral/left, lesser tubercle anterior, shaft descending)
    hum_pts = [
        (168, 166), (208, 168), (228, 202), (222, 246), (194, 274),
        (188, 338), (192, 462), (126, 462), (128, 336), (112, 266),
        (106, 212), (126, 176),
    ]
    d_hum, _, _ = _poly(hum_pts)
    ctx.append(_ctx("ctx_humerus_ant", d_hum, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))

    # 1. AC Joint highlight zone (articulatio_acromioclavicularis)
    d_acj = ellipse_path(184, 112, 14, 16)
    els.append(_el(pid, "articulatio_acromioclavicularis", "right", d_acj, (170, 96, 28, 32), (184, 112), 18, CARTILAGE_FILL, CARTILAGE_STROKE, 1.3, opacity=0.85))

    # 2. Acromioclavicular ligament (superior strap over AC joint)
    d_acl, bb_acl, anc_acl = _band((154, 110), (214, 102), 16.0, 16.0, bend=-4.0)
    els.append(_el(pid, "lig_acromioclaviculare", "right", d_acl, bb_acl, (184, 102), 24, LIGAMENT_FILL, LIGAMENT_STROKE, 1.4))

    # 3. Coracoclavicular ligament (conoid + trapezoid double-band)
    b_trap = _band((236, 160), (242, 110), 16.0, 18.0, bend=-3.0)
    b_con = _band((258, 160), (282, 112), 14.0, 16.0, bend=3.0)
    d_cc, bb_cc, _ = _combine([b_trap, b_con])
    els.append(_el(pid, "lig_coracoclaviculare", "right", d_cc, bb_cc, (256, 136), 22, LIGAMENT_FILL_WARM, LIGAMENT_STROKE, 1.4))

    # 4. Coracoacromial ligament (triangular arch from coracoid to acromion)
    ca_pts = [(232, 160), (156, 134), (152, 150), (226, 178)]
    d_ca, bb_ca, anc_ca = _poly(ca_pts)
    els.append(_el(pid, "lig_coracoacromiale", "right", d_ca, bb_ca, anc_ca, 26, LIGAMENT_FILL, LIGAMENT_STROKE, 1.4))

    # 5. Articulatio humeri — anterior capsule envelope bridging glenoid neck to anatomical neck of humerus
    ah_pts = [(164, 174), (240, 178), (246, 248), (228, 282), (176, 284), (154, 246)]
    d_ah, bb_ah, anc_ah = _poly(ah_pts)
    els.append(_el(pid, "articulatio_humeri", "right", d_ah, bb_ah, (200, 232), 14, CAPSULE_FILL, CAPSULE_STROKE, 1.35, opacity=0.72))

    # 6. Glenohumeral ligaments (SGHL, MGHL, IGHL Z-bands reinforcing anterior capsule)
    g1 = _band((236, 188), (168, 196), 11.0, 11.0, bend=-2.0)
    g2 = _band((238, 212), (172, 234), 13.0, 13.0, bend=2.0)
    g3 = _band((236, 246), (178, 272), 15.0, 14.0, bend=6.0)
    d_gh, bb_gh, _ = _combine([g1, g2, g3])
    els.append(_el(pid, "ligg_glenohumeralia", "right", d_gh, bb_gh, (206, 224), 28, LIGAMENT_FILL, LIGAMENT_STROKE, 1.35))

    # 7. Supraspinatus tendon gliding under coracoacromial arch onto greater tubercle
    d_sup, bb_sup, anc_sup = _band((232, 158), (118, 194), 16.0, 20.0, bend=-8.0)
    els.append(_el(pid, "tendo_m_supraspinati", "right", d_sup, bb_sup, (160, 168), 30, TENDON_FILL, TENDON_STROKE, 1.4))

    # 8. Long head of biceps tendon emerging from bicipital groove down humeral shaft
    d_bic, bb_bic, anc_bic = _band((164, 206), (152, 412), 12.0, 13.0, bend=-5.0)
    els.append(_el(pid, "tendo_capitis_longi_bicipitis", "right", d_bic, bb_bic, (154, 314), 34, TENDON_FILL, TENDON_STROKE, 1.45))

    # Transverse humeral ligament holding biceps tendon in groove (context detail)
    ctx.append(_ctx("ctx_trans_hum_lig", "M 140 232 Q 160 226 178 232 M 140 242 Q 160 236 178 242", None, LIGAMENT_STROKE, 1.4, 0.65, above=True))
    ctx.append(_ctx(
        "ctx_shoulder_fibers",
        _fiber_lines((238, 212), (172, 234), 10.0, 10.0, 2, 2.0) + " " +
        _fiber_lines((164, 206), (152, 412), 9.0, 10.0, 2, -5.0),
        None, FIBER_STROKE, 0.9, 0.52, above=True,
    ))

    return ctx, els


# =============================================================================
# 6. SHOULDER JOINT — CORONAL SECTION (EXACT BONE SEATING, LABRUM, BURSA)
# =============================================================================
def _build_shoulder_coronal() -> Tuple[List[Dict], List[Dict]]:
    pid = "joints_shoulder_coronal"
    ctx: List[Dict] = []
    els: List[Dict] = []

    # Supraspinatus muscle belly (medial/right) tapering smoothly into tendon (context)
    sup_m = [
        (292, 134), (336, 120), (382, 114), (424, 116), (426, 144),
        (424, 172), (382, 174), (334, 172), (294, 162),
    ]
    d_sm, _, _ = _poly(sup_m)
    ctx.append(_ctx("ctx_sup_muscle", d_sm, MUSCLE_CTX_FILL, MUSCLE_CTX_STROKE, 1.35, 0.88, above=False))
    ctx.append(_ctx(
        "ctx_sup_fibers",
        "M 304 142 Q 362 132 414 134 M 304 150 Q 362 146 416 148 M 306 158 Q 362 160 414 162",
        None, "#7E2B24", 0.9, 0.45, above=False,
    ))

    # Acromion roof section (top left-center)
    acr_sec = [(104, 96), (218, 86), (242, 106), (224, 124), (112, 130)]
    d_as, _, _ = _poly(acr_sec)
    ctx.append(_ctx("ctx_acrom_cor", d_as, BONE_FILL_LIGHT, BONE_STROKE, 1.5, 0.96, above=False))

    # Scapula glenoid fossa & neck (right side)
    glen_pts = [
        (280, 192), (318, 178), (398, 196), (402, 276), (340, 316),
        (308, 306), (284, 286), (274, 240),
    ]
    d_gl, _, _ = _poly(glen_pts)
    ctx.append(_ctx("ctx_glenoid_cor", d_gl, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))

    # Proximal humerus coronal section (spherical head seated into glenoid, greater tubercle lateral/left)
    hum_cor = [
        (178, 172), (226, 172), (256, 202), (260, 246), (236, 286),
        (206, 306), (194, 366), (196, 462), (124, 462), (126, 354),
        (114, 282), (114, 214), (142, 180),
    ]
    d_hc, _, _ = _poly(hum_cor)
    ctx.append(_ctx("ctx_hum_cor", d_hc, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))
    # Trabecular arches inside humeral head
    ctx.append(_ctx(
        "ctx_hum_trab",
        "M 142 460 L 142 356 C 142 326 178 326 178 356 L 178 460 "
        "M 148 254 Q 192 204 242 220 M 156 286 Q 196 234 244 252",
        None, SPONGIOSA_STROKE, 1.1, 0.48, above=False,
    ))

    # 1. Joint capsule (capsula_articularis) with characteristic axillary recess pouch inferiorly
    cap_top = [(146, 170), (222, 162), (286, 182), (284, 194), (222, 176), (150, 184)]
    cap_bot = [(286, 294), (274, 336), (238, 344), (206, 318), (216, 304), (242, 326), (264, 320), (274, 288)]
    d_cap, bb_cap, _ = _combine([_poly(cap_top), _poly(cap_bot)])
    els.append(_el(pid, "capsula_articularis", "midline", d_cap, bb_cap, (254, 332), 18, CAPSULE_FILL, CAPSULE_STROKE, 1.45, layer="internal"))

    # 2. Joint cavity (cavitas_articularis) — narrow space between humeral cartilage and glenoid cartilage + axillary recess
    cav_pts = [(248, 188), (272, 198), (274, 286), (264, 318), (242, 322), (222, 302), (254, 276), (264, 240)]
    d_cav, bb_cav, anc_cav = _poly(cav_pts)
    els.append(_el(pid, "cavitas_articularis", "midline", d_cav, bb_cav, (262, 244), 20, CAVITY_FILL, CAVITY_STROKE, 1.1, layer="internal", opacity=0.88))

    # 3. Articular cartilage (cartilago_articularis) on humeral head & glenoid face
    c_hh = [(194, 168), (234, 170), (262, 204), (264, 248), (240, 288), (230, 282), (254, 246), (252, 206), (226, 178), (192, 176)]
    c_gl = [(274, 196), (282, 196), (278, 240), (284, 282), (274, 284), (268, 240)]
    d_cart, bb_cart, _ = _combine([_poly(c_hh), _poly(c_gl)])
    els.append(_el(pid, "cartilago_articularis", "midline", d_cart, bb_cart, (248, 200), 24, CARTILAGE_FILL, CARTILAGE_STROKE, 1.35, layer="internal"))

    # 4. Glenoid labrum (labrum_glenoidale) — superior & inferior triangular fibrocartilage wedges deepening the socket
    lab_s = [(266, 184), (284, 180), (276, 206)]
    lab_i = [(266, 294), (284, 298), (276, 272)]
    d_lab, bb_lab, _ = _combine([_poly(lab_s), _poly(lab_i)])
    els.append(_el(pid, "labrum_glenoidale", "right", d_lab, bb_lab, (276, 190), 30, FIBROCART_FILL, FIBROCART_STROKE, 1.4, layer="internal"))

    # 5. Supraspinatus tendon (tendo_m_supraspinati) gliding over humeral head to greater tubercle
    d_st, bb_st, anc_st = _band((304, 148), (132, 194), 24.0, 20.0, bend=-10.0)
    els.append(_el(pid, "tendo_m_supraspinati", "right", d_st, bb_st, (226, 152), 28, TENDON_FILL, TENDON_STROKE, 1.4, layer="internal"))

    # 6. Subacromial bursa (bursa_subacromialis) — cushion between acromion roof and supraspinatus tendon
    b_pts = [(126, 134), (178, 126), (232, 130), (234, 144), (176, 148), (124, 156)]
    d_bur, bb_bur, anc_bur = _poly(b_pts)
    els.append(_el(pid, "bursa_subacromialis", "right", d_bur, bb_bur, anc_bur, 32, BURSA_FILL, BURSA_STROKE, 1.4, layer="internal"))

    # 7. Intra-articular long head of biceps tendon arcing from superior labrum over humeral head
    bic_pts = [(268, 188), (234, 174), (186, 178), (156, 212), (148, 296), (136, 296), (144, 206), (182, 168), (236, 164), (272, 178)]
    d_bic, bb_bic, _ = _poly(bic_pts)
    els.append(_el(pid, "tendo_capitis_longi_bicipitis", "right", d_bic, bb_bic, (192, 176), 34, "#D7DEE6", TENDON_STROKE, 1.35, layer="internal"))

    ctx.append(_ctx("ctx_sh_cor_fibers", _fiber_lines((304, 148), (132, 194), 18.0, 16.0, 3, -10.0), None, TENDON_FIBER_STROKE, 0.9, 0.50, above=True))
    return ctx, els


# =============================================================================
# 7. HIP JOINT — ANTERIOR VIEW (RIGHT HIP: PELVIS RIGHT/TOP, FEMUR LEFT/BOTTOM)
# =============================================================================
def _build_hip_anterior() -> Tuple[List[Dict], List[Dict]]:
    pid = "joints_hip_anterior"
    ctx: List[Dict] = []
    els: List[Dict] = []

    # Pelvis (os coxae — iliac wing, AIIS, superior & inferior pubic rami, ischial tuberosity)
    pelv_pts = [
        (224, 24), (322, 24), (366, 84), (358, 168), (406, 232), (408, 274),
        (356, 292), (326, 344), (274, 344), (244, 304), (242, 256), (200, 218),
        (194, 148), (218, 92),
    ]
    d_pv, _, _ = _poly(pelv_pts)
    # Obturator foramen cutout visually via light backdrop oval
    ctx.append(_ctx("ctx_hip_pelvis", d_pv, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))
    ctx.append(_ctx("ctx_hip_obturator", ellipse_path(328, 286, 30, 22), "#F7F7F5", BONE_STROKE, 1.3, 0.95, above=False))

    # Proximal femur (greater trochanter left, lesser trochanter inferomedial, femoral shaft descending)
    fem_pts = [
        (158, 186), (206, 176), (228, 216), (206, 266), (192, 294), (208, 312),
        (188, 334), (186, 462), (118, 462), (116, 316), (92, 252), (104, 198), (132, 198),
    ]
    d_fm, _, _ = _poly(fem_pts)
    ctx.append(_ctx("ctx_hip_femur", d_fm, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))

    # 1. Articulatio coxae capsule backdrop
    cox_pts = [(134, 188), (226, 160), (274, 206), (258, 284), (176, 304), (124, 252)]
    d_cx, bb_cx, anc_cx = _poly(cox_pts)
    els.append(_el(pid, "articulatio_coxae", "right", d_cx, bb_cx, (194, 234), 14, CAPSULE_FILL, CAPSULE_STROKE, 1.35, opacity=0.72))

    # 2. Ischiofemoral ligament (spiraling from posterior-inferior ischium, visible along inferior neck margin)
    d_isc, bb_isc, anc_isc = _band((268, 288), (156, 298), 16.0, 14.0, bend=12.0)
    els.append(_el(pid, "lig_ischiofemorale", "right", d_isc, bb_isc, (216, 302), 20, LIGAMENT_FILL_DEEP, LIGAMENT_STROKE, 1.35))

    # 3. Pubofemoral ligament (triangular band from superior pubic ramus toward lesser trochanter)
    pub_pts = [(296, 232), (294, 262), (186, 294), (172, 274)]
    d_pub, bb_pub, anc_pub = _poly(pub_pts)
    els.append(_el(pid, "lig_pubofemorale", "right", d_pub, bb_pub, (242, 268), 26, LIGAMENT_FILL_WARM, LIGAMENT_STROKE, 1.4))

    # 4. Iliofemoral ligament (Bertin's inverted-Y ligament — strongest ligament in human body!)
    y_upper = _band((234, 152), (128, 214), 22.0, 24.0, bend=-8.0)
    y_lower = _band((234, 160), (168, 286), 22.0, 24.0, bend=6.0)
    d_ili, bb_ili, _ = _combine([y_upper, y_lower])
    els.append(_el(pid, "lig_iliofemorale", "right", d_ili, bb_ili, (186, 204), 32, LIGAMENT_FILL, LIGAMENT_STROKE, 1.5))

    ctx.append(_ctx(
        "ctx_hip_ant_fibers",
        _fiber_lines((234, 152), (128, 214), 18.0, 20.0, 3, -8.0) + " " +
        _fiber_lines((234, 160), (168, 286), 18.0, 20.0, 3, 6.0) + " " +
        _fiber_lines((292, 248), (182, 284), 16.0, 14.0, 3, 0.0),
        None, FIBER_STROKE, 0.95, 0.52, above=True,
    ))
    return ctx, els


# =============================================================================
# 8. HIP JOINT — CORONAL SECTION (DEEP ACETABULAR SEATING, LABRUM, LIG. TERES)
# =============================================================================
def _build_hip_coronal() -> Tuple[List[Dict], List[Dict]]:
    pid = "joints_hip_coronal"
    ctx: List[Dict] = []
    els: List[Dict] = []

    # Pelvis acetabular coronal cutaway (deep C-shaped socket facing laterally-left & downward)
    acet_bone = [
        (252, 24), (358, 24), (382, 134), (362, 246), (344, 336), (274, 344),
        (264, 294), (288, 272), (300, 224), (294, 174), (264, 142), (222, 138), (226, 98),
    ]
    d_ab, _, _ = _poly(acet_bone)
    ctx.append(_ctx("ctx_acetabulum_cor", d_ab, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))

    # Femoral head, neck, greater/lesser trochanters, proximal shaft
    fem_cor = [
        (214, 154), (262, 160), (286, 198), (282, 246), (248, 274),
        (206, 274), (188, 304), (206, 324), (186, 344), (184, 462),
        (116, 462), (114, 314), (88, 246), (104, 194), (138, 196), (168, 212), (192, 184),
    ]
    d_fc, _, _ = _poly(fem_cor)
    ctx.append(_ctx("ctx_fem_cor", d_fc, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))
    # Classic femoral neck trabecular stress trajectories (Ward's triangle arches!)
    ctx.append(_ctx(
        "ctx_hip_trabeculae",
        "M 134 460 L 134 342 C 134 316 166 316 166 342 L 166 460 "
        "M 172 326 Q 198 250 258 184 M 162 316 Q 192 246 244 176 "
        "M 118 278 Q 166 226 248 228 M 114 252 Q 168 206 238 208",
        None, SPONGIOSA_STROKE, 1.1, 0.50, above=False,
    ))

    # 1. Joint capsule (capsula_articularis) enveloping neck down to intertrochanteric line
    cap_up = [(214, 134), (160, 168), (132, 194), (142, 206), (172, 182), (218, 148)]
    cap_lo = [(268, 294), (222, 308), (184, 304), (188, 290), (224, 292), (264, 280)]
    d_cap, bb_cap, _ = _combine([_poly(cap_up), _poly(cap_lo)])
    els.append(_el(pid, "capsula_articularis", "midline", d_cap, bb_cap, (174, 174), 18, CAPSULE_FILL, CAPSULE_STROKE, 1.45, layer="internal"))

    # 2. Joint cavity (cavitas_articularis) — concentric crescent space around femoral head
    cav_pts = [(204, 148), (264, 146), (298, 186), (296, 254), (262, 286), (254, 274), (284, 246), (288, 194), (260, 158), (208, 158)]
    d_cav, bb_cav, _ = _poly(cav_pts)
    els.append(_el(pid, "cavitas_articularis", "midline", d_cav, bb_cav, (286, 178), 20, CAVITY_FILL, CAVITY_STROKE, 1.1, layer="internal", opacity=0.88))

    # 3. Hyaline articular cartilage (cartilago_articularis) on lunate surface + femoral head (leaving fovea bare!)
    c_fh = [(204, 154), (258, 152), (288, 188), (290, 212), (280, 214), (278, 194), (254, 162), (208, 162)]
    c_fh2 = [(290, 232), (286, 254), (250, 280), (242, 272), (276, 248), (280, 232)]
    c_ac = [(222, 138), (268, 140), (300, 176), (302, 206), (292, 206), (290, 180), (264, 148), (222, 146)]
    d_cart, bb_cart, _ = _combine([_poly(c_fh), _poly(c_fh2), _poly(c_ac)])
    els.append(_el(pid, "cartilago_articularis", "midline", d_cart, bb_cart, (246, 156), 24, CARTILAGE_FILL, CARTILAGE_STROKE, 1.35, layer="internal"))

    # 4. Acetabular labrum (labrum_acetabulare) — triangular rim hugging femoral head past equator
    lab_s = [(202, 146), (224, 134), (222, 156)]
    lab_i = [(250, 286), (270, 294), (268, 274)]
    d_lab, bb_lab, _ = _combine([_poly(lab_s), _poly(lab_i)])
    els.append(_el(pid, "labrum_acetabulare", "right", d_lab, bb_lab, (214, 144), 30, FIBROCART_FILL, FIBROCART_STROKE, 1.4, layer="internal"))

    # 5. Transverse acetabular ligament (lig_transversum_acetabuli) bridging inferior notch
    d_tal, bb_tal, anc_tal = _band((266, 282), (298, 270), 12.0, 12.0, bend=4.0)
    els.append(_el(pid, "lig_transversum_acetabuli", "right", d_tal, bb_tal, (282, 280), 32, LIGAMENT_FILL_WARM, LIGAMENT_STROKE, 1.35, layer="internal"))

    # 6. Ligament of head of femur (lig_capitis_femoris / ligamentum teres) from acetabular fossa to fovea capitis
    d_lcf, bb_lcf, anc_lcf = _band((304, 244), (278, 222), 14.0, 12.0, bend=-5.0)
    els.append(_el(pid, "lig_capitis_femoris", "right", d_lcf, bb_lcf, (292, 232), 34, LIGAMENT_FILL, LIGAMENT_STROKE, 1.4, layer="internal"))

    return ctx, els


# =============================================================================
# 9. ELBOW JOINT — ANTERIOR VIEW (RIGHT ELBOW: LATERAL/RADIUS LEFT, MEDIAL/ULNA RIGHT)
# =============================================================================
def _build_elbow_anterior() -> Tuple[List[Dict], List[Dict]]:
    pid = "joints_elbow_anterior"
    ctx: List[Dict] = []
    els: List[Dict] = []

    # Distal humerus (lateral epicondyle left x~126, capitulum x~166, trochlea x~238, medial epicondyle right x~312)
    hum_pts = [
        (174, 16), (254, 16), (260, 108), (294, 150), (324, 174), (314, 198),
        (274, 212), (242, 224), (206, 214), (170, 220), (140, 206), (118, 186),
        (126, 162), (164, 126),
    ]
    d_hm, _, _ = _poly(hum_pts)
    ctx.append(_ctx("ctx_elbow_humerus", d_hm, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))
    # Articular surface cartilage on capitulum & trochlea
    elb_cart = (
        "M 142 204 C 158 224 188 226 204 212 C 222 228 258 230 274 210 "
        "C 258 220 226 218 204 204 C 186 216 158 214 142 204 Z"
    )
    ctx.append(_ctx("ctx_elbow_cart", elb_cart, CARTILAGE_FILL, CARTILAGE_STROKE, 1.1, 0.88, above=False))

    # Proximal ulna (medial/right side: trochlear notch, coronoid process, shaft)
    ulna_pts = [
        (216, 224), (270, 222), (288, 250), (280, 304), (274, 462),
        (228, 462), (232, 316), (218, 272),
    ]
    d_ul, _, _ = _poly(ulna_pts)
    ctx.append(_ctx("ctx_elbow_ulna", d_ul, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))

    # Proximal radius (lateral/left side: discoid head, neck, radial tuberosity, shaft)
    rad_pts = [
        (146, 226), (194, 226), (198, 248), (186, 266), (196, 294),
        (188, 326), (186, 462), (144, 462), (146, 322), (154, 272), (144, 248),
    ]
    d_rd, _, _ = _poly(rad_pts)
    ctx.append(_ctx("ctx_elbow_radius", d_rd, BONE_FILL_LIGHT, BONE_STROKE, 1.6, 0.96, above=False))

    # 1. Articulatio cubiti — joint space & capsule zone
    cub_pts = [(138, 206), (284, 206), (286, 236), (138, 236)]
    d_cb, bb_cb, anc_cb = _poly(cub_pts)
    els.append(_el(pid, "articulatio_cubiti", "right", d_cb, bb_cb, (212, 220), 14, CAPSULE_FILL, CAPSULE_STROKE, 1.2, opacity=0.62))

    # 2. Annular ligament of radius (lig_anulare_radii) — collar wrapping radial head to ulna
    anu_pts = [(138, 232), (170, 226), (216, 234), (216, 258), (170, 252), (138, 256)]
    d_an, bb_an, anc_an = _poly(anu_pts)
    els.append(_el(pid, "lig_anulare_radii", "right", d_an, bb_an, (176, 242), 28, LIGAMENT_FILL, LIGAMENT_STROKE, 1.45))

    # 3. Ulnar collateral ligament (UCL — fan-shaped anterior + oblique bands on medial/right side)
    ucl_pts = [(298, 184), (316, 192), (294, 268), (274, 274), (270, 232)]
    d_ucl, bb_ucl, anc_ucl = _poly(ucl_pts)
    els.append(_el(pid, "lig_collaterale_ulnare", "right", d_ucl, bb_ucl, (292, 230), 26, LIGAMENT_FILL, LIGAMENT_STROKE, 1.45))

    # 4. Radial collateral ligament (RCL — lateral epicondyle blending into annular ligament)
    rcl_pts = [(122, 184), (140, 188), (154, 236), (136, 244), (120, 212)]
    d_rcl, bb_rcl, anc_rcl = _poly(rcl_pts)
    els.append(_el(pid, "lig_collaterale_radiale", "right", d_rcl, bb_rcl, (134, 214), 26, LIGAMENT_FILL_WARM, LIGAMENT_STROKE, 1.4))

    # 5. Interosseous membrane of forearm (membrana_interossea_antebrachii) — taut collagen sheet cleanly spanning radius & ulna
    iom_pts = [
        (186, 326), (208, 336), (232, 344), (232, 378), (231, 418), (230, 456),
        (208, 452), (186, 446), (186, 412), (186, 370),
    ]
    d_iom, bb_iom, anc_iom = _poly(iom_pts)
    els.append(_el(pid, "membrana_interossea_antebrachii", "right", d_iom, bb_iom, (209, 392), 22, LIGAMENT_FILL_DEEP, LIGAMENT_STROKE, 1.35))

    # Oblique fiber striations on interosseous membrane & elbow ligaments
    iom_fibers = " ".join(
        f"M 190 {fmt(y)} L 228 {fmt(y + 18)}" for y in range(338, 438, 16)
    )
    ctx.append(_ctx(
        "ctx_elbow_fibers",
        iom_fibers + " M 146 240 Q 176 236 208 242 M 146 248 Q 176 244 208 250 " +
        _fiber_lines((306, 190), (284, 266), 14.0, 16.0, 3, 2.0),
        None, FIBER_STROKE, 0.95, 0.52, above=True,
    ))
    return ctx, els


# =============================================================================
# 10. ANKLE JOINT — LATERAL VIEW (RIGHT FOOT FACING LEFT)
# =============================================================================
def _build_ankle_lateral() -> Tuple[List[Dict], List[Dict]]:
    pid = "joints_ankle_lateral"
    ctx: List[Dict] = []
    els: List[Dict] = []

    # Gastrocnemius/soleus muscle taper into Achilles tendon at top-right (context)
    gast = [
        (298, 14), (332, 12), (364, 14), (364, 52), (356, 92),
        (344, 126), (322, 126), (308, 92), (300, 52),
    ]
    d_g, _, _ = _poly(gast)
    ctx.append(_ctx("ctx_gast_lat", d_g, MUSCLE_CTX_FILL, MUSCLE_CTX_STROKE, 1.35, 0.88, above=False))
    ctx.append(_ctx("ctx_gast_lat_fibers", "M 314 22 Q 320 68 328 116 M 332 20 Q 334 68 334 118 M 350 22 Q 346 68 340 116", None, "#7E2B24", 0.9, 0.45, above=False))

    # Distal tibia (behind fibula, visible anteriorly)
    tib = [(184, 14), (218, 12), (254, 14), (256, 118), (258, 224), (238, 244), (192, 238), (186, 194), (185, 108)]
    d_tb, _, _ = _poly(tib)
    ctx.append(_ctx("ctx_ank_tibia_lat", d_tb, BONE_FILL_DEEP, BONE_STROKE, 1.5, 0.94, above=False))

    # Distal fibula & prominent lateral malleolus overlapping talus
    fib = [(234, 14), (254, 12), (274, 14), (274, 116), (274, 212), (282, 262), (266, 294), (240, 290), (232, 256), (233, 124)]
    d_fb, _, _ = _poly(fib)
    ctx.append(_ctx("ctx_ank_fibula_lat", d_fb, BONE_FILL_LIGHT, BONE_STROKE, 1.6, 0.96, above=False))

    # Talus seated in ankle mortise
    tal = [(146, 274), (184, 246), (236, 242), (274, 274), (256, 312), (188, 318), (144, 304)]
    d_tl, _, _ = _poly(tal)
    ctx.append(_ctx("ctx_ank_talus_lat", d_tl, BONE_FILL, BONE_STROKE, 1.5, 0.96, above=False))

    # Calcaneus (heel bone extending posteriorly to right)
    calc = [(182, 326), (258, 316), (324, 312), (358, 344), (354, 396), (304, 412), (222, 404), (176, 376)]
    d_cl, _, _ = _poly(calc)
    ctx.append(_ctx("ctx_ank_calc_lat", d_cl, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))

    # Navicular, cuboid & 5th metatarsal base anteriorly (left side)
    cub = [(126, 336), (176, 330), (182, 378), (132, 392)]
    nav = [(106, 286), (146, 282), (150, 326), (108, 328)]
    mt5 = [(34, 358), (124, 342), (136, 386), (40, 398)]
    for cid, pts in [("ctx_cub_lat", cub), ("ctx_nav_lat", nav), ("ctx_mt5_lat", mt5)]:
        d, _, _ = _poly(pts)
        ctx.append(_ctx(cid, d, BONE_FILL_DEEP, BONE_STROKE, 1.4, 0.92, above=False))

    # 1. Articulatio talocruralis — ankle mortise joint line / cartilage
    mort = [(182, 236), (236, 234), (242, 250), (184, 254)]
    d_mt, bb_mt, anc_mt = _poly(mort)
    els.append(_el(pid, "articulatio_talocruralis", "right", d_mt, bb_mt, anc_mt, 18, CARTILAGE_FILL, CARTILAGE_STROKE, 1.35))

    # 2. Distal tibiofibular syndesmosis (AITFL)
    d_syn, bb_syn, anc_syn = _band((206, 212), (254, 234), 16.0, 16.0, bend=-3.0)
    els.append(_el(pid, "syndesmosis_tibiofibularis", "right", d_syn, bb_syn, (228, 222), 26, LIGAMENT_FILL_WARM, LIGAMENT_STROKE, 1.4))

    # 3. Anterior talofibular ligament (ATFL — from anterior lateral malleolus to talar neck)
    d_atfl, bb_atfl, anc_atfl = _band((244, 272), (174, 284), 15.0, 15.0, bend=-3.0)
    els.append(_el(pid, "lig_talofibulare_anterius", "right", d_atfl, bb_atfl, (208, 276), 30, LIGAMENT_FILL, LIGAMENT_STROKE, 1.45))

    # 4. Calcaneofibular ligament (CFL — cord from malleolus tip down & back to lateral calcaneus)
    d_cfl, bb_cfl, anc_cfl = _band((258, 288), (294, 356), 13.0, 14.0, bend=-3.0)
    els.append(_el(pid, "lig_calcaneofibulare", "right", d_cfl, bb_cfl, (278, 326), 30, LIGAMENT_FILL, LIGAMENT_STROKE, 1.45))

    # 5. Posterior talofibular ligament (PTFL — horizontal band behind lateral malleolus to posterior talus)
    d_ptfl, bb_ptfl, anc_ptfl = _band((270, 274), (314, 294), 13.0, 12.0, bend=-2.0)
    els.append(_el(pid, "lig_talofibulare_posterius", "right", d_ptfl, bb_ptfl, (292, 282), 28, LIGAMENT_FILL_DEEP, LIGAMENT_STROKE, 1.35))

    # 6. Achilles tendon (tendo_calcaneus — shared with muscles!)
    d_ach, bb_ach, anc_ach = _band((332, 114), (350, 344), 24.0, 22.0, bend=-10.0)
    els.append(_el(pid, "tendo_calcaneus", "right", d_ach, bb_ach, (336, 228), 24, TENDON_FILL, TENDON_STROKE, 1.45))

    # 7. Plantar fascia (aponeurosis_plantaris — shared with muscles!)
    d_pf, bb_pf, anc_pf = _band((324, 412), (48, 404), 16.0, 14.0, bend=-6.0)
    els.append(_el(pid, "aponeurosis_plantaris", "right", d_pf, bb_pf, (186, 412), 24, TENDON_FILL, TENDON_STROKE, 1.4))

    ctx.append(_ctx(
        "ctx_ank_lat_fibers",
        _fiber_lines((332, 114), (350, 344), 18.0, 16.0, 3, -10.0) + " " +
        _fiber_lines((244, 272), (174, 284), 12.0, 12.0, 2, -3.0) + " " +
        _fiber_lines((258, 288), (294, 356), 10.0, 10.0, 2, -3.0),
        None, FIBER_STROKE, 0.9, 0.50, above=True,
    ))
    return ctx, els


# =============================================================================
# 11. ANKLE JOINT — MEDIAL VIEW (RIGHT FOOT FACING RIGHT)
# =============================================================================
def _build_ankle_medial() -> Tuple[List[Dict], List[Dict]]:
    pid = "joints_ankle_medial"
    ctx: List[Dict] = []
    els: List[Dict] = []

    # Gastrocnemius muscle taper at top-left (heel on left, toes on right)
    gast = [
        (78, 14), (112, 12), (144, 14), (142, 52), (134, 92),
        (120, 126), (98, 126), (86, 92), (78, 52),
    ]
    d_g, _, _ = _poly(gast)
    ctx.append(_ctx("ctx_gast_med", d_g, MUSCLE_CTX_FILL, MUSCLE_CTX_STROKE, 1.35, 0.88, above=False))
    ctx.append(_ctx("ctx_gast_med_fibers", "M 92 22 Q 96 68 102 116 M 110 20 Q 110 68 110 118 M 128 22 Q 124 68 118 116", None, "#7E2B24", 0.9, 0.45, above=False))

    # Distal tibia + broad medial malleolus
    tib = [(178, 14), (212, 12), (244, 14), (246, 114), (248, 210), (242, 266), (208, 272), (186, 250), (182, 202), (180, 112)]
    d_tb, _, _ = _poly(tib)
    ctx.append(_ctx("ctx_ank_tibia_med", d_tb, BONE_FILL_LIGHT, BONE_STROKE, 1.6, 0.96, above=False))

    # Talus (dome under tibia, head projecting forward-right)
    tal = [(164, 272), (204, 244), (254, 248), (296, 278), (294, 314), (234, 322), (172, 312)]
    d_tl, _, _ = _poly(tal)
    ctx.append(_ctx("ctx_ank_talus_med", d_tl, BONE_FILL, BONE_STROKE, 1.5, 0.96, above=False))

    # Calcaneus with sustentaculum tali shelf
    calc = [(90, 344), (124, 312), (206, 316), (264, 328), (260, 376), (218, 404), (132, 412), (88, 392)]
    d_cl, _, _ = _poly(calc)
    ctx.append(_ctx("ctx_ank_calc_med", d_cl, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))

    # Navicular, medial cuneiform & 1st metatarsal (medial arch on right)
    nav = [(294, 284), (332, 286), (330, 336), (288, 334)]
    cun = [(332, 294), (370, 304), (368, 356), (328, 348)]
    mt1 = [(370, 312), (424, 332), (420, 374), (366, 360)]
    for cid, pts in [("ctx_nav_med", nav), ("ctx_cun_med", cun), ("ctx_mt1_med", mt1)]:
        d, _, _ = _poly(pts)
        ctx.append(_ctx(cid, d, BONE_FILL_DEEP, BONE_STROKE, 1.4, 0.92, above=False))

    # 1. Articulatio talocruralis — joint line
    mort = [(194, 238), (254, 238), (256, 254), (192, 254)]
    d_mt, bb_mt, anc_mt = _poly(mort)
    els.append(_el(pid, "articulatio_talocruralis", "right", d_mt, bb_mt, anc_mt, 18, CARTILAGE_FILL, CARTILAGE_STROKE, 1.35))

    # 2. Deltoid ligament (lig_deltoideum) — powerful 4-band triangular fan radiating from medial malleolus
    delt_pts = [
        (202, 248), (236, 248), (308, 296), (302, 320), (242, 342), (178, 314), (172, 294),
    ]
    d_dt, bb_dt, anc_dt = _poly(delt_pts)
    els.append(_el(pid, "lig_deltoideum", "right", d_dt, bb_dt, (232, 294), 30, LIGAMENT_FILL, LIGAMENT_STROKE, 1.5))

    # 3. Plantar calcaneonavicular (spring) ligament (lig_calcaneonaviculare_plantare) supporting talar head
    d_sp, bb_sp, anc_sp = _band((242, 342), (308, 330), 17.0, 16.0, bend=7.0)
    els.append(_el(pid, "lig_calcaneonaviculare_plantare", "right", d_sp, bb_sp, (276, 342), 28, LIGAMENT_FILL_WARM, LIGAMENT_STROKE, 1.45))

    # 4. Achilles tendon (tendo_calcaneus)
    d_ach, bb_ach, anc_ach = _band((110, 114), (94, 344), 24.0, 22.0, bend=10.0)
    els.append(_el(pid, "tendo_calcaneus", "right", d_ach, bb_ach, (106, 228), 24, TENDON_FILL, TENDON_STROKE, 1.45))

    # 5. Plantar fascia (aponeurosis_plantaris)
    d_pf, bb_pf, anc_pf = _band((122, 412), (408, 386), 16.0, 14.0, bend=8.0)
    els.append(_el(pid, "aponeurosis_plantaris", "right", d_pf, bb_pf, (268, 404), 24, TENDON_FILL, TENDON_STROKE, 1.4))

    # Fan-like fiber lines across deltoid ligament
    delt_fibers = (
        "M 212 256 L 182 302 M 216 258 L 222 332 M 224 258 L 266 326 M 230 256 L 298 304 " +
        _fiber_lines((110, 114), (94, 344), 18.0, 16.0, 3, 10.0)
    )
    ctx.append(_ctx("ctx_ank_med_fibers", delt_fibers, None, FIBER_STROKE, 0.95, 0.55, above=True))
    return ctx, els


# =============================================================================
# 12. WRIST JOINT & CARPAL TUNNEL — PALMAR ANTERIOR VIEW (RIGHT WRIST: RADIAL LEFT, ULNAR RIGHT)
# =============================================================================
def _build_wrist_anterior() -> Tuple[List[Dict], List[Dict]]:
    pid = "joints_wrist_anterior"
    ctx: List[Dict] = []
    els: List[Dict] = []

    # Distal radius (left/lateral with styloid process)
    rad = [(104, 462), (108, 362), (96, 304), (104, 282), (168, 294), (218, 296), (222, 336), (204, 388), (202, 462)]
    d_rd, _, _ = _poly(rad)
    ctx.append(_ctx("ctx_wrist_radius", d_rd, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))

    # Distal ulna (right/medial with rounded head & styloid)
    uln = [(248, 462), (248, 356), (238, 318), (254, 306), (298, 308), (314, 294), (322, 314), (308, 358), (306, 462)]
    d_ul, _, _ = _poly(uln)
    ctx.append(_ctx("ctx_wrist_ulna", d_ul, BONE_FILL_DEEP, BONE_STROKE, 1.6, 0.96, above=False))

    # 8 sculpted carpal bones seated in proximal & distal rows (context osteology)
    carpals = [
        ("scaph", [(114, 250), (154, 232), (176, 256), (164, 286), (124, 286)]),
        ("lunat", [(176, 242), (222, 240), (232, 272), (214, 288), (176, 284)]),
        ("triqu", [(234, 244), (284, 246), (296, 274), (268, 286), (236, 278)]),
        ("pisif", [(282, 250), (308, 252), (312, 276), (288, 280)]),
        ("trpzm", [(92, 198), (138, 192), (146, 232), (112, 246), (86, 230)]),
        ("trpzd", [(144, 194), (180, 194), (182, 234), (148, 234)]),
        ("capit", [(182, 178), (234, 178), (236, 236), (184, 236)]),
        ("hamat", [(238, 186), (292, 194), (296, 240), (240, 240)]),
    ]
    for name, pts in carpals:
        d, _, _ = _poly(pts)
        ctx.append(_ctx(f"ctx_carp_{name}", d, BONE_FILL_LIGHT if name in ("pisif", "capit") else BONE_FILL, BONE_STROKE, 1.35, 0.95, above=False))

    # 5 sculpted metacarpal bases with waisted shafts & flared articular bases
    mc_bases = [
        ("mc1", [(48, 116), (66, 104), (86, 112), (102, 152), (126, 184), (106, 194), (86, 194), (72, 158)]),
        ("mc2", [(130, 56), (150, 54), (170, 56), (168, 122), (176, 184), (156, 190), (136, 186), (138, 122)]),
        ("mc3", [(180, 48), (204, 46), (226, 48), (222, 114), (228, 174), (206, 178), (184, 174), (186, 114)]),
        ("mc4", [(234, 56), (254, 54), (274, 56), (270, 120), (276, 182), (256, 186), (236, 182), (238, 120)]),
        ("mc5", [(288, 86), (308, 88), (324, 98), (314, 146), (314, 194), (294, 196), (278, 188), (284, 142)]),
    ]
    for name, pts in mc_bases:
        d, _, _ = _poly(pts)
        ctx.append(_ctx(f"ctx_wrist_{name}", d, BONE_FILL, BONE_STROKE, 1.4, 0.92, above=False))

    # Median nerve passing longitudinally beneath flexor retinaculum (subtle golden anatomical cue)
    ctx.append(_ctx("ctx_median_nerve", "M 206 392 L 206 164 M 206 164 L 166 122 M 206 164 L 240 124", None, "#D9AA1E", 6.5, 0.42, above=False))

    # 1. Articulatio radiocarpea — smooth elliptical wrist joint line
    rc_pts = [(114, 282), (228, 286), (234, 298), (112, 296)]
    d_rc, bb_rc, anc_rc = _poly(rc_pts)
    els.append(_el(pid, "articulatio_radiocarpea", "right", d_rc, bb_rc, (172, 292), 18, CARTILAGE_FILL, CARTILAGE_STROKE, 1.35))

    # 2. Triangular fibrocartilage complex (TFCC — between ulnar head and triquetrum/lunate)
    tfcc_pts = [(232, 284), (306, 282), (308, 304), (236, 306)]
    d_tf, bb_tf, anc_tf = _poly(tfcc_pts)
    els.append(_el(pid, "discus_articularis_radioulnaris", "right", d_tf, bb_tf, anc_tf, 24, FIBROCART_FILL, FIBROCART_STROKE, 1.4))

    # 3. Radial collateral ligament of wrist
    d_rcw, bb_rcw, anc_rcw = _band((98, 296), (110, 242), 14.0, 14.0, bend=-4.0)
    els.append(_el(pid, "lig_collaterale_carpi_radiale", "right", d_rcw, bb_rcw, (100, 268), 26, LIGAMENT_FILL, LIGAMENT_STROKE, 1.4))

    # 4. Ulnar collateral ligament of wrist
    d_ucw, bb_ucw, anc_ucw = _band((316, 304), (302, 250), 14.0, 13.0, bend=4.0)
    els.append(_el(pid, "lig_collaterale_carpi_ulnare", "right", d_ucw, bb_ucw, (312, 276), 26, LIGAMENT_FILL, LIGAMENT_STROKE, 1.4))

    # 5. Articulationes manus — intercarpal / CMC joint band across distal carpal row
    am_pts = [(94, 182), (304, 182), (306, 200), (92, 200)]
    d_am, bb_am, anc_am = _poly(am_pts)
    els.append(_el(pid, "articulationes_manus", "right", d_am, bb_am, (200, 190), 20, CAPSULE_FILL, CAPSULE_STROKE, 1.25, opacity=0.72))

    # 6. Flexor retinaculum / transverse carpal ligament (retinaculum_flexorum) bridging carpal tunnel
    ret_pts = [(108, 212), (206, 206), (304, 214), (306, 266), (206, 260), (108, 266)]
    d_ret, bb_ret, anc_ret = _poly(ret_pts)
    els.append(_el(pid, "retinaculum_flexorum", "right", d_ret, bb_ret, (206, 236), 34, LIGAMENT_FILL, LIGAMENT_STROKE, 1.5, opacity=0.86))

    # Horizontal retinaculum fibers
    ret_fibers = " ".join(
        f"M 118 {fmt(y)} Q 206 {fmt(y - 4)} 296 {fmt(y)}" for y in (222, 234, 246, 256)
    )
    ctx.append(_ctx("ctx_ret_fibers", ret_fibers, None, FIBER_STROKE, 0.95, 0.55, above=True))
    return ctx, els


# =============================================================================
# 13. SPINE LIGAMENTS & INTERVERTEBRAL DISC — LUMBAR SAGITTAL CUTAWAY (L2–L4)
# =============================================================================
def _build_spine_ligaments() -> Tuple[List[Dict], List[Dict]]:
    pid = "joints_spine_ligaments"
    ctx: List[Dict] = []
    els: List[Dict] = []

    # Subtle spinal cord / cauda equina inside vertebral canal (context)
    cord = [(248, 22), (274, 22), (272, 462), (246, 462)]
    d_cd, _, _ = _poly(cord)
    ctx.append(_ctx("ctx_spinal_canal", d_cd, "#F2DF9B", "#B89A3D", 1.1, 0.42, above=False))

    # 3 lumbar vertebrae (L2, L3, L4) in sagittal cutaway: anterior body on left (x 102–228), spinous process on right (x 298–386)
    vert_ys = [42, 186, 330]
    for idx, vy in enumerate(vert_ys):
        body = [
            (108, vy), (226, vy), (222, vy + 46), (226, vy + 94),
            (108, vy + 94), (114, vy + 46),
        ]
        d_vb, _, _ = _poly(body)
        ctx.append(_ctx(f"ctx_vbody_{idx}", d_vb, BONE_FILL, BONE_STROKE, 1.6, 0.96, above=False))
        # Vertebral arch + pedicle bridge + spinous process projecting posteriorly (right)
        ped = [(224, vy + 18), (278, vy + 18), (278, vy + 52), (224, vy + 52)]
        d_pd, _, _ = _poly(ped)
        ctx.append(_ctx(f"ctx_vped_{idx}", d_pd, BONE_FILL_DEEP, BONE_STROKE, 1.2, 0.55, above=False))
        arch = [
            (278, vy + 14), (308, vy + 12), (326, vy + 36), (384, vy + 48),
            (388, vy + 66), (384, vy + 84), (324, vy + 88), (296, vy + 100), (276, vy + 84), (276, vy + 48),
        ]
        d_va, _, _ = _poly(arch)
        ctx.append(_ctx(f"ctx_varch_{idx}", d_va, BONE_FILL_LIGHT, BONE_STROKE, 1.5, 0.96, above=False))
        ctx.append(_ctx(f"ctx_vtrab_{idx}", f"M 124 {vy + 22} L 210 {vy + 22} M 124 {vy + 72} L 210 {vy + 72}", None, SPONGIOSA_STROKE, 1.0, 0.45, above=False))

    # Supraspinous ligament cord along posterior tips of spinous processes (context)
    ctx.append(_ctx("ctx_supraspinous", "M 388 46 Q 394 240 388 432", None, LIGAMENT_STROKE, 6.0, 0.32, above=False))

    # 1. Anterior longitudinal ligament (ALL) — broad strap down anterior face of vertebral bodies
    all_pts = [(86, 26), (108, 26), (110, 160), (110, 304), (108, 456), (86, 456), (86, 304), (86, 160)]
    d_all, bb_all, anc_all = _poly(all_pts)
    els.append(_el(pid, "lig_longitudinale_anterius", "midline", d_all, bb_all, (96, 240), 28, LIGAMENT_FILL, LIGAMENT_STROKE, 1.45, layer="internal"))

    # 2. Posterior longitudinal ligament (PLL) — scalloped strap down posterior face of bodies (anterior wall of canal)
    pll_pts = [(226, 26), (242, 26), (240, 160), (242, 304), (240, 456), (226, 456), (228, 304), (228, 160)]
    d_pll, bb_pll, anc_pll = _poly(pll_pts)
    els.append(_el(pid, "lig_longitudinale_posterius", "midline", d_pll, bb_pll, (234, 240), 28, LIGAMENT_FILL_DEEP, LIGAMENT_STROKE, 1.4, layer="internal"))

    # 3. Upper intervertebral disc (disci_intervertebrales — shared with skeletal) intact view between L2 & L3
    disc_top = [(108, 138), (168, 136), (226, 138), (228, 160), (226, 182), (168, 184), (108, 182), (106, 160)]
    d_dt, bb_dt, anc_dt = _poly(disc_top)
    els.append(_el(pid, "disci_intervertebrales", "midline", d_dt, bb_dt, (167, 160), 24, FIBROCART_FILL, FIBROCART_STROKE, 1.4, layer="internal"))

    # 4. Lower disc cutaway exposing Anulus fibrosus (outer fibrous rings) + Nucleus pulposus (gel core) between L3 & L4
    anul_pts = [(108, 282), (168, 280), (226, 282), (228, 305), (226, 328), (168, 330), (108, 328), (106, 305)]
    d_an, bb_an, anc_an = _poly(anul_pts)
    els.append(_el(pid, "anulus_fibrosus", "midline", d_an, bb_an, (132, 305), 24, LIGAMENT_FILL_WARM, FIBROCART_STROKE, 1.4, layer="internal"))

    nuc_d = ellipse_path(174, 305, 32, 14)
    els.append(_el(pid, "nucleus_pulposus", "midline", nuc_d, (142, 291, 64, 28), (174, 305), 32, "#6AC4DC", "#1E6F88", 1.45, layer="internal"))

    # 5. Zygapophysial (facet) joints (articulationes_intervertebrales) capsules between articular processes
    f1 = ellipse_path(302, 162, 16, 14)
    f2 = ellipse_path(302, 306, 16, 14)
    els.append(_el(pid, "articulationes_intervertebrales", "midline", f1 + " " + f2, (286, 148, 32, 172), (302, 162), 30, CAPSULE_FILL, CAPSULE_STROKE, 1.4, layer="internal"))

    # 6. Ligamentum flavum (yellow elastic ligament bridging laminae on posterior wall of canal)
    fl1 = [(274, 122), (284, 122), (294, 126), (294, 162), (294, 198), (284, 202), (274, 200), (274, 162)]
    fl2 = [(274, 266), (284, 266), (294, 270), (294, 306), (294, 342), (284, 346), (274, 344), (274, 306)]
    d_fl, bb_fl, _ = _combine([_poly(fl1), _poly(fl2)])
    els.append(_el(pid, "lig_flavum", "midline", d_fl, bb_fl, (284, 298), 26, ELASTIC_LIG_FILL, ELASTIC_LIG_STROKE, 1.4, layer="internal"))

    # 7. Interspinous ligament (lig_interspinale) taut fibrous sheets filling interspinous gaps
    is1 = [(322, 128), (354, 128), (382, 128), (384, 182), (382, 234), (352, 228), (324, 220), (322, 174)]
    is2 = [(322, 272), (354, 272), (382, 272), (384, 326), (382, 378), (352, 372), (324, 364), (322, 318)]
    d_is, bb_is, _ = _combine([_poly(is1), _poly(is2)])
    els.append(_el(pid, "lig_interspinale", "midline", d_is, bb_is, (354, 180), 22, LIGAMENT_FILL, LIGAMENT_STROKE, 1.35, layer="internal"))

    # Concentric lamellae on anulus fibrosus & ALL vertical fibers
    ctx.append(_ctx(
        "ctx_spine_lig_fibers",
        "M 94 34 L 94 446 M 101 34 L 101 446 M 234 34 L 234 446 "
        "M 116 288 C 110 305 116 322 116 322 M 126 286 C 120 305 126 324 126 324 "
        "M 218 288 C 224 305 218 322 218 322 M 210 286 C 216 305 210 324 210 324 "
        "M 338 134 L 368 214 M 352 132 L 374 192 M 338 278 L 368 358 M 352 276 L 374 336",
        None, FIBER_STROKE, 0.9, 0.50, above=True,
    ))
    return ctx, els


# =============================================================================
# DISPATCHER
# =============================================================================
_BUILDERS = {
    "joints_overview_anterior": _build_overview_anterior,
    "joints_synovial_section": _build_synovial_section,
    "joints_knee_anterior": _build_knee_anterior,
    "joints_knee_sagittal": _build_knee_sagittal,
    "joints_shoulder_anterior": _build_shoulder_anterior,
    "joints_shoulder_coronal": _build_shoulder_coronal,
    "joints_hip_anterior": _build_hip_anterior,
    "joints_hip_coronal": _build_hip_coronal,
    "joints_elbow_anterior": _build_elbow_anterior,
    "joints_ankle_lateral": _build_ankle_lateral,
    "joints_ankle_medial": _build_ankle_medial,
    "joints_wrist_anterior": _build_wrist_anterior,
    "joints_spine_ligaments": _build_spine_ligaments,
}


def build_joint_plate_data(plate_id: str) -> Tuple[List[Dict], List[Dict]]:
    return _BUILDERS[plate_id]()
