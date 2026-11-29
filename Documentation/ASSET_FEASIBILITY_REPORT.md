# Anatomorf – Anatomical Asset Feasibility & Licensing Report

## 1. Environment Assessment (Stage 1)

- **Host OS:** macOS (Apple Silicon `arm64`)
- **Xcode:** Xcode 27.2 (`Build 27B52`), iOS 27.2 SDK, iOS Simulator 27.2 SDK
- **Swift:** Apple Swift 6.4.2
- **Scripting:** Python 3.9.6, Node.js v25.9.0
- **External 3D Tools:** Blender not pre-installed in the offline build sandbox
- **Reference Project (`Zeměkvíz`):** Not present in the active workspace; Anatomorf was architected cleanly as a standalone, independent repository following reversed-quiz principles (structure prompt → interactive vector tap identification with multi-perspective switching, cumulative progress, and rich study atlas).

## 2. Candidate Open Anatomical Asset Sources

| Source | Coverage | Formats | License | Commercial & App Store Viability | Key Constraints |
|---|---|---|---|---|---|
| **Wikimedia Commons – Mariana Ruiz Villarreal (LadyofHats)** | Skeleton (front/back), skull, digestive, circulatory, respiratory, urinary, heart | SVG | Public Domain (`PD-self`) | **Excellent** – unrestricted commercial use, modification, redistribution; no ShareAlike obligation | Individual plates vary in internal SVG grouping; requires path normalization & semantic ID mapping |
| **NIH NIAID BioArt Source** (`bioart.niaid.nih.gov`) | Sex-neutral body overviews, skeleton, internal organs, brain, cross-sections | SVG, AI, EPS, PNG | Public Domain (US Government Work / CC0 equivalent) | **Excellent** – unrestricted commercial use & App Store bundling; courtesy credit recommended | Strong for organs and overviews; partial coverage of deep peripheral nerves & minor carpal/tarsal subdivisions |
| **OpenStax Anatomy & Physiology 2e** (`openstax.org`) | All 8 anatomical systems, cross-sections, regional details | SVG / High-res raster | CC BY 4.0 | **Good** – commercial use and modification allowed with attribution | Must verify individual figures do not embed third-party non-CC-BY derivatives; vector text labels must be stripped |
| **BodyParts3D** (DBCLS, Japan) | Comprehensive 3D segmented meshes of adult human male | OBJ / VTK meshes | CC BY-SA 2.1 Japan | **Conditional (ShareAlike)** – commercial use permitted, but derivative artwork/meshes must be released under compatible CC BY-SA | App Store DRM compatibility requires distributing modified anatomical asset files openly under CC BY-SA (e.g., public asset repository) while keeping app code separate |
| **Z-Anatomy** (`github.com/Z-Anatomy`) | Full hierarchical multi-layer 3D human anatomy atlas derived from BodyParts3D | Blender `.blend` / glTF | CC BY-SA 4.0 | **Conditional (ShareAlike)** – commercial use permitted; derivative renders/vectors inherit CC BY-SA 4.0 + BodyParts3D attribution | Ideal long-term 3D-to-2D orthographic pipeline via Blender; requires maintaining open CC BY-SA release of exported vector plates |

## 3. Recommended Illustration Strategy & Offline Pipeline

To satisfy **both** immediate 100% offline version 1.0 delivery AND seamless upgradeability to external medical-grade SVGs or Blender-rendered 3D orthographic plates:

1. **Unified Illustration Data Contract (`VectorIllustration` JSON + SVG):**
   - Every illustration is stored as a lightweight, preprocessed vector bundle (`Resources/Illustrations/<Module>/<illustrationId>.json` + archival `.svg`) using normalized viewBox coordinates, multi-curve Bézier SVG paths, compound paths with `evenOdd` holes, explicit `zIndex`, `layer` (`superficial`, `deep`, `external`, `internal`), anatomical `side` (`left`, `right`, `midline`), `kind` (`filledRegion`, `vesselStroke`, `nerveStroke`, `nodeCluster`), and precomputed bounding boxes & label anchors.
   - Adding or replacing an illustration requires zero Swift code changes—only replacing the data file and running `Tools/CatalogValidation/validate_catalog.py`.

2. **Bundled Version 1.0 Vector Atlas (Original CC0-1.0 Anatomical Plates):**
   - Because the build environment is offline without Blender or network SVG fetch access, version 1.0 bundles a complete, coherent, custom-authored **Anatomorf Vector Atlas** covering all **8 modules**, **36 anatomical plates** (anterior, posterior, lateral, superior, inferior, sagittal/coronal/horizontal cross-sections, male & female internal organs, superficial & deep muscular/venous layers, and regional details for skull, spine, hand, foot, pelvis, heart, kidney, digestive tract, coronary/cerebral arteries, cranial nerves, nerve plexuses, hepatic portal system, and thoracic lymphatics).
   - Every bundled illustration is constructed from proportional human anatomical coordinates using smooth cubic/quadratic Bézier contours, compound silhouettes, and dedicated vessel/nerve paths—never flat images or rectangular hit boxes.
   - All bundled plates are transparently logged in `Resources/AssetManifest/asset_manifest.json` with `reviewStatus: "pending_medical_review"` and license `CC0-1.0`.

3. **Drop-in External Asset Ingestion Pipelines Included in `Tools/`:**
   - `Tools/AssetImport/import_svg_asset.py`: Parses external Public Domain / CC0 / CC BY SVG plates (Wikimedia Commons, NIH BioArt, OpenStax), strips embedded text labels, converts SVG primitives (`path`, `polygon`, `polyline`, `ellipse`, `circle`, `rect`) + transforms into canonical paths, maps SVG layer/element IDs to canonical Anatomorf structure IDs via a mapping table, simplifies geometry, and updates `asset_manifest.json`.
   - `Tools/AssetGeneration/blender_render_pipeline.py`: Implements the full 8-step segmented 3D-to-2D pipeline for Blender + Z-Anatomy/BodyParts3D `.blend` scenes (canonical mesh tagging, orthographic camera rig per perspective, unique Cryptomatte/Object-ID pass export, contour vectorization, Ramer-Douglas-Peucker simplification, and JSON export).

## 4. Future 3D Architecture Readiness

The rendering layer is abstracted behind `AnatomySceneProviding` (`AnatomorfCore/Rendering/AnatomySceneProtocol.swift`), decoupling quiz state, structure selection, highlights, and camera perspective requests from the concrete renderer (`Vector2DAnatomyRenderer` in v1.0; ready for a RealityKit/SceneKit `Interactive3DAnatomyRenderer` in v2.0).
