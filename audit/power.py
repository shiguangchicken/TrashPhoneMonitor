"""A1 20 V two-joint sensitivity study, not a component or PD model."""
from pathlib import Path
import itertools, csv, os, re, subprocess, tempfile
out = Path('audit/results')
out.mkdir(exist_ok=True)
spice=os.environ.get('NGSPICE','ngspice')
def circuit(joint, gap, c, r, load):
    # p=1 is a closed joint. Resistances include send and return together.
    def control(j):
        return f'PULSE(1 0 15m 0.1u 0.1u {gap}m 60m)' if joint==j else '1'
    return f"""A1 {joint} open {gap} ms, C_eff={c} uF per joint, loops {r} ohm, deck {load} W
Vsrc in 0 20
Bline in h I=v(ctlh)*min(3,max(0,(v(in)-v(h))/(0.1+{r})))
Vh ctlh 0 {control('H')}
Vv ctlv 0 {control('V')}
.ic v(hc)=20 v(vc)=20
Bcontact h v I=v(ctlv)*(v(h)-v(v))/{r}
Resrh h hc 0.05
Resrv v vc 0.05
Ch hc 0 {c}u
Cv vc 0 {c}u
Bdeck h 0 I={load}*v(h)/(max(v(h),12)^2)
Bphone v 0 I=16.666667*v(v)/(max(v(v),12)^2)
.options method=gear
.tran 2u 45m uic
.measure tran ih0 find par('-i(Vsrc)') at=14m
.measure tran vh0 find v(h) at=14m
.measure tran vv0 find v(v) at=14m
.measure tran vhmin min v(h) from=14m to=45m
.measure tran vvmin min v(v) from=14m to=45m
.measure tran peak max par('-i(Vsrc)') from=14m to=45m
.measure tran vvend find v(v) at=45m
.end
"""
keys='ih0 vh0 vv0 vhmin vvmin peak vvend'.split()
rows=[]
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'model.cir'
    for case in itertools.product('HV',[.1,.5,1,2],[400,500,1000,2200],[.05,.2],[17,29]):
        p.write_text(circuit(*case))
        run=subprocess.run([spice,'-n','-b',str(p)],capture_output=True,text=True)
        vals=dict(re.findall(r'^(\w+)\s+=\s+([-+.e0-9]+)',run.stdout,re.M))
        if run.returncode or not all(k in vals for k in keys):raise RuntimeError(run.stderr+run.stdout[-1200:])
        row=[*case,*[float(vals[k]) for k in keys]]
        assert 1.65 < row[5] < 2.5 and 19 < row[7] < row[6] < 20 and (abs(row[7]-row[-1]) < .02 or min(row[8:10])<12), row
        rows.append(row)
        if case[1:]==(1,500,.05,29) or case[1:]==(1,400,.2,29):print(row)
with (out/'power.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['open_joint','ms','effective_uF_each','ohm_each_loop','deck_W',*keys])
    w.writerows(rows)
print('runs',len(rows),'min(Vh,Vv)<18 V',sum(min(row[8:10])<18 for row in rows))
