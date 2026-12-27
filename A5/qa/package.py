"""Offline documentation, manifest, complete and restricted fabrication archives."""
import markdown,zipfile,hashlib,re,html
from pathlib import Path
from urllib.parse import unquote
D=Path(__file__).resolve().parents[1]
style="""body{margin:0;background:#f1f5f4;color:#1c323a;font:16px/1.85 system-ui,"Noto Sans CJK SC",sans-serif}main{margin:16px auto 45px;max-width:920px;padding:clamp(18px,4vw,50px);background:white;border-top:5px solid #17806a}nav{background:#112f38;padding:14px 4%;display:flex;flex-wrap:wrap;gap:20px}nav a{color:#e6f7f3;font-size:14px;text-decoration:none}img{width:100%;height:auto;max-width:870px;display:block;margin:0 auto}h1{line-height:1.35;margin-top:0}h2{border-top:1px solid #c9dbd5;padding-top:20px;margin-top:40px;color:#066d5b;line-height:1.4}li{margin:.6em 0}a{color:#006c5d;text-underline-offset:4px}strong{color:#9b3b0e}table{border-collapse:collapse;font-size:15px;display:block;overflow:auto}th{background:#19424b;color:white}td,th{padding:10px;border:1px solid #d8e1df;vertical-align:top;text-align:left;min-width:85px}pre{overflow:auto;padding:12px;font-size:13px;background:#eef2f4}@media print{nav{display:none}main{border:none;margin:0;padding:0}body{font-size:10pt}img{max-width:126mm}h2,h1{break-after:avoid}li,tr{break-inside:avoid}pre{white-space:pre-wrap}a{color:inherit}}"""
for p in [D/'README.md',*(D/'docs').glob('*.md'),D/'electrical/EF/制作与验收.md']:
    home=p.name=='README.md'
    b='../'*len(p.parent.relative_to(D).parts)
    body=markdown.markdown(p.read_text(),extensions=['tables','fenced_code']).replace('.md">','.html">')
    nav=''.join(f'<a href="{b}{l}">{n}</a>' for l,n in [('index.html','A5　首页'),('docs/采购说明.html','先读采购条件'),('release/buy.html','询价'),('release/图纸.html','平板图'),('release/review.html','三维'),('docs/在家组装.html','图解组装'),('docs/电气与线束.html','接线'),('docs/验证报告.html','验证')])
    dest=D/'index.html' if home else p.with_suffix('.html')
    dest.write_text(f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>A5 · {p.stem}</title><style>{style}</style><nav>{nav}</nav><main>{body}</main></html>')
def allowed(p):
    return p.is_file() and not {'.pio','__pycache__','.git'}&set(p.parts) and p.name!='SHA256SUMS'
files=sorted(p for p in D.rglob('*') if allowed(p))
for p in files:
    if p.suffix=='.html':
        for l in re.findall('(?:href|src)="([^"]+)"',p.read_text()):
            if not l.startswith(('https:','http:','#')):assert (p.parent/unquote(l)).is_file(),(p,l)
m=D/'SHA256SUMS'
m.write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(D).as_posix()+'\n' for p in files))
full={p:Path('A5')/p.relative_to(D) for p in files+[m]}
factory={p:Path('A5-RFQ')/p.relative_to(D/'release') for p in files if D/'release' in p.parents and (p.suffix in ['.dxf','.stl','.step'] and not p.name.startswith('A5_') or p.name in ['图纸.html','面板与防护.svg','W02.svg'])}
for name in ['孔位.csv','载板孔位.csv','加工说明.md']:factory[D/'docs'/name]=Path('A5-RFQ')/name
assert len(factory)==32
ef={p:Path('A5-EF')/p.relative_to(D/'electrical/EF') for p in files if D/'electrical/EF' in p.parents and p.suffix!='.html'}
gerb={p:Path(p.name) for p in files if p.parent==D/'electrical/EF/Gerber'}
for title,items in [('TPM-A5-ONE',full),('TPM-A5-RFQ',factory),('TPM-A5-EF',ef),('TPM-A5-Gerber',gerb)]:
    out=D.parent/(title+'.zip')
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for p,a in items.items():z.write(p,str(a))
    with zipfile.ZipFile(out) as z:
        assert not z.testzip() and len(z.namelist())==len(items)
        print(out.name,len(items),out.stat().st_size)
