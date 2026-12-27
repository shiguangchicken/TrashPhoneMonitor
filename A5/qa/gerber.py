"""Read back this board's D01/D02/D03 RS-274X subset and compare to the pin table."""
import csv,re
from pathlib import Path
from shapely.geometry import box,Point,LineString
from shapely.ops import unary_union
D=Path(__file__).resolve().parents[1]/'electrical/EF'
def shapes(path):
    apert={};objs=[]
    for l in path.read_text().splitlines():
        if l.startswith('%ADD'):
            m=re.fullmatch(r'%ADD(\d+)([RC]),([.\d]+)(X[.\d]+)?\*%',l);a,k,w,h=m.groups()
            apert[a]=(k,float(w),float(h[1:]) if h else None)
        elif l.startswith('D'):k,w,h=apert[l[1:-1]]
        elif l.startswith('X'):
            x,y,op=re.fullmatch(r'X(\d+)Y(\d+)D0([123])\*',l).groups()
            p=(int(x)/1e6,int(y)/1e6)
            if op=='3':
                x,y=p
                objs.append(Point(p).buffer(w/2) if k=='C' else box(x-w/2,y-h/2,x+w/2,y+h/2))
            elif op=='1':
                assert k=='C'
                objs.append(LineString([prev,p]).buffer(w/2))
            prev=p
        else:assert l in ['%FSLAX46Y46*%','%MOMM*%','%LPD*%','G01*','M02*'] or l.startswith('G04')
    return objs
def geo(ext):return shapes(D/('Gerber/EF.'+ext))
polys=[]
for ext in ('GTL','GBL'):
    pieces=list(unary_union(geo(ext)).geoms)
    for i,p in enumerate(pieces):assert all(p.distance(q)>.149 for q in pieces[:i])
    polys.append(pieces)
def locate(layer,p):
    ix,=[j for j,s in enumerate(polys[layer]) if s.contains(p)]
    return layer,ix
root={(i,j):(i,j) for i in [0,1] for j in range(len(polys[i]))}
def find(n):return n if root[n]==n else find(root[n])
holes=0
for line in (D/'Gerber/EF-PTH.drl').read_text().splitlines():
    if line.startswith('T'):tool=line[:3]
    if not line.startswith('X'):continue
    x,y=line[1:].split('Y');p=Point(float(x),float(y))
    a,b=locate(0,p),locate(1,p)
    for l,j in (a,b):assert polys[l][j].contains(p.buffer(.24 if tool=='T01' else .29))
    root[find(a)]=find(b);holes+=1
assert holes==19
byNet={};byIsland={};pads=list(csv.DictReader((D/'pads.csv').open()))
for r in pads:
    p=Point(float(r['X_left']),24-float(r['Y_from_top']));n=r['Net']
    cluster=find(locate(0,p))
    assert byNet.setdefault(n,cluster)==cluster and byIsland.setdefault(cluster,n)==n,r
    assert any(q.contains(p) for q in geo('GTS'))
assert len(byIsland)==len(set(find(i) for i in root))
assert len(geo('GTP'))==34 and len(geo('GKO'))==4 and len(pads)==35
print('EF copper readback: 35 pads, 19 plated holes,',len(byIsland),'connected groups including NC. No net merges, unconnected islands or open nets relative to pads.csv.')
