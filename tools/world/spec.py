"""Small strict schema for original or explicitly measured world layouts."""
import json, math, re
from pathlib import Path

def number(x, low, high):
    return type(x) in (int,float) and math.isfinite(x) and low <= x <= high

def vec(x, n, low=-2000, high=2000):
    return isinstance(x,list) and len(x)==n and all(number(v,low,high) for v in x)

def slug(x):
    return isinstance(x,str) and re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}",x) is not None

def check(condition, message):
    if not condition: raise ValueError(message)

def validate(d):
    check(isinstance(d,dict) and d.get("schemaVersion")==1,"World schema version 1 required")
    check(slug(d.get("id")),"Invalid world ID")
    rights=d.get("rights",{})
    check(isinstance(rights,dict) and rights.get("status")=="approved" and isinstance(rights.get("source"),str) and rights["source"].strip(),"Document project rights")
    size=d.get("size")
    check(vec(size,2,10,2000),"World dimensions out of range")
    check(type(d.get("seed")) is int and 0 <= d["seed"] < 2**32,"Seed required")
    check(vec(d.get("spawn"),2),"Spawn must use metre XY")
    def in_bounds(center,extent=(0,0)):
        return all(abs(center[i])+extent[i]/2 <= size[i]/2 for i in range(2))
    check(in_bounds(d["spawn"],(1,1)),"Spawn outside world")
    def rectangles(key, extra):
        items=d.get(key,[])
        check(isinstance(items,list) and len(items)<=100,f"Invalid {key}")
        for item in items:
            check(isinstance(item,dict) and vec(item.get("center"),2) and vec(item.get("size"),2,.4,2000) and in_bounds(item["center"],item["size"]),f"Invalid {key} footprint")
            extra(item)
        return items
    def building(b):
        check(slug(b.get("id")) and type(b.get("floors")) is int and 1<=b["floors"]<=12 and b.get("style") in ("brick","stone","modern") and min(b["size"])>=3,"Invalid building")
    buildings=rectangles("buildings",building)
    check(len({b["id"] for b in buildings})==len(buildings),"Duplicate building ID")
    rectangles("paving",lambda b:check(b.get("style") in ("paving","asphalt"),"Invalid paving style"))
    planters=rectangles("planters",lambda b:check(type(b.get("trees")) is int and 0<=b["trees"]<=8,"Invalid tree count"))
    def overlap(a,b,margin=0):
        return all(abs(a["center"][i]-b["center"][i]) < (a["size"][i]+b["size"][i])/2+margin for i in range(2))
    solid=buildings+planters
    for i,a in enumerate(solid):
        check(not overlap(a,{"center":d["spawn"],"size":[1,1]}),"Spawn obstructed")
        for b in solid[i+1:]: check(not overlap(a,b),"Overlapping solid footprints")
    for key in ("benches","lamps"):
        items=d.get(key,[])
        check(isinstance(items,list) and len(items)<=100,f"Invalid {key}")
        for pos in items:
            footprint={"center":pos,"size":[1.9,.8] if key=="benches" else [.3,.3]}
            check(vec(pos,2) and in_bounds(pos,footprint["size"]) and not any(overlap(a,footprint) for a in solid),"Invalid furniture location")
            check(not overlap(footprint,{"center":d["spawn"],"size":[1,1]}),"Spawn obstructed by furniture")
    props=d.get("assets",[])
    check(isinstance(props,list) and len(props)<=100,"Invalid library placements")
    for p in props:
        check(isinstance(p,dict) and slug(p.get("id")) and slug(p.get("asset")) and vec(p.get("position"),3) and in_bounds(p["position"][:2]) and number(p.get("scale",1),.01,100) and number(p.get("yaw",0),-360,360),"Invalid library placement")
        if "collider" in p:
            check(vec(p["collider"],3,.02,100) and in_bounds(p["position"][:2],p["collider"][:2]),"Invalid library collider")
            check(not overlap({"center":p["position"][:2],"size":p["collider"][:2]},{"center":d["spawn"],"size":[1,1]}),"Spawn obstructed by library asset")
    check(len({p["id"] for p in props})==len(props),"Duplicate library placement IDs")
    overrides=d.get("materialOverrides",{})
    check(isinstance(overrides,dict) and set(overrides)<= {"Brick","Limestone","Modern facade","Paving","Road","Concrete","Grass","Soil","Roof","Oak","Steel"} and all(slug(v) for v in overrides.values()),"Invalid material overrides")
    cams=d.get("cameras")
    check(isinstance(cams,list) and 1<=len(cams)<=8,"Provide 1–8 camera views")
    check(all(isinstance(c,dict) and slug(c.get("id")) and vec(c.get("position"),3) and vec(c.get("target"),3) and math.dist(c["position"],c["target"])>.1 for c in cams),"Invalid camera")
    check(len({c["id"] for c in cams})==len(cams),"Duplicate camera IDs")
    return d

def load(path):
    return validate(json.loads(Path(path).read_text()))
