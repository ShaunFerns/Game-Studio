"""Local, opt-in asset intake. Never downloads, uploads or grants rights."""
import argparse, hashlib, json, shutil, subprocess
from pathlib import Path
import re, struct
from urllib.parse import urlparse

CHANNELS = {"baseColor", "roughness", "metallic", "normal"}
MAX_FILE = 256 * 1024 * 1024

def confined(root, name):
    if not isinstance(name, str) or Path(name).is_absolute():
        raise ValueError("Relative source path required")
    p = (root / name).resolve(strict=True)
    if not p.is_relative_to(root) or not p.is_file() or p.stat().st_size > MAX_FILE:
        raise ValueError("Invalid source file")
    return p

def validate(root, data):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", data.get("id", "")):
        raise ValueError("Invalid asset id")
    for field in ("provider", "source", "license", "acquired", "rightsEvidence"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            raise ValueError("Missing " + field)
    u = urlparse(data["source"])
    if u.scheme != "https" or not u.netloc:
        raise ValueError("HTTPS source listing required")
    if data.get("rightsStatus") != "approved" or data.get("authorizedForProject") is not True:
        raise ValueError("Operator must document project rights before processing")
    evidence = confined(root, data["rightsEvidence"])
    model = data.get("model")
    textures = data.get("textures", {})
    if not isinstance(textures, dict) or set(textures) - CHANNELS:
        raise ValueError("Unsupported texture channel")
    if not model and "baseColor" not in textures:
        raise ValueError("Provide GLB or baseColor texture")
    paths = {}
    if model:
        p = confined(root, model)
        if p.suffix.lower() != ".glb":
            raise ValueError("Only self-contained GLB imported; convert FBX separately in trusted Blender")
        with p.open("rb") as f:
            header=f.read(20)
            if len(header)!=20:
                raise ValueError("Invalid GLB")
            magic, version, total, length, kind=struct.unpack("<4sIIII",header)
            if magic!=b"glTF" or version!=2 or total!=p.stat().st_size or kind!=0x4E4F534A or length>total-20:
                raise ValueError("Invalid GLB")
            doc=json.loads(f.read(length))
            if any("uri" in entry for key in ("images","buffers") for entry in doc.get(key,[])):
                raise ValueError("GLB must not reference external or data URIs")
        paths["model"] = p
    for channel, filename in textures.items():
        p = confined(root, filename)
        if p.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
            raise ValueError("PNG/JPEG textures required")
        paths[channel] = p
    size = data.get("maxTextureSize", 2048)
    if type(size) is not int or size not in (256, 512, 1024, 2048, 4096):
        raise ValueError("Unsupported maximum texture size")
    return paths, evidence

def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def run(root, manifest, output, blender):
    root, output = root.resolve(), output.resolve()
    data = json.loads(manifest.read_text())
    paths, evidence = validate(root, data)
    # Restrict output to designated private local folder, disallow source overwrite.
    if output == root or output.is_relative_to(root) or root.is_relative_to(output):
        raise ValueError("Provide a distinct private output directory")
    output.mkdir(parents=True, exist_ok=True)
    dest = output / data["id"]
    dest.mkdir(exist_ok=False)
    try:
        job = {"id": data["id"], "paths": {k:str(v) for k,v in paths.items()},
               "maxTextureSize": data.get("maxTextureSize",2048)}
        config = dest / "job.json"
        config.write_text(json.dumps(job))
        script = Path(__file__).with_name("prepare_blender.py")
        cmd = [blender, "-b", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1",
               "--python", str(script), "--", str(config), str(dest)]
        version = subprocess.check_output([blender,"--version"], text=True).splitlines()[0]
        subprocess.run(cmd, check=True, timeout=300)
        config.unlink()
        glb, blend = dest/"asset.glb", dest/"asset.blend"
        if not glb.is_file() or not blend.is_file():
            raise ValueError("Missing output")
        report = {"id":data["id"], "provider":data["provider"], "source":data["source"],
                  "license":data["license"], "acquired":data["acquired"], "rightsStatus":"operator-approved",
                  "rightsEvidenceSHA256":digest(evidence), "toolVersion":version,
                  "sourceHashes":{k:digest(v) for k,v in paths.items()}, "outputHashes":{p.name:digest(p) for p in (glb,blend)},
                  "distribution":"private-review-only", "qualityStatus":"unreviewed"}
        (dest/"provenance.json").write_text(json.dumps(report,indent=2)+"\n")
        return dest
    except BaseException:
        shutil.rmtree(dest)
        raise

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--blender", default="blender")
    a=p.parse_args()
    print(run(a.source,a.manifest,a.output,a.blender))
