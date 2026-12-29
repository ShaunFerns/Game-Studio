---
name: production-review
description: Review game production artifacts against reproducible technical and visual criteria.
---
# Production review

Inputs: brief, reference rights, source revision, artifact, target device and acceptance criteria.
1. Check provenance and source editability; reject missing rights evidence.
2. Environment: compare fixed reference views, scale, silhouettes, UVs, collision and material consistency.
3. Character: inspect topology, rig, extreme poses, hair/clothing clipping and texture rights.
4. Animation: inspect root motion, foot and hand contact, transitions and loop seams.
5. Runtime: test held input, diagonal speed, collision, reset and frame pacing; record device and sample duration.
6. Compare approved and candidate outputs under identical conditions.
7. Report severity, evidence location, reproduction steps and suggested correction. Mark unavailable evidence as untested.
Output: pass/fail/untested per criterion, reviewer identity, revision and decision. Do not approve on narrative alone.

For Blender changes, run the real fixture using `python tools/blender/roundtrip.py` when Blender is available. Record its measured results and separately inspect the actual delivered asset; a fixture pass alone never establishes character quality. If Blender cannot execute, label round-trip evidence untested. Keep the final approval separate from the generation step: assess the delivered output against acceptance criteria, not the generator's description.
