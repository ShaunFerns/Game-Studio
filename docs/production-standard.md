# Production standard

## Asset-first process
1. Establish a measured coordinate system and record source rights.
2. Block out the scene against verified plans and reference photographs.
3. Build individual objects in Blender. Maintain meaningful names, metre scale, pivot/origin, UVs and separate simplified colliders.
4. Export GLB, inspect it in a scene, compare fixed camera views with the references, and review in context.
5. Approve only after geometry, materials, navigability and performance pass.

## Initial working budgets
These are provisional, to be refined on actual devices: 30 FPS sustained on target mobile, p95 frame time below 40 ms, 60 FPS desktop where supported; initial compressed download under 15 MB, 150 visible draw calls and 250k visible triangles as planning targets. Measure, don't just estimate; sample cold load and continuous walking for 60 seconds on a representative phone. No untested performance claims.

## AI use
Use tools for generic prop prototypes, texture exploration, code review and QA. Never treat generated landmark geometry or plausible photos as authoritative reference. Verify rights, dimensions, topology, textures and suitability for public distribution. Store source/rights and human approval in the manifest.

## Release gate
A vertical slice requires visual sign-off against fixed reference views, reliable held touch and keyboard movement, collision checks, responsive rendering, accessibility controls and documented device metrics. Greybox previews are not release candidates.
