"""A3 full unused stock to A4. Credit each physical part at most once."""
from pathlib import Path
import csv,collections
D=Path(__file__).resolve().parents[1]/'docs'
rows=list(csv.reader((D/'采购总表.csv').open(encoding='utf-8-sig')))[1:]
new=set('PD EF U3 S3 K0 C2 RB1 RA1 RO1 RH1 W15 W16 W17 T05 T06 T07 T08 T09 F20 F21 F22 F23 F24 F25 M19'.split())
mapold={'U2':'U2','BU2':'BU2','Q3':'Q3～Q5','D0':'D1、D4、D5、DB','K4':'K4、K5','CA1':'CA1～3、CD','RD4':'RU1～3','RG3':'RG3～5','RP3':'RP3～5、RD1～3','RB2':'RI1、RI2','RL1':'RL1、RL2'}
note={'S3':'原 B3F 按钮不适配面板孔。','U3':'原隔离模块不按 XL6009 孔位直接安装。','PD':'固定 20 V 板，实测协商。','EF':'原 EVM 不能装入前舱。','M17':'原罩尺寸、前舱开口和急停触达均需重核，不合适需重买。','W1':'原线须允许串 K4 且重新测试端压，否则换新。','H':'彻底清除旧线号，逐芯重新分配。','U2':'只用一台，重新烧录。','F07':'旧件16颗，装12颗，余4颗作找正。','F20':'原柱规格不确定，先按新件备料。','M19':'原带仅200长，换250。','P01':'旧板底面另转印4个限深导孔。','CA1':'五只100n中补一只，旧件核耐压。','RB2':'三只4.7k中补一只，旧RB2为10k不能沿用。','F22':'旧柱若已配合规螺钉则扣减对应数量。','C2':'旧C2为2200u，不能按同位号代入。','RH1':'旧82k必须换100k。','W17':'工具可借用。','K0':'24V线圈，不可用旧5V继电器替代。','C1':'旧电容只取一只2200u，确认耐压、ESR和尺寸。'}
a=[];cnt=collections.Counter()
for r in rows:
    ref,n,part,use,tip,url,key,tao=r
    k=ref.split()[0];n=int(n)
    credit=0 if k in new else n-1 if k in ('CA1','RB2') else n
    kind='新增或更换' if not credit else '补数量' if credit<n else '按余料核减' if k.startswith('W') or k in ('F19','M18','M21') else '可复用，先检验'
    cnt[kind]+=1
    a.append([ref,part,n,kind,mapold.get(k,ref) if credit else '—',credit,n-credit,note.get(k,'')+tip,key,tao])
assert len(a)==118 and all(x[2]==x[5]+x[6] for x in a)
for title,seq in [('A3升级核对表',a),('A3升级补购',filter(lambda x:x[6],a))]:
    with (D/(title+'.csv')).open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow('A4位号 规格 A4净用量 分类 A3来源 可抵数量 最少补购 备注 淘宝搜索词 淘宝入口'.split());w.writerows(seq)
print(cnt)
