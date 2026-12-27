"""A5 DC averaged constant-power simulations. No device macromodels. Units SI."""
from pathlib import Path
import os,csv,itertools as it,subprocess,tempfile,re
D=Path(__file__).resolve().parents[1]
def solve(deck,keys):
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'a.cir';p.write_text(deck)
        r=subprocess.run([os.getenv('NGSPICE','ngspice'),'-b','-n',str(p)],capture_output=True,text=True)
        found=dict(re.findall(r'^([a-z]+)\s+=\s+([-+.e0-9]+)',r.stdout,re.M))
        if not set(keys)<=set(found):raise RuntimeError(r.stderr+r.stdout[-400:])
        return [float(found[k]) for k in keys]
def bus(j,gap,vin,r,c,p,u,ramp=0):
    def sw(k):return f'PULSE(1 0 12m 1u 1u {gap}m 100m)' if j==k else '1'
    # UV input assumed valid. Equivalent EF slew-current ceiling and reverse blocking.
    return f"""A5 H and local F2 DC transient
Vin raw 0 {vin}
Vh ch 0 {sw('H')}

Bef raw out I=min(2.05,max(0,(min(v(raw),{f'time*{ramp}' if ramp else 'v(raw)'})-v(out))/.21))
Ce out 0 1u ic={0 if ramp else vin}
Bh out h I=v(ch)*(v(out)-v(h))/{r}
Rfuse h v .035
Rh h a .045
Rv v b .08
Ch a 0 {2530*c}u ic={0 if ramp else vin}
Cv b 0 {320*c}u ic={0 if ramp else vin}
Bdeck h 0 I={p}*v(h)/max(8,v(h))^2
Busb v 0 I={u}*v(v)/max(12,v(v))^2
.options method=gear
.tran 8u 115m uic
.measure tran imax max par('-i(Vin)')
.measure tran iss find par('-i(Vin)') at=11m
.measure tran hmin min v(h) from=11m to=115m
.measure tran vmin min v(v) from=11m to=115m
.measure tran vpre find v(v) at=11m
.measure tran vend find v(v) at=115m
.measure tran hend find v(h) at=115m
.end
"""
def run(name,keys,seq):
    with (D/'results'/f'{name}.csv').open('w') as f:
        w=csv.writer(f);w.writerow(keys.split());rows=[]
        for row in seq:
            assert len(row)==len(keys.split());rows.append(row);w.writerow(row)
        print(name,len(rows),sum(r[-1] for r in rows),flush=True)
def outages():
    for a in it.product('H',[.1,.2,.5,1,2,5],[19,20,21],[.05,.1,.2],[.8,1],[(10,8),(16,14),(19,18)]):
        j,t,v,r,c,(p,u)=a
        m=solve(bus(j,t,v,r,c,p,u),'imax iss hmin vmin vpre vend hend'.split())
        ok=m[1]<2 and m[2]>=18.2 and m[3]>=12 and abs(m[4]-m[5])<.1 and m[6]<21.5
        if v==20 and r==.1 and c==.8 and p==16 and t==.2:(D/'electrical'/f'slip-{j}.cir').write_text(bus(j,t,v,r,c,p,u))
        yield [j,t,v,r,c,p,u,*m,int(ok)]
def startup():
    for a in it.product([19,20,21],[.05,.1,.2],[.8,1.2],[233,296,380],[3,5]):
        v,r,c,k,p=a
        s=bus('X',1,v,r,c,p,.3,k)
        m=solve(s,'imax hend vend'.split())
        yield [*a,*m,int(m[0]<2.05 and m[1]>=18.2 and m[2]>=12)]
        if v==20 and r==.1 and c==1.2 and k==296 and p==5:(D/'electrical/start.cir').write_text(s)
def loss():
    for i,r,b,eta,f in it.product([1.2,1.4],[1.6,2.2,3.0],[3.7,5],[.78,.88],[3.5,5.0]):
        p=i*i*r+b/eta+f
        yield [i,r,b,eta,f,p,int(p<=16)]
def usb():
    for v,i,r in it.product([4.845,5,5.1,5.2,5.25,5.355],[.5,1,1.5,2,2.4],[.1,.15,.2,.25,.3]):
        yield [v,i,r,v-i*r,int(v<=5.25 and 4.75<=v-i*r<=5.25 and v*i/.85<=14)]
def brake():
    for l,r,release,relay in it.product([.05,.2,.6,1.2],[115.2,155.7],[.10,.25],[3,8,15]):
        t=relay/1000
        s=f"""24V coil decay with DB after effective contact opening
Lcoil feed series {l} ic={24/r}
Rcoil series 0 {r}
DB 0 feed rec
.model rec D(Is=5n N=1.7 Rs=.05)
Vdrive src 0 24
Vs ctrl 0 pulse(1 0 {t} 1u 1u .2 .4)
S1 src feed ctrl 0 sw
.model sw sw(ron=.05 roff=1e9 vt=.5)
.tran 5u 80m uic
.measure tran fall when i(Lcoil)={24/r*release} fall=1
.end
"""
        ms=1000*solve(s,['fall'])[0]
        if l==.6 and r==115.2 and release==.1 and relay==8:(D/'electrical/brake.cir').write_text(s)
        yield [l,r,release,relay,ms,int(ms<20)]
def dropout():
    for t,c,i in it.product([1,5,10,20,50,100,200],[10,47,100,220],[.5,1,1.5]):
        deck=f"""V contact outage, generic load and phone-side capacitance
V1 src 0 5.1
Rlead src v .2
S1 v phone ctrl 0 sw
.model sw sw(ron=.001 roff=1e9 vt=.5)
Vs ctrl 0 pulse(1 0 100u 2n 2n {t}u 1m)
Cphone phone 0 {c}u
Bload phone 0 I={i}*min(1,v(phone)/4)
.tran .05u 400u
.measure tran low min v(phone)
.end
"""
        low=solve(deck,['low'])[0]
        if (t,c,i)==(20,100,1.5):(D/'electrical/slip-V.cir').write_text(deck)
        yield [t,c,i,low,int(low>=4.75)]
def unplug():
    for vin,c,cut in it.product([19,20,21],[1,10,47,100],[12.5,13.5,14.5]):
        deck=f"""Input after physical disconnect, ideal EF reverse isolation
Cr raw 0 {c}u ic={vin}
Rb raw 0 1k
Bled raw 0 I=max(0,(v(raw)-13.2)/1200)
.tran 2u 80m uic
.measure tran drop when v(raw)={cut} fall=1
.end
"""
        ms=1000*solve(deck,['drop'])[0]
        if (vin,c,cut)==(20,10,13.5):(D/'electrical/unplug.cir').write_text(deck)
        yield [vin,c,cut,ms,int(ms<5)]
if __name__=='__main__':
    run('dropout','gap_us assumed_uF load_A min_V pass',dropout())
    run('unplug','in_V upstream_uF threshold_V delay_ms under_5ms',unplug())
    run('motor','peak_A hot_ohm brake_W boost_eta other_W head_W pass',loss())
    run('usb','source_V load_A path_ohm phone_V pass',usb())
    run('brake','coil_H ohm fraction relay_ms electrical_ms under_20ms',brake())
    run('startup','in_V loop_ohm C_factor slew_V_s logic_W peak_A H_V BU3_V pass',startup())
    run('power','joint gap_ms in_V loop_ohm C_factor head_W BU3_W peak_A steady_A Hmin_V BU3min_V BU3pre_V BU3end_V Hend_V pass',outages())
