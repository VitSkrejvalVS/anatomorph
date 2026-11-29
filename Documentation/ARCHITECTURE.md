# Anatomorf – System Architecture

## Overview

**Anatomorf** is a native SwiftUI iOS and iPadOS educational anatomy application built around a strict separation between:

1. **`AnatomorfCore` (Swift Package / Core Framework):** Pure Swift, platform-agnostic business logic, anatomical catalog loader, SVG path parser, CoreGraphics geometry & spatial hit-testing engine, label layout engine, quiz engine, study engine, progression/XP engine, adaptive mistake practice engine, statistics aggregator, and persistence/backup codecs. Fully testable via `swift test` and Xcode XCTest.
2. **`AnatomorfApp` (iOS & iPadOS SwiftUI Target):** Adaptive SwiftUI views for iPhone (portrait & landscape) and iPad (split/side-by-side layout), SwiftData persistence container, interactive CoreGraphics/Canvas vector illustration viewport with smooth pinch/pan/double-tap gestures, audio/haptic feedback, Czech-first String Catalog localization, and full accessibility support.
3. **`Resources/` (Data-Driven Anatomical Content):** Centralized canonical catalog (`anatomy_catalog.json`), 36 vector illustration plates across 8 systems, machine-readable `asset_manifest.json`, licenses, and Czech localization strings. Adding a new anatomical module or perspective requires only new JSON/vector data—never quiz engine changes.
4. **`Tools/` (Offline Authoring, Import & Validation):** Vector atlas generator, Wikimedia/NIH SVG importer, Blender 3D-to-2D pipeline script, and strict catalog/geometry validator with automated coverage report generation.

## Module Structure

```text
Anatomorf/
├── Package.swift                      # Swift Package for AnatomorfCore + automated tests
├── Anatomorf.xcodeproj/               # Complete native iOS/iPadOS Xcode project
├── Sources/
│   ├── AnatomorfCore/
│   │   ├── Models/                    # Canonical Structure, Module, Region, Illustration, Quiz, Progress
│   │   ├── Geometry/                  # SVGPathParser, AffineTransform2D, SpatialIndex, LabelLayoutEngine
│   │   ├── HitTesting/                # HitTestEngine (fill + wide stroke + zoom tolerance + overlap resolution)
│   │   ├── Rendering/                 # ViewportTransform, HighlightManager, PerspectiveManager, AnatomySceneProtocol
│   │   ├── Catalog/                   # AnatomyCatalog, AnatomyCatalogLoader, DictionarySearchEngine
│   │   ├── QuizEngine/                # QuizEngine, QuizQuestionGenerator, AnswerEvaluator, AdaptivePracticeEngine
│   │   ├── StudyEngine/               # StudySessionState, KnowledgeOverlayResolver
│   │   ├── ProgressionEngine/         # LevelCurve (100 levels / 10 ranks), XPCalculator, MasteryEvaluator
│   │   ├── StatisticsEngine/          # StatisticsAggregator
│   │   └── Persistence/               # ProgressStoreProtocol, ProgressBackupCodec
│   └── AnatomorfApp/
│       ├── App/                       # AnatomorfApp entry point, AppContainer, SwiftDataModels, FeedbackManager
│       ├── Components/                # InteractiveIllustrationView, PerspectiveBar, StructureBadge, etc.
│       ├── Features/
│       │   ├── Home/                  # HomeView, ModuleCard, QuizConfigSheet, UnfinishedGamesCard
│       │   ├── Quiz/                  # QuizView (adaptive iPhone/iPad + accessible list mode)
│       │   ├── Study/                 # AtlasView, StudyDetailPanel, LabelSettingsSheet
│       │   ├── Dictionary/            # DictionaryView (diacritic-insensitive search & filters)
│       │   ├── Results/               # QuizResultsView & AnswerReviewList
│       │   ├── Statistics/            # StatisticsView (overall, per-module charts, mastery breakdown)
│       │   ├── Settings/              # SettingsView, BookmarksManagerView, AttributionView, AboutView
│       │   └── Onboarding/            # OnboardingView (5-step skippable & reopenable guide)
│       └── Resources/                 # Localizable.xcstrings, Info.plist, Assets.xcassets
├── Resources/
│   ├── AnatomyCatalog/                # anatomy_catalog.json (450 canonical structures)
│   ├── Illustrations/                 # 8 module folders (36 JSON + SVG vector plates)
│   ├── AssetManifest/                 # asset_manifest.json
│   └── Licenses/                      # CC0-1.0.txt, THIRD_PARTY_NOTICES.md
├── Tools/
│   ├── AssetGeneration/               # generate_atlas.py, blender_render_pipeline.py
│   ├── AssetImport/                   # import_svg_asset.py
│   └── CatalogValidation/             # validate_catalog.py
├── Tests/
│   ├── AnatomorfCoreTests/            # Unit, Renderer, HitTesting, Progression, Catalog Integrity tests
│   └── AnatomorfUITests/              # iOS/iPadOS UI test suite
└── Documentation/
    ├── ASSET_FEASIBILITY_REPORT.md
    ├── ARCHITECTURE.md
    ├── COVERAGE_REPORT.md
    ├── DEVELOPMENT_LOG.md
    └── KNOWN_LIMITATIONS.md
```

## Key Architectural Invariants

- **Canonical Structure Identity:** Every anatomical entity has one immutable ID (e.g., `splen`, `thymus`, `femur`). Cross-system organs belong to multiple `modules` (e.g., `splen` in `organs` and `lymphatic`) so progress, bookmarks, and mastery automatically synchronize across modules.
- **Fair Hit Detection:** `HitTestEngine` resolves overlapping structures purely by visibility, active layer, z-index, and geometric distance—it never receives the current quiz target ID and therefore can never bias toward the correct answer.
- **Rotation & Perspective State Preservation:** `ViewportTransform` stores normalized canvas center + zoom factor rather than raw pixel offsets, preserving focus across portrait/landscape rotations and iPhone/iPad resize events. Switching perspectives during a quiz preserves question state, highlights, timer, and score.
- **Lazy Illustration Loading & Memory-Aware Caching:** `IllustrationRepository` decodes individual illustration plates on demand with an LRU cache (`NSCache`/bounded dictionary) and pre-parsed `CGPath` cache—never loading all 8 systems into memory at launch.
- **3D Extensibility:** `AnatomySceneProviding` abstracts perspective selection, hit testing, and highlight state application so a future 3D RealityKit/SceneKit backend can plug in without altering `QuizEngine`, `StudyEngine`, or catalog data.
