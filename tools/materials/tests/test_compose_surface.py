import sys,unittest
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from compose_surface import masonry_variation,layout_composite
class SurfaceTests(unittest.TestCase):
 def test_determinism(self):
  im=Image.new('RGB',(128,128),(136,125,110))
  a=np.asarray(masonry_variation(im,8,4,42));b=np.asarray(masonry_variation(im,8,4,42))
  self.assertTrue(np.array_equal(a,b))
  self.assertGreater(float(a.std()),0)
  self.assertEqual(a.shape,(128,128,3))
 def test_preserve_layout(self):
  a=np.full((64,64,3),170,np.uint8);a[:32]=80
  scan=Image.fromarray(np.random.default_rng(42).integers(50,200,(64,64),dtype=np.uint8))
  out=np.asarray(layout_composite(Image.fromarray(a),scan,128,4))
  self.assertLess(float(out[:60].mean()),float(out[68:].mean())-70)
  self.assertEqual(out.shape,(128,128,3))
if __name__=='__main__':unittest.main()
