"""CN1 purchase screening. Forces at the shaft, power at the slip ring."""
import csv, itertools
from power import D, make, run, keys
with (D/'results/motor.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['peak_A','hot_R_ohm','BK_W','deck_W','input_V','joint','vhmin_V','vvmin_V','v_recovery_delta_V','within_budget_and_screen'])
    for i,r,b,v,j in itertools.product([1.2,1.4],[1.6,2.2,3.0],[3.7,5],[19,20],'HV'):
        # Sine/cosine winding loss Ipeak^2 R. Driver+controller allowance and mechanical power included separately.
        p=i*i*r+(b+.15)/.80+3.5
        vals=run(make((j,1,v,.1,.8,p,14)).replace('min(2,','min(1.8,'),keys)
        delta=abs(vals[-1]-vals[2])
        ok=p<=16 and min(vals[3:5])>=18.2 and delta<.1
        w.writerow([i,r,b,round(p,4),v,j,*vals[3:5],round(delta,5),int(ok)])
        if r<=2.2:assert ok
