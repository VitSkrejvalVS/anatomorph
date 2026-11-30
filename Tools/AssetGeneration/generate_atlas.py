#!/usr/bin/env python3
"""Builds the unified Anatomorf 2.0 biological catalog (Anatomie 477 + Mikrosvět ~340 = ~817 items),
72 interactive vector plates (41 Anatomie + 31 Mikrosvět), 12 Virtual Microscope multi-scale chains,
illustration index, archival SVGs, and machine-readable asset manifest.
"""

import datetime
import json
import sys
from pathlib import Path
from typing import Dict, List

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent
sys.path.insert(0, str(SCRIPT_DIR))

from catalog_data_part1 import (
    BRAIN_STRUCTURES,
    LYMPHATIC_STRUCTURES,
    ORGANS_STRUCTURES,
    SKELETAL_STRUCTURES,
)
from catalog_data_part2 import (
    ARTERIES_STRUCTURES,
    MUSCLES_STRUCTURES,
    NERVES_STRUCTURES,
    VEINS_STRUCTURES,
)
from heart_atlas_geometry import (
    HEART_CUSTOM_PLATE_IDS,
    HEART_NEW_STRUCTURES,
    HEART_PLATE_DEFINITIONS,
    HEART_SHARED_VESSEL_MODULES,
    HEART_VIEWBOX,
    build_heart_plate_data,
)
from joints_atlas_geometry import (
    JOINTS_CUSTOM_PLATE_IDS,
    JOINTS_PLATE_DEFINITIONS,
    build_joint_plate_data,
)
from joints_catalog_data import (
    JOINTS_SHARED_MODULES,
    JOINTS_STRUCTURES,
)
from mikrosvet_catalog_part1 import (
    BACTERIOLOGY_ITEMS,
    CELL_BIOLOGY_ITEMS,
    MYCOLOGY_ITEMS,
    VIROLOGY_ITEMS,
)
from mikrosvet_catalog_part2 import (
    HISTOLOGY_ITEMS,
    IMMUNOLOGY_ITEMS,
    MOLECULAR_BIOLOGY_ITEMS,
    PARASITOLOGY_ITEMS,
    VIRTUAL_MICROSCOPE_CHAINS,
)
from mikrosvet_vector_geometry import (
    MIKROSVET_PLATE_DEFINITIONS,
    build_mikrosvet_element,
    microscopy_metadata_for_plate,
    mikrosvet_context_paths,
)
from muscle_heads_data import MUSCLE_HEADS_BY_ID
from muscles_atlas_geometry import MUSCLE_CUSTOM_PLATE_IDS, build_muscle_plate_data
from organs_atlas_geometry import ORGANS_CUSTOM_PLATE_IDS, build_organ_plate_data
from skeleton_atlas_geometry import (
    SKELETON_CUSTOM_PLATE_IDS,
    build_skeleton_plate_data,
    refine_whole_body_skeleton_element,
    skeleton_whole_body_overlays,
)
from vector_geometry import (
    PLATE_DEFINITIONS,
    PLATE_MAP,
    build_elements_for_spec,
    context_paths_for_plate,
)

ALL_ANATOMY_RAW = (
    SKELETAL_STRUCTURES
    + JOINTS_STRUCTURES
    + ORGANS_STRUCTURES
    + HEART_NEW_STRUCTURES
    + ARTERIES_STRUCTURES
    + BRAIN_STRUCTURES
    + MUSCLES_STRUCTURES
    + NERVES_STRUCTURES
    + VEINS_STRUCTURES
    + LYMPHATIC_STRUCTURES
)

ALL_MIKROSVET_RAW = (
    CELL_BIOLOGY_ITEMS
    + BACTERIOLOGY_ITEMS
    + VIROLOGY_ITEMS
    + MYCOLOGY_ITEMS
    + PARASITOLOGY_ITEMS
    + IMMUNOLOGY_ITEMS
    + HISTOLOGY_ITEMS
    + MOLECULAR_BIOLOGY_ITEMS
)

_BASE_PLATES = []
for _p in PLATE_DEFINITIONS:
    if _p[0] == "organs_heart_section":
        _BASE_PLATES.extend(HEART_PLATE_DEFINITIONS)
    elif _p[0] == "arteries_coronary":
        _BASE_PLATES.append(_p[:9] + (HEART_VIEWBOX,))
    else:
        _BASE_PLATES.append(_p)
    if _p[0] == "skeleton_pelvis_anterior":
        _BASE_PLATES.extend(JOINTS_PLATE_DEFINITIONS)

ALL_PLATE_DEFINITIONS = _BASE_PLATES + MIKROSVET_PLATE_DEFINITIONS
ALL_PLATE_MAP = {p[0]: p for p in ALL_PLATE_DEFINITIONS}
MIKROSVET_PLATE_IDS = {p[0] for p in MIKROSVET_PLATE_DEFINITIONS}


def main() -> None:
    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    resources_dir = REPO_ROOT / "Resources"
    catalog_dir = resources_dir / "AnatomyCatalog"
    illustrations_dir = resources_dir / "Illustrations"
    svg_dir = illustrations_dir / "SVG"
    manifest_dir = resources_dir / "AssetManifest"

    for d in (catalog_dir, illustrations_dir, svg_dir, manifest_dir):
        d.mkdir(parents=True, exist_ok=True)

    # Collect all canonical IDs across both Anatomie and Mikrosvět
    all_ids = {row[0] for row in ALL_ANATOMY_RAW} | {item["id"] for item in ALL_MIKROSVET_RAW}

    children_by_parent: Dict[str, List[str]] = {}
    for row in ALL_ANATOMY_RAW:
        sid, parent_id = row[0], row[12]
        if parent_id and parent_id in all_ids:
            children_by_parent.setdefault(parent_id, []).append(sid)
    for item in ALL_MIKROSVET_RAW:
        sid, parent_id = item["id"], item.get("parent")
        if parent_id and parent_id in all_ids:
            children_by_parent.setdefault(parent_id, []).append(sid)

    plate_elements: Dict[str, List[Dict]] = {p[0]: [] for p in ALL_PLATE_DEFINITIONS}
    plate_z_counter: Dict[str, int] = {p[0]: 10 for p in ALL_PLATE_DEFINITIONS}

    # Pre-build all custom high-detail anatomical plates (Heart 6 + Coronary, Skeleton 6, Joints 13, Muscles 5, Organs 5)
    custom_plate_builders = {}
    for hpid in HEART_CUSTOM_PLATE_IDS:
        custom_plate_builders[hpid] = build_heart_plate_data
    for spid in SKELETON_CUSTOM_PLATE_IDS:
        custom_plate_builders[spid] = build_skeleton_plate_data
    for jpid in JOINTS_CUSTOM_PLATE_IDS:
        custom_plate_builders[jpid] = build_joint_plate_data
    for mpid in MUSCLE_CUSTOM_PLATE_IDS:
        custom_plate_builders[mpid] = build_muscle_plate_data
    for opid in ORGANS_CUSTOM_PLATE_IDS:
        custom_plate_builders[opid] = build_organ_plate_data

    custom_context_paths: Dict[str, List[Dict]] = {}
    custom_reps_by_struct: Dict[str, Dict[str, List[str]]] = {}
    for cpid in sorted(custom_plate_builders):
        cctx, cels = custom_plate_builders[cpid](cpid)
        custom_context_paths[cpid] = cctx
        plate_elements[cpid].extend(cels)
        for el in cels:
            custom_reps_by_struct.setdefault(el["structureId"], {}).setdefault(cpid, []).append(el["id"])

    catalog_structures: List[Dict] = []

    # 1. Existing Anatomie structures + upgraded Heart/Skeleton/Muscle/Organ Detail structures
    for row in ALL_ANATOMY_RAW:
        (
            sid, modules, regions, cs_name, la_name, en_name,
            aliases_cs, aliases_la, aliases_en, difficulty, laterality,
            accept_either, parent_id, related_ids, desc_cs, func_cs,
            loc_cs, plates_spec,
        ) = row

        resolved_modules = HEART_SHARED_VESSEL_MODULES.get(sid, JOINTS_SHARED_MODULES.get(sid, modules))

        representations: List[Dict] = []
        for plate_id, layer, kind, coords_spec in plates_spec:
            if plate_id in custom_plate_builders:
                continue
            plate_def = ALL_PLATE_MAP[plate_id]
            module_id = plate_def[2]
            perspective = plate_def[4]
            is_container = sid in children_by_parent
            base_z = plate_z_counter[plate_id]
            plate_z_counter[plate_id] += 2
            z_idx = max(1, base_z - 100) if is_container else base_z

            created = [
                refine_whole_body_skeleton_element(plate_id, el)
                for el in build_elements_for_spec(
                    structure_id=sid,
                    plate_id=plate_id,
                    layer=layer,
                    kind=kind,
                    spec=coords_spec,
                    laterality=laterality,
                    z_index=z_idx,
                    module_id=module_id,
                    perspective=perspective,
                )
            ]
            plate_elements[plate_id].extend(created)
            representations.append({
                "illustrationId": plate_id,
                "pathIds": [el["id"] for el in created],
            })

        # Attach high-detail custom plate representations
        if sid in custom_reps_by_struct:
            for cpid, path_ids in custom_reps_by_struct[sid].items():
                representations.append({
                    "illustrationId": cpid,
                    "pathIds": path_ids,
                })

        extra_related = ["valva_mitralis", "valva_tricuspidalis", "valva_aortae", "myocardium", "nodus_sinuatrialis"] if sid == "cor" else []
        valid_related = list(dict.fromkeys([r for r in (list(related_ids) + extra_related) if r in all_ids and r != sid]))
        valid_parent = parent_id if (parent_id in all_ids) else None
        valid_children = children_by_parent.get(sid, [])

        refs = ["terminologia_anatomica"]
        if "brain" in resolved_modules or "nerves" in resolved_modules:
            refs.append("terminologia_neuroanatomica")
        refs.append("cihak_anatomie")

        entry = {
            "id": sid,
            "modules": resolved_modules,
            "regionIds": regions,
            "names": {"cs": cs_name, "la": la_name, "en": en_name},
            "aliases": {"cs": aliases_cs, "la": aliases_la, "en": aliases_en},
            "difficulty": difficulty,
            "description": {"cs": desc_cs},
            "function": {"cs": func_cs},
            "location": {"cs": loc_cs},
            "laterality": laterality,
            "acceptEitherSide": accept_either,
            "parentStructureId": valid_parent,
            "relatedStructureIds": valid_related,
            "childStructureIds": valid_children,
            "representations": representations,
            "referenceIds": refs,
            "itemType": "anatomical_structure",
            "reviewStatus": "pending_medical_review",
        }
        if sid in MUSCLE_HEADS_BY_ID:
            entry["muscleHeads"] = MUSCLE_HEADS_BY_ID[sid]
        catalog_structures.append(entry)

    # 2. Update 2.0 Mikrosvět items
    for item in ALL_MIKROSVET_RAW:
        sid = item["id"]
        representations: List[Dict] = []
        for plate_id, layer, kind, coords_spec in item["plates"]:
            plate_def = ALL_PLATE_MAP[plate_id]
            module_id = plate_def[2]
            is_bg = sid in ("cell_cytoplasm", "cell_plasma_membrane", "bact_capsule", "bact_cell_wall", "bact_outer_membrane", "bact_periplasmic_space", "bact_plasma_membrane", "vir_envelope", "vir_matrix_proteins", "vir_capsid", "myc_cell_wall", "imm_antibody", "mol_chromosome", "mol_nucleotide")
            base_z = plate_z_counter[plate_id]
            plate_z_counter[plate_id] += 2
            z_idx = max(1, base_z - 90) if is_bg else base_z

            el = build_mikrosvet_element(
                structure_id=sid,
                plate_id=plate_id,
                layer=layer,
                kind=kind,
                spec=coords_spec,
                z_index=z_idx,
                module_id=module_id,
            )
            plate_elements[plate_id].append(el)
            representations.append({
                "illustrationId": plate_id,
                "pathIds": [el["id"]],
            })

        valid_related = [r for r in item["related"] if r in all_ids and r != sid]
        valid_parent = item["parent"] if (item["parent"] in all_ids) else None
        valid_children = children_by_parent.get(sid, [])

        relationships = []
        if valid_parent:
            relationships.append({"type": "part_of", "targetId": valid_parent})
        for cid in valid_children:
            relationships.append({"type": "contains", "targetId": cid})
        for rid in valid_related:
            relationships.append({"type": "related_structure", "targetId": rid})

        entry = {
            "id": sid,
            "modules": item["modules"],
            "regionIds": item["regionIds"],
            "names": item["names"],
            "aliases": item["aliases"],
            "difficulty": item["difficulty"],
            "description": item["description"],
            "function": item["function"],
            "location": item["location"],
            "laterality": "unpaired",
            "acceptEitherSide": True,
            "parentStructureId": valid_parent,
            "relatedStructureIds": valid_related,
            "childStructureIds": valid_children,
            "representations": representations,
            "referenceIds": item["refs"],
            "itemType": item["itemType"],
            "scale": item["scale"],
            "reviewStatus": "pending_scientific_review",
        }
        if item.get("organismProfile"):
            entry["organismProfile"] = item["organismProfile"]
        if item.get("processStages"):
            entry["processStages"] = item["processStages"]
        if item.get("functionPromptCs"):
            entry["functionPromptCs"] = item["functionPromptCs"]
        if item.get("recognitionPromptCs"):
            entry["recognitionPromptCs"] = item["recognitionPromptCs"]
        if item.get("supportedQuestionTypes"):
            entry["supportedQuestionTypes"] = item["supportedQuestionTypes"]
        if relationships:
            entry["relationships"] = relationships
        catalog_structures.append(entry)

    # Validate Virtual Microscope chains against canonical IDs
    valid_chains = []
    for ch in VIRTUAL_MICROSCOPE_CHAINS:
        steps = [s for s in ch["steps"] if s["itemId"] in all_ids]
        rel_micro = [m for m in ch.get("relatedMicroorganismIds", []) if m in all_ids]
        valid_chains.append({
            "id": ch["id"],
            "titleCs": ch["titleCs"],
            "subtitleCs": ch["subtitleCs"],
            "rootStructureId": ch["rootStructureId"],
            "steps": steps,
            "relatedMicroorganismIds": rel_micro,
        })

    catalog_doc = {
        "version": "2.0.0",
        "generatedAt": now_iso,
        "references": [
            {"id": "terminologia_anatomica", "title": "Terminologia Anatomica (TA98 / TA2)", "authority": "Federative International Programme for Anatomical Terminology (FIPAT)", "url": "https://fipat.library.dal.ca/"},
            {"id": "terminologia_neuroanatomica", "title": "Terminologia Neuroanatomica (TNA)", "authority": "Federative International Programme for Anatomical Terminology (FIPAT)", "url": "https://fipat.library.dal.ca/"},
            {"id": "cihak_anatomie", "title": "Anatomie 1–3", "authority": "Radomír Čihák, Grada Publishing (české anatomické názvosloví)", "url": None},
            {"id": "ncbi_taxonomy", "title": "NCBI Taxonomy Database", "authority": "National Center for Biotechnology Information (NIH)", "url": "https://www.ncbi.nlm.nih.gov/datasets/taxonomy/"},
            {"id": "ictv", "title": "ICTV Virus Taxonomy (MSL)", "authority": "International Committee on Taxonomy of Viruses", "url": "https://ictv.global/"},
            {"id": "lpsn", "title": "List of Prokaryotic names with Standing in Nomenclature (LPSN)", "authority": "DSMZ – German Collection of Microorganisms and Cell Cultures", "url": "https://lpsn.dsmz.de/"},
            {"id": "wikiskripta", "title": "WikiSkripta (česká lékařská a biologická terminologie)", "authority": "1. lékařská fakulta Univerzity Karlovy", "url": "https://www.wikiskripta.eu/"},
            {"id": "cell_ontology", "title": "Cell Ontology (CL)", "authority": "OBO Foundry", "url": "https://obofoundry.org/ontology/cl.html"},
            {"id": "human_reference_atlas", "title": "Human Reference Atlas", "authority": "HuBMAP Consortium", "url": "https://humanatlas.io/"},
            {"id": "pdb", "title": "RCSB Protein Data Bank", "authority": "RCSB PDB", "url": "https://www.rcsb.org/"},
            {"id": "pubchem", "title": "PubChem Compound Database", "authority": "NCBI / NIH", "url": "https://pubchem.ncbi.nlm.nih.gov/"},
        ],
        "structures": catalog_structures,
        "microscopeChains": valid_chains,
    }
    (catalog_dir / "anatomy_catalog.json").write_text(
        json.dumps(catalog_doc, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    index_items: List[Dict] = []
    manifest_entries: List[Dict] = []

    for plate_def in ALL_PLATE_DEFINITIONS:
        (
            plate_id, title_cs, module_id, folder, perspective,
            avail_layers, default_layer, region_id, sex_variant, vb,
        ) = plate_def

        folder_path = illustrations_dir / folder
        folder_path.mkdir(parents=True, exist_ok=True)
        elements = sorted(plate_elements[plate_id], key=lambda e: e["zIndex"])
        is_micro = plate_id in MIKROSVET_PLATE_IDS
        if plate_id in custom_context_paths:
            ctx_paths = custom_context_paths[plate_id]
        elif is_micro:
            ctx_paths = mikrosvet_context_paths(plate_id, vb)
        else:
            ctx_paths = context_paths_for_plate(plate_id, region_id, perspective, vb) + skeleton_whole_body_overlays(plate_id)
        present_layers = list(dict.fromkeys([default_layer] + avail_layers + [e["layer"] for e in elements]))

        plate_doc = {
            "id": plate_id,
            "titleCs": title_cs,
            "moduleId": module_id,
            "perspective": perspective,
            "availableLayers": present_layers,
            "defaultLayer": default_layer,
            "regionId": region_id,
            "sexVariant": sex_variant,
            "viewBox": {"x": vb[0], "y": vb[1], "width": vb[2], "height": vb[3]},
            "contextPaths": ctx_paths,
            "elements": elements,
        }
        if is_micro:
            plate_doc["microscopy"] = microscopy_metadata_for_plate(plate_id, module_id)

        rel_path = f"{folder}/{plate_id}.json"
        (folder_path / f"{plate_id}.json").write_text(
            json.dumps(plate_doc, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        # Archival SVG export (preserving under-layer and foreground surface shading)
        under_ctx = [c for c in ctx_paths if not c.get("aboveElements")]
        over_ctx = [c for c in ctx_paths if c.get("aboveElements")]
        svg_lines = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}" data-plate-id="{plate_id}">',
            f'  <title>{title_cs}</title>',
            '  <g id="context-under">',
        ]
        for c in under_ctx:
            svg_lines.append(
                f'    <path id="{c["id"]}" d="{c["svgPath"]}" fill="{c["fillHex"] or "none"}" stroke="{c["strokeHex"] or "none"}" stroke-width="{c["strokeWidth"]}" opacity="{c["opacity"]}" stroke-linecap="round" stroke-linejoin="round" />'
            )
        svg_lines.append("  </g>")
        svg_lines.append('  <g id="structures">')
        for el in elements:
            fill_attr = el["fillHex"] if el["fillHex"] else "none"
            stroke_attr = el["strokeHex"] if el["strokeHex"] else "none"
            fr_attr = "evenodd" if el["fillRule"] == "even_odd" else "nonzero"
            svg_lines.append(
                f'    <path id="{el["id"]}" data-structure-id="{el["structureId"]}" data-side="{el["side"]}" data-layer="{el["layer"]}" d="{el["svgPath"]}" fill="{fill_attr}" fill-rule="{fr_attr}" stroke="{stroke_attr}" stroke-width="{el["strokeWidth"]}" stroke-linecap="round" stroke-linejoin="round" />'
            )
        svg_lines.append("  </g>")
        if over_ctx:
            svg_lines.append('  <g id="context-over">')
            for c in over_ctx:
                svg_lines.append(
                    f'    <path id="{c["id"]}" d="{c["svgPath"]}" fill="{c["fillHex"] or "none"}" stroke="{c["strokeHex"] or "none"}" stroke-width="{c["strokeWidth"]}" opacity="{c["opacity"]}" stroke-linecap="round" stroke-linejoin="round" />'
                )
            svg_lines.append("  </g>")
        svg_lines.append("</svg>")
        (svg_dir / f"{plate_id}.svg").write_text("\n".join(svg_lines), encoding="utf-8")

        struct_ids = sorted({el["structureId"] for el in elements})
        index_items.append({
            "id": plate_id,
            "titleCs": title_cs,
            "moduleId": module_id,
            "perspective": perspective,
            "availableLayers": present_layers,
            "defaultLayer": default_layer,
            "regionId": region_id,
            "sexVariant": sex_variant,
            "relativePath": rel_path,
            "structureIds": struct_ids,
        })

        manifest_entries.append({
            "id": f"asset_{plate_id}",
            "illustrationId": plate_id,
            "title": title_cs,
            "author": "Anatomorf Vector Atlas (Mikrosvět 2.0 Schematic)" if is_micro else "Anatomorf Vector Atlas (Original Anatomical Schematic)",
            "sourceURL": "https://anatomorf.local/atlas/v2" if is_micro else "https://anatomorf.local/atlas/v1",
            "license": "CC0-1.0",
            "modifications": "Original educational scientific vector schematic authored for Anatomorf 2.0 Mikrosvět (transparently flagged as non-microscopy diagram)" if is_micro else "Original vector anatomical plate authored for Anatomorf v1.0",
            "requiredAttribution": "Anatomorf Vector Atlas (CC0 1.0 Universal)",
            "moduleId": module_id,
            "perspective": perspective,
            "regionId": region_id,
            "representedStructureIds": struct_ids,
            "reviewStatus": "pending_scientific_review" if is_micro else "pending_medical_review",
        })

    (illustrations_dir / "index.json").write_text(
        json.dumps({"version": "2.0.0", "illustrations": index_items}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    (manifest_dir / "asset_manifest.json").write_text(
        json.dumps({"version": "2.0.0", "generatedAt": now_iso, "entries": manifest_entries}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    anat_cnt = len(ALL_ANATOMY_RAW)
    micro_cnt = len(ALL_MIKROSVET_RAW)
    print(f"Generated {len(catalog_structures)} total items ({anat_cnt} Anatomie + {micro_cnt} Mikrosvět) across {len(ALL_PLATE_DEFINITIONS)} plates and {len(valid_chains)} Virtual Microscope chains.")


if __name__ == "__main__":
    main()
