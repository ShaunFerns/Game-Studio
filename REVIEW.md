# Independent developer review

## Purpose
Request early architectural and technical criticism from an experienced game developer. No playable showcase is required for this review. This is a prototype repository, not a production-ready studio.

## Suggested reading order
README, ARCHITECTURE, src/navigation.mjs, src/quality.mjs, test/core.test.mjs, tools/blender/export_glb.py, AGENTS, pipelines/README, ROADMAP. Run npm test if convenient.

## Questions
1. Is the studio/game boundary sensible? Which components should be delegated to existing engines?
2. Are Blender and glTF appropriate interchange choices? What would you change for skeletal animation and large environments?
3. Is the proposed artifact contract sufficient for reproducible production and review?
4. Which specialist workflows are credible, and which are premature or redundant?
5. What are the biggest scaling, performance, maintainability and security risks?
6. What should be implemented first to demonstrate meaningful production value?
7. What would make you reject this architecture outright?

## Internal critical assessment
- High: no end-to-end production pipeline or independent asset evidence yet.
- High: third-party candidates have not been independently verified, licensed or pinned.
- High: Blender exporter selects meshes; rig/animation preservation is not established.
- Medium: navigation is planar and uses discrete axis-separated collision; edge cases and malformed inputs need stronger validation.
- Medium: manifest checks metadata presence, not file existence, rights validity or actual geometry.
- Medium: no device benchmark, engine integration or automated visual regression evidence.
- Medium: no explicit reuse licence; do not adopt commercially without permission.

Please distinguish blocking architectural issues from improvements and personal preferences. File/line references and alternative approaches are especially welcome. Suggested severity: blocker, major, minor, question.

## Evidence status
Existing source and tests inspected on 29 December 2026. Test execution and Blender round-trip results are not asserted here. Check Actions for actual CI results.
