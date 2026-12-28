"""A6 R2 interface model, mm. Origin on tilt axis. X across U, Y forward, Z up."""
from pathlib import Path
from math import cos, sin, radians
import cadquery as cq
import ezdxf

OUT = Path(__file__).parent
# Product dimensions. The split at the pivot and its fore/aft position are estimates.
TOTAL, BASE, AXIS = 135, 71, 15
TOP = TOTAL - BASE - AXIS
PITCH, WIDTH, DEPTH = 14, 56, 25
LENGTH, RISE = 50, 40
POINTS = [(-PITCH/2, 0), (PITCH/2, 0)]
PHONES = {"Mi10": (74.8,8.96,162.6), "S20FE": (74.5,8.4,159.8)}

def box(w,d,h,x,y,z):
    return cq.Workplane("XY").box(w,d,h).translate((x,y,z))

def plate():
    # 50x50x3 angle. Ignore extrusion fillets.
    foot = box(LENGTH,50,3,0,5,1.5)
    wall = box(LENGTH,3,50,0,28.5,25)
    holes = cq.Workplane("XY").pushPoints(POINTS).circle(1.7).extrude(5)
    bore = cq.Workplane("XZ").center(0,RISE).circle(3.4).extrude(-40)
    return foot.union(wall).cut(holes).cut(bore)

def marking_views(part):
    # Project the two outside faces of the actual part, no developed sheet.
    for tag,side in [("foot","<Z"),("wall",">Y")]:
        wires = part.faces(side).wires()
        if tag == "wall":
            wires = wires.translate((0,-30,0)).rotate((0,0,0),(1,0,0),-90)
        dxf = str(OUT / ("mark-"+tag+".dxf"))
        cq.exporters.exportDXF(cq.Workplane("XY").newObject(wires.vals()),dxf)
        doc = ezdxf.readfile(dxf)
        assert doc.units == ezdxf.units.MM
        circles = sorted((round(e.dxf.center.x,4),round(e.dxf.center.y,4),round(e.dxf.radius*2,4))
                         for e in doc.modelspace().query("CIRCLE"))
        expected = [(x,y,3.4) for x,y in POINTS] if tag=="foot" else [(0,RISE,6.8)]
        assert circles == expected, circles
        print(tag, circles)

def mockup(part,phone):
    ass = cq.Assembly(name="A6_R2_"+phone)
    moving, fixed = [], []
    def add(shape,name,rgb,tilts=False):
        ass.add(shape,name=name,color=cq.Color(*rgb))
        (moving if tilts else fixed).append(shape.val())
    steel,green = (.25,.31,.39),(.04,.67,.51)
    # Approximate envelopes. Bottom posts represent mounting axes only.
    posts = [(x,y) for x in (-35,35) for y in (-35,35)]
    disk = cq.Workplane("XY").circle(60).extrude(-14)
    disk = disk.cut(cq.Workplane("XY").pushPoints(posts).circle(2).extrude(-14))
    add(disk.translate((0,0,-AXIS)),"disk_reference",steel)
    for i,(x,y) in enumerate(posts):
        leg = cq.Workplane("XY").circle(3.5).circle(2).extrude( BASE-14)
        add(leg.translate((x,y,-AXIS-BASE)),"post_"+str(i),(.84,.60,.25))
    add(box(22,42,49,0,0,-AXIS-14-24.5),"pan_servo",steel)
    add(box(44,54,20,0,-9,0),"tilt_servo",(.68,.25,.45))
    add(box(40,36,AXIS-10,0,0,-(AXIS+10)/2),"seat",steel)
    u = box(WIDTH,DEPTH,2,0,0,TOP-1)
    for s in [-1,1]:
        arm = (cq.Workplane("YZ").moveTo(-DEPTH/2,TOP).lineTo(-DEPTH/2,0)
               .threePointArc((0,-DEPTH/2),(DEPTH/2,0)).lineTo(DEPTH/2,TOP)
               .close().extrude(2).translate((s*(WIDTH/2-1)-1,0,0)))
        u = u.union(arm)
    u = u.cut(cq.Workplane("XY").pushPoints(POINTS).circle(1.5).extrude(TOP+1))
    add(u,"inverted_U",steel,True)
    add(part.translate((0,0,TOP)),"P01",green,True)
    w,d,h = PHONES[phone]
    z = TOP+RISE
    add(box(w,12,24,0,36,z),"clamp_back",(.13,.49,.41),True)
    for s in [-1,1]:
        add(box(4,21,24,s*(w/2+2),40.5,z),"jaw"+str(s),green,True)
    add(box(w,d,h,0,42+d/2,z),phone,(.21,.37,.59),True)
    add(box(12,d,16,0,42+d/2,z+h/2+8),"USB",(.91,.56,.12),True)
    name = str(OUT / ("A6-envelope.step" if phone=="Mi10" else "A6-S20FE.step"))
    ass.export(name)
    items = cq.importers.importStep(name).solids().vals()
    assert len(items)==len(moving)+len(fixed) and all(p.isValid() for p in items)
    for i,p in enumerate(items):
        for q in items[i+1:]:
            assert p.intersect(q).Volume()<1e-5
    # Only relative motion is between these two groups.
    for angle in range(-15,16):
        for p in moving:
            obj = p.rotate((0,0,0),(1,0,0),-angle)
            for q in fixed:
                a,b = obj.BoundingBox(),q.BoundingBox()
                if a.zmin>b.zmax or a.xmin>b.xmax or a.xmax<b.xmin or a.ymin>b.ymax:
                    continue
                assert obj.intersect(q).Volume()<1e-5, (phone,angle)
        gap = AXIS+(z-h/2)*cos(radians(angle))-(42+d)*sin(radians(angle))
        if angle in [10,15]:
            print(phone, angle, round(gap,3))
            assert gap>5
    print(phone,len(items),"solids, 31 poses passed")

if __name__ == "__main__":
    part = plate()
    step = str(OUT/"P01-angle.step")
    cq.exporters.export(part,step)
    copy = cq.importers.importStep(step).val()
    assert copy.isValid() and abs(copy.Volume()-part.val().Volume())<1e-4
    marking_views(part)
    print("P01 aluminium %.2f g" % (copy.Volume()*.0027))
    for phone in PHONES:
        mockup(part,phone)
