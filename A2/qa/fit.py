"""Dimensional sensitivity for principal moving joints and a manufacturing register."""
from pathlib import Path
import csv
import cadquery as cq
D=Path(__file__).resolve().parents[1]
cad=D/'release/CAD'
materials={s.split('|')[0]:s.split('|')[1] for s in (D/'mechanical/details.txt').read_text().splitlines()}
parts={}
with (D/'docs/加工件.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['图号','数量','材料','STEP参考','图纸','特殊要求'])
    for p in sorted(cad.glob('P*.step')):
        n=p.stem[:3]
        parts[n]=cq.importers.importStep(str(p)).val()
        note={'P05':'按工艺卡滚齿 节圆建模','P09':'按工艺卡滚齿 节圆建模','P08':'两处共用 锁紧后复测','P03':'待滑环图纸确认','P13':'待滑环图纸确认','P06':'实测配磨','P16':'待实测扭矩和轴端尺寸'}.get(n,'机型专用 待验真机' if n in ['P18','P19'] else '按首件工艺卡')
        w.writerow([p.stem,2 if n=='P08' else 1,materials[n],p.name,p.with_suffix('.dxf').name,note])
# These are design allowances, not measurements or statistical process capability.
with (D/'results/fit.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['part_a','part_b','nominal_mm','adverse_closure_mm','remaining_mm'])
    for i,j,worst,expected in [('P04','P10',1.5,3),('P05','P07',.5,2),('P11','P16',.5,2.441),('P12','P17',.5,4)]:
        gap=parts[i].distance(parts[j])
        print(i,j,gap)
        assert gap>worst and abs(gap-expected)<.001
        w.writerow([i,j,round(gap,3),worst,round(gap-worst,3)])
