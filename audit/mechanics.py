"""Offline audit of delivered A1 and parametric model. Run from project root."""
from pathlib import Path
import csv, math, sys, runpy, tempfile, contextlib, io
import numpy as np
import ezdxf
sys.path.insert(0, str(Path('mechanical').resolve()))
import layout as m

out = Path('audit/results')
out.mkdir(exist_ok=True)
sheet = ezdxf.readfile('output/A1_layout.dxf')
check = sheet.audit()
assert sheet.units == 4 and not check.errors
print('DXF entities / repairs', len(sheet.modelspace()), len(check.fixes))
with tempfile.TemporaryDirectory() as d:
    m.OUT = Path(d)
    with contextlib.redirect_stdout(io.StringIO()):
        runpy.run_path('mechanical/contact_check.py')
    assert (m.OUT/'contacts.csv').read_bytes() == Path('output/contacts.csv').read_bytes()
    print('8 contact locations match')

reference = list(csv.reader(open('output/clearance.csv')))[1:]
angles = np.deg2rad(np.arange(0,360,.25))
sn, cs = np.sin(angles), np.cos(angles)
sweep = []
# Four boundary combinations of width and thickness at maximum length (max already present).
m.phones.update(narrow=(172,68,8,260), narrow_thick=(172,68,13,260), wide_thin=(172,85,8,260))
for name in m.phones:
    parts = m.build(name)
    row = m.verify(name,parts)
    if name in ('S20FE','Mi10','max'):
        assert list(map(str,row)) in reference
        stored = m.cq.importers.importStep('output/A1_'+name+'.step').solids().vals()
        assert len(stored) == len(parts) and all(s.isValid() for s in stored)
        # Compare volumes separately to avoid floating-point tie ordering on symmetric parts.
        vol = lambda ss: sorted(s.Volume() for s in ss)
        a,b=map(np.array,(vol(stored),vol([p[2] for p in parts])))
        assert np.allclose(a,b,rtol=1e-4,atol=1e-5)
        print(name,"largest absolute and relative volume delta",abs(a-b).max(),(abs(a-b)/b).max(),flush=True)
    floor = np.full(angles.size, np.inf)
    reach = np.zeros_like(floor)
    for g,n,s,_ in parts:
        if g!=2: continue
        b=s.BoundingBox()
        for y in (b.ymin,b.ymax):
            for z in (b.zmin-m.Z,b.zmax-m.Z):
                floor=np.minimum(floor,m.Z+y*sn+z*cs)
                reach=np.maximum(reach,np.hypot(max(abs(b.xmin),abs(b.xmax)),y*cs-z*sn))
    assert min(floor)>m.TOP and max(reach)<130
    sweep.append(row+[round(min(floor)-m.TOP,4),round(max(reach),4)])
    print(sweep[-1],flush=True)
    if name=='max':
        shapes={n:s for g,n,s,c in parts}
with (out/'sweep.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['model','radius_bound_mm','gap_bound_mm','jaw_mm','reach_bound_mm','solids','sample_gap_mm','sample_reach_mm'])
    w.writerows(sweep)
with (out/'interfaces.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['part_a','part_b','distance_mm','offset_z_a_mm','overlap_after_offset_mm3'])
    for x,y,dz in [('waist','reveal',-.1),('motor_H','yoke1',.1),('bearing_V','journal_V',0),
                   ('bearing_V','yoke1',0),('motor_V','yoke-1',0),('loom_cover','bridge',0),
                   ('loom_cover','source_5V',0),('l_foot','loom_cover',0),('l_slider','bridge',0)]:
        a,b=shapes[x],shapes[y]
        result=[x,y,round(a.distance(b),5),dz,round(a.translate((0,0,dz)).intersect(b).Volume(),5)]
        print(result,flush=True)
        w.writerow(result)
