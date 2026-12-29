#!/usr/bin/env python3
"""Game Studio local desktop production command. Python standard library only."""
import argparse, datetime, hashlib, html, json, shutil, struct, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"tools/world"))
from spec import load

def version(command):
    try:
        p=subprocess.run([command,"--version"],capture_output=True,text=True,timeout=10)
        return (p.stdout.strip() or p.stderr.strip()).splitlines()[0] if p.returncode==0 else None
    except (OSError,subprocess.TimeoutExpired,IndexError):
        return None

def doctor(a):
    tools={"python":sys.version.split()[0],"blender":version(a.blender),"godot":version(a.godot),"node":version("node"),"ffmpeg":version("ffmpeg")}
    print(json.dumps({"profile":"desktop","tools":tools},indent=2))

def run(command,log,timeout=360):
    print("Running",Path(command[0]).name,"·",log.name,flush=True)
    with log.open("w") as f:
        subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=timeout)

def digest(path):
    with path.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()

def inspect_glb(path):
    with path.open("rb") as f:
        magic,ver,length,size,kind=struct.unpack("<4sIIII",f.read(20))
        if (magic,ver,length,kind)!=(b"glTF",2,path.stat().st_size,0x4E4F534A) or size>length-20 or size%4:
            raise ValueError("Invalid GLB header")
        doc=json.loads(f.read(size))
    if not doc.get("meshes") or any("uri" in entry for key in ("buffers","images") for entry in doc.get(key,[])):
        raise ValueError("Expected self-contained GLB with meshes")
    return {"bytes":path.stat().st_size,"meshes":len(doc["meshes"]),"materials":len(doc.get("materials",[])),"textures":len(doc.get("textures",[])),"sha256":digest(path)}

def resolve_library(d, root):
    ids=set(d.get("materialOverrides",{}).values()) | {p["asset"] for p in d.get("assets",[])}
    if not ids: return {}
    if root is None: raise ValueError("Provide --asset-library for world asset references")
    root=root.resolve(strict=True)
    records={}
    for id in sorted(ids):
        folder=(root/id).resolve(strict=True)
        if not folder.is_relative_to(root): raise ValueError("Asset outside private library")
        model=(folder/"asset.glb").resolve(strict=True)
        provenance=(folder/"provenance.json").resolve(strict=True)
        if not model.is_relative_to(folder) or not provenance.is_relative_to(folder):
            raise ValueError("Asset file outside its folder")
        record=json.loads(provenance.read_text())
        if record.get("id")!=id or record.get("rightsStatus")!="operator-approved" or record.get("distribution")!="private-review-only" or not record.get("rightsEvidenceSHA256"):
            raise ValueError("Missing intake provenance for "+id)
        artifact=inspect_glb(model)
        if artifact["sha256"]!=record.get("outputHashes",{}).get("asset.glb"):
            raise ValueError("Asset hash mismatch for "+id)
        with model.open("rb") as f:
            f.seek(12); size=struct.unpack("<I",f.read(4))[0]; f.seek(20)
            doc=json.loads(f.read(size))
        if doc.get("skins") or doc.get("animations"):
            raise ValueError("World library assets must be static")
        if id in d.get("materialOverrides",{}).values() and artifact["materials"]!=1:
            raise ValueError("Material override must contain exactly one material")
        records[id]={"path":str(model),"sha256":artifact["sha256"],"rightsEvidenceSHA256":record["rightsEvidenceSHA256"],"provider":record.get("provider"),"source":record.get("source")}
    return records

def render_report(job,report,d):
    e=html.escape
    images=[c["id"]+".png" for c in d["cameras"] if (job/(c["id"]+".png")).exists()]
    gallery="".join(f'<figure><a href="{e(x)}"><img src="{e(x)}" alt="{e(x[:-4])} review view"></a><figcaption>{e(x[:-4].replace("-"," ").title())}</figcaption></figure>' for x in images)
    metrics=report.get("geometry",{})
    details=report.get("artifact",{})
    stats=[("Triangles",f'{metrics.get("triangles",0):,}'),("Mesh objects",str(metrics.get("meshObjects","—"))),("GLB",f'{details.get("bytes",0)/1048576:.2f} MB'),("Colliders",str(metrics.get("colliders","—")))]
    cards="".join(f'<div class="stat"><strong>{e(v)}</strong><small>{e(k)}</small></div>' for k,v in stats)
    checks="".join(f'<tr><td>{e(k)}</td><td>{e(str(v))}</td></tr>' for k,v in report["checks"].items())
    assets="".join(f'<li><a href="{e(p)}">{e(p)}</a></li>' for p in ["world.blend","world.glb","collision.json","geometry.json","report.json","blender.log","godot/project.godot","godot-smoke.log"] if (job/p).exists())
    page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Game Studio — {e(d["id"])}</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#111720;color:#e5eaf2;font:15px system-ui,-apple-system,sans-serif}}header{{padding:22px 4vw;background:#192330;border-bottom:1px solid #344256;display:flex;justify-content:space-between;align-items:center}}header strong{{font-size:20px;letter-spacing:-.02em}}header span{{color:#a7b6c8}}main{{max-width:1450px;margin:auto;padding:35px 4vw 50px}}h1{{font-size:clamp(28px,4vw,47px);letter-spacing:-.045em;margin:8px 0}}h2{{font-size:20px;margin-top:30px}}p{{color:#b4c1d0;line-height:1.55}}.tag{{display:inline-flex;padding:5px 10px;border:1px solid #568c88;color:#a6e2d4;border-radius:20px;font-size:12px}}.stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:25px 0}}.stat{{background:#1a2532;padding:20px;border-radius:12px;border:1px solid #304358}}.stat strong{{font-size:29px;display:block}}small,figcaption{{color:#a8b8cb}}.gallery{{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}}figure{{margin:0;background:#192430;border-radius:10px;overflow:hidden;border:1px solid #344256}}figure:first-child{{grid-column:span 2}}img{{display:block;width:100%;height:auto}}figcaption{{padding:12px 15px}}.columns{{display:grid;grid-template-columns:1.6fr 1fr;gap:22px}}section{{background:#1a2532;padding:20px;border:1px solid #344256;border-radius:12px}}section h2{{margin:0 0 15px}}table{{width:100%;border-collapse:collapse;text-align:left}}td{{padding:11px 6px;border-bottom:1px solid #344256;vertical-align:top}}td:first-child{{color:#9eafc3;width:40%}}a{{color:#91d9f3}}li{{margin:9px 0}}@media(max-width:750px){{.stats{{grid-template-columns:repeat(2,1fr)}}.gallery,.columns{{grid-template-columns:1fr}}figure:first-child{{grid-column:1}}}}
</style><header><strong>GAME STUDIO / WORLD REVIEW</strong><span>Desktop production</span></header>
<main><div class="tag">Candidate · independent review required</div><h1>{e(d["id"].replace("-"," ").title())}</h1><p>{e(d.get("description","Original world job"))}</p><div class="stats">{cards}</div><h2>Fixed camera views</h2><div class="gallery">{gallery or "<p>Rendering not requested.</p>"}</div><h2>Production evidence</h2><div class="columns"><section><h2>Validation</h2><table>{checks}</table><p>These are automated checks, not visual approval or device performance evidence.</p></section><section><h2>Artifacts</h2><ul>{assets}</ul><p>Open the Godot project for a desktop walkthrough. WASD / mouse look / Shift / R / Esc.</p></section></div></main></html>'''
    (job/"review.html").write_text(page)

def world(a):
    d=load(a.spec)
    # Only the deterministic benchmark has a known-route automated smoke script.
    if a.godot_smoke:
        fixture=load(ROOT/"examples/worlds/courtyard.json")
        if d!=fixture: raise ValueError("--godot-smoke is specific to the original courtyard fixture")
    library=resolve_library(d,a.asset_library)
    output=a.output.resolve()
    output.mkdir(parents=True,exist_ok=True)
    job=output/d["id"]
    job.mkdir(exist_ok=False)
    spec=job/"world.json"
    spec.write_text(json.dumps(d,indent=2)+"\n")
    (job/"asset-inputs.json").write_text(json.dumps({i:r["path"] for i,r in library.items()}))
    report={"toolHashes":{str(p.relative_to(ROOT)):digest(p) for p in (ROOT/"studio.py",ROOT/"tools/world/spec.py",ROOT/"tools/world/build_blender.py",ROOT/"tools/godot/review.gd",ROOT/"tools/godot/desktop_quality.gd")},"libraryAssets":{i:{k:v for k,v in r.items() if k!="path"} for i,r in library.items()},"schemaVersion":1,"id":d["id"],"profile":"desktop","createdUTC":datetime.datetime.now(datetime.timezone.utc).isoformat(),"sourceSHA256":digest(spec),"rights":d["rights"],"tools":{"blender":version(a.blender),"godot":version(a.godot) if a.godot_preview or a.godot_smoke else None},"checks":{"world schema":"passed","geometry":"pending","GLB structure":"pending","Godot import and walk":"not requested","fixed camera render":"not requested","visual sign-off":"not approved","desktop FPS":"not measured","mobile":"deferred"}}
    try:
        cmd=[a.blender,"-b","--factory-startup","--disable-autoexec","--python-exit-code","1","--python",str(ROOT/"tools/world/build_blender.py"),"--",str(spec),str(job)]
        if a.render: cmd.append("--render")
        run(cmd,job/"blender.log",600)
        report["geometry"]=json.loads((job/"geometry.json").read_text())
        report["artifact"]=inspect_glb(job/"world.glb")
        report["editableSHA256"]=digest(job/"world.blend")
        report["checks"]["geometry"]="generated"
        report["checks"]["GLB structure"]="passed (basic self-contained structure)"
        if a.render:
            for c in d["cameras"]:
                if not (job/(c["id"]+".png")).is_file(): raise ValueError("Missing review render")
            report["checks"]["fixed camera render"]="generated; inspect visually"
        if a.godot_preview or a.godot_smoke:
            target=job/"godot"; target.mkdir()
            for f in ("project.godot","main.tscn","review.gd","desktop_quality.gd"):
                shutil.copyfile(ROOT/"tools/godot"/f,target/f)
            for f in ("world.glb","collision.json"):
                shutil.copyfile(job/f,target/f)
            run([a.godot,"--headless","--path",str(target),"--editor","--import","--rendering-method","gl_compatibility"],job/"godot-import.log")
            log=(job/"godot-import.log").read_text(errors="replace")
            if "SCRIPT ERROR:" in log or "Parse Error:" in log: raise ValueError("Godot import script error")
            if a.godot_smoke:
                run([a.godot,"--headless","--path",str(target),"--rendering-method","gl_compatibility","--","--smoke"],job/"godot-smoke.log",60)
                if "STUDIO_SMOKE_PASS" not in (job/"godot-smoke.log").read_text(): raise ValueError("Missing Godot test success marker")
                report["checks"]["Godot import and walk"]="passed (headless fixture; not rendered)"
            else:
                report["checks"]["Godot import and walk"]="import completed; walk not tested"
        report["status"]="candidate"
    except Exception as exc:
        report["status"]="failed"
        report["error"]=str(exc)
        raise
    finally:
        (job/"asset-inputs.json").unlink(missing_ok=True)
        (job/"report.json").write_text(json.dumps(report,indent=2)+"\n")
        render_report(job,report,d)
    print("Review:",job/"review.html")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender",default="blender")
    parser.add_argument("--godot",default="godot")
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("doctor").set_defaults(func=doctor)
    p=sub.add_parser("world",help="Build a private, versioned desktop review job")
    p.add_argument("--spec",type=Path,required=True)
    p.add_argument("--output",type=Path,default=ROOT/"private-output")
    p.add_argument("--asset-library",type=Path,help="Private local asset-intake output root")
    p.add_argument("--render",action="store_true")
    p.add_argument("--godot-preview",action="store_true")
    p.add_argument("--godot-smoke",action="store_true")
    p.set_defaults(func=world)
    a=parser.parse_args()
    a.func(a)

if __name__=="__main__": main()
