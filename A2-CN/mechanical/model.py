"""A2-CN1, mm. Global coordinates for assembly and individual neutral files."""
from pathlib import Path
import cadquery as cq, math, csv, itertools
D=Path(__file__).resolve().parents[1]
out=D/'release'/'CAD'
out.mkdir(exist_ok=True,parents=True)
Z=270
def box(x,y,z,w,d,h,r=0):
    p=cq.Workplane().box(w,d,h)
    if r:p=p.edges('|Y').fillet(r)
    return p.translate((x,y,z))
def rod(r,a,b,x=0,y=0,axis='z',ri=0):
    p=cq.Workplane().circle(r)
    if ri:p=p.circle(ri)
    p=p.extrude(b-a)
    if axis=='x':return p.rotate((0,0,0),(0,1,0),90).translate((a,x,y))
    if axis=='y':return p.rotate((0,0,0),(1,0,0),-90).translate((x,a,y))
    return p.translate((x,y,a))
def horiz(r,a,b,ri=0):return rod(r,a,b,0,Z,'x',ri)
def circle(r,n=4,a=45):
    for i in range(n):
        t=math.radians(a+i*360/n)
        yield r*math.cos(t),r*math.sin(t)
def build(dev):
    parts=[]
    def add(g,n,p,qty=1):
        s=p.val()
        assert s.isValid() and len(s.Solids())==1,n
        parts.append((g,n,s,qty))
    def fixed(n,p,q=1):add(0,n,p,q)
    def pan(n,p,q=1):add(1,n,p,q)
    def tilt(n,p,q=1):add(2,n,p,q)
    base=rod(120,0,8,ri=19)
    tower=rod(31,8,49,ri=18).cut(rod(21,7,15)).cut(rod(21,42,50))
    sun=rod(50,49,59,ri=19)
    for x,y in circle(26):
        base=base.cut(rod(2.25,-1,9,x,y)).cut(rod(4,-1,4.5,x,y))
        tower=tower.cut(rod(1.65,7,22,x,y)).cut(rod(1.65,35,50,x,y))
        sun=sun.cut(rod(2.25,48,60,x,y)).cut(rod(4,54.5,60,x,y))
    # Fixed capsule support below the base. 3 radial, non-metallic pads.
    cup=rod(29,-5,0,ri=11.15).union(rod(17,-17,-5,ri=11.15))
    for x,y in circle(24,a=0):
        cup=cup.cut(rod(1.7,-6,1,x,y))
        base=base.cut(rod(1.25,-1,7,x,y))
    for a in [0,120,240]:
        cup=cup.cut(rod(1.25,10,19,0,-11,'x').rotate((0,0,0),(0,0,1),a))
    fixed('P03_Hsocket',cup)
    fixed('B_Hslip',rod(11,-17,23))
    guard=rod(117,8,65,ri=114)
    for x,y in circle(115.5,6,0):
        # Local thick bosses for the M3 base screws
        guard=guard.union(rod(6,8,24,x*.95,y*.95)).cut(rod(1.25,7,21,x*.95,y*.95))
        base=base.cut(rod(1.7,-1,9,x*.95,y*.95))
    fixed('P04_guard',guard)
    for i,(x,y) in enumerate(circle(97)):
        base=base.cut(rod(2.25,-1,9,x,y)).cut(rod(4,3.5,9,x,y))
        fixed('B_foot'+str(i),rod(14,-36,0,x,y,ri=2))
    fixed('P01_base',base); fixed('P02_tower',tower); fixed('P05_sun100',sun)
    fixed('B_Hlower',rod(21,8,15,ri=15));fixed('B_Hupper',rod(21,42,49,ri=15))
    pan('P06_spacer',rod(16.2,15,42,ri=15.05))
    # Under-cut threads, shaft shoulders and lock rings specified on detail sheet.
    hub=rod(15,2,49,ri=12).union(rod(16.2,49,61,ri=12)).union(rod(31,61,68,ri=12))
    plate=rod(121,68,76,ri=14)
    for x,y in circle(24):
        hub=hub.cut(rod(1.65,60,69,x,y))
        plate=plate.cut(rod(2.25,67,77,x,y)).cut(rod(4,71.5,77,x,y))
    pan('P07_Hspindle',hub)
    def nut():
        p=rod(18,0,6,ri=15).cut(rod(19,-1,.4,ri=16.2)).cut(rod(19,5.6,7,ri=16.2))
        for x,y in circle(17.5):
            p=p.cut(rod(1.25,-1,7,x,y))
        return p
    pan('P08_Hnut',nut().translate((0,0,2)),2)
    yy=60.10
    plate=plate.cut(rod(11.5,67,77,0,yy))
    for x,y in itertools.product([-15.5,15.5],repeat=2):
        plate=plate.cut(rod(1.7,67,77,x,y+yy)).cut(rod(3.1,67,71.4,x,y+yy))
    pan('B_Hmotor',box(0,yy,99.5,42.4,42.4,47).union(rod(2.5,54,76,0,yy)).union(rod(11,74,76,0,yy)))
    # pinion turns relative to carrier. assembly shows pitch cylinders.
    pin=rod(10,49,59,0,yy,ri=2.5).union(rod(7.5,59,72,0,yy,ri=2.5))
    pin=pin.cut(rod(1.25,1,9,yy,63,'x'))
    pan('P09_pinion20',pin)
    for side in [-1,1]:
        x=side*93
        arm=box(x,0,191,10,68,230)
        for y in (-23,0,23):
            arm=arm.cut(rod(1.65,75,94,x,y))
            plate=plate.cut(rod(2.25,67,77,x,y)).cut(rod(4,67,72.5,x,y))
        if side<0:
            arm=arm.cut(horiz(11.4,-99,-87))
            for y,z in itertools.product([-15.5,15.5],repeat=2):
                arm=arm.cut(rod(1.7,-99,-87,y,z+Z,'x')).cut(rod(3.1,-91.4,-87,y,z+Z,'x'))
            pan('P11_Larm',arm)
        else:
            arm=arm.cut(horiz(19,87,99)).cut(horiz(21,87,95))
            cover=horiz(31,103,108,11.15).union(horiz(17,108,120,11.15))
            for a in (0,120,240):
                cover=cover.cut(rod(1.25,10,19,114,Z,'y').rotate((0,0,Z),(1,0,Z),a))
            for j,(y,z) in enumerate(circle(26)):
                cover=cover.cut(rod(1.7,102,109,y,z+Z,'x'))
                arm=arm.cut(rod(1.25,87,99,y,z+Z,'x'))
                pan('B_standoff'+str(j),rod(3,98,103,y,z+Z,'x',1.7))
            pan('P12_Rarm',arm)
            pan('P13_Vsocket',cover)
            pan('B_Vslip',horiz(11,80,120))
    # Controller tray and independent harness restraints
    for x,y in itertools.product([-62,62],[-85,-23]):
        plate=plate.cut(rod(1.25,67,77,x,y))
    pan('P10_deck',plate)
    board=box(0,-54,83,135,76,2)
    for x,y in itertools.product([-62,62],[-85,-23]):
        board=board.cut(rod(1.7,81,85,x,y))
    pan('P21_board',board)
    pan('B_board',box(0,-54,109,135,76,50))
    pan('B_Vmotor',box(-121.5,0,Z,47,42.4,42.4).union(horiz(11,-98,-96)).union(horiz(2.5,-98,-76)))
    # Total rear allowance: brake, rear shaft, fasteners and adapter.
    pan('B_Vbrake',box(-162.5,0,Z,35,42.4,42.4))
    pan('B_Vbearing',horiz(21,88,95,15))
    tilt('P08_Vnut',nut().rotate((0,0,0),(0,1,0),90).translate((95,0,Z)))
    vh=horiz(24,64,70,12).union(horiz(16.2,70,88,12)).union(horiz(15,88,101,12))
    lh=horiz(24,-70,-64,2.5).union(horiz(10,-86,-70,2.5)).cut(rod(1.65,0,12,-80,Z,'y'))
    for side in (-1,1):
        cheek=box(59*side,0,Z,10,44,64)
        if side>0:cheek=cheek.cut(horiz(12,53,65)).cut(box(59,14,Z,12,24,12))
        for y,z in itertools.product([-12,12],[-15,15]):
            if side>0:
                vh=vh.cut(rod(1.7,63,71,y,Z+z,'x'))
                cheek=cheek.cut(rod(1.25,53,65,y,Z+z,'x'))
            else:
                lh=lh.cut(rod(1.7,-71,-63,y,Z+z,'x'))
                cheek=cheek.cut(rod(1.25,-65,-53,y,Z+z,'x'))
        for z in [-26,26]:
            cheek=cheek.cut(rod(1.7,side*59-6,side*59+6,-10,Z+z,'x'))
        tilt('P14_Lcheek' if side<0 else 'P15_Rcheek',cheek)
    tilt('P16_Vdrive',lh);tilt('P17_Vjournal',vh)
    W,L,T={'S20FE':(74.5,159.8,8.4),'Mi10':(74.8,162.6,8.96)}[dev]
    # Solid-backed pocket, independent end stops. Phone camera looks toward -Y.
    seat=-6
    f=seat-T-1.5
    tray=box(0,f/2,Z,108,-f,198,6).cut(box(0,(f+seat-1)/2,Z,W+2,seat-f+1,L+2,7))
    tray=tray.cut(box(0,-11,Z-93,32,24,28))
    for side in [-1,1]:
        for z in [-26,26]:
            tray=tray.cut(rod(1.25,49*side-6,49*side+6,-10,Z+z,'x'))
        # relief at both side keys. retain outer structural wall
        tray=tray.cut(box(39*side,-13,Z+38,7,20,63))
    mask=box(0,f-2,Z,108,4,198,6).cut(box(0,f-2,Z,W-6,6,L-7,4))
    mask=mask.cut(box(0,f-2,Z-93,32,6,34))
    for x,z in itertools.product([-47,47],[-88,-50,0,50,88]):
        tray=tray.cut(rod(1.25,f-1,f+10,x,Z+z,'y'))
        mask=mask.cut(rod(1.7,f-5,f+1,x,Z+z,'y'))
    for x,z in itertools.product([-32,32],[-35,35]):
        tray=tray.cut(rod(1.25,-5,1,x,Z+z,'y'))
    tilt('P18_'+dev,tray);tilt('P19_'+dev,mask)
    tilt('B_device',box(0,seat-.75-T/2,Z,W,T,L,8))
    carrier=box(0,1,Z,76,2,84,3)
    for x,z in itertools.product([-32,32],[-35,35]):
        carrier=carrier.cut(rod(1.65,-1,3,x,Z+z,'y'))
    for x,z in itertools.product([-32,32],[-20,0,20]):
        carrier=carrier.cut(box(x,1,Z+z,3,4,6))
    tilt('P20_powerback',carrier)
    tilt('B_USB',box(0,24,Z,58,44,76))
    tilt('B_elbow',box(0,-12,Z-L/2-10,24,12,20))
    return parts
if __name__=='__main__':
    for dev in ['S20FE','Mi10']:
        p=build(dev); a=cq.Assembly(name='A2_'+dev)
        print('parts',len(p),flush=True)
        for g,n,s,q in p:
            c=[(.33,.39,.45),(.66,.75,.79),(.93,.83,.60)][g] if n.startswith('P') else (.13,.18,.23)
            a.add(s,name=n,color=cq.Color(*c))
            if n.startswith('P') and n!='P08_Vnut' and (dev=='S20FE' or n.startswith(('P18','P19'))):
                cq.exporters.export(s,str(out/(n+'.step')))
        a.export(str(out/('A2_'+dev+'.step')))
        bodies=cq.importers.importStep(str(out/('A2_'+dev+'.step'))).solids().vals()
        assert len(bodies)==len(p) and all(s.isValid() for s in bodies)
        with (D/'results'/(dev+'.csv')).open('w') as f:
            wr=csv.writer(f,lineterminator='\n');wr.writerow(['a','b','mm3'])
            bb=[s.BoundingBox() for g,n,s,q in p]
            for i,(g,n,s,q) in enumerate(p):
                for j,(h,m,t,r) in enumerate(p[:i]):
                    if any(getattr(bb[i],k+'max')-getattr(bb[j],k+'min')<1e-5 or getattr(bb[j],k+'max')-getattr(bb[i],k+'min')<1e-5 for k in 'xyz'):continue
                    v=s.intersect(t).Volume()
                    assert v<1e-5,(n,m,v)
                    wr.writerow([n,m,round(v,6)])
