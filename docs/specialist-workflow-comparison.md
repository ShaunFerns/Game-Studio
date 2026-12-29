# Specialist workflow comparison — 29 December 2026

Scope: upstream READMEs for all 14 candidates listed below, with selected workflow files examined in Claude Code Game Studios (asset audit, completion review gates, visual direction). This is a capability comparison, not a complete source, dependency, licence or model-weight audit. No third-party code or weight files are imported by this change.

| Upstream | What Studio lacks or should avoid | Decision |
| --- | --- | --- |
| [Claude Code Game Studios](https://github.com/Donchitos/Claude-Code-Game-Studios) | Measured review evidence and separation of generation from acceptance; Studio has a short checklist | Apply the evidence rule in production-review and implement an executable Blender test now. Do not copy the full agent hierarchy. |
| [Unity MCP](https://github.com/CoplayDev/unity-mcp) | Editor inspection, scene operations and test/profiling automation | Unity-specific; defer until a Unity consumer exists. |
| [Infinigen](https://github.com/princeton-vl/infinigen) | Parametric environment asset generation | Evaluate for vegetation/interiors, not for reconstructing measured campus landmarks. |
| [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | Interactive scene inspection and feedback, currently export-only | Useful candidate; do not install arbitrary remote scripts or expose unrestricted Python execution. |
| [TRELLIS](https://github.com/microsoft/TRELLIS) | Image-to-3D mesh generation | Candidate for props; GPU requirement and output topology/materials need actual testing, not assumed character-ready. |
| [UniRig](https://github.com/VAST-AI-Research/UniRig) | Automated skeleton and skin weight generation | Candidate for generated character meshes; validate hierarchy, weights and deformation. GPU required. |
| [HY-Motion](https://github.com/Tencent-Hunyuan/HY-Motion-1.0) | Text-driven skeleton motion | Candidate; retarget to chosen rig and check contact, deformation and loops. |
| [LLMUnity](https://github.com/undreamai/LLMUnity) | Interactive NPC dialogue | Unity-specific; no direct web integration. |
| [Kokoro](https://github.com/hexgrad/kokoro) | Local speech synthesis | Evaluate only when dialogue is needed; do not assume an Irish accent is supported. |
| [ACE-Step](https://github.com/ACE-Music/ACE-Step) | Music generation research | Catalogue only; no dependency or generated music added. |
| [HunyuanVideo-Foley](https://github.com/Tencent-Hunyuan/HunyuanVideo-Foley) | Video-conditioned sound effects | Defer until gameplay audio requirements warrant evaluation. |
| [Mirror](https://github.com/MirrorNetworking/Mirror) | Unity multiplayer | Defer; no multiplayer requirement for the campus prototype. |
| [Autopilot](https://github.com/ramenvr/autopilot) | Automated playtesting and repeatable observations | Adopt the approach, not the engine-specific implementation; Three.js is not a listed target. |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | Programmatic video rendering | Later trailer/documentation use; no impact on character asset production. |

## Implemented

`tools/blender/roundtrip.py` runs real Blender processes for asset generation, the existing exporter and re-import checks. See [validation](validation.md) for measured results. This implements the measured-evidence workflow rather than adding another proposed agent role. The first student character remains a separate deliverable, not the geometric smoke fixture.

Registry candidates remain unapproved until independently pinned and vetted. No repository licensing change.
