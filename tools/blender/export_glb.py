"""Run in Blender: blender -b source.blend --python export_glb.py -- destination.glb
Export visible mesh objects using glTF Y-up conversion. Review scale, UVs and materials separately."""
import bpy, sys
from pathlib import Path
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not args or Path(args[0]).suffix.lower() != ".glb":
    raise SystemExit("Provide a destination .glb path after --")
if abs(bpy.context.scene.unit_settings.scale_length - 1.0) > 1e-6:
    raise SystemExit("Set scene unit scale to 1 metre before export")
meshes=[o for o in bpy.context.scene.objects if o.type=="MESH" and o.visible_get() and not o.hide_render]
if not meshes:
    raise SystemExit("No visible mesh objects to export")
bpy.ops.object.select_all(action="DESELECT")
for o in meshes: o.select_set(True)
bpy.context.view_layer.objects.active=meshes[0]
out=Path(args[0]).resolve()
out.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_yup=True)
print("Exported", len(meshes), "meshes to", out)
