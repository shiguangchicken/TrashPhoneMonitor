"""A4 EF. Coordinates viewed from top in mm, y positive downward. RS274X and Excellon."""
from pathlib import Path
from shapely.geometry import LineString,box,Point
from shapely.ops import unary_union
from itertools import combinations
import csv
D=Path(__file__).resolve().parent/'EF'
P=D/'Gerber'
layers={l:[] for l in ['GTL','GBL','GTS','GBS','GTP','GTO','GKO']}
viaholes=[];pads=[];bom=[]
def rect(l,n,x,y,w,h):
    layers[l].append((n,'R',w,h,[(x,y)],box(x-w/2,y-h/2,x+w/2,y+h/2)))
def line(l,n,w,*pts):
    s=Point(pts[0]) if len(pts)==1 else LineString(pts)
    layers[l].append((n,'C',w,0,list(pts),s.buffer(w/2)))
def tr(n,w,*pts):line('GTL',n,w,*pts)
def pad(k,n,x,y,w,h,paste=True):
    pads.append((k,n,x,y))
    rect('GTL',n,x,y,w,h);rect('GTS',n,x,y,w+.08,h+.08)
    if paste:rect('GTP',n,x,y,w*.96,h*.96)
def via(n,x,y,d=.3,od=.72):
    for l in ('GTL','GBL'):line(l,n,od,(x,y))
    viaholes.append((x,y,d,n))
def sm(k,val,n1,n2,x,y,vert=True):
    dx,dy=(0,1) if vert else (1,0)
    for i,n in enumerate((n1,n2)):
        pad(k+'.'+str(i+1),n,x+(2*i-1)*dx,y+(2*i-1)*dy,1.3 if vert else 1,1 if vert else 1.3)
    bom.append((k,val,'0805',x,24-y,90 if vert else 0,'Top'))
bom.append(('U1','TPS26601PWPR','HTSSOP16 PWP EP',18,12,0,'Top'))
for j,n in enumerate('IN IN UV NC4 OV NC6 NC7 RTN GND NC10 LIM DVD NC13 NC14 OUT OUT'.split()):
    pad('U1.'+str(j+1),n,15.1 if j<8 else 20.9,9.725+.65*min(j,15-j),1.5,.45)
pad('U1.17','RTN',18,12,3.3,3.3,False)
for x in [17.2,18.8]:
    for y in [11.2,12.8]:rect('GTP','RTN',x,y,1.28,1.28)
for x in (16.9,18,19.1):
    for y in (10.9,12,13.1):via('RTN',x,y,.2,.5)
tr('RTN',.34,(15.1,14.275),(16.08,14.275),(16.86,13.5),(17.1,13))
# Ground and RTN are separate. RTN thermally connected to pad and pin 8.
rect('GBL','RTN',18,12.5,24,14)
for x,y,w,h in [(18,2.8,34,4),(18,21.8,34,3),(3,12,4,18),(33,12,4,18)]:rect('GBL','GND',x,y,w,h)
for x,j,n in [(2.6,'J1','IN'),(33.4,'J2','OUT')]:
    pad(j+'+',n,x,8.25,3.4,4.5,False);pad(j+'-','GND',x,16.25,3.4,4.5,False)
    for u in [-.65,.65]:
        tr('GND',.7,(x+u,17.5),(x+u,19.24));via('GND',x+u,19.24)
for n,x,u,k in [('IN',2.6,8,'C1'),('OUT',33.4,28,'C2')]:
    sm(k,'1u 50V X7R','GND',n,u,6.55)
    tr('GND',.6,(u,5.55),(u,4));via('GND',u,4)
    s=1 if x<18 else -1
    tr(n,1.9,(x,8.25),(18-6*s,8.25))
    tr(n,1.08,(18-6*s,8.25),(18-4.2*s,10.05))
    tr(n,1.05,(18-4.2*s,10.05),(18-3.4*s,10.05))
    for y in (9.725,10.375):tr(n,.4,(18-3.85*s,y),(18-2.9*s,y))
sm('R1','140k 0.1%','IN','UV',10,10.25)
sm('R2','2.10k 0.1%','UV','OV',10,13.85)
sm('R3','7.87k 0.1%','OV','RTN',10,17.45)
tr('IN',.5,(10,8.25),(10,9.25))
tr('UV',.28,(10,12.85),(10,11.25),(12,11.25),(12.225,11.025),(15.1,11.025))
tr('OV',.28,(10,16.45),(10,14.85),(11.5,14.85),(14.025,12.325),(15.1,12.325))
tr('RTN',.4,(10,18.45),(11.55,18.45));via('RTN',11.55,18.45)
sm('C3','390n 5% 25V','DVD','RTN',26.2,12.325,False)
tr('DVD',.3,(20.9,12.325),(25.2,12.325))
tr('RTN',.4,(27.2,12.325),(28.6,12.325));via('RTN',28.6,12.325)
sm('R4','5.49k 0.1%','LIM','RTN',24.5,14.8,False)
tr('LIM',.28,(20.9,12.975),(21.9,12.975),(23.5,14.575),(23.5,14.8))
tr('RTN',.4,(25.5,14.8),(27,14.8));via('RTN',27,14.8)
tr('GND',.45,(20.9,14.275),(21.45,14.275),(21.45,21.7));via('GND',21.45,21.7)
line('GKO','-',.1,(0,0),(36,0),(36,24),(0,24),(0,0))
line('GTO','-',.55,(15,8.7))
for x in [2.6,33.4]:
    line('GTO','-',.23,(x-.9,4.5),(x+.9,4.5));line('GTO','-',.23,(x,3.6),(x,5.4))
    line('GTO','-',.23,(x-.9,12.5),(x+.9,12.5))
# Input arrow, output arrow
for x in [5.3,30.7]:line('GTO','-',.2,(x-.5,7.55),(x+.2,8.25),(x-.5,8.95))
# Geometric DRC and via-aware connectivity of every conductive net.
cu={};minspace=1e3
for l in ('GTL','GBL'):
    for n in set(a[0] for a in layers[l]):
        cu[l,n]=unary_union([a[-1] for a in layers[l] if a[0]==n])
        assert box(.4,.4,35.6,23.6).contains(cu[l,n])
    for (ll,n),(lm,m) in combinations(cu,2):
        if ll==lm==l:
            gap=cu[ll,n].distance(cu[lm,m]);minspace=min(minspace,gap)
            assert gap>.149,(n,m,gap)
for (l,n),g in cu.items():
    if l=='GBL':assert g.geom_type=='Polygon'
    if g.geom_type!='Polygon':
        for piece in g.geoms:assert any(piece.contains(Point(x,y)) for x,y,d,m in viaholes if m==n),n
for a,b in combinations(layers['GTS'],2):assert a[-1].distance(b[-1])>.09
for s in layers['GTO']:
    for p in layers['GTS']:assert s[-1].distance(p[-1])>.15
print('min copper clearance',round(minspace,4),'vias',len(viaholes),'pads',len(pads))
def pos(p):
    return 'X%dY%d'%(round(p[0]*1000000),round((24-p[1])*1000000))
for l,items in layers.items():
    if not items:continue
    aps={}
    for n,k,w,h,pts,g in items:aps.setdefault((k,w,h),10+len(aps))
    s=['G04 A4 EF 36x24*','%FSLAX46Y46*%','%MOMM*%','%LPD*%']
    for (k,w,h),a in aps.items():s.append('%%ADD%d%s,%.5f%s*%%'%(a,k,w,'X%.5f'%h if h else ''))
    s+=['G01*']
    for n,k,w,h,pts,g in items:
        s+=['D%d*'%aps[k,w,h],pos(pts[0])+('D03*' if len(pts)==1 else 'D02*')]
        for p in pts[1:]:s.append(pos(p)+'D01*')
    (P/('EF.'+l)).write_text('\n'.join(s+['M02*','']))
s=['M48','METRIC','T01C0.200','T02C0.300','%','G90']
for i,d in enumerate([.2,.3],1):
    s+=['T0%d'%i]+['X%.3fY%.3f'%(x,24-y) for x,y,z,n in viaholes if z==d]
(P/'EF-PTH.drl').write_text('\n'.join(s+['M30','']))
for name,header,rows in [('BOM-CPL','Ref Value Package X_mm Y_mm angle_side_ccw Layer',bom),('pads','Pin Net X_left Y_from_top',pads)]:
    with (D/(name+'.csv')).open('w') as f:
        w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
s='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 24" font-family="monospace" font-size="0.95"><rect width="36" height="24" fill="#123833"/>'
for l,col in [('GTL','#287564'),('GTS','#e6c38b'),('GTO','#fff')]:
    for n,k,w,h,pts,g in layers[l]:
        s+=f'<polygon fill="{col}" points="'+ ' '.join(f'{x},{y}' for x,y in g.exterior.coords)+'"/>'
for k,v,fp,x,y,a,t in bom:
    s+=f'<text fill="white" x="{x-2.5 if a else x-1}" y="{24-y+.35 if a else 24-y-1}">{k}</text>'
for x,y,m in [(1,2,'IN'),(32,2,'OUT'),(14,4,'A4 / EF'),(14,20,'36 x 24 mm'),(15,7.9,'1')]:s+=f'<text x="{x}" y="{y}" fill="white">{m}</text>'
(D/'layout.svg').write_text(s+'</svg>')
