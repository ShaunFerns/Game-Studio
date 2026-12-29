# Production workflow contracts

These are production contracts. Asset intake and original world generation now have local executable pipelines; character, motion, and cinematic processes are still operator-run. See [desktop production](../docs/desktop-production.md).

| Pipeline | Input | Procedure | Output and gate |
|---|---|---|---|
| Environment | Licensed references, dimensions | Model in Blender, UV, materials, simplified collision | Editable blend + GLB; scale and reference comparison |
| Character | Original brief, licensed base | Model, retopology, skin, rig, hair and clothing | Editable rig; deformation review; GLB round-trip fixture tested; production character untested |
| Animation | Rig, motion brief | Author/retarget, check contacts and transitions | Named clips; loop and contact evidence |
| Materials | Licensed textures | PBR channels, UV checks, texture budgets | Versioned material sources and runtime maps |
| Cinematics | Storyboard, approved assets | Camera, lighting, audio, edit | Render and source; continuity and rights review |

For each job retain input revision, tool version, parameters, outputs and review result. Use the existing mesh exporter only for its documented scope. Do not silently substitute experimental tools for approved ones.
