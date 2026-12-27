"""Lumped thermal sensitivity only. No measured conductance or airflow assumed."""
import csv,itertools,math
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'results'
with (out/'thermal.csv').open('w') as f:
    w=csv.writer(f);w.writerow('case ambient_C I_A local_W theta_K_W capacity_J_K T_at_30min_C steady_C'.split())
    for a,i,rt,c in itertools.product([25,35],[1,1.5,2],[3,6,10],[120,250]):
        # PD board assumed loss 0.20 W, EF 0.21 ohm, S2 branch budget 0.15 W
        for case,p in [('T05',.20+.21*i*i+20**2/1000+.15),
                       ('T07_low',3+5.1*i*(1/.85-1)),('T07_high',6+5.1*i*(1/.85-1))]:
            w.writerow([case,a,i,p,rt,c,a+p*rt*(1-math.exp(-1800/(rt*c))),a+p*rt])
with (out/'wire.csv').open('w') as f:
    w=csv.writer(f);w.writerow('oneway22_m T_C K4_mohm V_pair_mohm termination_mohm loop_mohm Vphone_at_1p5A pass'.split())
    for L,T,k,v,j in itertools.product([.55,.7,.9],[20,60],[20,50,100],[20,50,100],[20,50]):
        # effective AWG22-equivalent length, assumed copper values, all contacts independent
        r=2*L*53.5*(1+.00393*(T-20))+k+v+j
        w.writerow([L,T,k,v,j,r,5.1-1.5*r/1000,int(r<=200)])
