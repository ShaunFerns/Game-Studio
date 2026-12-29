# Validation

Run npm test with Node 22+. The existing v1 manifest validator is metadata-only; src/artifact-gate.mjs is a separate asynchronous Node-only integrity gate. Call inspectArtifact(workspace, asset) and reject any returned error. It checks SHA-256, workspace containment, rights approval declaration, required provenance and basic GLB structure. It does not establish legal rights, validate geometry/accessors, prove renderability or enforce OS isolation. The synthetic test is not a real asset. The Blender round-trip fixture below checks the actual exporter and importer; Khronos validation and target-engine smoke testing remain outstanding. Navigation remains legacy experimental runtime code, not a production dependency.

## Real Blender smoke test

Run `python tools/blender/roundtrip.py --blender blender`. It creates an original two-bone skinned mesh with a material and keyed action in a temporary directory, exports using the production script, then imports the result in a fresh Blender process. It fails on missing geometry, unexpected triangle count, missing rig/material/action, invalid skin weights, wrong scale or absent evaluated deformation. Temporary files are cleaned up.

Locally executed with Blender 4.3.2: 20 triangles, 2 bones, 32 normalized imported skin vertices, 0 invalid skin vertices, 2 m height, 0.603 m midpoint vertex displacement, one material and one action. Uncompressed GLB succeeded; optional Draco library was absent. This is a pipeline smoke test, not skeletal fidelity certification, a human character, a runtime-engine acceptance test or a hosted CI result.

## Local asset intake smoke test (2026-12-29)

Both Python tests passed with STUDIO_TEST_BLENDER=1 on Blender 4.3.2, including operator-rights/path rejection and a 512px original synthetic texture converted to a packed 256px GLB texture with matching output hash. A repeat job refuses overwrite. No downloaded Megascans asset, imported real model, browser rendering or device performance measured.
