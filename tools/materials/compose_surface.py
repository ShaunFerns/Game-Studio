"""Surface composition for architectural scans. No source modification.
Layout-preserving texture composites and seeded per-unit tone variation.
Requires Pillow and NumPy; the source scan's physical texture detail is retained.
"""
import numpy as np
from PIL import Image,ImageFilter
def masonry_variation(source,rows=26,columns=10,seed=2809,strength=.22):
    rgb=np.asarray(source.convert("RGB"),dtype=np.float32)/255
    h,w=rgb.shape[:2];y,x=np.indices((h,w));r=np.floor(y*rows/h).astype(int);c=np.floor(x*columns/w+(r%2)*.5).astype(int)%columns
    rng=np.random.default_rng(seed)
    tone=rng.normal(0,strength*.53,(rows,columns)).clip(-strength,strength)
    colors=rng.uniform(-.045,.045,(rows,columns,3))
    # Preserve the mortar; weight change towards the interior of each nominal brick.
    u=(x*columns/w+(r%2)*.5)%1;v=(y*rows/h)%1
    mask=np.minimum(np.minimum(u,1-u)*30,np.minimum(v,1-v)*10).clip(0,1)
    out=rgb*(1+tone[r,c,None]*mask[...,None])+colors[r,c]*mask[...,None]
    return Image.fromarray((out.clip(0,1)*255).astype('uint8'))
def layout_composite(layout,scan,size=2048,repeat=4,strength=.5):
    """Preserve architectural striping and layout; overlay only zero-mean scan detail."""
    a=np.asarray(layout.convert('RGB').resize((size,size),Image.Resampling.LANCZOS),dtype=np.float32)/255
    s=scan.convert("L").resize((size//repeat,size//repeat),Image.Resampling.LANCZOS)
    low=s.filter(ImageFilter.GaussianBlur(radius=12))
    hi=(np.asarray(s,dtype=np.float32)-np.asarray(low,dtype=np.float32))/255
    hi=np.tile(hi,(repeat,repeat))[:size,:size]
    out=a*(1+hi[...,None]*strength)
    return Image.fromarray((out.clip(0,1)*255).astype('uint8'))

if __name__=="__main__":
    import argparse
    from pathlib import Path
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='mode',required=True)
    b=sub.add_parser('masonry');b.add_argument('source',type=Path);b.add_argument('output',type=Path);b.add_argument('--rows',type=int,default=26);b.add_argument('--columns',type=int,default=10);b.add_argument('--seed',type=int,default=2809)
    l=sub.add_parser('layout');l.add_argument('layout',type=Path);l.add_argument('scan',type=Path);l.add_argument('output',type=Path);l.add_argument('--size',type=int,default=2048);l.add_argument('--repeat',type=int,default=4)
    a=p.parse_args()
    if a.output.exists():p.error("Output already exists; choose a fresh candidate.")
    if a.mode=='masonry':
        if min(a.rows,a.columns)<1:p.error("Rows and columns must be positive.")
        result=masonry_variation(Image.open(a.source),a.rows,a.columns,a.seed)
    else:
        if a.size<64 or a.repeat<1 or a.size%a.repeat:p.error("Size must be divisible by repeat.")
        result=layout_composite(Image.open(a.layout),Image.open(a.scan),a.size,a.repeat)
    result.save(a.output)
