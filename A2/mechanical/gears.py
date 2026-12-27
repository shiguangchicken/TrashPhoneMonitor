"""Analytic involute reference DXFs. Cutter root transitions are the hob maker's responsibility."""
from pathlib import Path
from math import *
import csv
import shapely as sh
from shapely.affinity import rotate, translate
import ezdxf
D=Path(__file__).resolve().parents[1]
alpha=radians(20)
def outline(z):
    rp=z/2; rb=rp*cos(alpha); rf=rp-1.25; ra=rp+1
    def half(r):
        a=acos(min(1,rb/r))
        return pi/(2*z)+tan(alpha)-alpha-(tan(a)-a)
    pts=[]
    for i in range(z):
        angle=i*2*pi/z
        def add(r,offset):pts.append((r*cos(angle+offset),r*sin(angle+offset)))
        radii=[max(rb,rf)+(ra-max(rb,rf))*j/24 for j in range(25)]
        if rf<rb:add(rf,-half(rb))
        for r in radii:add(r,-half(r))
        for j in range(1,6):add(ra,half(ra)*(j/3-1))
        for r in reversed(radii):add(r,half(r))
        if rf<rb:add(rf,half(rb))
        for j in range(1,6):add(rf,half(rf)+(2*pi/z-2*half(rf))*j/6)
    doc=ezdxf.new('R2010');doc.units=4
    doc.modelspace().add_lwpolyline(pts,close=True)
    doc.modelspace().add_circle((0,0),19 if z==100 else 2.5)
    doc.saveas(D/'release'/'CAD'/f'REF_m1_Z{z}.dxf')
    p=sh.Polygon(pts);assert p.is_valid
    return p
sun,pin=outline(100),outline(20)
# One tooth period. Freeze the carrier, rotate sun -theta and pinion +5theta.
with (D/'results'/'gears.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['axis_mm','contact_ratio','backlash_est_mm','samples','max_area_mm2'])
    for dist in [60.06,60.1,60.14]:
        a=acos(60*cos(alpha)/dist)
        cr=(sum(sqrt((r+1)**2-(r*cos(alpha))**2) for r in [10,50])-dist*sin(a))/(pi*cos(alpha))
        area=0
        for i in range(361):
            t=i*.01
            left=rotate(sun,-t,origin=(0,0))
            right=translate(rotate(pin,9+5*t,origin=(0,0)),dist,0)
            area=max(area,left.intersection(right).area)
        print(dist,cr,area);assert area<1e-7 and cr>1.3
        w.writerow([dist,round(cr,4),round(2*(dist-60)*tan(alpha),4),361,area])
