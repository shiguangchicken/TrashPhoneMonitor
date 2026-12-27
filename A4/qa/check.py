"""A4 file and circuit consistency. Independent of the CAD and net generators."""
import csv, re
from pathlib import Path
from xml.etree import ElementTree as et
from collections import defaultdict
import cadquery as cq
import ezdxf

D=Path(__file__).resolve().parents[1]
def table(name):
    with (D/name).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
for folder in ('docs','results','electrical'):
    for path in (D/folder).glob('*.csv'):
        with path.open(encoding='utf-8-sig') as f:
            rows=list(csv.reader(f))
        assert len(rows)>1 and all(len(r)==len(rows[0]) for r in rows),path

bom=set()
for r in table('docs/电气采购.csv'):
    refs=[]
    for group in r['位号'].split():
        m=re.fullmatch(r'([A-Z]+)(\d+)-\1(\d+)',group)
        refs.extend([m[1]+str(i) for i in range(int(m[2]),int(m[3])+1)] if m else [group])
    assert (3 if refs==['BRG'] else len(refs))==int(r['数量'].strip('套')) and not bom.intersection(refs),refs
    bom.update(refs)
pins={}; nets=defaultdict(set)
for r in table('electrical/pins.csv'):
    p=r['ref']+'.'+r['pin']
    assert p not in pins
    pins[p]=r['net']
    if r['net']!='NC': nets[r['net']].add(p)
refs={p.split('.')[0] for p in pins}
assert refs-{'LOAD'}==bom,refs^bom
nt=table('electrical/nets.csv')
assert len(nets)==len(nt)==63
for row in nt:
    terms=row['terminals'].split()
    assert len(terms)==len(nets[row['net']])>=2 and set(terms)==nets[row['net']]
sheets={}
for path in sorted((D/'electrical').glob('E0[123].svg')):
    svg=et.parse(path).getroot()
    for col in svg.findall('{*}g'):
        for box in col.findall('{*}g'):
            labels=box.findall('{*}text')
            ref=labels[0].text.split()[0]
            assert int(re.search(r',(\d+)',box.get('transform'))[1])+int(labels[-1].get('y'))<1008
            for key,val in zip(labels[1::2],labels[2::2]):
                p=ref+'.'+key.text
                assert p not in sheets
                sheets[p]=val.text
assert len(list((D/'electrical').glob('E0[123].svg')))==3 and pins==sheets
for p,n in dict([item.split('=') for item in (
 'K0.NO=FEED EF.J1+=FEED EF.J2+=PROT S0.NC1b=KSTART S0.NC2b=SAFE H.3a=SAFE H.3b=OKIN H.6a=KEYF H.6b=GH '
 'H.1a=PROT H.1b=BUS H.2a=G H.2b=GH V.1a=VFEED V.1b=V20 V.2a=GH V.2b=GV V.3a=H5 V.4a=RETK Q3.S=GH Q3.D=RETK '
 'BU2.1=BUS BU2.2=GH BU2.3=H5 U2.25=HS U2.26=HD U2.27=HE U2.18=VS U2.19=VD U2.23=VE U2.16=KICK U2.17=USB_EN '
 'U2.21=PERMIT U2.22=RELEASE U2.34=ADC20 U2.35=ADC24 U2.32=ARM_N U2.33=PAIR_N U4.3=PERMIT U4.13=WD U4.2=KICK '
 'K5.NO=BR K5.COM=V24 DB.K=BR K4.NO=SW5 W1.A+=SW5 K4.COM=USB5 BU3.IN+=V20 BU3.IN-=GV U3.OUT+=V24 '
 'DRVH.SLEEP=WD DRVV.SLEEP=WD DRVH.RESET=WD DRVV.RESET=WD'
 ).split()]).items(): assert pins[p]==n,p
for axis,mode in [('H',['GH','GH','H33']),('V',['GH','GH','H33'])]:
    assert [pins['DRV'+axis+'.M'+str(i)] for i in range(3)]==mode
assert not any(p.startswith('U1.') for p in pins)
assert nets['G']==set('PD.- RB1.2 K0.coil- D0.A EF.J1- EF.J2- H.2a'.split())
assert nets['GV']==set('V.2b C2.- BU3.IN- BU3.A1- W1.A-'.split())
print(f'BOM refs checked, {len(refs)} symbols / {len(nets)} nets / {len(pins)} pin entries. 3 SVG sheets agree with CSV.')
from urllib.parse import urlsplit,parse_qs
import struct
for r in table('docs/采购总表.csv'):
    url=urlsplit(r['淘宝搜索入口'])
    assert url.netloc=='s.taobao.com' and parse_qs(url.query)['q']==[r['淘宝搜索词']]
assert len(table('docs/采购总表.csv'))==118
print('118 BOM search links checked offline')
for file,total,ok in [('power',648,337),('startup',108,108),('brake',48,36),('motor',48,46),('usb',80,43),('torque',144,59)]:
    rows=table('results/'+file+'.csv')
    assert len(rows)==total and sum(int(list(r.values())[-1]) for r in rows)==ok
    if file=='power':
        subset=[r for r in rows if float(r['loop_ohm'])<=.1 and float(r['head_W'])<=16 and float(r['gap_ms'])<=.2]
        assert len(subset)==96 and all(int(r['pass']) for r in subset)
        print('DC subset 96/96, minima',*(min(float(r[k]) for r in subset) for k in ['Hmin_V','Vmin_V']))
for name in ['Mi10','S20FE']:
    assert all(float(r['mm3'])==0 for r in table('results/'+name+'.csv'))
cad=D/'release/CAD'
steps=list(cad.glob('*.step'))
dxfs=list((D/'release/DXF').glob('*.dxf'))
stls=list((D/'release/PRINT').glob('*.stl'))
assert len(steps)==16 and len(dxfs)==5 and len(stls)==9
for path in steps:
    ss=cq.importers.importStep(str(path)).solids().vals()
    assert len(ss)==(82 if path.name.startswith('A4_') else 1),path
    assert all(s.isValid() and s.Volume()>0 for s in ss),path
for path in dxfs:
    doc=ezdxf.readfile(path)
    audit=doc.audit()
    assert doc.units==4 and not audit.errors and not audit.fixes,path
    contours=list(doc.modelspace())
    assert all(c.dxftype()=='CIRCLE' or c.closed for c in contours)
    assert len(contours)==1+sum(r['件号']==path.stem for r in table('docs/孔位.csv'))
for path in stls:
    data=path.read_bytes()
    edges=defaultdict(int)
    for t in struct.iter_unpack('<12fH',data[84:]):
        a,b,c=t[3:6],t[6:9],t[9:12]
        for u,v in [(a,b),(b,c),(c,a)]:edges[tuple(sorted((u,v)))]+=1
    assert set(edges.values())=={2},path
print('16 STEP valid, both 82 solids. 5 DXF mm closed. 9 STL every edge shared twice.')
fea=table('results/plates.csv')
assert len(fea)==18
for i in '45':
    r=[float(x['ringUz_mm']) for x in fea if x['part']==i and x['case']=='lateral']
    assert len(r)==3 and abs(r[-1]/r[-2]-1)<.02
print('Plate FEA lateral average displacement change <2% between two finest meshes')
t=table('docs/首件检验.csv')
assert all(r['状态']=='未测' for r in t)
print(len(t),'physical checks not performed')
tray=table('results/tray.csv')
assert len(tray)==6 and max(float(x['maxRingU_mm']) for x in tray)<.41
assert len(table('results/sweep.csv'))==222 and len(table('results/coast.csv'))==36
assert len(table('results/frame.csv'))==54 and len(table('results/tip.csv'))==54
assert len(table('results/belts.csv'))==18
print('Tray FEA and mechanical screen tables present.')
