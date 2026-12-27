from pathlib import Path
D=Path(__file__).resolve().parents[1]
s=(D/'release/review.html').read_text()
d=D.parent/'.cache/audit/a5steps'
d.mkdir(exist_ok=True,parents=True)
for i,(cz,zoom,yaw,pitch,label) in enumerate([(24,1.24,.28,.31,'底座与前面板'),(76,1.59,-2.85,.45,'下转板、隔离柱及水平传动'),(125,1.3,.49,.6,'转台与散热盖'),(244,1.42,.87,.24,'侧板、立柱与俯仰电机'),(299,1.73,.86,.22,'手机托架和左侧皮带'),(321,1.74,-2.44,.24,'右侧滑环和手机短线')],1):
    p=s.replace('cz0=176','cz0='+str(cz)).replace('yaw=.68,pitch=.30,zoom=1',f'yaw={yaw},pitch={pitch},zoom={zoom}').replace('小米 10　/　竖装',f'0{i}　/　'+label).replace('window.onresize=()=>draw();selectMode(0)',f"el('#stage').value={i};selectMode(0)").replace('</style>','header,footer,aside,.hint,#toolbar>div{display:none}main{padding:0}section{display:block;border-radius:0}#scene{height:650px}body{margin:0}</style>')
    (d/f'{i}.html').write_text(p)
