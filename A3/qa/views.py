from pathlib import Path
D=Path(__file__).resolve().parents[1]
s=(D/'release/review.html').read_text()
d=D.parent/'.cache/audit/a3steps'
d.mkdir(exist_ok=True,parents=True)
for i,(cz,zoom,yaw,pitch,label) in enumerate([(12,1.52,-.42,.43,'底板、夹座与止挡'),(76,1.75,-.43,.45,'下转板、隔离柱及水平传动'),(108,1.49,2.45,.58,'上层、电机和水平滑环'),(244,1.42,.87,.24,'侧板、立柱与俯仰电机'),(299,1.73,.86,.22,'手机托架和左侧皮带'),(321,1.74,-2.44,.24,'右侧滑环和夹背供电')],1):
    p=s.replace('cz0=197','cz0='+str(cz)).replace('yaw=-.63,pitch=.26,zoom=1',f'yaw={yaw},pitch={pitch},zoom={zoom}').replace('小米 10　/　竖装',f'0{i}　/　'+label).replace('window.onresize=()=>draw();selectMode(0)',f"el('#stage').value={i};selectMode(0)").replace('</style>','header,footer,aside,.hint{display:none}main{padding:0}section{display:block;border-radius:0}#scene{height:650px}body{margin:0}</style>')
    (d/f'{i}.html').write_text(p)
