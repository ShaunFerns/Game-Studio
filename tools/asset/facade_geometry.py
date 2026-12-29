"""Reusable rectangle-subdivision toolkit for true facade openings.

All input values use a facade-local metric coordinate system. The function
returns solid rectangular cells and boundary edges where recess jambs belong.
Neither asset-specific dimensions nor any proprietary geometry are included.
"""
def opening_cells(bounds, openings):
    x0,x1,y0,y1=bounds
    if not (x0<x1 and y0<y1): raise ValueError("Invalid facade bounds")
    holes=[(max(x0,a),min(x1,c),max(y0,e),min(y1,f)) for a,c,e,f in openings]
    holes=[h for h in holes if h[0]<h[1] and h[2]<h[3]]
    xs=sorted({x0,x1,*[x for h in holes for x in h[:2]]})
    ys=sorted({y0,y1,*[y for h in holes for y in h[2:]]})
    def solid(u,v):
        return x0<u<x1 and y0<v<y1 and not any(a<u<c and e<v<f for a,c,e,f in holes)
    occupied={(i,j) for i in range(len(xs)-1) for j in range(len(ys)-1)
              if solid((xs[i]+xs[i+1])/2,(ys[j]+ys[j+1])/2)}
    for i,j in sorted(occupied):
        yield (xs[i],xs[i+1],ys[j],ys[j+1]), tuple(
            edge for edge,neighbor in enumerate(((i,j-1),(i+1,j),(i,j+1),(i-1,j)))
            if neighbor not in occupied)
if __name__=="__main__":
    cells=list(opening_cells((0,10,0,10),[(2,4,3,7),(6,9,2,5)]))
    assert abs(sum((c-a)*(f-e) for (a,c,e,f),_ in cells)-83)<1e-8
    for (a,c,e,f),_ in cells:
        assert not (2<(a+c)/2<4 and 3<(e+f)/2<7)
    assert len(list(opening_cells((0,1,0,1),[])))==1
    print("Facade subdivision checks passed")
