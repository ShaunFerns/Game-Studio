"""Generate an editable material swatch or import a trusted local GLB."""
import bpy, json, sys
from pathlib import Path
jobfile, dest = map(Path, sys.argv[sys.argv.index("--")+1:])
job=json.loads(jobfile.read_text())
paths=job["paths"]
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.unit_settings.system="METRIC"
scene.unit_settings.scale_length=1
if "model" in paths:
    bpy.ops.import_scene.gltf(filepath=paths["model"])
else:
    bpy.ops.mesh.primitive_cube_add(size=1)
    bpy.context.object.name="Material swatch (1 metre)"
meshes=[o for o in scene.objects if o.type=="MESH"]
if not meshes:
    raise RuntimeError("No mesh")
if any(k!="model" for k in paths):
    if len(meshes)!=1 or len(meshes[0].material_slots)>1:
        raise RuntimeError("Explicit texture overrides require a single mesh and at most one material slot")
    mat=bpy.data.materials.new(job["id"])
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    links=mat.node_tree.links
    bsdf=nodes.get("Principled BSDF")
    for channel,socket in [("baseColor","Base Color"),("roughness","Roughness"),("metallic","Metallic"),("normal","Normal")]:
        if channel not in paths: continue
        image=bpy.data.images.load(paths[channel],check_existing=False)
        image.colorspace_settings.name="sRGB" if channel=="baseColor" else "Non-Color"
        node=nodes.new("ShaderNodeTexImage")
        node.image=image
        if channel=="normal":
            normal=nodes.new("ShaderNodeNormalMap")
            links.new(node.outputs["Color"],normal.inputs["Color"])
            links.new(normal.outputs["Normal"],bsdf.inputs[socket])
        else:
            links.new(node.outputs["Color"],bsdf.inputs[socket])
    meshes[0].data.materials.clear()
    meshes[0].data.materials.append(mat)
for image in bpy.data.images:
    w,h=image.size
    cap=job["maxTextureSize"]
    if max(w,h)>cap:
        factor=cap/max(w,h)
        image.scale(max(1,round(w*factor)),max(1,round(h*factor)))
        image.pack()
    elif image.source=="FILE" and w and h:
        image.pack()
bpy.ops.wm.save_as_mainfile(filepath=str(dest/"asset.blend"))
result=bpy.ops.export_scene.gltf(filepath=str(dest/"asset.glb"),export_format="GLB")
if "FINISHED" not in result:
    raise RuntimeError("Export failed")
