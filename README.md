# Game Studio

Independent toolkit for creating browser-based, navigable 3D spaces. It contains no scene-specific assets, maps, institutional material or student data.

## Architecture
- **Runtime:** renderer-independent navigation, collision and frame metrics; ES modules usable with Three.js or another renderer.
- **Authoring:** Blender source files remain editable; export GLB for delivery, never author architecture directly in the runtime.
- **Quality:** asset provenance, scale, geometry budgets, repeatable device tests, documented visual review.

## Quick start
Run `npm test` (Node 22+). Consume this repository as a pinned Git dependency in a project. Import from `@game-studio/core`.

```js
import { createNavigator, FrameStats, validateManifest } from '@game-studio/core';
```

See [Production standard](docs/production-standard.md), [asset manifest specification](docs/asset-manifest.md) and [Blender export](tools/blender/export_glb.py).

This is a foundation, not a fully featured game engine. No third-party art or AI-generated assets are bundled. Do not assume a reuse licence for this repository without explicit permission.
