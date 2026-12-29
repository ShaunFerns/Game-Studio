# Character production and studio review
2026-12-29. Candidate tools, not installed or verified. Links supplied by project owner; confirm exact upstream paths, code, weights and asset licences before adoption.

| Repository | Role | Priority |
|---|---|---|
| https://github.com/ahujasid/mcp-for-blender | Live Blender bridge | Core candidate |
| https://github.com/EL4CTEO/blender-skills | Authoring skills | Core candidate |
| https://github.com/makehumancommunity/mpfb2 | Human base | Core candidate |
| https://github.com/azakhary/humanoit | Alternative character authoring | Alternative |
| https://github.com/google/GNM | Head reconstruction | Experimental |
| https://github.com/directed-games/charbaby | Character reconstruction | Experimental |
| https://github.com/vibegameengine/mesh-2-hair | Hair | Specialist |
| https://github.com/maria-korosteleva/GarmentCode | Clothing | Specialist |
| https://github.com/Arminando/GameRig | Rigging | High |
| https://github.com/kevintngo/handcraft | Hand motion | Specialist |
| https://github.com/nv-tlabs/kimodo | Motion generation | Experimental, hardware gate |
| https://github.com/mrdoob/three.js | Runtime | Core |

## Production architecture
Brief and reference rights -> editable Blender source -> independent visual review -> rig and deformation tests -> animation contact tests -> GLB export -> runtime inspection -> device tests -> approved versioned asset.
Keep studio engine-neutral and game-specific assets outside this repository. Prefer headless Blender Python for reproducibility; live MCP is optional. No paid services or external uploads by default.

## Additional candidates from supplied field guide
BlenderGIS, Infinigen, Material Maker, Gaffer, OpenUSD, UniRig, FreeMoCap, MediaPipe, Rapier, Recast, Khronos glTF Sample Assets, three-mesh-bvh, Playwright, FFmpeg, Godot, Donchitos/Claude-Code-Game-Studios. Evaluate individually, not as bulk dependencies.

## Review of existing foundation
README: appropriate separation of runtime and authoring. Production standard: good measured scale, reference comparison, provisional device budgets. Manifest: provenance and approval fields are a good start; add versioned character skeleton, animation clips, texture and dependency rights, evidence links and LODs. Blender export: selects visible meshes only; explicit armature selection and animation export/reimport tests are needed for character assets; do not assume current exporter preserves a rig. Package: Node 22 and node --test entry point; no test execution performed in this review. Runtime implementation not inspected in this documentation review.

## Required reusable review skills
- Contact sheet: same cameras, lighting, scale, front/side/rear/hero; report exact visible issues, preserve approved source.
- Deformation: shoulders, elbows, knees, wrists, hands; inspect extreme poses and skin weights.
- Foot contact: world-space drift after applying root motion, record worst frame.
- Hand contact: palm/thumb/fingertip motion relative to held object, penetration and sliding.
- Secondary motion: inspect hair/clothing clipping, distinguish keyed versus simulated.
- Playable route: known reset state, held input, diagonal motion, collision, restart, camera occlusion; record input and state.
- Layout stress: phone portrait/landscape, desktop, long text, focus and failed media.
- Regression: preserve approved A; compare candidate B under identical conditions.
- Independent reviewer: inspect actual outputs before builder notes; separate defects from preferences and missing evidence.
- Dependency intake: inspect scripts, credentials, network calls, code/weight/asset rights, pin revision, disposable test and rollback.

## Next milestone
One original rigged adult character, separate clothing and hair, idle/walk/run/cycle/mount/dismount clips, stable grips and foot contacts, editable blend and validated GLB, contact sheet and actual mobile gameplay recording. Use generic studio test scene; TU Dublin Explorer consumes approved output separately. Existing provisional mobile budgets remain targets, not measured results. No AAA claim without visual and device evidence.

## Status
Documentation review only. No upstream tools installed, licences audited, renders generated or runtime tests executed. Prioritize a reproducible character export test and independent review before adding more tools.
