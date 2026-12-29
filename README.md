# Game Studio

An early-stage, independent AI-assisted game production toolkit. The goal is to coordinate established authoring tools, reusable production skills and evidence-based quality gates, not to build another game engine.

**External architecture review requested.** Start with [REVIEW.md](REVIEW.md), then [architecture](ARCHITECTURE.md) and [roadmap](ROADMAP.md).

## Desktop-first production
The Studio targets high-quality desktop environments first; mobile optimisation is a separate later tier. [Desktop production workflow](docs/desktop-production.md).

## Current implementation
- Local command-line Studio: `python3 studio.py doctor` and `python3 studio.py world` (validated procedural world, editable Blender, GLB, fixed-camera review, native Godot adapter).
- Private library asset placements and PBR material overrides, verified provenance hashes, desktop benchmark capture hooks.
- [42-tool audit](docs/tool-audit-2026-12-29.md) and machine-readable registry screening.
- [Local asset intake](docs/local-asset-intake.md): private, provenance-tracked Blender/GLB pipeline with a tested texture swatch export; suitable for evaluating properly acquired Megascans textures.
- Rigged mesh round-trip tested in Blender 4.3.2.
- Renderer-independent planar navigation, collision and frame metrics in JavaScript.
- Asset manifest validation and a headless Blender GLB export script.
- Node unit tests and GitHub Actions workflow.
- Production standards, candidate tool catalogue and reusable agent instructions.

Character generation, autonomous agents, full cinematic pipeline and production-ready geography/landmark automation are not implemented. The native Godot review adapter is implemented; game-specific integration remains separate. No AAA quality or performance claim is made.

## Run locally
Requires Node 22+. No npm dependencies are required.
```sh
git clone https://github.com/ShaunFerns/Game-Studio.git
cd Game-Studio
npm test
```
Import createNavigator, FrameStats and validateManifest from src/index.mjs, or consume as a pinned Git dependency (@game-studio/core).

## Repository guide
- [Architecture](ARCHITECTURE.md)
- [Agent instructions](AGENTS.md)
- [Production workflows](pipelines/README.md)
- [Tool intake and character candidates](docs/character-production-and-studio-review.md)
- [Production standard](docs/production-standard.md)
- [Manifest](docs/asset-manifest.md)
- [Blender export](tools/blender/export_glb.py)
- [Review questions and known risks](REVIEW.md)

Game-specific content belongs in separate repositories. No third-party art or AI model weights are bundled. Public visibility permits inspection; no reuse licence is granted by this README. Contact the owner for reuse permission.
