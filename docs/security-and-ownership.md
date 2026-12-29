# Security and source ownership

No autonomous command runner is implemented. Agent instructions are not a sandbox. Future execution must use an isolated non-root worker, read-only inputs, dedicated output directory, no credentials, denied network by default, resource/time limits and approved immutable tool revisions. Never execute commands embedded in assets or model output. Require human approval for network access and dependency changes.

The artifact gate resolves real paths and rejects paths outside its workspace, but assumes a trusted, non-concurrently-mutated workspace; it is not an OS security boundary.

Editable source is canonical until an artist explicitly promotes an engine-side edit. Record engine edits as a separate revision or override; never overwrite them during regeneration. Resolve conflicts through human review and retain prior approved artifacts. Engine-native gameplay and navigation remain game-owned.

Repository reuse licence remains undecided by owner. Public inspection is not permission to redistribute.
