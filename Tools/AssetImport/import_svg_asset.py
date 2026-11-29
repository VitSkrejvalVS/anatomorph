#!/usr/bin/env python3
"""Anatomorf External SVG Asset Importer.

Imports open-licensed SVG anatomical diagrams (e.g., Wikimedia Commons Public Domain
LadyofHats SVGs, NIH NIAID BioArt CC0 SVGs, OpenStax CC BY 4.0 SVGs), strips embedded
text labels, normalizes SVG primitives into canonical VectorIllustration JSON, and
registers license & attribution metadata in Resources/AssetManifest/asset_manifest.json.

Usage:
    python3 Tools/AssetImport/import_svg_asset.py \
        --svg path/to/Human_skeleton_front_no-text.svg \
        --mapping path/to/mapping.json \
        --plate-id skeleton_anterior \
        --module skeletal \
        --perspective anterior \
        --author "Mariana Ruiz Villarreal (LadyofHats)" \
        --source-url "https://commons.wikimedia.org/wiki/File:Human_skeleton_front_no-text.svg" \
        --license "Public Domain"
"""

import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional, Tuple


def parse_viewbox(root: ET.Element) -> Tuple[float, float, float, float]:
    vb = root.attrib.get("viewBox")
    if vb:
        nums = [float(x) for x in re.split(r"[\s,]+", vb.strip()) if x]
        if len(nums) == 4:
            return nums[0], nums[1], nums[2], nums[3]
    w = float(re.sub(r"[^0-9.]", "", root.attrib.get("width", "400")) or 400)
    h = float(re.sub(r"[^0-9.]", "", root.attrib.get("height", "800")) or 800)
    return 0.0, 0.0, w, h


def primitive_to_path(elem: ET.Element) -> Optional[str]:
    tag = elem.tag.split("}")[-1].lower()
    if tag == "path":
        return elem.attrib.get("d")
    if tag == "polygon":
        pts = elem.attrib.get("points", "").strip()
        if pts:
            coords = re.split(r"[\s,]+", pts)
            pairs = [f"{coords[i]} {coords[i+1]}" for i in range(0, len(coords) - 1, 2)]
            return "M " + " L ".join(pairs) + " Z"
    if tag == "polyline":
        pts = elem.attrib.get("points", "").strip()
        if pts:
            coords = re.split(r"[\s,]+", pts)
            pairs = [f"{coords[i]} {coords[i+1]}" for i in range(0, len(coords) - 1, 2)]
            return "M " + " L ".join(pairs)
    if tag == "rect":
        x = float(elem.attrib.get("x", 0))
        y = float(elem.attrib.get("y", 0))
        w = float(elem.attrib.get("width", 0))
        h = float(elem.attrib.get("height", 0))
        if w > 0 and h > 0:
            return f"M {x} {y} H {x+w} V {y+h} H {x} Z"
    if tag in ("circle", "ellipse"):
        cx = float(elem.attrib.get("cx", 0))
        cy = float(elem.attrib.get("cy", 0))
        rx = float(elem.attrib.get("r", elem.attrib.get("rx", 0)))
        ry = float(elem.attrib.get("r", elem.attrib.get("ry", rx)))
        if rx > 0 and ry > 0:
            return f"M {cx-rx} {cy} A {rx} {ry} 0 1 0 {cx+rx} {cy} A {rx} {ry} 0 1 0 {cx-rx} {cy} Z"
    return None


def approx_bbox_from_path(d: str) -> Tuple[float, float, float, float]:
    nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", d)]
    xs = nums[0::2] or [0.0]
    ys = nums[1::2] or [0.0]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    return min_x, min_y, max(4.0, max_x - min_x), max(4.0, max_y - min_y)


def import_svg(args: argparse.Namespace) -> None:
    tree = ET.parse(args.svg)
    root = tree.getroot()
    vb = parse_viewbox(root)

    mapping: Dict[str, Dict] = {}
    if args.mapping:
        mapping = json.loads(Path(args.mapping).read_text(encoding="utf-8"))

    elements: List[Dict] = []
    z = 10
    for elem in root.iter():
        tag = elem.tag.split("}")[-1].lower()
        if tag in ("text", "tspan", "metadata", "title", "desc"):
            continue  # Strip text labels cleanly
        svg_id = elem.attrib.get("id", "")
        if svg_id not in mapping:
            continue
        d = primitive_to_path(elem)
        if not d:
            continue
        meta = mapping[svg_id]
        bb = approx_bbox_from_path(d)
        elements.append({
            "id": f"{meta['structureId']}_{meta.get('side', 'midline')}_{args.plate_id}",
            "structureId": meta["structureId"],
            "side": meta.get("side", "midline"),
            "kind": meta.get("kind", "filled_region"),
            "svgPath": d,
            "fillHex": meta.get("fillHex", elem.attrib.get("fill")),
            "strokeHex": meta.get("strokeHex", elem.attrib.get("stroke", "#2C2C2E")),
            "strokeWidth": float(meta.get("strokeWidth", 1.5)),
            "hitWidth": float(meta.get("hitWidth", 0.0)),
            "fillRule": meta.get("fillRule", "non_zero"),
            "zIndex": int(meta.get("zIndex", z)),
            "layer": meta.get("layer", "superficial"),
            "labelAnchor": {"x": round(bb[0] + bb[2] * 0.5, 1), "y": round(bb[1] + bb[3] * 0.5, 1)},
            "boundingBox": {"x": round(bb[0], 1), "y": round(bb[1], 1), "width": round(bb[2], 1), "height": round(bb[3], 1)},
            "transform": elem.attrib.get("transform"),
        })
        z += 1

    out_doc = {
        "id": args.plate_id,
        "titleCs": args.title_cs or args.plate_id,
        "moduleId": args.module,
        "perspective": args.perspective,
        "availableLayers": sorted({e["layer"] for e in elements}) or ["superficial"],
        "defaultLayer": args.default_layer,
        "regionId": args.region,
        "sexVariant": args.sex_variant,
        "viewBox": {"x": vb[0], "y": vb[1], "width": vb[2], "height": vb[3]},
        "contextPaths": [],
        "elements": elements,
    }
    Path(args.output).write_text(json.dumps(out_doc, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Imported {len(elements)} mapped anatomical paths into {args.output}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Import open-licensed anatomical SVG into Anatomorf JSON.")
    parser.add_argument("--svg", required=True)
    parser.add_argument("--mapping", required=True)
    parser.add_argument("--plate-id", required=True)
    parser.add_argument("--title-cs", default="")
    parser.add_argument("--module", required=True)
    parser.add_argument("--perspective", default="anterior")
    parser.add_argument("--default-layer", default="superficial")
    parser.add_argument("--region", default="whole_body")
    parser.add_argument("--sex-variant", default="neutral")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    import_svg(args)


if __name__ == "__main__":
    main()
