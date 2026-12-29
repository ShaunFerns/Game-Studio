"""Generate and round-trip an original two-bone test asset using Studio's exporter.

Run: python tools/blender/roundtrip.py [--blender /path/to/blender]
No external assets or packages required. This is a pipeline fixture, not a character.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def fixture(path):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1
    scene.render.fps = 24
    scene.frame_start, scene.frame_end = 1, 25
    arm = bpy.data.armatures.new('SmokeSkeleton')
    rig = bpy.data.objects.new('SmokeRig', arm)
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    root = arm.edit_bones.new('Root')
    root.head, root.tail = (0, 0, 0), (0, 0, 1)
    tip = arm.edit_bones.new('Tip')
    tip.head, tip.tail = (0, 0, 1), (0, 0, 2)
    tip.parent = root
    tip.use_connect = True
    bpy.ops.object.mode_set(mode='OBJECT')
    verts = [(x, y, z) for z in (0, 1, 2) for x, y in
             ((-.2, -.2), (.2, -.2), (.2, .2), (-.2, .2))]
    faces = [(3, 2, 1, 0), (8, 9, 10, 11)]
    for base in (0, 4):
        for i in range(4):
            j = (i + 1) % 4
            faces.append((base+i, base+j, base+j+4, base+i+4))
    data = bpy.data.meshes.new('SmokeMesh')
    data.from_pydata(verts, [], faces)
    data.update()
    mesh = bpy.data.objects.new('SmokeAsset', data)
    scene.collection.objects.link(mesh)
    mesh.parent = rig
    mod = mesh.modifiers.new('Skin', 'ARMATURE')
    mod.object = rig
    bottom = mesh.vertex_groups.new(name='Root')
    top = mesh.vertex_groups.new(name='Tip')
    bottom.add(list(range(4)), 1, 'REPLACE')
    bottom.add(list(range(4, 8)), .5, 'REPLACE')
    top.add(list(range(4, 8)), .5, 'REPLACE')
    top.add(list(range(8, 12)), 1, 'REPLACE')
    material = bpy.data.materials.new('SmokeBlue')
    material.diffuse_color = (.1, .3, .7, 1)
    data.materials.append(material)
    bone = rig.pose.bones['Tip']
    bone.rotation_mode = 'XYZ'
    for frame, angle in ((1, 0), (13, .6), (25, 0)):
        bone.rotation_euler = (angle, 0, 0)
        bone.keyframe_insert(data_path='rotation_euler', frame=frame)
    rig.animation_data.action.name = 'SmokeBend'
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(path))


def inspect(path):
    import bpy
    import hashlib
    import math
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    result = bpy.ops.import_scene.gltf(filepath=str(path))
    if 'FINISHED' not in result:
        raise RuntimeError('GLB import failed')
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    rigs = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE']
    # Blender may add hidden display meshes for pose-bone widgets.
    widgets = {b.custom_shape for r in rigs for b in r.pose.bones if b.custom_shape}
    meshes = [m for m in meshes if m not in widgets]
    points = [o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
    if not points or not all(math.isfinite(c) for p in points for c in p):
        raise RuntimeError('Missing or non-finite bounds')
    dimensions = [max(p[i] for p in points)-min(p[i] for p in points)
                  for i in range(3)]
    triangles = 0
    weighted = unweighted = 0
    for m in meshes:
        m.data.calc_loop_triangles()
        triangles += len(m.data.loop_triangles)
        bones = {b.name for mod in m.modifiers if mod.type == 'ARMATURE' and mod.object
                 for b in mod.object.data.bones}
        if bones:
            indices = {g.index for g in m.vertex_groups if g.name in bones}
            for v in m.data.vertices:
                total = sum(g.weight for g in v.groups if g.group in indices)
                if math.isclose(total, 1, abs_tol=.001):
                    weighted += 1
                else:
                    unweighted += 1
    # Inspect evaluated skin deformation across the imported animation.
    scene = bpy.context.scene
    def pose_at(frame):
        scene.frame_set(frame)
        graph = bpy.context.evaluated_depsgraph_get()
        return [v.co.copy() for m in meshes for v in m.evaluated_get(graph).data.vertices]
    actions = list(bpy.data.actions)
    start = math.floor(min((a.frame_range[0] for a in actions), default=1))
    end = math.ceil(max((a.frame_range[1] for a in actions), default=1))
    first = pose_at(start)
    middle = pose_at((start + end) // 2)
    movement = max(((a-b).length for a, b in zip(first, middle)), default=0)
    report = {
        'blender': bpy.app.version_string,
        'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'meshes': len(meshes), 'triangles': triangles,
        'rigs': len(rigs), 'bones': sum(len(r.data.bones) for r in rigs),
        'normalized_skin_vertices': weighted, 'invalid_skin_vertices': unweighted,
        'actions': [a.name for a in bpy.data.actions],
        'dimensions_m': dimensions, 'mid_clip_vertex_displacement_m': movement,
        'materials': sorted({m.name for o in meshes for m in o.data.materials if m}),
    }
    print('STUDIO_ROUNDTRIP ' + json.dumps(report, sort_keys=True))
    if not (report['meshes'] == 1 and triangles == 20 and report['rigs'] == 1
            and report['bones'] >= 2 and weighted >= 12 and unweighted == 0
            and report['actions'] and report['materials']
            and abs(max(dimensions)-2) < .02 and movement > .1):
        raise RuntimeError('Fixture round-trip requirements not met')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--blender', default='blender')
    args = parser.parse_args()
    script = Path(__file__).resolve()
    with tempfile.TemporaryDirectory(prefix='studio-roundtrip-') as directory:
        blend = Path(directory) / 'fixture.blend'
        glb = Path(directory) / 'fixture.glb'
        def run(*options):
            subprocess.run([args.blender, '-b', '--factory-startup', *options],
                           check=True, timeout=180)
        run('--python-exit-code', '1', '--python', str(script), '--', 'fixture', str(blend))
        run(str(blend), '--python-exit-code', '1', '--python', str(script.with_name('export_glb.py')), '--', str(glb))
        run('--python-exit-code', '1', '--python', str(script), '--', 'inspect', str(glb))


if __name__ == '__main__':
    if '--' in sys.argv:
        mode, filename = sys.argv[sys.argv.index('--')+1:]
        {'fixture': fixture, 'inspect': inspect}[mode](Path(filename))
    else:
        main()
