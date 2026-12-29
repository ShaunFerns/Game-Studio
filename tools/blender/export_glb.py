"""Blender headless GLB export. Use --python-exit-code 1 before --python.
Rig and animation preservation require independent round-trip testing."""
import bpy, sys
from pathlib import Path
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if len(args) != 1 or Path(args[0]).suffix.lower() != ".glb":
    raise ValueError("Provide one destination .glb path")
if abs(bpy.context.scene.unit_settings.scale_length - 1.0) > 1e-6:
    raise ValueError("Set scene unit scale to 1 metre")
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.visible_get() and not o.hide_render]
if not meshes:
    raise ValueError("No visible mesh objects")
rigs = set()
for mesh in meshes:
    for mod in mesh.modifiers:
        if mod.type == "ARMATURE" and mod.object:
            rigs.add(mod.object)
    if mesh.parent and mesh.parent.type == "ARMATURE":
        rigs.add(mesh.parent)
bpy.ops.object.select_all(action="DESELECT")
for obj in [*meshes, *rigs]:
    if not obj.visible_get():
        raise ValueError("Required rig is not visible: " + obj.name)
    obj.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
out = Path(args[0]).resolve()
out.parent.mkdir(parents=True, exist_ok=True)
result = bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_yup=True, export_animations=True, export_skins=True)
if "FINISHED" not in result or not out.is_file():
    raise RuntimeError("Export failed")
print("Exported", len(meshes), "meshes and", len(rigs), "rigs")
