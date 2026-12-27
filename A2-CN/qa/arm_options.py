"""Unreleased arm alternatives. Constant Poisson ratio. Linear elasticity scales with 1/E."""
from pathlib import Path
import sys,csv
from arms import D,run
import cadquery as cq
import math
folder=D/'alternatives'
folder.mkdir(exist_ok=True)
def make(i,design):
    sign=-1 if i==11 else 1
    def box(a,b,y,t,lo,hi):
        return cq.Workplane().box(b-a,t,hi-lo).translate((sign*(a+b)/2,y,(hi+lo)/2))
    part=cq.importers.importStep(str(next((D/'release/CAD').glob(f'P{i}_*.step'))))
    if design=='thick':
        # 25 mm thick lower section, keeping motor and bearing interfaces free.
        part=part.union(box(98,113,0,68,76,234))
    elif design=='rib':
        part=part.cut(box(93,100,0,62,102,230))
        for side in (-1,1):
            part=part.union(box(88,133,34.5*side,5,76,306))
        # Transverse webs below the hardware. Leave open for cable exit.
        for z in (98,165,230):
            part=part.union(box(93,133,0,64,z,z+4))
    body=part.val()
    assert body.isValid() and len(body.Solids())==1
    mass_scale=body.Volume()/1000
    file=folder/f'STUDY_P{i}_{design}.step'
    if design!='flat':cq.exporters.export(part,str(file))
    return file,mass_scale
def main():
    with (D/'results/arm-options.csv').open('w') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow('part design material E_MPa mass_g size_mm case mean_x_mm peak_ring_mm tilt_mrad extrapolated_axis_mm'.split())
        for i in (11,12):
            for design in ('flat','rib','thick'):
                file,volume=make(i,design)
                if design=='flat':
                    r=list(csv.reader((D/'results/arms.csv').open()))[1:]
                    rows=[[i,float(a[1]),0,0,a[4],*map(float,a[5:])] for a in r if int(a[0])==i and float(a[1])==5]
                else:rows=run(i,5,file)
                for label,E,rho in [('Al',68900,2.7),('PETG-Z',1540,1.28),('PETG-XY',1810,1.28)]:
                    if label=='Al' and design!='flat':continue
                    for a in rows:
                        k=68900/E
                        angle=math.hypot(a[-1],a[-2])*k
                        w.writerow([i,design,label,E,round(rho*volume,1),5,a[4],*[round(x,6) for x in (a[5]*k,a[8]*k,angle,.176*angle)]])
                out.flush()
if __name__=='__main__':main()
