"""Run with python3 tools/asset/test_intake.py; Blender smoke test is optional."""
import hashlib, json, os, struct, tempfile, unittest, zlib
from pathlib import Path
from intake import validate,run

def png(path, size=512):
    def chunk(t,x):
        return struct.pack(">I",len(x))+t+x+struct.pack(">I",zlib.crc32(t+x))
    pixels=(b"\x00"+bytes([163,110,66])*size)*size
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",size,size,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(pixels))+chunk(b"IEND",b""))

class IntakeTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.base=Path(self.temp.name)
        self.root=self.base/"sources"; self.root.mkdir()
        png(self.root/"sample.png")
        (self.root/"rights.txt").write_text("Original synthetic test texture.")
        self.data={"id":"sample","provider":"studio","source":"https://example.invalid/original-fixture","license":"original fixture","acquired":"2026-12-29","rightsEvidence":"rights.txt","rightsStatus":"approved","authorizedForProject":True,"textures":{"baseColor":"sample.png"},"maxTextureSize":256}
    def tearDown(self):
        self.temp.cleanup()
    def test_rights_and_paths(self):
        validate(self.root,self.data)
        for override in [{"rightsStatus":"unknown"},{"authorizedForProject":False},{"id":"../x"},{"textures":{"baseColor":"../outside.png"}},{"textures":{"baseColor":"sample.png","unknown":"sample.png"}}]:
            with self.assertRaises((ValueError,FileNotFoundError)):
                validate(self.root,self.data|override)
        (self.base/"outside.png").write_bytes(b"outside")
        (self.root/"link.png").symlink_to(self.base/"outside.png")
        with self.assertRaises(ValueError):
            validate(self.root,self.data|{"textures":{"baseColor":"link.png"}})
    @unittest.skipUnless(os.environ.get("STUDIO_TEST_BLENDER"),"Enable with STUDIO_TEST_BLENDER=1")
    def test_blender(self):
        manifest=self.base/"asset.json"
        manifest.write_text(json.dumps(self.data))
        dest=run(self.root,manifest,self.base/"output","blender")
        report=json.loads((dest/"provenance.json").read_text())
        glb=(dest/"asset.glb").read_bytes()
        self.assertEqual(report["outputHashes"]["asset.glb"],hashlib.sha256(glb).hexdigest())
        self.assertEqual(glb[:4],b"glTF")
        length=struct.unpack_from("<I",glb,12)[0]
        doc=json.loads(glb[20:20+length])
        self.assertTrue(doc["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"])
        self.assertTrue(doc["images"][0]["bufferView"]>=0)
        binstart=28+length
        view=doc["bufferViews"][doc["images"][0]["bufferView"]]
        start=binstart+view.get("byteOffset",0)
        self.assertEqual(struct.unpack_from(">II",glb,start+16),(256,256))
        with self.assertRaises(FileExistsError): run(self.root,manifest,self.base/"output","blender")

if __name__=="__main__": unittest.main()
