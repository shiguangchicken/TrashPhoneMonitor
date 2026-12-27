"""CN1 DC link, averaged behavioral consistency test. SI units except suffixes."""
from pathlib import Path
import csv, subprocess, os, re, tempfile, itertools
D=Path(__file__).resolve().parents[1]
spice=os.getenv('NGSPICE','ngspice')
def make(c):
    joint,ms,v0,r,factor,p,vp=c
    def sw(x):return f'PULSE(1 0 30m 0.1u 0.1u {ms}m 200m)' if joint==x else '1'
    return f"""A2-CN1 post-contract DC bus transient
Vsrc in 0 {v0}
Bline in h I=v(ctlh)*min(2,max(0,(v(in)-v(h))/(0.12+{r})))
Vh ctlh 0 {sw('H')}
Vv ctlv 0 {sw('V')}
Bcontact h v I=v(ctlv)*(v(h)-v(v))/{r}
Rh h hc 0.017
Rv v vc 0.017
Ch hc 0 {6600*factor}u ic={v0}
Cv vc 0 {6600*factor}u ic={v0}
Bdeck h 0 I={p}*v(h)/(max(v(h),12)^2)
Bphone v 0 I={vp}*v(v)/(max(v(v),12)^2)
.options method=gear
.tran 5u 140m uic
.measure tran current find par('-i(Vsrc)') at=29m
.measure tran vh find v(h) at=29m
.measure tran vv find v(v) at=29m
.measure tran vhmin min v(h) from=29m to=140m
.measure tran vvmin min v(v) from=29m to=140m
.measure tran endv find v(v) at=140m
.end
"""
def run(text,keys):
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/'a.cir';f.write_text(text)
        r=subprocess.run([spice,'-n','-b',str(f)],text=True,capture_output=True,check=True)
        m=dict(re.findall(r'^(\w+)\s+=\s+([-+.e0-9]+)',r.stdout,re.M))
        return [float(m[k]) for k in keys.split()]
keys='current vh vv vhmin vvmin endv'
if __name__=="__main__":
    rows=[]
    for case in itertools.product('HV',[.1,1,2,5],[19,20],[.05,.10,.2],[.8,1],[12,16],[9,17.65]):
        vals=run(make(case),keys)
        assert vals[0]>0 and vals[0]<=2.01 and min(vals[1:3])>17.7
        rows.append([*case,*vals,int(min(vals[3:5])>=17.8 and abs(vals[5]-vals[2])<.1)])
    with (D/'results/power.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['joint','open_ms','input_V','loop_ohm','C_scale','head_W','USB_in_W',*keys.split(),'screen_ok']);w.writerows(rows)
    for sub in (rows,[r for r in rows if r[1]<=2 and r[2]==20 and r[3]==.05],[r for r in rows if r[1]<=2 and r[6]==9]):
        print(len(sub),sum(r[-1] for r in sub),min(min(r[10:12]) for r in sub))
    for f in [.8,1,1.2]:
        p=f"""A2-CN1 precharge at 21V with load contacts open
    V1 src 0 21
    R1 src h 15.3
    C1 h 0 {13200*f}u ic=0
    R2 h 0 5000
    .tran 50u 1210m uic
    .measure tran peak max par('-i(V1)') from=1u to=1200m
    .measure tran bus find v(h) at=1200m
    .end
    """
        peak,bus=run(p,'peak bus');print('precharge',f,peak,bus);assert peak<1.5 and bus>19.8
    (D/'electrical/example.cir').write_text(make(('H',2,20,.05,.8,16,17.65)))
