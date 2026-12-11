# CAD Pocket — Android prerelease candidate

**Version:** 0.2.0 RC.1 (`v0.2.0-rc.1`)  
**Target:** Android 10+ / ARM64 (`arm64-v8a`)  
**Status:** Prerelease candidate — GitHub Actions must pass before the APK is considered build-verified.

CAD Pocket is a mobile engineering intake and AI-assisted CAD workspace. It provides an AutoCAD-inspired mobile layout with model space, ribbon-style tools, touch navigation, sketch primitives, and two paper-space drawing-sheet previews.

## Candidate features

- Project-intake questionnaire covering industry, engineering discipline, deliverables, materials, standards, operating conditions and analysis scope.
- CAD-style workspace with HOME, DRAW, VIEW, LAYOUT and ANALYZE tool groups.
- Model-space viewport with touch orbit, pinch zoom, two-finger pan, zoom controls and view presets.
- Basic line, rectangle and circle sketch tools; sketches can be saved as project JSON.
- Layout 1 and Layout 2 with zoomable/pannable A3 landscape sheet templates.
- Local and third-party AI provider integrations, encrypted Android credential storage, STL preview and Android Downloads export.
- Standards/knowledge registry, LoRA dataset metadata and engineering-analysis input checks.

## Build and release

The `android-app` branch contains the prerelease pipeline. A push runs:

1. Python 3.14 dependency installation, import check and unit tests.
2. Buildozer Android debug build using python-for-android `develop`, Android API 36 and NDK 29.
3. APK artifact upload.
4. Creation or update of the GitHub prerelease `v0.2.0-rc.1`, attaching the APK and source archive, but only after the build succeeds.

The source archive is published as `cad-pocket-source.tar.xz`. Extract it and follow its `docs/ANDROID_BUILD.md` for local build instructions.

## Important limitations

This release is a mobile CAD workspace prototype, not an AutoCAD, SolidWorks, Fusion or FreeCAD replacement. The layout sheets are templates; they do not yet produce associative orthographic drawing views from the model. Sketch entities are currently saved in viewport coordinates, not a fully constrained model-coordinate document. DXF/DWG editing, parametric feature history, assemblies, dimensioning, constraints, automatic drawing projection, solver-backed structural/thermal/CFD analysis, and actual LoRA inference are not included as complete capabilities.

No structural, deformation, pressure-vessel, piping-code or fabrication-compliance result should be treated as certified. Validate geometry, material data, loads, boundary conditions, solver convergence and applicable standard editions independently before engineering use.

## Prerelease testing

- Local automated suite: 30 unit tests passing.
- Python compile check: passed.
- Buildozer INI / JSON / JSONL checks: passed.
- Android APK: awaiting the GitHub Actions result.
- Physical Android device verification: pending.

Install only on a test device. This candidate is a debug APK, not a production-signed release.

## Licensing

The repository does not currently declare a source-code license. The project owner must choose and add a license before public source redistribution. Check all third-party dependency, standards-document, training-data and model-weight rights before distributing the package.
