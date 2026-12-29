# Studio agent instructions

These are reusable instructions for human or AI operators, not autonomous services.

Before work: identify the game repository, task scope, source revision, acceptance criteria and permitted tools. Never invent reference dimensions or licence evidence. Preserve approved assets.

Use [production workflows](pipelines/README.md) and [production standard](docs/production-standard.md). Select the relevant [specialist skill](skills/production-review/SKILL.md). Record commands, versions, inputs, outputs, failures and unresolved questions.

Separate builder and reviewer roles. Reviewer inspects actual artifacts before accepting builder claims. No external uploads, arbitrary third-party script execution, secrets disclosure or dependency installation without appropriate authorization. Never claim a test or visual inspection that did not occur.
