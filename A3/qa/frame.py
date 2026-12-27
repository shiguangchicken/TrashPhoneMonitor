"""Idealized shaft, extrusion compliance and tabletop stability screens. Not joint proof."""
import csv,itertools,math
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'results'
with (D/'frame.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('post_I_mm4 posts lateral_N tube_tip_N post_tip_mm shaft_bending_mm shaft_stress_MPa'.split())
    I=math.pi*(12**4-8**4)/64
    for i,n,p,b in itertools.product([4500,6500,8500],[1,2],[5,10,20],[10,30,50]):
        w.writerow([i,n,p,b,p*220**3/(3*n*68900*i),b*120**3/(3*193000*I),b*120*6/I])
with (D/'tip.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('kg cg_offset_mm load_height_mm push_N static_tip_margin'.split())
    for m,x,h,p in itertools.product([4,6,8],[0,30,50],[400,500],[5,10,20]):
        w.writerow([m,x,h,p,m*9.81*(110-x)/(p*h)])
