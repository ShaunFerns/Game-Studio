# Validation

Run npm test with Node 22+. The existing v1 manifest validator is metadata-only; src/artifact-gate.mjs is a separate asynchronous Node-only integrity gate. Call inspectArtifact(workspace, asset) and reject any returned error. It checks SHA-256, workspace containment, rights approval declaration, required provenance and basic GLB structure. It does not establish legal rights, validate geometry/accessors, prove renderability or enforce OS isolation. The synthetic test is not a real asset. The Blender round-trip fixture below checks the actual exporter and importer; Khronos validation and target-engine smoke testing remain outstanding. Navigation remains legacy experimental runtime code, not a production dependency.

## Real Blender smoke test

Run `python tools/blender/roundtrip.py --blender blender`. It creates an original two-bone skinned mesh with a material and keyed action in a temporary directory, exports using the production script, then imports the result in a fresh Blender process. It fails on missing geometry, unexpected triangle count, missing rig/material/action, invalid skin weights, wrong scale or absent evaluated deformation. Temporary files are cleaned up.

Locally executed with Blender 4.3.2: 20 triangles, 2 bones, 32 normalized imported skin vertices, 0 invalid skin vertices, 2 m height, 0.603 m midpoint vertex displacement, one material and one action. Uncompressed GLB succeeded; optional Draco library was absent. This is a pipeline smoke test, not skeletal fidelity certification, a human character, a runtime-engine acceptance test or a hosted CI result.

## Local asset intake smoke test (2026-12-29)

Both Python tests passed with STUDIO_TEST_BLENDER=1 on Blender 4.3.2, including operator-rights/path rejection and a 512px original synthetic texture converted to a packed 256px GLB texture with matching output hash. A repeat job refuses overwrite. No downloaded Megascans asset, imported real model, browser rendering or device performance measured.

## Desktop world pipeline — 29 December 2026

Original fictional 50 × 38 m courtyard; produced with `python3 studio.py world --spec examples/worlds/courtyard.json --output private-output/desktop-release --render --godot-smoke`. Blender 4.3.2 and Godot 4.8. Final fixture: 83,676 triangles, 84 mesh objects, 18 declared colliders, 3 embedded textures, 8,822,308-byte GLB (8.41 MiB). Blender GLB hash f4ab46d6ac9028b0c436440d615398ed2b4c9411886e25564560fd9f2837f215. Three rendered camera views inspected; identified and corrected overlapping paving, improved portal/façade details, replaced geometric tree canopies with original leaf and branch geometry, and batched tree parts by material (318 to 84 mesh objects, not a measured draw-call count).

Godot headless compatibility import and automated fixture walk passed; player stood on the ground, moved and stopped at a solid building wall (x=-11.179 m at wall edge -11.5 m). The 60-second graphical benchmark and screenshot hotkeys are implemented but not exercised on a physical GPU. No actual desktop FPS measured. The original renders remain procedural and noisy because OpenImageDenoise is unavailable on the test build. They are technical quality evidence, not visual release approval.

Five Node tests, two asset intake tests (including actual Blender export), three world schema tests and two world library tests (including actual Blender + Godot import) passed locally. The library test verified explicit model position, material override, collider metadata and rejection of altered asset data. Hosted CI intentionally runs only the non-Blender/non-Godot subset by default; local integration tests are opt-in. No actual acquired Quixel Megascans source was added or tested. Review HTML local links were checked; the headless Chromium executable was unavailable, so browser presentation was not visually verified.
