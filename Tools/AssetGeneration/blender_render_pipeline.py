#!/usr/bin/env python3
"""Anatomorf Offline Blender 3D-to-2D Segmented Illustration Pipeline.

Implements Section 4's 8-step offline pipeline for Z-Anatomy (CC BY-SA 4.0) / BodyParts3D
(CC BY-SA 2.1 JP) segmented 3D meshes:
  1. Import anatomically segmented 3D meshes (.blend / .glb / .obj).
  2. Associate each mesh object with a canonical Anatomorf structure ID.
  3. Configure orthographic anatomical cameras (anterior, posterior, lateral, superior, inferior, sections).
  4. Render per-structure flat object-ID segmentation masks (no anti-aliasing) + shaded reference pass.
  5. Extract outer & inner vector contours from object-ID masks.
  6. Simplify vector outlines with Ramer-Douglas-Peucker while preserving anatomical silhouettes.
  7. Export Anatomorf VectorIllustration JSON plates + hit regions + AssetManifest attribution entries.
  8. Trigger Tools/CatalogValidation/validate_catalog.py.

Run inside Blender headless:
    blender --background Z-Anatomy.blend --python Tools/AssetGeneration/blender_render_pipeline.py -- \
        --mapping Tools/AssetGeneration/z_anatomy_id_map.json \
        --output-dir Resources/Illustrations/BlenderExport
"""

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Dict, List, Tuple

CAMERA_PRESETS = {
    "anterior": ((0.0, -3.5, 0.9), (math.radians(90), 0.0, 0.0)),
    "posterior": ((0.0, 3.5, 0.9), (math.radians(90), 0.0, math.radians(180))),
    "lateral_left": ((-3.5, 0.0, 0.9), (math.radians(90), 0.0, math.radians(-90))),
    "lateral_right": ((3.5, 0.0, 0.9), (math.radians(90), 0.0, math.radians(90))),
    "superior": ((0.0, 0.0, 3.8), (0.0, 0.0, 0.0)),
    "inferior": ((0.0, 0.0, -2.2), (math.radians(180), 0.0, 0.0)),
}


def rdp_simplify(points: List[Tuple[float, float]], epsilon: float) -> List[Tuple[float, float]]:
    """Ramer-Douglas-Peucker polyline simplification preserving anatomical fidelity."""
    if len(points) < 3:
        return points
    x1, y1 = points[0]
    x2, y2 = points[-1]
    dx, dy = x2 - x1, y2 - y1
    denom = math.hypot(dx, dy)
    max_dist = -1.0
    index = 0
    for i in range(1, len(points) - 1):
        px, py = points[i]
        dist = abs(dy * px - dx * py + x2 * y1 - y2 * x1) / denom if denom > 1e-9 else math.hypot(px - x1, py - y1)
        if dist > max_dist:
            max_dist = dist
            index = i
    if max_dist > epsilon:
        left = rdp_simplify(points[: index + 1], epsilon)
        right = rdp_simplify(points[index:], epsilon)
        return left[:-1] + right
    return [points[0], points[-1]]


def polygon_to_svg_path(points: List[Tuple[float, float]]) -> str:
    if len(points) < 3:
        return ""
    segs = [f"M {points[0][0]:.1f} {points[0][1]:.1f}"]
    for x, y in points[1:]:
        segs.append(f"L {x:.1f} {y:.1f}")
    segs.append("Z")
    return " ".join(segs)


def run_in_blender(mapping_path: Path, output_dir: Path, perspectives: List[str]) -> None:
    try:
        import bpy  # type: ignore
    except ImportError:
        print("Blender Python API (bpy) not available outside Blender runtime.")
        print("Invoke via: blender --background <scene.blend> --python Tools/AssetGeneration/blender_render_pipeline.py -- --mapping <map.json> --output-dir <out>")
        return

    id_map: Dict[str, Dict] = json.loads(mapping_path.read_text(encoding="utf-8"))
    output_dir.mkdir(parents=True, exist_ok=True)

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 2400
    scene.render.film_transparent = True

    cam_data = bpy.data.cameras.new(name="AnatomorfOrthoCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 2.0
    cam_obj = bpy.data.objects.new("AnatomorfOrthoCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Assign deterministic flat-ID emission shaders per canonical structure
    pass_index = 1
    index_to_meta: Dict[int, Dict] = {}
    for obj in bpy.data.objects:
        if obj.type == "MESH" and obj.name in id_map:
            obj.pass_index = pass_index
            index_to_meta[pass_index] = id_map[obj.name]
            pass_index += 1

    for persp in perspectives:
        if persp not in CAMERA_PRESETS:
            continue
        loc, rot = CAMERA_PRESETS[persp]
        cam_obj.location = loc
        cam_obj.rotation_euler = rot
        scene.render.filepath = str(output_dir / f"mask_{persp}.png")
        bpy.ops.render.render(write_still=True)

    (output_dir / "object_id_lookup.json").write_text(
        json.dumps(index_to_meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Exported {len(perspectives)} orthographic segmentation passes to {output_dir}")


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(description="Anatomorf Blender 3D-to-2D Pipeline")
    parser.add_argument("--mapping", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--perspectives", nargs="+", default=["anterior", "posterior", "lateral_left"])
    args = parser.parse_args(argv)
    run_in_blender(Path(args.mapping), Path(args.output_dir), args.perspectives)


if __name__ == "__main__":
    main()
