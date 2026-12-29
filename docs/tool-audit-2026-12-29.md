# Studio tool audit — 29 December 2026

Scope: all 20 registry entries, 19 additional named candidates, plus 3 validation/optimisation tools. All 42 upstream repository identities resolved via GitHub metadata; none marked archived. 39 returned a license-file header; three require follow-up. License headers are initial screening, not legal clearance; model weights, sample data, textures, dependencies, full terms, pinned commits and security review remain unresolved. No third-party code or weight installation. The existing runner has Node 24.24.0, Python 3.12.16, Blender 4.3.2, FFmpeg 7.1.6 and Godot 4.8; only Node and Blender have run functional Studio fixtures. 

| Tool | License screening | Studio decision |
|---|---|---|
| [Blender](https://github.com/blender/blender) | GPL notice | core-tested |
| [Three.js](https://github.com/mrdoob/three.js) | MIT header | runtime priority |
| [Godot](https://github.com/godotengine/godot) | Review full terms | installed version only |
| [MPFB](https://github.com/makehumancommunity/mpfb2) | Review full terms | character priority |
| [GameRig](https://github.com/Arminando/GameRig) | GPL-2 header | rigging evaluation |
| [Kimodo](https://github.com/nv-tlabs/kimodo) | Apache-2 header | experimental GPU |
| [Claude Code Game Studios](https://github.com/Donchitos/Claude-Code-Game-Studios) | MIT header | workflow reference |
| [Unity MCP](https://github.com/CoplayDev/unity-mcp) | MIT header | defer Unity |
| [Infinigen](https://github.com/princeton-vl/infinigen) | BSD-3 header | procedural trial |
| [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | GPL-3 header | optional interactive bridge |
| [TRELLIS](https://github.com/microsoft/TRELLIS) | MIT header | experimental GPU |
| [UniRig](https://github.com/VAST-AI-Research/UniRig) | MIT header | experimental GPU |
| [HY-Motion](https://github.com/Tencent-Hunyuan/HY-Motion-1.0) | Not resolved | hold rights/GPU |
| [LLMUnity](https://github.com/undreamai/LLMUnity) | Apache-2 header | defer Unity |
| [Kokoro](https://github.com/hexgrad/kokoro) | Apache-2 header | speech later |
| [ACE-Step](https://github.com/ACE-Music/ACE-Step) | Apache-2 header | defer music |
| [HunyuanVideo-Foley](https://github.com/Tencent-Hunyuan/HunyuanVideo-Foley) | Custom; EU excluded in header | hold EU rights |
| [Mirror](https://github.com/MirrorNetworking/Mirror) | MIT header | defer Unity |
| [Autopilot](https://github.com/ramenvr/autopilot) | Apache-2 header | method reference |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | Apache-2 header | trailer later |
| [BlenderGIS](https://github.com/domlysz/BlenderGIS) | GPL-3 header | world priority |
| [Material Maker](https://github.com/RodZill4/material-maker) | MIT header | material priority |
| [Gaffer](https://github.com/GafferHQ/gaffer) | Review full terms | defer film |
| [OpenUSD](https://github.com/PixarAnimationStudios/OpenUSD) | Apache-2 header | defer interchange |
| [FreeMoCap](https://github.com/freemocap/freemocap) | AGPL-3 header | motion evaluation |
| [MediaPipe](https://github.com/google-ai-edge/mediapipe) | Apache-2 header | motion evaluation |
| [Rapier](https://github.com/dimforge/rapier) | Apache-2 header | runtime priority |
| [Recast](https://github.com/recastnavigation/recastnavigation) | Not resolved | navigation later |
| [glTF Sample Assets](https://github.com/KhronosGroup/glTF-Sample-Assets) | Not resolved | test fixtures per asset |
| [three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh) | MIT header | runtime priority |
| [Playwright](https://github.com/microsoft/playwright) | Apache-2 header | test priority |
| [FFmpeg](https://github.com/FFmpeg/FFmpeg) | LGPL/GPL mixed notice | installed version only |
| [blender-skills](https://github.com/EL4CTEO/blender-skills) | MIT header | workflow reference |
| [humanoit](https://github.com/azakhary/humanoit) | MIT header | character evaluation |
| [GNM](https://github.com/google/GNM) | Apache-2 header | experimental |
| [charbaby](https://github.com/directed-games/charbaby) | MIT header | experimental |
| [mesh-2-hair](https://github.com/vibegameengine/mesh-2-hair) | MIT header | experimental |
| [GarmentCode](https://github.com/maria-korosteleva/GarmentCode) | MIT header | character later |
| [handcraft](https://github.com/kevintngo/handcraft) | MIT header | motion later |
| [glTF Validator](https://github.com/KhronosGroup/glTF-Validator) | Apache-2 header | validation priority |
| [glTF Transform](https://github.com/donmccurdy/glTF-Transform) | MIT header | optimization priority |
| [meshoptimizer](https://github.com/zeux/meshoptimizer) | MIT header | optimization priority |

## Findings and build order

1. Blender headless + local source intake + provenance + GLB exports; current tested spine. Quixel Megascans is a free source library, not a game engine. Fab Standard License permits incorporation into projects but prohibits standalone redistribution; keep raw assets outside public Git. Quixel announces AI training rights, but account-specific terms still matter. Megaplants .uasset workflow is not part of this Blender/GLB adapter. Sources: https://quixel.com/news/update-megascans-are-going-free-again and https://www.fab.com/eula.
2. Environment: BlenderGIS for GIS inputs after source rights, coordinate and accuracy checks; scanned materials and measured building modelling first. Infinigen for procedural greenery, not landmark reconstruction. Material Maker for reusable authored shaders.
3. Runtime: retain Three.js as browser candidate for the existing mobile workflow; evaluate Rapier, BVH, meshoptimizer, glTF Transform and Khronos Validator on a representative scene before pinning. Godot is installed but no game runtime has been tested. OpenUSD/Gaffer are unnecessary for first web delivery.
4. Character: choose one MPFB or original rig pipeline, test rig and contact with GameRig/UniRig alternatives; GPU-generated meshes and motion are research-only until licenses, resources and actual quality pass. No reconstruction of real people without permissions.
5. Sound and film: defer until game needs defined; FFmpeg may be used for video review; no music generation integrated. HunyuanVideo-Foley license header explicitly excludes applicability in the EU, so hold in Ireland pending applicable terms. HY-Motion license unresolved. Unity tools not applicable to current web target.
6. Quality: browser/device evidence, independent visual approval of actual assets, repeatable interaction and performance benchmarks are required; none of the tool inventory itself establishes game visual quality.

## Audit limitations

This is comprehensive candidate triage, not complete dependency, security, model or license approval. The existing five Node tests passed and the Blender rig roundtrip independently ran (20 triangles, 2 bones, 32 normalized skin vertices, 0 invalid, 2m height, 0.603m displacement, 1 action). Draco library missing; uncompressed export passed. No live mobile scene acceptance. Tool selection is provisional.

