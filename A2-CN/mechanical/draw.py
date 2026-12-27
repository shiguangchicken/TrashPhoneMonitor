"""Project the actual Mi10 STEP layout onto a review sheet. Scale 1 model unit per mm."""
from model import build, out as OUT, cq, D
import ezdxf
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2,gp_Dir,gp_Pnt
from OCP.BRepLib import BRepLib
from ezdxf.enums import TextEntityAlignment as Align
import math
def line(a,b,layer="DIM"):
    m.add_line(a,b,dxfattribs={"layer":layer})
def label(x,y,value,size=5,layer="TITLE",rot=0):
    m.add_text(value,height=size,rotation=rot,dxfattribs={"layer":layer}).set_placement((x,y),align=Align.MIDDLE_CENTER)
def dim(a,b,coord,vertical=False,caption=None):
    x1,y1=a;x2,y2=b
    if vertical:
        start,end=(coord,y1),(coord,y2)
    else:
        start,end=(x1,coord),(x2,coord)
    for p,q in [(a,start),(b,end)]:
        line(p,q)
        line((q[0]-2,q[1]-2),(q[0]+2,q[1]+2))
    line(start,end)
    label((start[0]+end[0])/2-(5 if vertical else 0),(start[1]+end[1])/2+(0 if vertical else 5),
          caption or str(round(abs(y2-y1 if vertical else x2-x1),1)),4.5,"DIM",90 if vertical else 0)
def view(parts,normal,xdir,x,y,scale=1):
    world=cq.Compound.makeCompound([s for _,_,s,_ in parts])
    algo=HLRBRep_Algo()
    algo.Add(world.wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(),gp_Dir(*normal),gp_Dir(*xdir))))
    algo.Update();algo.Hide()
    result=HLRBRep_HLRToShape(algo)
    for comp in (result.VCompound(),result.Rg1LineVCompound(),result.OutLineVCompound()):
        if comp.IsNull(): continue
        BRepLib.BuildCurves3d_s(comp,1e-6)
        for edge in cq.Shape(comp).Edges():
            if edge.Length()<.001: continue
            n=2 if edge.geomType()=="LINE" else min(250,max(6,math.ceil(edge.Length())))
            pts=[(x+p.x*scale,y+p.y*scale) for p in edge.positions([i/(n-1) for i in range(n)])]
            m.add_lwpolyline(pts,dxfattribs={"layer":"OUTLINE"})

details={r.split('|')[0]:r.split('|')[1:] for r in (D/'mechanical/details.txt').read_text().splitlines()}
def sheet(n,parts,notes):
    global doc,m
    doc=ezdxf.new("R2010",setup=True);doc.units=4;m=doc.modelspace()
    for key,col in [('OUTLINE',7),('DIM',4),('TITLE',7),('AXIS',1)]:doc.layers.add(key,color=col)
    b=cq.Compound.makeCompound([s for _,_,s,_ in parts]).BoundingBox()
    u,v,w=b.xlen,b.ylen,b.zlen
    s=min(136/u,136/v,91/v,91/w,3)
    x,y,z=[-(getattr(b,k+'min')+getattr(b,k+'max'))/2 for k in 'xyz']
    pp=[(g,n,p.translate((x,y,z)),q) for g,n,p,q in parts]
    view(pp,(0,-1,0),(1,0,0),103,211,s)
    view(pp,(1,0,0),(0,1,0),310,211,s)
    view(pp,(0,0,1),(1,0,0),103,83,s)
    def dim2(x,y,L,vert=False):
        a=(x,y);b=(x+L*s*(not vert),y+L*s*vert);line(a,b)
        for X,Y in [a,b]:line((X-1,Y-1),(X+1,Y+1))
        label((x+b[0])/2-(4 if vert else 0),(y+b[1])/2+(0 if vert else 4),f'{L:.2f}',3,'DIM',90 if vert else 0)
    dim2(103-u*s/2,151,u);dim2(22,211-w*s/2,w,True);dim2(310-v*s/2,151,v)
    for a,b in [((7,7),(413,7)),((413,7),(413,290)),((413,290),(7,290)),((7,290),(7,7)),((7,268),(413,268)),((7,24),(413,24)),((209,24),(209,140)),((7,140),(413,140))]:line(a,b,'TITLE')
    label(83,279,'TPM   /   A2-CN1    +    '+n,5)
    label(321,279,'MM    /    FRONT  -  RIGHT    /    TOP BELOW',4)
    for i,note in enumerate(notes):label(311,128-i*11,note,3.1,'TITLE' if i else 'AXIS')
    label(210,15,'A2-CN1     /     PROTOTYPE     /     SCALE %.3f     /     USE STEP AND DETAIL NOTES     /     DO NOT SCALE'%s,3.2)
    path=OUT/(n+'.dxf');doc.saveas(path);assert not ezdxf.readfile(path).audit().errors
    print(n,flush=True)
for dev in ('S20FE','Mi10'):
    pp=build(dev)
    for g,n,p,q in pp:
        if not n.startswith('P') or n=='P08_Vnut' or (dev=='Mi10' and n[:3] not in ('P18','P19')):continue
        extra=[]
        if n[:3]=='P18':extra=['Pocket 76.50 x161.80 R7 depth9.90' if dev=='S20FE' else 'Pocket 76.80 x164.60 R7 depth10.46']
        if n[:3]=='P19':extra=['Window 68.50 x152.80 R4' if dev=='S20FE' else 'Window 68.80 x155.60 R4']
        sheet(n,[(g,n,p,q)],details[n[:3]]+extra)
    sheet('A2_'+dev,pp,['ASSEMBLY - '+dev,'Axis Z270 / base bottom Z0 / arm clear 176','Gear centers 60.10 +/-0.04','Check supplier interface prints first','Electrical parts are envelopes','Add guard and restraint before power'])
