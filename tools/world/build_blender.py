"""Generate an original modular environment from a validated metre-XY specification."""
import bpy, json, math, random, sys
from pathlib import Path
from mathutils import Vector, Matrix
from array import array

config,out=map(Path,sys.argv[sys.argv.index("--")+1:sys.argv.index("--")+3])
render="--render" in sys.argv[sys.argv.index("--")+3:]
d=json.loads(config.read_text())
rng=random.Random(d["seed"])
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.unit_settings.system="METRIC"; scene.unit_settings.scale_length=1
asset_paths=json.loads((out/"asset-inputs.json").read_text()) if (out/"asset-inputs.json").exists() else {}
materials={}
def material(name,color,rough=.7,metal=0,pattern=None):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metal
    if pattern:
        # Original deterministic tile textures; no external imagery.
        n=512; img=bpy.data.images.new(name+" - base colour",width=n,height=n,alpha=False)
        pixels=array("f")
        rr=random.Random(name)
        palette={}
        for y in range(n):
            for x in range(n):
                if pattern=="brick":
                    row=y//64; xx=(x+(128 if row%2 else 0))%256
                    tile=(row,(x+(128 if row%2 else 0))//256)
                    joint=y%64<4 or xx<4
                elif pattern=="stone":
                    row=y//128; xx=(x+(128 if row%2 else 0))%256
                    tile=(row,(x+(128 if row%2 else 0))//256)
                    joint=y%128<3 or xx<3
                else:
                    tile=(x//128,y//128); joint=x%128<3 or y%128<3
                if tile not in palette: palette[tile]=rr.uniform(.88,1.13)
                value=palette[tile]*rr.uniform(.94,1.06)
                c=(.32,.30,.27) if joint else tuple(min(1,v*value) for v in color)
                pixels.extend((*c,1))
        img.pixels.foreach_set(pixels); img.pack()
        node=m.node_tree.nodes.new("ShaderNodeTexImage"); node.image=img
        m.node_tree.links.new(node.outputs["Color"],p.inputs["Base Color"])
    materials[name]=m
    return m

for name,col,rough,metal,pattern in [
    ("Brick",(.28,.11,.075),.91,0,"brick"),
    ("Limestone",(.53,.49,.40),.84,0,"stone"),
    ("Modern facade",(.43,.48,.52),.65,.12,None),
    ("Paving",(.36,.34,.29),.9,0,"paving"),
    ("Road",(.09,.10,.11),.95,0,None),
    ("Concrete",(.43,.42,.38),.88,0,None),
    ("Grass",(.10,.19,.075),.9,0,None),
    ("Soil",(.085,.062,.043),.93,0,None),
    ("Window glass",(.06,.17,.23),.19,.40,None),
    ("Window frame",(.055,.067,.072),.43,.35,None),
    ("Roof",(.095,.12,.13),.8,0,None),
    ("Oak",(.30,.14,.065),.74,0,None),
    ("Steel",(.075,.085,.09),.37,.65,None),
    ("Leaves warm",(.17,.33,.06),.85,0,None),
    ("Leaves green",(.075,.23,.09),.8,0,None),
    ("Leaves light",(.28,.42,.10),.82,0,None),
    ("Tree bark",(.16,.095,.052),.95,0,None),
    ("Lamp shade",(.84,.80,.62),.45,0,None)
]: material(name,col,rough,metal,pattern)

# An intake material swatch is used only for its single imported glTF material.
def import_library(id):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=asset_paths[id])
    objects=list(set(bpy.data.objects)-before)
    if not objects or not any(o.type=="MESH" for o in objects):
        raise RuntimeError("Missing library mesh: "+id)
    return objects
for target,asset in d.get("materialOverrides",{}).items():
    obs=import_library(asset)
    mats={slot.material for ob in obs if ob.type=="MESH" for slot in ob.material_slots if slot.material}
    if len(mats)!=1: raise RuntimeError("Expected one imported material: "+asset)
    mat=mats.pop()
    mat.name="Library "+target+" / "+asset
    materials[target]=mat
    for ob in obs: bpy.data.objects.remove(ob,do_unlink=True)

# Mesh per logical group and material; groups stay editable while reducing draw calls.
groups={}; collision=[]
def box(group,mat,center,extent,texscale=1):
    g=groups.setdefault((group,mat),[[],[],[]])
    vs,faces,uvs=g; cx,cy,cz=center; hx,hy,hz=[v/2 for v in extent]
    i=len(vs)
    vs.extend([(cx+x*hx,cy+y*hy,cz+z*hz) for x,y,z in
        [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]])
    fs=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    dimensions=[(extent[1],extent[0]),(extent[0],extent[1]),(extent[0],extent[2]),(extent[1],extent[2]),(extent[0],extent[2]),(extent[1],extent[2])]
    for f,(w,h) in zip(fs,dimensions):
        faces.append(tuple(i+j for j in f)); uvs.append([(0,0),(w/texscale,0),(w/texscale,h/texscale),(0,h/texscale)])
def collider(name,center,size):
    # glTF/Godot Y-up: Blender (x,y,z) becomes (x,z,-y)
    collision.append({"name":name,"center":[center[0],center[2],-center[1]],"size":[size[0],size[2],size[1]]})
w,h=d["size"]
box("ground","Grass",(0,0,-.17),(w,h,.3))
collider("ground",(0,0,-.17),(w,h,.3))
# Partition overlapping paving rectangles into disjoint cells (no coplanar surfaces).
paving=d.get("paving",[])
xs=sorted({p["center"][0]+sign*p["size"][0]/2 for p in paving for sign in (-1,1)})
ys=sorted({p["center"][1]+sign*p["size"][1]/2 for p in paving for sign in (-1,1)})
for l,r in zip(xs,xs[1:]):
    for b,t in zip(ys,ys[1:]):
        x,y=(l+r)/2,(b+t)/2
        matching=[p for p in paving if abs(x-p["center"][0])<p["size"][0]/2 and abs(y-p["center"][1])<p["size"][1]/2]
        if matching:
            box("paving-grid","Paving" if matching[-1]["style"]=="paving" else "Road",(x,y,0),(r-l,t-b,.08),2)
for b in d.get("buildings",[]):
    name=b["id"]; x,y=b["center"]; a,c=b["size"]; height=b["floors"]*3.35
    wall={"brick":"Brick","stone":"Limestone","modern":"Modern facade"}[b["style"]]
    box(name,wall,(x,y,height/2),(a,c,height),2)
    box(name,"Concrete",(x,y,.18),(a+.15,c+.15,.36))
    box(name,"Roof",(x,y,height+.14),(a+.2,c+.2,.28))
    # Parapet walls and rooftop service core.
    for sign in (-1,1):
        box(name,"Concrete",(x+sign*a/2,y,height+.47),(.19,c+.2,.66))
        box(name,"Concrete",(x,y+sign*c/2,height+.47),(a,.19,.66))
    box(name,"Roof",(x+a*.20,y+c*.21,height+.80),(min(2.2,a*.2),min(2.2,c*.2),1.2))
    for k in (-1,1):
        box(name,"Steel",(x+k*a*.16,y-c*.2,height+.43),(.9,.7,.5))
    # Parapet, horizontal string courses and detailed window recess/frame geometry.
    for z in [height-.08]+[3.35*f for f in range(1,b["floors"])]:
        box(name,"Concrete",(x,y,z),(a+.20,c+.20,.13))
    for f in range(b["floors"]):
        z=1.7+f*3.35
        for axis in (0,1):
            width=a if axis==0 else c
            count=max(1,int((width-1.6)/2.25)); step=width/count
            for sign in (-1,1):
                for i in range(count):
                    along=(i+.5)*step-width/2
                    entrance=(axis==1 and abs(x)>5 and sign==(-1 if x>0 else 1)) or (axis==0 and abs(x)<=5 and sign==-1)
                    if f==0 and entrance and abs(along)<1.9: continue
                    depth=(c if axis==0 else a)/2
                    def facade(mat,u,zz,ww,hh,offset):
                        xx,yy=(x+u,y+sign*(depth+offset)) if axis==0 else (x+sign*(depth+offset),y+u)
                        box(name,mat,(xx,yy,zz),(ww,.055,hh) if axis==0 else (.055,ww,hh))
                    ww=min(1.48,step*.70); hh=1.90
                    facade("Window frame",along,z,ww+.16,hh+.14,.035)
                    facade("Window glass",along,z,ww,hh,.070)
                    facade("Window frame",along,z,.055,hh,.104)
                    facade("Window frame",along,z+.22,ww,.05,.105)
                    facade("Concrete",along,z-hh/2-.08,ww+.25,.13,.11)
    # Ground-floor feature entrance facing plaza / south.
    sign=-1 if x>0 else 1
    if abs(x)>5:
        doorx=x+sign*(a/2+.065); doory=y
        box(name,"Window frame",(doorx,doory,1.2),(.15,2.50,2.40))
        box(name,"Window glass",(doorx+sign*.09,doory,1.2),(.05,2.25,2.18))
        box(name,"Concrete",(doorx+sign*.6,doory,2.62),(1.4,3.05,.16))
    else:
        box(name,"Window frame",(x,y-c/2-.07,1.2),(3.1,.15,2.4))
        box(name,"Window glass",(x,y-c/2-.16,1.2),(2.8,.05,2.18))
        box(name,"Concrete",(x,y-c/2-.65,2.62),(3.6,1.4,.16))
    collider(name,(x,y,height/2),(a,c,height))
def cylinder(group,mat,center,radius,depth,vertices=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=radius,depth=depth,location=center)
    ob=bpy.context.object; ob.name=group+" "+mat; ob.data.materials.append(materials[mat])
    return ob
def branch(group,a,b,radius):
    a,b=Vector(a),Vector(b)
    length=(b-a).length
    bpy.ops.mesh.primitive_cone_add(vertices=9,radius1=radius,radius2=radius*.38,depth=length,location=(a+b)/2)
    ob=bpy.context.object; ob.name=group+" Tree bark"
    ob.rotation_euler=(b-a).to_track_quat("Z","Y").to_euler()
    ob.data.materials.append(materials["Tree bark"])
def leaf(group,mat,center,length,width):
    # Folded, pointed leaves in randomly varied 3D orientation, batched by material.
    vs,faces,uvs=groups.setdefault((group,mat),[[],[],[]])
    center=Vector(center)
    angle=rng.uniform(0,math.tau); tilt=rng.uniform(-1,1)
    u=Vector((math.cos(angle),math.sin(angle),tilt)).normalized()
    v=Vector((-math.sin(angle),math.cos(angle),rng.uniform(-.45,.45))).normalized()
    n=u.cross(v).normalized(); i=len(vs)
    vs.extend([tuple(center-u*length*.5),tuple(center-v*width*.5),tuple(center+u*length*.55),tuple(center+v*width*.5),tuple(center+n*width*.14)])
    for a,b in [(0,1),(1,2),(2,3),(3,0)]:
        faces.append((i+a,i+b,i+4));uvs.append([(0,0),(1,0),(.5,1)])
for i,p in enumerate(d.get("planters",[])):
    x,y=p["center"]; a,b=p["size"]; name=f"planter-{i}"
    box(name,"Concrete",(x,y,.18),(a,b,.36))
    box(name,"Soil",(x,y,.37),(a-.22,b-.22,.08))
    for n in range(p["trees"]):
        tx=x+rng.uniform(-a*.14,a*.14); ty=y+((n+.5)/p["trees"]-.5)*b
        ht=rng.uniform(3.8,4.7)
        group=f"{name}-tree-{n}"
        branch(group,(tx,ty,.4),(tx+.06,ty,ht*.91),.17)
        for k in range(13):
            angle=k*2.39996
            z=ht*(.50+k*.029); rad=rng.uniform(.9,1.55)*(1-.035*k)
            end=(tx+math.cos(angle)*rad,ty+math.sin(angle)*rad,z+rng.uniform(.55,1.0))
            branch(group,(tx,ty,z-.35),end,.065*(1-k*.035))
            for q in range(2):
                theta=angle+(-.8 if q==0 else .8)
                tip=(end[0]+math.cos(theta)*.34,end[1]+math.sin(theta)*.34,end[2]+.35)
                branch(group,(end[0]*.85+tx*.15,end[1]*.85+ty*.15,end[2]-.16),tip,.023)
                for j in range(100):
                    # Uniform radial sample within small organic canopy cluster.
                    zz=rng.uniform(-1,1); phi=rng.uniform(0,math.tau); rho=rng.random()**(1/3)
                    xy=math.sqrt(max(0,1-zz*zz))*rho
                    center=(tip[0]+math.cos(phi)*xy*.68,tip[1]+math.sin(phi)*xy*.68,tip[2]+zz*rho*.68)
                    leaf(group,rng.choices(["Leaves green","Leaves warm","Leaves light"],weights=[6,3,1])[0],center,rng.uniform(.18,.28),rng.uniform(.09,.16))
    collider(name,(x,y,.2),(a,b,.4))
for i,(x,y) in enumerate(d.get("benches",[])):
    name=f"bench-{i}"
    for dx in (-.68,.68):
        box(name,"Steel",(x+dx,y,.24),(.08,.51,.48))
        box(name,"Steel",(x+dx,y+.20,.65),(.08,.08,.54))
    for dy in (-.20,-.067,.067,.2):
        box(name,"Oak",(x,y+dy,.49),(1.82,.12,.065))
    for z in (.69,.84):
        box(name,"Oak",(x,y+.25,z),(1.82,.06,.12))
    collider(name,(x,y,.48),(1.84,.65,.96))
for i,(x,y) in enumerate(d.get("lamps",[])):
    name=f"lamp-{i}"; cylinder(name,"Steel",(x,y,1.85),.055,3.7)
    cylinder(name,"Steel",(x,y,.13),.15,.26)
    box(name,"Steel",(x,y,3.67),(.46,.22,.11))
    box(name,"Lamp shade",(x,y,3.59),(.38,.17,.06))
    collider(name,(x,y,1.85),(.3,.3,3.7))

for (group,mat),(vs,faces,uvs) in groups.items():
    mesh=bpy.data.meshes.new(group+" / "+mat); mesh.from_pydata(vs,[],faces); mesh.update()
    uv=mesh.uv_layers.new(name="Meters")
    for poly,coords in zip(mesh.polygons,uvs):
        for li,xy in zip(poly.loop_indices,coords): uv.data[li].uv=xy
    ob=bpy.data.objects.new(group+" / "+mat,mesh); scene.collection.objects.link(ob)
    ob.data.materials.append(materials[mat])

# Place approved static library assets using explicit Blender XY/metres transforms.
for p in d.get("assets",[]):
    obs=import_library(p["asset"])
    bpy.context.view_layer.update()
    transformation=Matrix.Translation(Vector(p["position"])) @ Matrix.Rotation(math.radians(p.get("yaw",0)),4,"Z") @ Matrix.Scale(p.get("scale",1),4)
    for ob in obs:
        if ob.parent not in obs:
            ob.matrix_world=transformation @ ob.matrix_world
    bpy.context.view_layer.update()
    # Flatten imported hierarchy, preserving each mesh's world transform, so GLB export can select meshes only.
    for i,ob in enumerate(obs):
        if ob.type=="MESH":
            transform=ob.matrix_world.copy()
            ob.parent=None; ob.matrix_world=transform
            ob.name=p["id"]+" / Library mesh "+str(i)
    for ob in obs:
        if ob.type!="MESH": bpy.data.objects.remove(ob,do_unlink=True)
    if "collider" in p:
        x,y,z=p["position"]; a,b,c=p["collider"]
        collider(p["id"],(x,y,z+c/2),(a,b,c))

# Keep original editable mesh objects, but organise by named logical asset in collections.
for ob in list(scene.objects):
    if ob.type!="MESH": continue
    group=ob.name.split(" / ")[0] if " / " in ob.name else ob.name.split(" ")[0]
    col=bpy.data.collections.get(group)
    if not col:
        col=bpy.data.collections.new(group); scene.collection.children.link(col)
    for existing in list(ob.users_collection): existing.objects.unlink(ob)
    col.objects.link(ob)

# Join tree branches by collection and material without losing editable asset grouping.
for col in list(scene.collection.children):
    by_mat={}
    for ob in col.objects:
        if ob.type=="MESH" and ob.data.materials and (ob.data.materials[0].name.startswith("Leaves") or ob.data.materials[0].name=="Tree bark"):
            by_mat.setdefault(ob.data.materials[0].name,[]).append(ob)
    for mat,objects in by_mat.items():
        if len(objects)>1:
            bpy.ops.object.select_all(action="DESELECT")
            for ob in objects: ob.select_set(True)
            bpy.context.view_layer.objects.active=objects[0]
            bpy.ops.object.join()
            bpy.context.object.name=col.name+" / "+mat

meshes=[o for o in scene.objects if o.type=="MESH"]
triangle_count=0
for ob in meshes:
    ob.data.calc_loop_triangles(); triangle_count+=len(ob.data.loop_triangles)
# Export geometry only, leaving cameras/lights in the editable master.
bpy.ops.object.select_all(action="DESELECT")
for ob in meshes: ob.select_set(True)
result=bpy.ops.export_scene.gltf(filepath=str(out/"world.glb"),export_format="GLB",use_selection=True,export_cameras=False,export_lights=False)
if "FINISHED" not in result: raise RuntimeError("GLB export failed")
(out/"collision.json").write_text(json.dumps({"spawn":[d["spawn"][0],.1,-d["spawn"][1]],"bounds":d["size"],"colliders":collision},indent=2))
(out/"geometry.json").write_text(json.dumps({"meshObjects":len(meshes),"triangles":triangle_count,"materials":len(materials),"colliders":len(collision)},indent=2))
# Desktop review lighting and fixed, reproducible camera viewpoints.
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get("Background")
bg.inputs[0].default_value=(.65,.78,.95,1); bg.inputs[1].default_value=.85
scene.view_settings.exposure=.5
bpy.ops.object.light_add(type="SUN",location=(0,0,10)); sun=bpy.context.object
sun.name="Sun"; sun.data.energy=3.0; sun.data.angle=.13
sun.rotation_euler=(math.radians(31),math.radians(-38),math.radians(-28))
scene.render.engine="CYCLES"; scene.cycles.samples=32; scene.cycles.use_denoising=False
scene.render.resolution_x=960; scene.render.resolution_y=540; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
for c in d["cameras"]:
    bpy.ops.object.camera_add(location=c["position"])
    camera=bpy.context.object; camera.name=c["id"]
    camera.rotation_euler=(Vector(c["target"])-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.lens=25 if c["id"]=="overview" else 24
    camera.data.clip_end=3000
    if render:
        scene.camera=camera; scene.render.filepath=str(out/(c["id"]+".png")); bpy.ops.render.render(write_still=True)
scene.camera=bpy.data.objects.get(d["cameras"][0]["id"])
bpy.ops.wm.save_as_mainfile(filepath=str(out/"world.blend"))
