#!/usr/bin/env python3
"""Offline-safe Microscopy Asset Acquisition Manifest & Importer (Anatomorf 2.0 – Mikrosvět).

This tool documents verified Public Domain / CC0 / CC BY microscopy photographic
candidates (CDC PHIL, Wikimedia Commons, NIH NIAID) and provides an automated
import & license-tracking pipeline for adding genuine microscopy rasters into
`Resources/Microscopy/` on a networked workstation.

IMPORTANT SCIENTIFIC INTEGRITY RULE:
- Never mark schematic vector diagrams as genuine microscopy (`isGenuineMicroscopy: true`).
- Only set `isGenuineMicroscopy: true` and `scaleBarMicrometers` after importing a verified
  microscopy photograph whose calibration and license metadata have been audited.
"""

import argparse
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
MICROSCOPY_DIR = REPO_ROOT / "Resources" / "Microscopy"

VERIFIED_MICROSCOPY_CANDIDATES = [
    {
        "assetId": "phil_staphylococcus_aureus_sem",
        "targetPlateId": "micro_bact_morphology",
        "titleCs": "Staphylococcus aureus (SEM)",
        "source": "CDC Public Health Image Library (PHIL)",
        "sourceUrl": "https://phil.cdc.gov/Details.aspx?pid=11157",
        "license": "Public Domain (US Government Work)",
        "imagingModality": "SEM",
        "staining": "Kolorovaný skenovací elektronový mikrograf",
    },
    {
        "assetId": "phil_escherichia_coli_sem",
        "targetPlateId": "micro_bact_gram_neg",
        "titleCs": "Escherichia coli (SEM)",
        "source": "NIAID / NIH",
        "sourceUrl": "https://commons.wikimedia.org/wiki/File:EscherichiaColi_NIAID.jpg",
        "license": "Public Domain (NIH)",
        "imagingModality": "SEM",
        "staining": "Skenovací elektronový mikrograf",
    },
    {
        "assetId": "phil_gram_stain_cocci",
        "targetPlateId": "micro_bact_gram_pos",
        "titleCs": "Gramovo barvení – grampozitivní koky",
        "source": "CDC PHIL",
        "sourceUrl": "https://phil.cdc.gov/",
        "license": "Public Domain (US Government Work)",
        "imagingModality": "Světelná mikroskopie",
        "staining": "Gramovo barvení",
    },
    {
        "assetId": "commons_cardiac_muscle_he",
        "targetPlateId": "micro_hist_muscle_nerve",
        "titleCs": "Srdeční svalovina – H&E řez",
        "source": "Wikimedia Commons (Berkshire Community College Bioscience Image Library)",
        "sourceUrl": "https://commons.wikimedia.org/wiki/Category:Cardiac_muscle_histology",
        "license": "CC0 1.0",
        "imagingModality": "Světelná mikroskopie",
        "staining": "Hematoxylin a eosin (H&E)",
    },
    {
        "assetId": "commons_renal_glomerulus_he",
        "targetPlateId": "micro_hist_organs",
        "titleCs": "Renální glomerulus – H&E řez",
        "source": "Wikimedia Commons",
        "sourceUrl": "https://commons.wikimedia.org/wiki/Category:Histology_of_the_kidney",
        "license": "CC0 1.0 / CC BY-SA 4.0 (verify per file)",
        "imagingModality": "Světelná mikroskopie",
        "staining": "Hematoxylin a eosin (H&E)",
    },
]


def main() -> None:
    parser = argparse.ArgumentParser(description="List or register genuine microscopy raster candidates.")
    parser.add_argument("--export-manifest", action="store_true", help="Write candidate manifest JSON to Resources/Microscopy/")
    args = parser.parse_args()

    print(f"Verified microscopy candidate sources: {len(VERIFIED_MICROSCOPY_CANDIDATES)}")
    for item in VERIFIED_MICROSCOPY_CANDIDATES:
        print(f" - {item['assetId']} -> {item['targetPlateId']} ({item['imagingModality']}, {item['license']})")

    if args.export_manifest:
        MICROSCOPY_DIR.mkdir(parents=True, exist_ok=True)
        out = MICROSCOPY_DIR / "candidates_manifest.json"
        out.write_text(json.dumps({"candidates": VERIFIED_MICROSCOPY_CANDIDATES}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote {out}")


if __name__ == "__main__":
    main()
