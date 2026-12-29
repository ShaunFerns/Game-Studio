# Architecture

## Boundaries
Game Studio owns production contracts, validation and small portable runtime utilities. Game projects own scene assets, gameplay, deployment and engine integration. Blender is the proposed editable source of truth; GLB is a delivery format, not a replacement for source files.

```mermaid
flowchart TD
 B[Brief and references] --> P[Production planning]
 P --> A[Authoring tools and specialist skills]
 A --> S[Editable source]
 S --> E[Export adapter]
 E --> V[Validation and independent review]
 V -->|Reject| A
 V -->|Approve| G[Versioned game assets]
 G --> R[Game-specific runtime]
 R --> Q[Device and interaction evidence]
 Q --> V
```

The JavaScript utilities, manifest/GLB checks, Blender exporter and private asset intake execute. The local Studio command now builds an original architectural world, review artifacts and a native Godot desktop adapter. Other production boxes are intended interfaces, not running services.

## Decisions for review
- Keep renderer-independent code small; delegate physics, animation graphs, streaming and rendering to mature engines/libraries.
- Prefer deterministic headless scripts to live agent-controlled UI where feasible.
- Use metres and Y-up runtime coordinates; document Blender conversion.
- Treat AI output as untrusted candidate material, never automatic approval.
- Pin dependencies only after licence, security, reproducibility and hardware checks.
- No mandatory cloud service; external processing requires explicit consent.

## Proposed artifact contract
Each production job records input revisions, reference rights, tool versions, parameters, editable source, exported artifact, validation results and reviewer decision. Failed jobs must not overwrite approved assets. The existing v1 manifest is a partial implementation, not a complete provenance system.

## Runtime limitations
Current navigation is a planar polygon prototype, not a physics engine or navmesh. No stairs, slopes, dynamic bodies, continuous collision guarantee, animation or networking. FrameStats reports a rolling sample, not a complete device benchmark.
