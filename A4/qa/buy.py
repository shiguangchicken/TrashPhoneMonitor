"""Offline quote worksheet. The BOM is the single source for references and search terms."""
import csv,json
from pathlib import Path
D=Path(__file__).resolve().parents[1]
rows=list(csv.reader((D/'docs/采购总表.csv').open(encoding='utf-8-sig')))[1:]
first='PD EF U2 U3 BU3 MH MV BK'.split()
rows.sort(key=lambda r:first.index(r[0]) if r[0] in first else 4)
assert len(rows)>80
for a,b in [('装配','后轴制动器配套和安装费'),('装箱','线束及整机装配、检验和防护费用'),('运费','运输及其他增量费用')]:
    rows.append([a,'1',b,'','','','',''])
page=r'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>A4 ONE 国内询价</title><style>
*{box-sizing:border-box}body{margin:0;background:#f5f5ef;color:#183a35;font:15px/1.55 system-ui,"Noto Sans CJK SC",sans-serif}main{max-width:1180px;margin:auto;padding:30px 20px}
header{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}h1{font-size:30px;margin:6px 0}p{margin:6px 0 15px;color:#485d58}
a{color:#067364;font-weight:600;text-underline-offset:4px}button{cursor:pointer;padding:12px 18px;background:#124c40;color:#fff;border:0;border-radius:6px;font:inherit}
.stats{background:#143e36;color:#fff;display:flex;gap:24px;flex-wrap:wrap;padding:18px 24px;border-radius:10px;margin:15px 0}.stats div{flex:1;min-width:160px}.stats strong{display:block;font-size:25px;color:#fcdea8}input{padding:9px;border:1px solid #becbc3;border-radius:5px;font:inherit;width:108px}#q{width:min(100%,480px)}table{border-collapse:collapse;width:100%;min-width:830px;background:white;text-align:left}th{background:#e0ebe6}td,th{padding:12px;border-bottom:1px solid #dce2df}td:nth-child(2){width:28%}td:nth-child(3){width:33%}td:last-child{min-width:120px}small{display:block;color:#546863}tr.motor{background:#fff9ec}article{overflow:auto;margin:12px 0}#warn{font-size:14px;color:#824513}nav{display:flex;align-items:center;gap:16px;flex-wrap:wrap}</style>
<main><header><div><b>A4 ONE　/　工程首件</b><h1>国内采购询价表</h1></div><button id="out">导出报价 CSV</button></header>
<p>先查 PD、EF、MH、MV 和 BK，确认双出轴与抱闸能配套。淘宝链接打开搜索结果，具体规格、库存和到手价以卖家回复为准。<a href="../docs/采购说明.html">询价文字与技术条件</a></p>
<div class="stats"><div>两台电机＋抱闸＋配装<strong id="mot"></strong></div><div>全部已填项合计<strong id="sum"></strong></div><div>待报价项<strong id="miss"></strong></div></div>
<p id="warn">所有单价初始为空。实际免付或已包含的费用填 0。使用人民币含税价，按每行数量采购。关闭前导出，页面不联网保存。</p>
<nav><input id="q" type="search" placeholder="搜索型号、位号、用途或店铺" aria-label="搜索物料"><label><input type="checkbox" style="width:auto" id="todo"> 只看未报价</label></nav>
<article><table><thead><tr><th>位号</th><th>型号及用途</th><th>确认事项</th><th>数量</th><th>单价（元）</th><th>询价入口</th></tr></thead><tbody id="list"></tbody></table></article>
<p>总计包括电子料、分项机械件及配装等附加行。配装单独填写，避免计入 MV 和 BK 两次。<a href="../docs/孔位.csv">孔位</a>　<a href="../docs/采购总表.csv">总表</a></p></main>
<script>
const rows=@@ROWS@@,get=id=>document.getElementById(id),inputs=[],trs=[];
const group=['MH','MV','BK','装配'];
function cell(parent,tag,t){let el=document.createElement(tag);el.textContent=t;parent.append(el);return el}
for(let [ref,n,part,use,tip,url,keyword,tao] of rows){
 let tr=cell(get('list'),'tr','');trs.push(tr);if(group.includes(ref))tr.className='motor';
 cell(tr,'td',ref);cell(cell(tr,'td',part),'small',use);cell(tr,'td',tip);cell(tr,'td',n);
 let inp=cell(cell(tr,'td',''),'input','');inputs.push(inp);inp.type='number';inp.min=0;inp.step='0.01';inp.placeholder='待询';inp.setAttribute('aria-label',ref+' 单价');inp.oninput=update;inp.onchange=filter;
 let links=cell(tr,'td','');for(let [s,u] of [['淘宝',tao],[' 资料',url]])if(u){let a=cell(links,'a',s);a.href=u;a.target='_blank';a.rel='noopener noreferrer';a.title=keyword}cell(links,'small',keyword);
}
function price(i){let p=inputs[i];return p.value!==''&&p.validity.valid?Math.round(p.valueAsNumber*100):null}
function amount(i){return price(i)*parseInt(rows[i][1])}
function update(){let cost=0,m=0,k=0,missing=0;rows.forEach((r,i)=>{if(price(i)===null){missing++;return}cost+=amount(i);if(group.includes(r[0])){m+=amount(i);k++}});get('mot').textContent=k===4?'¥ '+(m/100).toFixed(2):'待补 '+(4-k)+' 项';get('sum').textContent='¥ '+(cost/100).toFixed(2);get('miss').textContent=missing+' / '+rows.length}
function filter(){trs.forEach((tr,i)=>tr.hidden=(!rows[i].join(' ').toLowerCase().includes(get('q').value.trim().toLowerCase())||(get('todo').checked&&price(i)!==null)))}
get('q').oninput=filter;get('todo').onchange=filter;update();
get('out').onclick=()=>{let data=[['位号','数量','型号','单价元','金额元','淘宝搜索词','资料','淘宝入口'],...rows.map((r,i)=>[r[0],r[1],r[2],price(i)===null?'':price(i)/100,price(i)===null?'':amount(i)/100,r[6],r[5],r[7]])];let text=data.map(r=>r.map(x=>'"'+String(x).replaceAll('"','""')+'"').join(',')).join('\r\n');let a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+text],{type:'text/csv;charset=utf-8'}));a.download='A4-报价.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)}
</script></html>'''
(D/'release/buy.html').write_text(page.replace('@@ROWS@@',json.dumps(rows,ensure_ascii=False).replace('<',r'\u003c')))
credit=list(csv.reader((D/'docs/A3升级核对表.csv').open(encoding='utf-8-sig')))[1:]
credit={r[0]:r for r in credit}
extra=[]
for r in rows:
    if r[0] in credit:
        c=credit[r[0]]
        extra.append([*r[:4],c[7],*r[5:],int(c[5]),c[3]])
    else:extra.append([*r,0,'其他费用'])
extra.sort(key=lambda r:0 if int(r[1])>r[8] else 1)
v=page.replace('国内采购询价表','A3 升级补购计算器').replace('先查 PD、EF、MH、MV 和 BK，确认双出轴与抱闸能配套。','以已有完整 A3 未使用物料为例。请逐行把“可用”改为手里实有且检验合格的数量。').replace('实际免付或已包含的费用填 0。','复用项默认抵扣。按实际库存调整，已包含的费用填 0。').replace('按每行数量采购','按补购量询价').replace('两台电机＋抱闸＋配装','需补购物料行').replace('数量</th>','净用 / 可用 / 补购</th>').replace('min-width:830px','min-width:960px').replace('inputs=[],trs=[]','inputs=[],trs=[],stocks=[],labels=[]')
v=v.replace('[ref,n,part,use,tip,url,keyword,tao]','[ref,n,part,use,tip,url,keyword,tao,stock,cls]').replace("cell(tr,'td',n);","""let qty=cell(tr,'td',n+' / ');let f=cell(qty,'input','');stocks.push(f);f.style.width='70px';f.type='number';f.min=0;f.step=1;f.max=n;f.value=stock;f.oninput=update;f.onchange=filter;f.setAttribute('aria-label',ref+' 可用数量');labels.push(cell(qty,'b',''));cell(qty,'small',cls);""")
v=v.replace("function amount(i){return price(i)*parseInt(rows[i][1])}","""function need(i){return +rows[i][1]-(stocks[i].validity.valid?Number(stocks[i].value):0)}
function amount(i){return price(i)*need(i)}""")
v=v[:v.index('function update()')]+"""function update(){let cost=0,n=0,missing=0;rows.forEach((r,i)=>{labels[i].textContent=' / '+need(i);if(!need(i))return;if(r[9]!=='其他费用')n++;if(price(i)===null)missing++;else cost+=amount(i)});get('mot').textContent=n;get('sum').textContent='¥ '+(cost/100).toFixed(2);get('miss').textContent=missing}
"""+v[v.index('function filter()'):]
v=v.replace("price(i)!==null","(price(i)!==null||!need(i))").replace("'数量','型号'","'净用','可用','补购','型号'").replace("[r[0],r[1],r[2],price","[r[0],r[1],+r[1]-need(i),need(i),r[2],price").replace('A4-报价.csv','A4-增购.csv').replace('A4 ONE 国内询价','A4 ONE 升级补购')
(D/'release/upgrade.html').write_text(v.replace('@@ROWS@@',json.dumps(extra,ensure_ascii=False).replace('<',r'\u003c')))
