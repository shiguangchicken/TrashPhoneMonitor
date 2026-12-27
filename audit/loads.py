"""What-if bounds for a rigid tilt assembly. No motor or friction data in A1."""
import csv, math, itertools
from pathlib import Path
out=Path('audit/results')
out.mkdir(exist_ok=True)
speed=math.radians(11.25)
mass=0.40
g=9.81
# Extreme all-mass-at-radius bound, excludes any reflected motor/gear inertia.
inertia=mass*.09930**2
with (out/'torque.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['offset_mm','reverse_ms','external_drag_Nm','gravity_peak_Nm','inertia_bound_Nm','sum_Nm'])
    for d,t,drag in itertools.product([10,25,40],[2,5,10,20,50,100,200],[0,.03,.06]):
        grav=mass*g*d/1000
        dynamic=inertia*2*speed/(t*.001)
        w.writerow([d,t,drag,round(grav,5),round(dynamic,5),round(grav+dynamic+drag,5)])
with (out/'stability.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['total_mass_kg','whole_unit_offset_mm','push_height_mm','static_tip_N'])
    for kg,dx,h in itertools.product([.7,1,1.5],[0,10,25],[176,275]):
        w.writerow([kg,dx,h,round(kg*g*(73-dx)/h,4)])
with (out/'timing.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['case','ms_after_last_camera_cmd','ideal_steps_max','angle_at_16000_deg'])
    for name,t in [('BT loss after last relay direction',319+300),('viewer loss only',319+80),('BT loss only',300)]:
        w.writerow([name,t,math.ceil(t/2),round(math.ceil(t/2)*360/16000,4)])
