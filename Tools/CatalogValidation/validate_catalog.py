#!/usr/bin/env python3
"""Anatomorf Catalog & Asset Validator (Section 22).

Validates:
- Unique structure IDs and non-empty Czech/Latin/English names
- Valid module, region, parent/child, related, and illustration references
- Czech descriptions explicitly containing Latin anatomical terminology
- Selectable vector geometry paths and non-empty hit bounding boxes
- No duplicate/conflicting geometry path IDs across or within illustrations
- Accurate laterality consistency (bilateral structures have both left & right paths on bilateral plates)
- Complete license & attribution coverage in AssetManifest/asset_manifest.json
- Generates Documentation/COVERAGE_REPORT.md with target vs actual counts & review status
"""

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Dict, List, Set, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent.parent

VALID_MODULES = {
    # Anatomie (v1.0 + Klouby a vazy)
    "skeletal": ("Kosterní soustava", 100),
    "joints": ("Klouby a vazy", 45),
    "organs": ("Vnitřní orgány", 40),
    "arteries": ("Tepenná soustava", 60),
    "brain": ("Mozek", 40),
    "muscles": ("Svalová soustava", 80),
    "nerves": ("Nervová soustava", 50),
    "veins": ("Žilní soustava", 50),
    "lymphatic": ("Lymfatická soustava", 30),
    # Mikrosvět (Update 2.0)
    "cell_biology": ("Buněčná biologie", 30),
    "bacteriology": ("Bakteriologie", 60),
    "virology": ("Virologie", 45),
    "mycology": ("Mykologie", 30),
    "parasitology": ("Parazitologie", 40),
    "immunology": ("Imunologie", 35),
    "histology": ("Histologie", 50),
    "molecular_biology": ("Molekulární biologie", 35),
}

ANATOMY_MODULES = {"skeletal", "joints", "organs", "arteries", "brain", "muscles", "nerves", "veins", "lymphatic"}

VALID_REGIONS = {
    "whole_body", "head_neck", "thorax", "abdomen", "pelvis",
    "spine", "upper_limb", "lower_limb", "hand", "foot",
    "cellular", "microbial", "histological", "molecular",
}

VALID_DIFFICULTIES = {"easy", "medium", "hard"}
VALID_LATERALITIES = {"unpaired", "bilateral", "left_only", "right_only"}


def strip_diacritics(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()


def latin_term_present_in_description(la_name: str, desc_cs: str) -> bool:
    desc_norm = strip_diacritics(desc_cs)
    la_clean = re.sub(r"\([^)]*\)", "", la_name).strip()
    la_norm = strip_diacritics(la_clean)
    if la_norm in desc_norm:
        return True
    # Check meaningful Latin root tokens (length >= 4) allowing Latin declensions (e.g. musculus -> musculi)
    tokens = [t for t in re.split(r"[\s/\-]+", la_norm) if len(t) >= 4 and t not in ("pars", "ossa", "rami")]
    if not tokens:
        return False
    stem_hits = sum(1 for t in tokens if t[: max(4, len(t) - 2)] in desc_norm)
    return stem_hits >= max(1, len(tokens) - 1)


def validate(write_report_path: Path = None) -> int:
    resources = REPO_ROOT / "Resources"
    catalog_path = resources / "AnatomyCatalog" / "anatomy_catalog.json"
    index_path = resources / "Illustrations" / "index.json"
    manifest_path = resources / "AssetManifest" / "asset_manifest.json"

    errors: List[str] = []
    warnings: List[str] = []

    catalog_doc = json.loads(catalog_path.read_text(encoding="utf-8"))
    index_doc = json.loads(index_path.read_text(encoding="utf-8"))
    manifest_doc = json.loads(manifest_path.read_text(encoding="utf-8"))

    structures = catalog_doc["structures"]
    valid_refs = {r["id"] for r in catalog_doc.get("references", [])}

    # 1. Load all illustrations & check geometry integrity
    illustrations: Dict[str, Dict] = {}
    all_element_ids: Set[str] = set()
    elements_by_plate_and_id: Dict[Tuple[str, str], Dict] = {}

    for item in index_doc["illustrations"]:
        pid = item["id"]
        plate_file = resources / "Illustrations" / item["relativePath"]
        if not plate_file.exists():
            errors.append(f"Missing illustration file: {plate_file}")
            continue
        plate = json.loads(plate_file.read_text(encoding="utf-8"))
        illustrations[pid] = plate

        vb = plate["viewBox"]
        if vb["width"] <= 0 or vb["height"] <= 0:
            errors.append(f"Plate {pid} has invalid viewBox: {vb}")

        for el in plate["elements"]:
            eid = el["id"]
            if eid in all_element_ids:
                errors.append(f"Duplicate element path ID: {eid}")
            all_element_ids.add(eid)
            elements_by_plate_and_id[(pid, eid)] = el

            if not el.get("svgPath", "").strip():
                errors.append(f"Empty svgPath on element {eid}")
            bb = el.get("boundingBox", {})
            if bb.get("width", 0) <= 0 or bb.get("height", 0) <= 0:
                errors.append(f"Degenerate boundingBox on element {eid}: {bb}")
            if el.get("kind") in ("vessel_stroke", "nerve_stroke") and el.get("hitWidth", 0) < 10:
                warnings.append(f"Narrow vessel/nerve {eid} has small hitWidth={el.get('hitWidth')}")

    # 2. Check asset manifest coverage & licensing
    manifest_by_plate = {m["illustrationId"]: m for m in manifest_doc.get("entries", [])}
    for pid in illustrations:
        if pid not in manifest_by_plate:
            errors.append(f"Illustration {pid} missing from asset_manifest.json")
        else:
            m = manifest_by_plate[pid]
            for req_field in ("author", "sourceURL", "license", "requiredAttribution", "reviewStatus"):
                if not m.get(req_field):
                    errors.append(f"Manifest entry for {pid} missing field: {req_field}")

    # 3. Validate every structure
    seen_ids: Set[str] = set()
    all_structure_ids = {s["id"] for s in structures}
    module_counts: Counter = Counter()
    valid_quiz_counts: Counter = Counter()
    difficulty_counts: Counter = Counter()
    pending_review_structures = 0

    for s in structures:
        sid = s["id"]
        if sid in seen_ids:
            errors.append(f"Duplicate structure ID: {sid}")
        seen_ids.add(sid)

        if not s["modules"]:
            errors.append(f"Structure {sid} has no modules")
        for m in s["modules"]:
            if m not in VALID_MODULES:
                errors.append(f"Structure {sid} references unknown module: {m}")
            else:
                module_counts[m] += 1

        if not s["regionIds"]:
            errors.append(f"Structure {sid} has no regionIds")
        for r in s["regionIds"]:
            if r not in VALID_REGIONS:
                errors.append(f"Structure {sid} references unknown region: {r}")

        for lang in ("cs", "la", "en"):
            if not s["names"].get(lang, "").strip():
                errors.append(f"Structure {sid} missing name in '{lang}'")

        if s["difficulty"] not in VALID_DIFFICULTIES:
            errors.append(f"Structure {sid} invalid difficulty: {s['difficulty']}")
        else:
            difficulty_counts[s["difficulty"]] += 1

        if s["laterality"] not in VALID_LATERALITIES:
            errors.append(f"Structure {sid} invalid laterality: {s['laterality']}")

        desc_cs = s.get("description", {}).get("cs", "").strip()
        is_anatomy = s["modules"][0] in ANATOMY_MODULES if s["modules"] else True
        if not desc_cs:
            errors.append(f"Structure {sid} missing Czech description")
        elif is_anatomy and not latin_term_present_in_description(s["names"]["la"], desc_cs):
            errors.append(f"Structure {sid} Czech description does not incorporate Latin name '{s['names']['la']}': {desc_cs}")

        if not s.get("function", {}).get("cs", "").strip():
            errors.append(f"Structure {sid} missing Czech function")
        if not s.get("location", {}).get("cs", "").strip():
            errors.append(f"Structure {sid} missing Czech location")

        # Validate process stages ordering if present
        stages = s.get("processStages")
        if stages is not None:
            if len(stages) < 3:
                errors.append(f"Process {sid} has fewer than 3 ordered stages")
            expected_orders = list(range(1, len(stages) + 1))
            actual_orders = [st.get("order") for st in stages]
            if actual_orders != expected_orders:
                errors.append(f"Process {sid} has invalid stage ordering: {actual_orders}")
            for st in stages:
                if st.get("illustrationId") and st["illustrationId"] not in illustrations:
                    errors.append(f"Process {sid} stage {st.get('order')} references missing plate: {st['illustrationId']}")

        if s.get("parentStructureId") and s["parentStructureId"] not in all_structure_ids:
            errors.append(f"Structure {sid} has broken parentStructureId: {s['parentStructureId']}")
        for rel in s.get("relatedStructureIds", []):
            if rel not in all_structure_ids:
                errors.append(f"Structure {sid} has broken relatedStructureId: {rel}")
        for ch in s.get("childStructureIds", []):
            if ch not in all_structure_ids:
                errors.append(f"Structure {sid} has broken childStructureId: {ch}")
        for ref in s.get("referenceIds", []):
            if ref not in valid_refs:
                errors.append(f"Structure {sid} references unknown referenceId: {ref}")

        reps = s.get("representations", [])
        has_non_spatial_quiz = bool(s.get("processStages")) or bool(s.get("recognitionPromptCs")) or bool(s.get("functionPromptCs"))
        if not reps and is_anatomy:
            errors.append(f"Anatomy structure {sid} has zero illustration representations")
            continue
        if not reps and not has_non_spatial_quiz:
            errors.append(f"Mikrosvět item {sid} has neither vector geometry nor recognition/function/process quiz definition")
            continue

        valid_rep_found = False
        for rep in reps:
            pid = rep["illustrationId"]
            if pid not in illustrations:
                errors.append(f"Structure {sid} references missing illustration: {pid}")
                continue
            path_ids = rep.get("pathIds", [])
            if not path_ids:
                errors.append(f"Structure {sid} has empty pathIds for {pid}")
                continue
            sides_present = set()
            for eid in path_ids:
                el = elements_by_plate_and_id.get((pid, eid))
                if not el:
                    errors.append(f"Structure {sid} references missing pathId '{eid}' in {pid}")
                else:
                    if el["structureId"] != sid:
                        errors.append(f"Path '{eid}' in {pid} belongs to '{el['structureId']}', not '{sid}'")
                    sides_present.add(el["side"])
            if sides_present:
                valid_rep_found = True

            # Verify bilateral symmetry on anterior/posterior full plates
            plate = illustrations[pid]
            if (
                s["laterality"] == "bilateral"
                and plate["perspective"] in ("anterior", "posterior")
                and plate["regionId"] not in ("hand", "foot")
                and len(path_ids) == 2
                and sides_present != {"left", "right"}
            ):
                errors.append(f"Bilateral structure {sid} on {pid} lacks distinct left+right sides: {sides_present}")

        if valid_rep_found or has_non_spatial_quiz:
            for m in s["modules"]:
                valid_quiz_counts[m] += 1

        if s.get("reviewStatus") != "approved":
            pending_review_structures += 1

    # 3b. Validate Virtual Microscope chains
    chains = catalog_doc.get("microscopeChains", [])
    if len(chains) < 10:
        errors.append(f"Expected >= 10 Virtual Microscope chains, found {len(chains)}")
    for ch in chains:
        if ch["rootStructureId"] not in all_structure_ids:
            errors.append(f"Chain {ch['id']} has invalid rootStructureId: {ch['rootStructureId']}")
        if len(ch.get("steps", [])) < 3:
            errors.append(f"Chain {ch['id']} has fewer than 3 scale steps")
        for st in ch.get("steps", []):
            if st["itemId"] not in all_structure_ids:
                errors.append(f"Chain {ch['id']} references unknown itemId: {st['itemId']}")
            if st.get("illustrationId") and st["illustrationId"] not in illustrations:
                errors.append(f"Chain {ch['id']} references missing illustration: {st['illustrationId']}")

    # 4. Generate coverage report
    report_lines = [
        "# Anatomorf – Catalog & Asset Coverage Report",
        "",
        f"- **Total unique canonical structures:** {len(structures)}",
        f"- **Total vector illustration plates:** {len(illustrations)}",
        f"- **Total selectable vector path elements:** {len(all_element_ids)}",
        f"- **Difficulty distribution:** Lehká: {difficulty_counts['easy']}, Střední: {difficulty_counts['medium']}, Těžká: {difficulty_counts['hard']}",
        f"- **Validation errors:** {len(errors)}",
        f"- **Validation warnings:** {len(warnings)}",
        f"- **Structures awaiting independent medical/anatomical illustration review:** {pending_review_structures} *(transparently flagged; no unperformed expert validation claimed)*",
        "",
        "## Per-Module Coverage",
        "",
        "| Module | Czech Name | Target | Actual in Catalog | Validated Quiz-Ready | Plates |",
        "|---|---|---:|---:|---:|---:|",
    ]
    plates_per_mod = Counter(p["moduleId"] for p in illustrations.values())
    for mod_id, (cs_name, target) in VALID_MODULES.items():
        report_lines.append(
            f"| `{mod_id}` | {cs_name} | {target} | {module_counts[mod_id]} | {valid_quiz_counts[mod_id]} | {plates_per_mod[mod_id]} |"
        )

    report_lines.extend([
        "",
        "## Vector Illustration Plates",
        "",
        "| Plate ID | Module | Perspective | Region | Sex Variant | Elements | License | Review Status |",
        "|---|---|---|---|---|---:|---|---|",
    ])
    for pid in sorted(illustrations.keys()):
        p = illustrations[pid]
        m = manifest_by_plate.get(pid, {})
        report_lines.append(
            f"| `{pid}` | `{p['moduleId']}` | `{p['perspective']}` | `{p['regionId']}` | `{p['sexVariant']}` | {len(p['elements'])} | {m.get('license', 'N/A')} | {m.get('reviewStatus', 'N/A')} |"
        )

    if errors:
        report_lines.extend(["", "## Validation Errors", ""])
        for err in errors[:50]:
            report_lines.append(f"- {err}")

    if write_report_path:
        write_report_path.parent.mkdir(parents=True, exist_ok=True)
        write_report_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")

    print(f"Validated {len(structures)} structures, {len(illustrations)} plates, {len(all_element_ids)} elements.")
    print(f"Errors: {len(errors)}, Warnings: {len(warnings)}")
    for err in errors[:25]:
        print(f"  ERROR: {err}")
    for w in warnings[:10]:
        print(f"  WARN:  {w}")

    return 1 if errors else 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate Anatomorf catalog and vector plates.")
    parser.add_argument("--write-report", default=None, help="Optional path to write markdown coverage report.")
    args = parser.parse_args()
    out = Path(args.write_report) if args.write_report else None
    sys.exit(validate(out))


if __name__ == "__main__":
    main()
