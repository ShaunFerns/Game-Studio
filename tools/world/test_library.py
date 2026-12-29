"""Integration proof with original synthetic asset, not a downloaded scan."""
import json, os, struct, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).parents[2]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/"tools/asset"))
from studio import resolve_library
from spec import load
from intake import run
from test_intake import png
class LibraryTest(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("STUDIO_TEST_BLENDER"),"Enable with STUDIO_TEST_BLENDER=1")
    def test_world_placement_and_material_override(self):
        with tempfile.TemporaryDirectory() as temp:
            temp=Path(temp)
            source=temp/"source"; source.mkdir()
            png(source/"sample.png",256)
            (source/"rights.txt").write_text("Original synthetic fixture")
            manifest=source/"job.json"
            manifest.write_text(json.dumps({"id":"fixture-pbr","provider":"studio","source":"https://example.invalid/fixture","license":"original fixture","acquired":"2026-12-29","rightsEvidence":"rights.txt","rightsStatus":"approved","authorizedForProject":True,"textures":{"baseColor":"sample.png"},"maxTextureSize":256}))
            lib=temp/"library"; folder=run(source,manifest,lib,"blender")
            spec=load(ROOT/"examples/worlds/courtyard.json")
            spec["id"]="library-placement-test"
            spec["materialOverrides"]={"Paving":"fixture-pbr"}
            spec["assets"]=[{"id":"test-prop","asset":"fixture-pbr","position":[3,0,.04],"scale":1,"yaw":30,"collider":[1,1,1]}]
            inp=temp/"world.json"; inp.write_text(json.dumps(spec))
            subprocess.run([sys.executable,str(ROOT/"studio.py"),"world","--spec",str(inp),"--output",str(temp/"jobs"),"--asset-library",str(lib),"--godot-preview"],check=True,timeout=240)
            dest=temp/"jobs"/spec["id"]
            report=json.loads((dest/"report.json").read_text())
            self.assertEqual(report["status"],"candidate")
            self.assertEqual(len(report["libraryAssets"]),1)
            glb=(dest/"world.glb").read_bytes()
            length=struct.unpack_from("<I",glb,12)[0]
            doc=json.loads(glb[20:20+length])
            self.assertTrue(any("Library Paving" in m.get("name","") for m in doc["materials"]))
            nodes=[n for n in doc["nodes"] if n.get("name","").startswith("test-prop")]
            self.assertEqual(len(nodes),1)
            t=nodes[0].get("translation")
            self.assertIsNotNone(t)
            self.assertAlmostEqual(t[0],3,places=3)
            self.assertAlmostEqual(t[1],.04,places=3)
            self.assertTrue(any(c["name"]=="test-prop" for c in json.loads((dest/"collision.json").read_text())["colliders"]))
            with (folder/"asset.glb").open("ab") as f: f.write(b"x")
            with self.assertRaises(ValueError): resolve_library(spec,lib)
    def test_missing_library(self):
        with self.assertRaises(ValueError): resolve_library({"assets":[{"asset":"unavailable"}]},None)
if __name__=="__main__": unittest.main()
