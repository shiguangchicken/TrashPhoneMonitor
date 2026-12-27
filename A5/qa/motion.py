"""Envelope separation for the two continuous joints. mm, N, s. Belt design and sensitivity, not ratings."""
import sys,csv,itertools
from pathlib import Path
from math import *
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'mechanical'))
from model import build,Z,D,CH,CV,center
out=D/'results'
def writer(f,k):
    w=csv.writer(f,lineterminator='\n');w.writerow(k.split());return w
# V rectangular wrap about X. No moving phone parts extend past |x|=71 except shafts and pulley.
# External plate/wheel axial separations and concentric journals checked separately.
angles=np.deg2rad(np.arange(3600)/10)
si,co=np.sin(angles),np.cos(angles)
with (out/'sweep.csv').open('w') as f:
    w=writer(f,'phone moving stationary check min_separation_mm')
    for phone in ['Mi10','S20FE']:
        a={n:s.BoundingBox() for g,n,s,_ in build(phone)}
        for name in ['T01_tray','T02_lid','B_device','W1_tail','B_elbow','SHF_left','SHF_right','wire_limit']:
            b=a.get(name)
            if b:
                y,z=np.array(list(itertools.product([b.ymin,b.ymax],[b.zmin-Z,b.zmax-Z]))).T
                x=max(abs(b.xmin),abs(b.xmax))
                low=Z+np.min(y[:,None]*si+z[:,None]*co,axis=0)
                r=np.hypot(y,z).max()
            else:x=60;r=110;low=np.full(3600,Z-r)
            for n in ['T07_dome','B_board','B_aux','B_USB','B_K4','MV_BK','MH','B_Hslip','T03_Hclip','P03_deck']:
                gap=low.min()-a[n].zmax-r*(1-cos(radians(.05)))
                w.writerow([phone,name,n,'vertical',round(gap,4)]);assert gap>10
            for n in ['KFL_left','2020_0','P05_right']:
                gap=min(abs(a[n].xmin),abs(a[n].xmax))-x
                w.writerow([phone,name,n,'axial_X',round(gap,4)]);assert gap>10
            assert r<111
        # exact full pan bound for fitted leads and cover. KFL screw head limits from procurement.
        for n,gap in [('guard_radial',260-220),('console_to_lower_screws',59.5-8-40.5),('console_to_KFL_radial',68-36),('guard_lip_to_screw',59.5-8-46),('guard_lip_to_console',46-3-40.5),('cover_top',550-(40+Z+110)),('base_fasteners',43.5-32),
                      ('H_hub_gap_to_clip',150-147.5),('H_60T_to_button',125.5-3.3-120.5),
                      ('V_60T_to_button',120-115-3.3),('V_stop_to_plate',118-115),('bridge_to_tube',145-132),
                      ('V_SHF_to_KFL',93-71),('V_motor_to_H_clip',27-14)]:
            assert gap>=1.5;w.writerow([phone,n,'interface','specified',round(gap,3)])
with (out/'belts.csv').open('w') as f:
    w=writer(f,'axis nominal_L pitch_error hole_error center small_wrap_deg small_teeth adjustment_margin_mm')
    for (axis,L),e,t in itertools.product([('H',260),('V',400)],[-2,0,2],[-.3,0,.3]):
        c=center(L+e);alpha=asin(40/pi/c);wrap=180-degrees(2*alpha)
        assert abs(2*c*cos(alpha)+80+80/pi*alpha-L-e)<1e-6
        margin=4-abs(c-center(L)+t)
        assert margin>2.5 and wrap>160
        w.writerow([axis,L,e,t,c,wrap,wrap/18,margin])
with (out/'torque.csv').open('w') as f:
    w=writer(f,'kg ecc_mm drag_Nm accel_s motor_Nm gravity_Nm required_V_Nm required_H_Nm available_Nm V_margin H_margin tension_diff_V_N pass_1p5')
    for m,e,d,t,p in itertools.product([.65,.85,1],[5,12,25,40],[.04,.08],[.30,.35],[.12,.16,.20]):
        # inertias conservatively bounded by group radii for declared mass caps
        alpha=radians(11.25)/t
        gv=m*9.81*e/1000
        tv=gv+d+m*.11**2*alpha
        th=d+6*.22**2*alpha
        avail=3*p*.80
        w.writerow([m,e,d,t,p,gv,tv,th,avail,avail/tv,avail/th,tv*pi/.06,int(avail>=1.5*max(tv,th))])
# Loss of all active motor torque until brake develops holding. Conservative no friction, worst gravity.
with (out/'coast.csv').open('w') as f:
    w=writer(f,'V_inertia_kgm2 ecc_mm delay_ms degrees_before_brake')
    for I,e,t in itertools.product([.001,.002,.004],[2,5,12],[20,50,100,250]):
        w.writerow([I,e,t,11.25*t/1000+degrees(.5*.85*9.81*e/1000/I*(t/1000)**2)])
for s in ['torque']:
    rows=list(csv.reader((out/(s+'.csv')).open()))[1:]
    print(s,len(rows),sum(int(r[-1]) for r in rows))
rows=list(csv.DictReader((out/'torque.csv').open()))
group=[r for r in rows if float(r['kg'])<=.85 and float(r['ecc_mm'])<=12 and float(r['motor_Nm'])>=.20]
print('selected',len(group),*(min(float(r[k]) for r in group) for k in ['V_margin','H_margin']))
assert all(int(r['pass_1p5']) for r in group)
