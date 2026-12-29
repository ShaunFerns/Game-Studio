# Production standard

## Asset-first process
1. Establish a measured coordinate system and record source rights.
2. Block out the scene against verified plans and reference photographs.
3. Build individual objects in Blender. Maintain meaningful names, metre scale, pivot/origin, UVs and separate simplified colliders.
4. Export GLB, inspect it in a scene, compare fixed camera views with the references, and review in context.
5. Approve only after geometry, materials, navigability and performance pass.

## Desktop-first working targets

See [desktop production](desktop-production.md). Establish the high-fidelity desktop master first: original or verified scale, strong material/lighting quality, 1920×1080 and 60 FPS target, p95 frame time <=20 ms over a repeatable 60-second route on documented desktop hardware. Texture, geometry and draw-call budgets are measured against that target, not mobile limits; start at 2K and use 4K where justified. Track cold-load performance and memory separately. No device performance claim without evidence. Mobile is a subsequent derived quality tier.

## AI use
Use tools for generic prop prototypes, texture exploration, code review and QA. Never treat generated landmark geometry or plausible photos as authoritative reference. Verify rights, dimensions, topology, textures and suitability for public distribution. Store source/rights and human approval in the manifest.

## Release gate
A vertical slice requires visual sign-off against fixed reference views, reliable held keyboard and mouse controls (touch in later mobile tier), collision checks, responsive rendering, accessibility controls and documented device metrics. Greybox previews are not release candidates.
