"""A5 module-level schematic. Pin labels are functional except explicit IC numbers."""
import csv,html
from collections import defaultdict
from pathlib import Path
out=Path(__file__).resolve().parent
parts={};nets=defaultdict(list)
def part(ref,model,pins):
    assert ref not in parts
    pairs=[x.split(':') for x in pins.split()]
    assert len(dict(pairs))==len(pairs)
    parts[ref]=(model,pairs)
    for pin,n in pairs:
        if n!='NC':nets[n].append(ref+'.'+pin)
def two(r,val,a,b):part(r,val,'1:'+a+' 2:'+b)
def cap(r,val,a,b):part(r,val,'+:'+a+' -:'+b)
def diode(r,val,a,b):part(r,val,'A:'+a+' K:'+b)
def mos(i,ctrl,d,s='G'):
    two('RG'+i,'100R',ctrl,'gate'+i)
    two('RP'+i,'47k','gate'+i,s)
    part('Q'+i,'AO3400A','G:gate'+i+' D:'+d+' S:'+s)
def relay(i,plus,minus,a,b):
    part('K'+i,'G5LE-1 DC5',f'coil+:{plus} coil-:{minus} COM:{a} NO:{b} NC:NC')
    diode('D'+i,'1N4007',minus,plus)
def ring(name,ends):
    part(name,'M220-0605',' '.join(f'{x+1}a:{a} {x+1}b:{b}' for x,(a,b) in enumerate(ends)))
part('PS','PD 65W 20V/3A','C:PD65')
part('J0','USB-C 3A','C1:PD65 C2:ADAPTER')
part('PD','CH224K fixed 20V','USB-C:ADAPTER +:RAW -:G')
two('F1','3A 32V DC','RAW','IN')
two('RB1','1k 1W','IN','G')
part('EF','A5-EF TPS26601','J1+:IN J1-:G J2+:PROT J2-:G')
part('S2','MTS-102 SPDT','COM:IN ARM:ARMF OFF:OFFF')
two('S3','PAIR NO','PAIRF','KEYF')
for i,n in enumerate(['ARM','OFF'],1):two('RO'+str(i),'1k2 0.25W',n+'F',n+'R')
ring('H',[('PROT','BUS'),('G','GH'),('ARMR','ARMX'),('OFFR','OFFX'),('PAIRF','PAIRX'),('KEYF','GH')])
for i,(n,outp) in enumerate([('ARM','PERMIT'),('OFF','OFF_OK')],1):
    diode('DZ'+str(i),'1N4742A 12V','LED'+str(i),n+'X')
    part('OK'+str(i),'LTV-817-C',f'1:LED{i} 2:GH 3:{outp} 4:H33')
    two('RD'+str(3+i),'10k',outp,'GH')
for i,n in enumerate(['PAIR'],2):
    two('RA'+str(i),'470R',n+'X',n+'_N')
    two('RU'+str(i),'4k7',n+'_N','H33')
    two('CK'+str(i),'100n',n+'_N','GH')
cap('C1','2200u 35V','BUS','GH');two('RB2','4k7 0.25W','BUS','GH')
part('BU2','K7805-2000R3','1:BUS 2:GH 3:H5')
two('CI2','22u 50V','BUS','GH');two('CO2','22u 10V','H5','GH')
part('U2','ESP32-DevKitC-32E','5V:H5 GND:GH 3V3:H33 25:HS 26:HD 27:HE 18:VS 19:VD 23:VE 32:OFF_OK 33:PAIR_N 21:PERMIT 22:RELEASE 16:KICK 17:USB_EN 34:ADC20 35:ADC24')
for i,(vs,adc) in enumerate([('BUS','ADC20'),('V24','ADC24')],1):
    two(f'RH{i}','100k 0.1%',vs,adc);two(f'RL{i}','10k 0.1%',adc,'GH');two(f'CA{i}','100n',adc,'GH')
for x,pin in enumerate(('HE','VE'),3):two('RU'+str(x),'10k',pin,'H33')
for x,pin in enumerate(('HS','VS','KICK'),1):two('RD'+str(x),'47k',pin,'GH')
for tag,motor in [('H','42BYGH47-401A single'),('V','42BYGH47-401A dual')]:
    outputs=' '.join(f'{s}:{tag}{s}' for s in ('A1','A2','B1','B2'))
    part('DRV'+tag,'DRV8825 R100',f'VMOT:BUS PGND:GH GND:GH STEP:{tag}S DIR:{tag}D ENn:{tag}E M0:GH M1:GH M2:H33 RESET:WD SLEEP:WD FAULT:NC '+outputs)
    part('M'+tag,motor,outputs)
    cap('CM'+tag,'100u 50V','BUS','GH')
part('U3','XL6009 boost set 24V','IN+:BUS IN-:GH OUT+:V24 OUT-:GH')
part('U4','CD74HC123E','16:H33 8:GH 1:GH 2:KICK 3:PERMIT 4:NC 13:WD 14:CX 15:RX 9:GH 10:GH 11:GH 5:NC 6:NC 7:NC 12:NC')
two('CW','1u film','CX','RX');two('RW','220k','RX','H33');two('CD','100n','H33','GH')
mos('4','RELEASE','BRL','CHAIN');mos('5','WD','CHAIN','GH')
relay('5','H5','BRL','V24','BR')
part('BK','24V power-off brake','+:BR -:GH')
diode('DB','1N4007','GH','BR')
mos('3','USB_EN','RETK','GH')
two('F2','2A 32V DC','BUS','VFEED')
cap('C2','220u 35V','VFEED','GH')
part('BU3','DFR0884 one port','IN+:VFEED IN-:GH A1+:USB5 A1-:GH D+:UDP D-:UDM A2:NC')
relay('4','H5','RETK','USB5','SW5')
ring('V',[('SW5','PHONE5'),('GH','GV'),('UDP','IDP'),('UDM','IDM'),('NC','NC'),('NC','NC')])
part('W1','A-C split tail','A+:PHONE5 A-:GV D+:IDP D-:IDM C:HANDSET')
part('LOAD','S20FE / Mi10','C:HANDSET')
assert all(len(p)>=2 for p in nets.values()),[n for n,p in nets.items() if len(p)<2]
for name,header,rows in [('nets',['net','terminals'],[(n,' '.join(p)) for n,p in nets.items()]),('pins',['ref','part','pin','net'],[(r,m,p,n) for r,(m,pp) in parts.items() for p,n in pp])]:
    with (out/(name+'.csv')).open('w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(header);w.writerows(rows)
# Printable multi-sheet label schematic. Every pin has a local net label.
pages=[]; cols=[]
for r,(m,pp) in parts.items():
    h=63+len(pp)*21
    if not cols or cols[-1][0]+h>990:cols.append([0,[]])
    y=cols[-1][0]
    k=[f'<g transform="translate(0,{y})"><rect x="4" y="0" width="318" height="{h-11}" fill="#f1f5f7" stroke="#b8c4cc"/><text x="17" y="23" font-weight="bold">{r}   {m}</text>']
    for i,(p,n) in enumerate(pp):
        t=45+i*21
        k.append(f'<text x="20" y="{t}">{p}</text><path d="M114 {t-5}h70" stroke="#687982"/><text x="197" y="{t}" fill="#006454">{n}</text>')
    cols[-1][1].append(''.join(k)+'</g>');cols[-1][0]+=h
for i in range(0,len(cols),4):
    s='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 1070" font-family="monospace" font-size="15"><rect width="100%" height="100%" fill="white"/>'
    s+=f'<text x="25" y="35" font-size="21">A5   /   E0{i//4+1}     MODULE SCHEMATIC     |     MATCH NET NAMES ACROSS SHEETS     |     NC = OPEN</text>'
    for j,(_,col) in enumerate(cols[i:i+4]):s+=f'<g transform="translate({20+j*344},62)">'+''.join(col)+'</g>'
    (out/f'E0{i//4+1}.svg').write_text(s+'</svg>')
print('symbols',len(parts),'nets',len(nets),'pins',sum(len(x[1]) for x in parts.values()))
