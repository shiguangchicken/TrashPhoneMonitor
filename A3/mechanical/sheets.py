"""Printable coordinate sheets. DXF remains authoritative."""
from model import plates,D
out=D/'release/图纸.html'
s="""<!doctype html><html lang="zh"><meta charset="UTF-8"><title>A3 · 单件孔位图</title>
<style>body{background:#f0f4f4;font:15px system-ui;color:#123847}section{background:white;max-width:1080px;margin:22px auto;padding:32px;break-after:page}section:last-child{break-after:auto}article,header{display:flex;align-items:center;justify-content:space-between}table{border-collapse:collapse;width:38%;font-size:14px;text-align:right;font-variant-numeric:tabular-nums}th{background:#173b46;color:white}td,th{padding:4px 6px;border-bottom:1px solid #d2dfdf}svg{width:60%}b{color:#a44518}h1{margin:0}p{padding:12px 0;border-top:1px solid #ccc}small{font-size:14px;color:#506c70}@page{size:A4 landscape;margin:10mm}@media print{body{margin:0;background:white}section{margin:0;padding:0}table{font-size:12px}td{padding:3px}}</style>"""
for i,(n,(w,h,t,b,holes)) in enumerate(plates.items()):
    name=['底板','下转板','上转板','左侧板','右侧板'][i]
    mat='6061-T6' if i else '桦木多层板'
    k=min(540/w,500/h);u=330;v=290+(b+h/2)*k
    s+=f'<section><header><h1>{n[:3]}　{name}　<small>{mat}　·　{w} × {h} × {t} mm　·　1 件</small></h1><b>A3-DIY　/　0{i+1} — 05</b></header><article>'
    s+=f'<svg viewBox="0 0 660 580"><rect x="{u-w*k/2}" y="{v-(b+h)*k}" width="{w*k}" height="{h*k}" fill="#f2f7f5" stroke="#18384b" stroke-width="1.8"/><path d="M{u} 15V565 M28 {v}H632" stroke="#51848d" stroke-dasharray="10 3 2 3"/><text x="629" y="{v-8}">+</text><text x="339" y="26">+</text>'
    rows=''
    for j,(x,y,d,*l) in enumerate(holes,1):
        length=d+(l or [0])[0];a=u+k*x;c=v-k*y
        s+=f'<rect x="{a-k*d/2}" y="{c-k*length/2}" width="{d*k}" height="{length*k}" rx="{k*d/2}" fill="white" stroke="#173b46" stroke-width="1.5"/><text x="{a+(k*d/2+3 if x>=0 else -k*d/2-3)}" y="{c-4}" text-anchor="{"start" if x>=0 else "end"}" fill="#ad4617" font-size="13" font-weight="600">{j}</text>'
        dim=f'{d} × {length:g}' if l else f'Ø{d}'
        rows+=f'<tr><td>{j}</td><td>{x:g}</td><td>{round(y,4):g}</td><td>{dim}</td></tr>'
    s+='</svg><table><tr><th>孔号</th><th>横</th><th>纵</th><th>孔 / 纵槽</th></tr>'+rows+'</table></article>'
    origin='板中心，横向 X，纵向 Y' if i<3 else '底边中点，横向 Y，纵向高度'
    s+=f'<p>原点为{origin}。槽列为宽 × 总长，坐标为中心。全部穿透，无沉孔。按 <a href="DXF/{n}.dxf">1∶1 DXF</a> 加工，网页示意请勿量图。</p><small>单位 mm　 /　孔位与尺寸公差、去毛刺和材料条件见加工说明　 /　样件接口确认前仅供询价</small></section>'
out.write_text(s+'</html>')
