# CAD Pocket 0.2.0 RC.1

This is an early Android prerelease for testing the mobile project-intake and CAD workspace experience.

## Included

- Engineering project questionnaire and saved project metadata.
- AutoCAD-inspired ribbon workspace with Model, Layout 1 and Layout 2 pages.
- Touch viewport navigation: orbit, pinch zoom, pan, zoom in/out, fit and standard view presets.
- Basic line, rectangle and circle sketch tools.
- STL preview, export, local geometry primitives and AI-provider integrations.
- Android Keystore credential encryption and MediaStore Downloads export.
- Standards knowledge profiles, adapter/dataset metadata and analysis-input checklists.

## Known limitations

- Model space is a touch-oriented preview/sketch workspace, not a full parametric CAD kernel.
- Layout sheets are templates, not associative projected drawing views.
- Sketches are stored in viewport coordinates and must not be used directly as fabrication geometry.
- DXF/DWG authoring, geometric constraints, layers, blocks, dimensioning, assemblies, parametric history and drawing automation remain future work.
- FreeCAD, Gmsh, CalculiX and OpenSCAD are detected as optional tools only; a complete CAD/FEA/CFD execution pipeline is not yet implemented.
- LoRA registry and training schemas are included; adapter weights and model inference are not included.
- Android Keystore, MediaStore, touch gestures and overall UI require physical-device verification.
- APK is debug-signed by the build process. Do not use as a production distribution build.

## Test evidence

The local source package passed 30 unit tests, Python compileall, Buildozer configuration parsing, JSON/JSONL parsing and archive integrity checks. GitHub Actions is the authoritative Android build verification for this candidate.

## Compatibility

- Android 10 or newer
- ARM64 (`arm64-v8a`)
- Android API 36 / NDK 29 build toolchain

## Engineering-use warning

AI-generated drawings and engineering outputs are preliminary. Do not use them for fabrication, pressure-rated equipment, safety-critical design or code compliance until reviewed and approved by a competent engineer using the applicable project specifications, standards and verified analysis tools.
