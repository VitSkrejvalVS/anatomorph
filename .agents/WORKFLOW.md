# Anatomorf – Multi-Model Agentic Workflow

Project-pinned workflow configuration based on `/Users/vitek/Desktop/gemini/.agents/WORKFLOW.md`.

## Pinned Project Commands

```bash
# Typecheck / Build (Swift Package Core):
swift build

# Typecheck / Build (Full iOS/iPadOS App via Xcode):
DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer xcodebuild -project Anatomorf.xcodeproj -scheme Anatomorf -sdk iphonesimulator -destination 'generic/platform=iOS Simulator' CODE_SIGNING_ALLOWED=NO build

# Catalog & Asset Validation + Coverage Report:
python3 Tools/CatalogValidation/validate_catalog.py --write-report Documentation/COVERAGE_REPORT.md

# Unit & Renderer Tests (Swift Package):
swift test

# Full Suite (Validation + Core Tests + iOS App Build):
python3 Tools/CatalogValidation/validate_catalog.py && swift test && DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer xcodebuild -project Anatomorf.xcodeproj -scheme Anatomorf -sdk iphonesimulator -destination 'generic/platform=iOS Simulator' CODE_SIGNING_ALLOWED=NO build
```
