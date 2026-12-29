# Desktop-first production

**Decision (29 December 2026):** prioritize visual fidelity, scene composition, realistic scale and responsive keyboard/mouse navigation on desktop. Mobile remains a later target; preserve portable Blender/GLB source assets and do not prematurely simplify the desktop master.

## Run the Studio

Requires Python 3.12+, Blender 4.3+; Godot 4.x is optional for native desktop preview. No third-party Python packages. The existing browser runtime remains a candidate for downstream games. Godot is a review adapter, not a decision to migrate TU Dublin Explorer.

```sh
python3 studio.py doctor
python3 studio.py world --spec examples/worlds/courtyard.json --render --godot-smoke
```

Open `private-output/courtyard-benchmark/review.html` in a browser to inspect fixed-camera views, metrics and files. Open `godot/project.godot` in the Godot editor and press F6/F5 (main scene) or launch `godot --path private-output/courtyard-benchmark/godot` after import. Default renderer is Forward+; systems without a suitable GPU can try `--rendering-method gl_compatibility` (reduced rendering features).

- WASD moves; mouse looks; Shift runs; Esc releases the pointer; click to recapture; R resets.
- F9 captures 60 seconds of frame metrics, draw calls, primitives, resolution, GPU/renderer and OS. Record the route separately.
- F10 saves a viewport screenshot. The HUD displays the local output path. These interactive capture features are implemented but not exercised on a physical GPU in the headless test.
- The smoke route is specific to the original courtyard fixture, checks actual Godot physics with a grounded walk and solid building wall collision, and is not a full gameplay or frame-rate test.

The pipeline refuses to overwrite an existing job; pass a new `--output` folder for a candidate revision. A failed job retains logs and a failed report. `world.blend`, `world.glb`, `collision.json`, `geometry.json`, `report.json`, camera PNGs and a native review project are generated locally (not checked into the repository).

## Private scanned assets

First use [asset intake](local-asset-intake.md) on trusted, lawfully acquired files. The world builder consumes those private outputs with recorded hashes and rights declarations. Example additions to a world JSON:

```json
{
  "materialOverrides": {"Paving":"approved-paving"},
  "assets": [
    {"id":"bench-scan-01","asset":"approved-bench","position":[3,2,0],"scale":1,"yaw":90,"collider":[1.8,0.65,0.9]}
  ]
}
```

Use `python3 studio.py world --spec my-world.json --asset-library private-output/assets --godot-preview --render`. A placement uses Blender XY metres with Z up and optional world-aligned box collision (dimensions must already account for scale and rotation); portable GLB/Godot Y-up conversion is automatic. Materials can override named building, pavement or terrain materials using a one-material swatch. Asset source and output hashes are retained. The intake operator remains responsible for rights and public distribution approval. No third-party scans are bundled; no provider download/API integration. Native FBX conversion, detailed mesh validation, automatic LOD/baking, terrain GIS and real-scan appearance comparison remain future work.

## Desktop acceptance targets (provisional)

- Visual: original or reference-verified geometry, physically plausible material mapping, detailed vegetation and furniture, no visible z-fighting or clipping. Independent comparison at agreed fixed views, weather and light; no photorealism claim for the procedural fixture.
- Runtime: desktop 1920×1080 at high settings, 60 FPS average target, p95 frame time at or below 20 ms, sample after warm up during a repeatable 60-second route. Record hardware, driver/render settings, route and asset version. Do not equate headless speed with runtime performance.
- Assets: prefer 2K textures as a starting point and 4K for justified hero surfaces; preserve high-detail source and derive runtime variants later. Profile texture memory, draw calls, triangles and loads rather than impose mobile-only limits.
- Mobile: separate later quality tier derived from approved desktop scene; no mobile constraints on this milestone.

## Current limitations

Original generated world is a technical fixture, not a TU Dublin model or production quality photorealistic art. The geometric buildings have no interiors, simplified box collision and no GIS integration. Texture checks do not replace Khronos validation. Physical GPU performance and real Megascans assets are untested. Rendered review views are CPU Cycles renders; this machine lacks OpenImageDenoise, so the previews may be noisy. Godot smoke uses headless compatibility rendering; native Forward+ appearance has not been verified. No executable installer or autonomous Studio agents yet.

## Native high-fidelity profile (29 December 2026)

`tools/godot/desktop_quality.gd` is now consumed by the native review generator. Forward+ selects AgX tone mapping, temporal antialiasing, SSR, SSAO, SSIL and SDFGI; reduced-cost mode disables SDFGI/SSIL and changes antialiasing. Static geometry is marked for GI, and the profile exposes an explicitly positioned local reflection probe helper. These are configurable art-direction settings, not device performance guarantees. Compatibility smoke tests disable unsupported effects. The EQ-specific placements and source assets are kept in the private game deliverable.

`tools/materials/compose_surface.py` provides two optional Pillow/NumPy material operations: seeded masonry tone variation, and layout-preserving scan-detail composition. The second keeps authored paving bands and other fixed colour layouts intact. Use a new output file, keep original scanned textures and their rights record, and inspect results at fixed camera positions before acceptance. Run `python tools/materials/tests/test_compose_surface.py` to test determinism and layout preservation. Native Forward+ rendering remains to be verified on a physical supported GPU.
