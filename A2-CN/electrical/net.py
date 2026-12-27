"""A2-CN1 module-level schematic. Pin labels are functional except explicit IC numbers."""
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
def divider(i,vs,adc):
    two('RH'+i,'82k 0.1%',vs,adc);two('RL'+i,'10k 0.1%',adc,'G');two('CA'+i,'100n',adc,'G')
def opto(i,src,pin,r):
    two('RO'+i,r,src,'led'+i)
    part('OK'+i,'LTV-817C',f'1:led{i} 2:G 3:G 4:{pin}')
def reg(i,raw,v):
    ground='G' if i=='1' else 'GH'
    part('BU'+i,'K7805-2000R3',f'1:{raw} 2:{ground} 3:{v}')
    two('CI'+i,'22u 50V X7R',raw,ground)
    two('CO'+i,'22u 10V X7R',v,ground)
part('PD','Adafruit 5807','VBUS:RAW GND:G SDA:SDA SCL:SCL USB-C:ADAPTER')
part('J0','USB2CC1MNC','C:ADAPTER supply:PD65')
part('PS','A2663','C:PD65')
two('F1','3A 32V DC','RAW','IN')
part('EF','TPS2663-166EVM CH1','T1+:IN T1-:G T2+:PROT T2-:G')
reg('1','PROT','B5')
part('U1','ESP32-DEVKITC-32E BASE','5V:B5 GND:G 3V3:B33 21:SDA 22:SCL 25:PRE 26:MAIN 27:AUX 32:START 33:S0_N 34:AI 35:AO 36:AV')
two('RI1','4k7','SDA','B33');two('RI2','4k7','SCL','B33')
divider('1','IN','AI');divider('2','HSENSE','AO');divider('3','VSENSE','AV')
part('S0','XB5AS8444','NC1a:B5 NC1b:SAFE1 NC2a:B5 NC2b:SAFE2')
two('S1','START NO','START','G');opto('1','SAFE2','S0_N','820R')
relay('1','SAFE1','K1L','PROT','LIMIT');two('R0','15R 50W','LIMIT','BUS')
relay('2','SAFE1','K2L','PROT','BUS')
mos('1','PRE','K1L');mos('2','MAIN','K2L');mos('3','AUX','COILRET')
def ring(name,ends):
    part(name,'M220-0605',' '.join(f'{x+1}a:{a} {x+1}b:{b}' for x,(a,b) in enumerate(ends)))
# Ground symbols GH/GV are joined through the designated slip contact only.
ring('H',[('BUS','H20'),('G','GH'),('SAFE2','HC'),('COILRET','HRET'),('HSENSE','H20'),('VSENSE','VSX')])
cap('C1','2200u 35V','H20','GH');cap('C2','2200u 35V','H20','GH')
cap("C4","2200u 35V","H20","GH")
two('RB1','10k 0.25W','H20','GH')
relay('3','HC','HRET','H20','RUN')
reg('2','RUN','H5')
part('U2','ESP32-DEVKITC-32E HEAD','5V:H5 GND:GH 3V3:H33 25:HS 26:HD 27:HE 18:VS 19:VD 23:VE 32:ARM_N 33:PAIR_N 21:GOOD_N 22:RELEASE 16:KICK')
two('S2','ARM maintained NO','ARM_N','GH');two('S3','PAIR momentary NO','PAIR_N','GH')
for x,pin in enumerate(('ARM_N','PAIR_N','GOOD_N','HE','VE'),1):two('RU'+str(x),'10k',pin,'H33')
for x,pin in enumerate(('HS','VS','KICK'),1):two('RD'+str(x),'47k',pin,'GH')
for tag,mode,motor in [('H','GH','42BYGH47-401A single'),('V','H33','42BYGH47-401A dual')]:
    outputs=' '.join(f'{s}:{tag}{s}' for s in ('A1','A2','B1','B2'))
    part('DRV'+tag,'DRV8825 R100',f'VMOT:RUN PGND:GH GND:GH STEP:{tag}S DIR:{tag}D ENn:{tag}E M0:{mode} M1:GH M2:H33 RESET:H33 SLEEP:H33 FAULT:NC '+outputs)
    part('M'+tag,motor,outputs)
    cap('CM'+tag,'100u 50V','RUN','GH')
part('BK','24V power-off brake','+:BR -:GH')
part('U3','URB2424YMD-10WR3','1:GH 2:RUN 3:V24 5:GH 6:NC')
cap('CI3','100u 50V','RUN','GH')
cap('CO3','10u 50V','V24','GH')
diode("DZ","1N4746A","ZX","V24");two("RO2","1k","ZX","LED24")
part('OK2','LTV-817C','1:LED24 2:GH 3:GH 4:GOOD_N')
part('U4','CD74HC123E','16:H33 8:GH 1:GH 2:KICK 3:H33 4:NC 13:WD 14:CX 15:RX 9:GH 10:GH 11:GH 5:NC 6:NC 7:NC 12:NC')
two('CW','1u film','CX','RX');two('RW','220k','RX','H33');two('CD','100n','H33','GH')
mos('4','RELEASE','BRL','CHAIN');mos('5','WD','CHAIN','GH')
relay('5','HC','BRL','V24','BR')
diode('DB','1N4007','GH','BR')
two('F2','2A 32V DC','H20','VFEED')
ring('V',[('VFEED','V20'),('GH','GV'),('HC','VC'),('HRET','VRET'),('VSX','V20'),('NC','NC')])
cap('C3','2200u 35V','V20','GV');two('RB2','10k 0.25W','V20','GV')
cap("C5","2200u 35V","V20","GV");cap("C6","2200u 35V","V20","GV")
relay('4','VC','VRET','V20','PHONE')
part('BU3','DFR0884','IN+:PHONE IN-:GV A1:USB5 A2:NC')
part('W1','R2ACR-30C-USB-CABLE','A:USB5 C:HANDSET')
part('LOAD','S20FE / MI10','C:HANDSET')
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
    s+=f'<text x="25" y="35" font-size="21">A2-CN1   /   E0{i//4+1}     MODULE SCHEMATIC     |     MATCH NET NAMES ACROSS SHEETS     |     NC = OPEN</text>'
    for j,(_,col) in enumerate(cols[i:i+4]):s+=f'<g transform="translate({20+j*344},62)">'+''.join(col)+'</g>'
    (out/f'E0{i//4+1}.svg').write_text(s+'</svg>')
print('symbols',len(parts),'nets',len(nets),'pins',sum(len(x[1]) for x in parts.values()))
