# Anatomorf – Known Limitations & Outstanding Review (v2.0)

## 1. Independent Medical, Anatomical & Microbiological Review
- All **477 anatomical structures** follow **Terminologia Anatomica (TA98/TA2)**, **Terminologia Neuroanatomica (TNA)**, and Czech anatomical nomenclature (Čihák, Grim & Druga).
- All **340 Mikrosvět items** follow **Terminologia Histologica (TH)**, **ICTV** viral taxonomy, and standard Czech medical microbiology/cell biology textbooks (Votava, Bednář, Alberts).
- **No independent medical, anatomical, or microbiological expert sign-off has been performed yet.** Every plate in `Resources/AssetManifest/asset_manifest.json` is transparently marked `reviewStatus: "pending_medical_review"` and should undergo academic review prior to public App Store distribution.

## 2. Schematic Vector Plates vs. Genuine Microscopy Photographs
- Because the offline build environment does not download external network assets at build time, Update 2.0 bundles **72 original CC0-1.0 schematic vector plates** (41 Anatomy + 31 Mikrosvět) authored in `Tools/AssetGeneration/vector_geometry.py` and `Tools/AssetGeneration/mikrosvet_vector_geometry.py`.
- All 31 Mikrosvět plates are transparently tagged `isGenuineMicroscopy: false` with schematic/diagram metadata and **no fabricated µm scale bar** — the app never presents conceptual diagrams as genuine optical/electron microscopy photographs.
- The renderer (`InteractiveIllustrationView`) and repository (`IllustrationRepository.microscopyImageURL(named:)`) fully support calibrated raster microscopy plates (`UIImage` background + calibrated scale bar drawn only when `scaleBarMicrometers` and `scaleBarViewBoxWidth` are verified).
- To acquire and import verified Public Domain / CC0 optical/TEM/SEM microscopy rasters from CDC PHIL, NIAID, or Wikimedia Commons on a networked workstation, run `Tools/AssetImport/fetch_microscopy_assets.py`, place verified rasters in `Resources/Microscopy/`, and re-run `Tools/CatalogValidation/validate_catalog.py`.

## 3. Bundle Size Impact
- Total bundled JSON catalog + 72 vector plates remain highly lightweight (~2.4 MB uncompressed across `Resources/AnatomyCatalog` and `Resources/Illustrations`), preserving instant offline startup and low memory footprint via the bounded LRU `IllustrationRepository` cache.

## 4. UI Test Execution Environment
- Full unit, renderer, hit-testing, progression, dictionary, backup codec, catalog integrity, and Update 2.0 Mikrosvět regression tests run and pass directly via `swift test`.
- The full iOS/iPadOS SwiftUI app target (`Anatomorf.xcodeproj`) compiles cleanly against the iOS Simulator SDK via `xcodebuild` and is visually verified on the booted iPad Pro Simulator.
- Live XCUITest execution (`xcodebuild test`) requires an active macOS CoreSimulator host service; run `⌘U` on the `Anatomorf` scheme in Xcode on macOS to execute `AnatomorfUITests`.
