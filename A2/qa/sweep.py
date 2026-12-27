import sys,csv,itertools
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'mechanical'))
from model import build,Z
a=np.deg2rad(np.arange(0,360,.1))
with (D/'results'/'sweep.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['phone','angles','R_mm','deck_gap_mm','pan_radius_mm','tilt_mass_g','gravity_Nm','inertial_Nm','drag_Nm','sum_Nm','nominal_cg_y_mm','nominal_cg_z_mm','nominal_ecc_mm','balanced5mm_req_1p5_Nm'])
    for name in ['S20FE','Mi10']:
        parts=build(name)
        low=Z*np.ones_like(a);reach=0;R=mass=moment=I=0; yz=np.zeros(2)
        for g,n,s,q in parts:
            b=s.BoundingBox()
            if g==1:
                reach=max(reach,np.hypot(max(abs(b.xmin),abs(b.xmax)),max(abs(b.ymin),abs(b.ymax))))
            if g!=2:continue
            assert b.xmin>=-86.01 and (b.xmax<=70.01 or n in ('P17_Vjournal','P08_Vnut'))
            r=0
            for y,z in itertools.product([b.ymin,b.ymax],[b.zmin-Z,b.zmax-Z]):
                low=np.minimum(low,Z+y*np.sin(a)+z*np.cos(a))
                r=max(r,np.hypot(y,z))
            reach=max(reach,np.hypot(max(abs(b.xmin),abs(b.xmax)),r))
            R=max(R,r)
            # pc 1.20, POM 1.42, 6061 2.70, stainless 7.93 g/cm3
            density={'P20':1.85,'P18':1.42,'P19':1.20,'P17':7.93,'P08':7.93}.get(n[:3],2.70)
            m={'B_device':260,'B_USB':165,'B_elbow':20}.get(n,s.Volume()*density/1000)
            mass+=m
            yz+=m*np.array([s.Center().y,s.Center().z-Z])
            moment+=m*np.hypot(s.Center().y,s.Center().z-Z)
            I+=m*r*r
        # Additional 60g clips + bolts at worst radius, allowance for off-centre phone and converter.
        mass+=60;moment+=60*R+260*10+165*20;I+=60*R*R
        grav=moment*9.81e-6; inertia=I*1e-9*np.deg2rad(11.25)/.35
        vals=[name,len(a),R,Z-R-134,reach,mass,grav,inertia,.09,grav+inertia+.09,*(yz/mass),np.linalg.norm(yz)/mass,1.5*(mass*5*9.81e-6+inertia+.09)]
        print(vals);w.writerow(vals)
        assert min(low)>134+15 and reach<200 and Z-R-134>15
