"""A3 DIY. Dimensions in mm. Solid models of made parts and fit envelopes of bought parts."""
from pathlib import Path
from math import *
import cadquery as cq, ezdxf,csv
D=Path(__file__).resolve().parents[1]
OUT=D/'release'
T=131.5
Z=T+220
def center(L):
    d=40/pi
    c=(L-80)/2
    for _ in range(8):c=sqrt(((L-80-2*d*asin(d/c))/2)**2+d*d)
    return c
CH,CV=center(260),center(400)
def box(x,y,z,w,h,d):
    return cq.Workplane().box(w,h,d).val().translate((x,y,z))
def tube(a,b,r,hole=0):
    w=cq.Workplane().circle(r)
    if hole:w=w.circle(hole)
    return w.extrude(b-a).val().translate((0,0,a))
def along(s):
    return s.rotate((0,0,0),(0,1,0),90)
def cut(s,x,y,d,dy=0):
    wp=cq.Workplane().center(x,y)
    tool=(wp.slot2D(d+dy,d,90) if dy else wp.circle(d/2)).extrude(80,both=True).val()
    return s.cut(tool)
def four(u,v):return [(x,y) for x in [-u,u] for y in [-v,v]]
def motor(y):
    return [(0,y,24,8)]+[(x,y+v,3.6,8) for x,v in four(15.5,15.5)]
base=[(0,0,14),(-18,0,5.6),(18,0,5.6)]+[(x,y,6.7) for x,y in four(130,110)]
bearing=[(0,0,26),(-24,0,6.7),(24,0,6.7)]
links=[(x,y,6.7) for x,y in four(45,38)]
deck=bearing+links+motor(CH)+[(x,y,5.6) for x,y in four(99,50)]+[(x,y-74,3.6) for x,y in four(62,31)]
arm=[(x,y,5.6) for x in [-50,50] for y in [18,110,200,228]]+[(x,y+220,d) for x,y,d in bearing]
plates={
 'P01_base':(300,260,12,-130,base),
 'P02_lower':(120,110,6,-55,bearing+links),
 'P03_deck':(260,250,6,-125,deck),
 'P04_left':(120,240,6,0,arm+motor(220-CV)),
 'P05_right':(120,240,6,0,arm+[(u,220,4.6) for u in [-39,39]])}
def panel(name,write=False):
    w,h,t,b,holes=plates[name]
    s=box(0,b+h/2,t/2,w,h,t)
    for hole in holes:s=cut(s,*hole)
    if write:
        doc=ezdxf.new('R2010');doc.units=4;m=doc.modelspace()
        m.add_lwpolyline([(-w/2,b),(w/2,b),(w/2,b+h),(-w/2,b+h)],close=True)
        for x,y,d,*slot in holes:
            r=d/2
            if not slot:m.add_circle((x,y),r)
            else:
                l=slot[0]/2
                m.add_lwpolyline([(x-r,y-l,1),(x+r,y-l,0),(x+r,y+l,1),(x-r,y+l,0)],format='xyb',close=True)
        doc.saveas(OUT/'DXF'/(name+'.dxf'))
    return s
def upright(s,x):
    return s.rotate((0,0,0),(1,1,1),120).translate((x,0,T))
def bracket(shf=False):
    # footprint approximation, long axis local X
    l,p,w,b,h,r,d=(47,18,25,7,13,14,5.6) if shf else (63,24,34,5.5,11.5,19,7)
    s=box(0,0,b/2,l,w,b).fuse(tube(0,h,r))
    if not shf:s=s.fuse(tube(h,16,10))
    for x in [-p,p]:s=cut(s,x,0,d)
    return cut(s,0,0,12).clean()
def tray(lid):
    # model flat on XY bed, then rotate up. Bed z=0 at back y=4 or outer cover
    if not lid:
        s=box(0,0,2,96,178,4)
        for a in [-1,1]:s=s.cut(box(45*a,0,2,10,56,8))
        for a in [-1,1]:
            for v in [-73,73]:
                s=s.fuse(box(a*43.5,v,10,9,30,12))
            for v in [-33,33]:
                s=s.fuse(box(a*47,v,-2,22,8,12))
            s=s.fuse(box(a*54,0,2,8,73,4))
            s=s.fuse(box(a*37.5,0,-5,4,168,10))
            s=s.fuse(box(a*54,0,5,8,56,22))
            s=s.cut(along(tube(-62,-49,6.6) if a<0 else tube(49,62,6.6)).translate((0,0,4)))
            for v in [-18,18]:
                s=s.cut(along(tube(-62,-49,2.8) if a<0 else tube(49,62,2.8)).translate((0,v,4)))
        for v in [-85.75,85.75]:
            s=s.fuse(box(0,v,10,94,6.5,12))
        s=s.cut(box(0,0,6,35,100,20))
        for u,v in four(32,26):
            s=s.cut(box(u,v,2,3.5,8,10))
    else:
        s=box(0,0,1.75,96,178,3.5).cut(box(0,0,2,69,156,10))
        s=s.cut(box(0,60,2,76,44,10))
    s=s.cut(box(0,-86,6,34,22,30))
    for u,v in four(43.5,72):
        s=cut(s,u,v,3.5)
    return s.clean()
def holder(h):
    # C clamps, retain stator only, slot on +Y
    if h:
        s=tube(-15,0,12,6.15).fuse(tube(0,3,14,5),tube(3,25,14,11.25))
    else:
        s=box(0,0,2.5,92,20,5).fuse(tube(0,5,14)).cut(tube(-1,6,10))
        for u in [-39,39]:s=cut(s,u,0,4.6)
        s=s.fuse(tube(5,27,14,11.25))
    return s.cut(box(0,9,5,2,16,60)).clean()
def printparts():
    return {'T01_tray':tray(False),'T02_lid':tray(True),'T03_Hclip':holder(True),'T04_Vclip':holder(False)}
def belt(C):
    r,R=20/pi,60/pi
    a=asin((R-r)/C)
    def loop(b):
        X,Y=(R+b)*cos(a),(R+b)*sin(a)
        u,v=(r+b)*cos(a),C+(r+b)*sin(a)
        return cq.Workplane().moveTo(X,Y).lineTo(u,v).threePointArc((0,C+r+b),(-u,v)).lineTo(-X,Y).threePointArc((0,-R-b),(X,Y)).close().extrude(3,both=True).val()
    return loop(1.1).cut(loop(0))
def pulley(big):
    r,h,f,b=(60/pi,6,22,14) if big else (20/pi,2.5,9.5,8)
    s=tube(-4,4,r,h).fuse(tube(-5,-4,f,h),tube(4,5,f,h),tube(-11,-5,b,h))
    return s.clean()
def flip(s):return s.rotate((0,0,0),(1,0,0),180)
def build(phone='Mi10'):
    out=[]
    def add(g,n,s,x=0,y=0,z=0):out.append((g,n,s.translate((x,y,z)),0))
    add(0,'P01_base',panel('P01_base'))
    for i,(x,y) in enumerate(four(130,110)):add(0,'foot'+str(i),tube(-40,0,9),x,y)
    add(0,'SHF_base_upper',bracket(True),z=12)
    add(0,'SHF_base_lower',flip(bracket(True)))
    add(0,'H_tube',tube(-15,165,6,4))
    add(0,'H_stop',tube(32,42,12,6))
    add(0,'H_shim',tube(42,43.5,8,6))
    add(1,'KFL_bottom',flip(bracket()),z=59.5)
    add(1,'P02_lower',panel('P02_lower'),z=59.5)
    for i,(x,y) in enumerate(four(45,38)):add(1,'link'+str(i),tube(65.5,125.5,6),x,y)
    add(1,'P03_deck',panel('P03_deck'),z=T-6)
    add(1,'KFL_top',bracket(),z=T)
    add(0,'H_60T',pulley(True),z=T-16)
    add(1,'H_belt',belt(CH),z=T-16)
    add(1,'H_20T',flip(pulley(False)),y=CH,z=T-16)
    add(1,'MH',box(0,CH,T+23.5,42.4,42.4,47))
    add(1,'MH_shaft',tube(-22,0,2.5),y=CH,z=T)
    add(0,'T03_Hclip',holder(True),z=165)
    add(0,'B_Hslip',tube(168,208,11))
    add(1,'B_board',box(0,-74,T+33,135,76,50))
    for i,(x,y) in enumerate(four(99,50)):add(1,'2020_'+str(i),box(x,y,T+120,20,20,240))
    for side,x in [('left',-115),('right',109)]:
        add(1,'P04_left' if x<0 else 'P05_right',upright(panel('P04_left' if x<0 else 'P05_right'),x))
        k=bracket().rotate((0,0,0),(0,0,1),90)
        add(1,'KFL_'+side,along(k if x<0 else flip(k)),-109 if x<0 else 109,0,Z)
        add(2,'SHF_'+side,along(flip(bracket(True)) if x<0 else bracket(True)),-58 if x<0 else 58,0,Z)
    add(2,'V_drive',along(tube(-142,-52,6)),z=Z)
    add(2,'V_tube',along(tube(52,132,6,4)),z=Z)
    add(2,'V_stop',along(tube(118,128,12,6)),z=Z)
    add(2,'V_60T',along(pulley(True)),-125,0,Z)
    add(1,'V_20T',along(flip(pulley(False))),-125,0,Z-CV)
    add(1,'V_belt',belt(CV).rotate((0,0,0),(1,0,0),-90).rotate((0,0,0),(0,0,1),-90),-125,0,Z)
    add(1,'MV_BK',box(-68,0,Z-CV,82,42.4,42.4))
    add(1,'MV_shaft',along(tube(-131,-109,2.5)),z=Z-CV)
    for y in [-39,39]:add(1,'V_post'+str(y),along(tube(115,145,4)),y=y,z=Z)
    add(1,'T04_Vclip',upright(holder(False),145),z=220)
    add(1,'B_Vslip',along(tube(150,190,11)),z=Z)
    add(2,'T01_tray',tray(False).rotate((0,0,0),(1,0,0),90),0,4,Z)
    add(2,'T02_lid',tray(True).rotate((0,0,0),(1,0,0),90),0,-12,Z)
    w,l,d=(74.8,162.6,8.96) if phone=='Mi10' else (74.5,159.8,8.4)
    add(2,'B_device',box(0,-1-d/2,Z,w,d,l))
    add(2,'B_elbow',box(0,-6,Z-l/2-10,24,12,20))
    add(2,'B_USB',box(0,27,Z,58,44,76))
    return out
if __name__=='__main__':
    with (D/'docs/孔位.csv').open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow('件号 板宽 板高 板厚 下边坐标 孔序 横坐标 纵坐标 孔径或槽宽 槽纵向总长'.split())
        for n,(a,b,t,y,holes) in plates.items():
            s=panel(n,True);s.exportStep(str(OUT/'CAD'/(n+'.step')))
            for j,(x,v,d,*l) in enumerate(holes,1):w.writerow([n,a,b,t,y,j,x,round(v,4),d,d+l[0] if l else ''])
    for n,s in printparts().items():
        assert s.isValid() and len(s.Solids())==1,n
        print(n,s.Volume()/1000)
        s.exportStep(str(OUT/'CAD'/(n+'.step')))
        s.exportStl(str(OUT/'PRINT'/(n+'.stl')),tolerance=.03,angularTolerance=.12)
    for phone in ['Mi10','S20FE']:
        parts=build(phone);print(phone,len(parts),CH,CV,flush=True)
        ass=cq.Assembly()
        for g,n,s,_ in parts:ass.add(s,name=n)
        ass.export(str(OUT/'CAD'/('A3_'+phone+'.step')))
        with (D/('results/'+phone+'.csv')).open('w') as f:
            w=csv.writer(f);w.writerow(['part','other','mm3'])
            for i,(_,n,s,_) in enumerate(parts):
                a=s.BoundingBox()
                for _,m,u,_ in parts[:i]:
                    b=u.BoundingBox()
                    if any(min(getattr(a,k+'max'),getattr(b,k+'max'))<=max(getattr(a,k+'min'),getattr(b,k+'min'))+1e-5 for k in 'xyz'):continue
                    v=s.intersect(u).Volume();w.writerow([n,m,round(v,5)])
                    if v>1e-5:print('CLASH',n,m,v,flush=True)
