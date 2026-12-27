"""A2-CN1 file and circuit consistency. Independent of the CAD and net generators."""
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
for r in table('docs/BOM.csv'):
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
assert refs-{'LOAD'}==bom-{'BRG','KIT'},refs^bom
nt=table('electrical/nets.csv')
assert len(nets)==len(nt)==77
for row in nt:
    terms=row['terminals'].split()
    assert len(terms)==len(nets[row['net']])>=2 and set(terms)==nets[row['net']]
sheets={}
for path in sorted((D/'electrical').glob('E*.svg')):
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
assert len(list((D/'electrical').glob('E*.svg')))==4 and pins==sheets
for p,n in dict([item.split('=') for item in (
 'BU1.1=PROT BU1.2=G BU1.3=B5 BU2.1=RUN BU2.2=GH BU2.3=H5 BU3.IN-=GV U3.5=GH U3.6=NC U3.1=GH U3.2=RUN U3.3=V24 BK.+=BR BK.-=GH CI3.+=RUN CO3.+=V24 U4.13=WD U4.2=KICK '
 'K5.NO=BR K5.COM=V24 DB.K=BR K3.NO=RUN K4.NO=PHONE U2.22=RELEASE U2.16=KICK '
 'U1.25=PRE U1.26=MAIN U1.27=AUX U1.34=AI U1.35=AO U1.36=AV H.2a=G H.2b=GH V.2a=GH V.2b=GV'
 ).split()]).items(): assert pins[p]==n,p
for axis,mode in [('H',['GH','GH','H33']),('V',['H33','GH','H33'])]:
    assert [pins['DRV'+axis+'.M'+str(i)] for i in range(3)]==mode
for i in range(1,7):
    h=i in [1,2,4]
    assert pins[f'C{i}.+']==('H20' if h else 'V20') and pins[f'C{i}.-']==('GH' if h else 'GV')
print(f'BOM refs checked, {len(refs)} symbols / {len(nets)} nets / {len(pins)} pin entries. 4 SVG sheets agree with CSV.')
for file,total,ok in [('power-initial',256,200),('power',384,368),('reserve',72,60)]:
    rows=table('results/'+file+'.csv')
    assert len(rows)==total and sum(int(r['screen_ok']) for r in rows)==ok
    if file=='reserve':
        subset=[r for r in rows if float(r['USB_in_W'])<=14 and float(r['loop_ohm'])<=.10 and float(r['open_ms'])<=1]
        v=min(min(float(r[k]) for k in ['vhmin','vvmin']) for r in subset)
        assert len(subset)==16 and v>=18.2 and all(int(r['screen_ok']) for r in subset)
        print('Power test subset',len(subset),'min V',v)
for name in ['Mi10','S20FE']:
    assert all(float(r['mm3'])==0 for r in table('results/'+name+'.csv'))
cad=D/'release/CAD'
steps=list(cad.glob('*.step'))
dxfs=list(cad.glob('*.dxf'))
assert len(steps)==25 and len(dxfs)==27
for path in steps:
    ss=cq.importers.importStep(str(path)).solids().vals()
    assert path.with_suffix('.dxf').exists() and len(ss)==(42 if path.name.startswith('A2_') else 1),path
    assert all(s.isValid() and s.Volume()>0 for s in ss),path
for path in dxfs:
    doc=ezdxf.readfile(path)
    audit=doc.audit()
    assert doc.units==4 and len(doc.modelspace()) and not audit.errors and not audit.fixes,path
print('25 STEP read back, 2 x 42 assembly solids + 23 part solids valid. 27 DXF in mm, no errors or fixes.')
assert len(table('docs/首件检验.csv'))==18
assert all(r['状态']=='未测' for r in table('docs/首件检验.csv'))
print('18 physical checks pending. File validation only.')
arms=table('results/arms.csv')
assert len(arms)==15
for part in ('11','12'):
    def ux(size):
        r,=[r for r in arms if r['part']==part and r['case']=='lateral' and float(r['size_mm'])==size]
        return float(r['ringUx_mm'])
    assert abs(ux(5)/ux(3.5)-1)<.001 and .115<abs(ux(3.5))<.125
    print(f'P{part} outer 20 N: mean bore ux {ux(3.5):.6f} mm; 5 to 3.5 mm relative change {abs(ux(5)/ux(3.5)-1):.4%}')
assert sum(int(r['数量']) for r in table('docs/加工件.csv'))==24
assert len(table('results/fit.csv'))==4
from urllib.parse import urlsplit,parse_qs
for r in table('docs/BOM.csv'):
    url=urlsplit(r['淘宝搜索入口'])
    assert url.netloc=='s.taobao.com' and parse_qs(url.query)['q']==[r['淘宝搜索词']]
assert len(table('docs/BOM.csv'))==45
mot=table('results/motor.csv')
assert len(mot)==48 and all(int(r['within_budget_and_screen']) for r in mot)
options=table('results/arm-options.csv')
assert len(options)==35 and len(list((D/'alternatives').glob('*.step')))==4
for f in (D/'alternatives').glob('*.step'):
    study,=cq.importers.importStep(str(f)).solids().vals()
    assert study.isValid() and study.Volume()>0
print('45 Taobao search links constructed (stock not verified). 48 motor power cases within model. 4 research parts separate from CAD.')
