"""Verify idealized annular coverage (all angles) on the two power joints."""
from layout import build,OUT,Z
from math import hypot
import csv
parts={n:(g,s) for g,n,s,c in build('max')}
rows=[]
for axis in 'HV':
    for pole in ('plus','return'):
        rg,ring=parts['ring_'+axis+'_'+pole]
        radii=sorted(set(round(e.radius(),6) for e in ring.Edges() if e.geomType()=='CIRCLE'))
        lo,hi=radii
        rc=ring.Center()
        horizontal=axis=='H'
        assert abs(rc.y)<1e-5 and abs(rc.x if horizontal else rc.z-Z)<1e-5
        height=ring.BoundingBox().zlen if horizontal else ring.BoundingBox().xlen
        from math import pi
        assert abs(ring.Volume()-pi*(hi**2-lo**2)*height)<1e-4
        for sign in (-1,1):
            bg,brush=parts['brush_'+axis+'_'+pole+str(sign)]
            assert (rg,bg)==((0,1) if horizontal else (2,1))
            assert ring.distance(brush)<1e-6
            center=brush.Center()
            d=hypot(center.y,center.x if horizontal else center.z-Z)
            r=next(e.radius() for e in brush.Edges() if e.geomType()=='CIRCLE')
            margin=min(d-r-lo,hi-d-r)
            assert margin>0
            rows.append([axis,pole,sign,lo,hi,round(d,4),r,round(margin,4)])
print(*rows,sep='\n')
with open(OUT/'contacts.csv','w') as f:
    csv.writer(f).writerows([['axis','rail','pickup','inner_mm','outer_mm','orbit_mm','contact_radius_mm','nominal_margin_mm'],*rows])
