"""Project the actual Mi10 STEP layout onto a review sheet. Scale 1 model unit per mm."""
from layout import build,OUT,cq
import ezdxf
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2,gp_Dir,gp_Pnt
from OCP.BRepLib import BRepLib
from ezdxf.enums import TextEntityAlignment as Align
import math
doc=ezdxf.new("R2010",setup=True)
doc.units=4
m=doc.modelspace()
for name,color in [('OUTLINE',7),('DIM',4),('TITLE',7),('AXIS',1)]:
    doc.layers.add(name,color=color)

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

parts=build('Mi10')
view(parts,(0,-1,0),(1,0,0),157,295)
view(parts,(1,0,0),(0,1,0),408,295)
view(parts,(0,0,1),(1,0,0),157,121)
power=[p for p in parts if p[1].startswith(('lead_in','plug_in','inlet','PD_sink','feed_','pad_','ring_','brush_','pickup_','post_','bus','source_','short_lead','elbow','phone_USB'))]
view(power,(-1,-2,1.6),(2,-1,0),450,70,.93)
dim((74,315),(240,315),278,caption="D166")
dim((104,462),(210,462),572,caption="106 CLEAR")
dim((237,471),(240,295),270,True)
dim((238,357),(240,295),253,True)
dim((412,556.3),(491,295),586,True,caption="261.3 REF")
line((63,471),(242,471),'AXIS');line((300,471),(538,471),'AXIS')
line((157,285),(157,562),'AXIS')
m.add_circle((408,471),94.34,dxfattribs={"layer":"AXIS"})
label(96,260,"FRONT    /    Mi 10",5)
label(432,274,"RIGHT    /    R94.34 SWEEP BOUND",5)
label(157,24,"TOP    /    KEEP D260 CLEAR",5)
label(438,24,"POWER PATH   /   H + V ROTARY CONTACTS   /   NTS",5)
for a,b in [((10,10),(620,10)),((10,10),(10,635)),((620,10),(620,635)),((10,635),(620,635)),((10,593),(620,593))]:line(a,b,"TITLE")
label(158,615,"TPM   /   PORTRAIT   /   360 x 360",9)
label(468,621,"A1    /    LAYOUT ONLY    /    mm",6)
label(468,605,"NOT FOR FABRICATION",6,"AXIS")
out=OUT/"A1_layout.dxf"
doc.saveas(out)
audit=ezdxf.readfile(out).audit()
assert not audit.errors
print("entities",len(m))
from ezdxf.addons.drawing import matplotlib as mp
from ezdxf.addons.drawing.config import Configuration,BackgroundPolicy, ColorPolicy
mp.qsave(doc.modelspace(),str(OUT/'A1_layout.png'),dpi=240,config=Configuration(background_policy=BackgroundPolicy.WHITE,color_policy=ColorPolicy.BLACK))
