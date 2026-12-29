# Local asset intake (including Quixel Megascans)

1. Acquire assets through Fab with your own account, review the applicable listing license and retain acquisition evidence privately. No automatic download/API or account access is implemented.
2. Place trusted source files and evidence in a private folder (outside public Git). Put a JSON manifest there. Example:
```json
{
  "id": "campus-paving",
  "provider": "Quixel Megascans",
  "source": "https://www.fab.com/listings/REPLACE-WITH-ACTUAL-LISTING",
  "license": "Fab Standard License",
  "acquired": "YYYY-MM-DD",
  "rightsEvidence": "acquisition-record.txt",
  "rightsStatus": "approved",
  "authorizedForProject": true,
  "textures": {"baseColor":"albedo.jpg","roughness":"roughness.jpg","normal":"normal.png"},
  "maxTextureSize": 2048
}
```
Only set approval after verifying rights. For a trusted self-contained model GLB supply "model":"asset.glb"; texture override is restricted to single-mesh/single-material inputs. Otherwise create a 1 m material swatch. FBX must be converted separately in trusted Blender; AO, opacity, displacement, packed maps, LODs, UV repair, automatic mesh reduction, KTX2 and Draco are not implemented. Normal maps must use the appropriate glTF/OpenGL convention.
3. Run:
```sh
python3 tools/asset/intake.py --source private-assets --manifest private-assets/job.json --output private-output
```
Each job creates one new private directory with an editable packed .blend, GLB and SHA-256 provenance record. It rejects missing rights declarations, path traversal, external GLB URI fields and unsupported texture channels. It never uploads or downloads. These checks are not a sandbox for untrusted binaries, nor proof of legal rights; use trusted source assets and independent review. Explicit texture override can replace imported materials; do not use it on complex models.
4. Review the source and artifact visually, verify scale, material and target-device budgets, check licensing before incorporating the approved asset into a game. Do not copy raw scans or standalone extracted assets to this public repository.
5. Tests: `python3 tools/asset/test_intake.py` (validation); `STUDIO_TEST_BLENDER=1 python3 tools/asset/test_intake.py` (actual Blender export). The original synthetic fixture proves a 512px source is reduced to 256px and embedded into GLB with recorded hash; no actual Megascans asset or model import fixture has been tested. Rights record is an operator assertion, not legal certification.

Desktop default texture cap is 2048; 4096 is supported for justified hero surfaces. Use the resulting private output as the world builder library (see [desktop production](desktop-production.md)).
