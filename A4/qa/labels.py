"""Create a local standalone UI test from the released viewer; open in a headless browser."""
from pathlib import Path
D=Path(__file__).resolve().parents[1]
out=D.parent/'.cache/audit/labels';out.mkdir(exist_ok=True,parents=True)
src=(D/'release/review.html').read_text()
checks="""
try{
function check(value,msg){if(!value)throw Error(msg)}
function redraw(){moving=true;paint(0);moving=false}
function count(){return markers.querySelectorAll('button:not([hidden])').length}
redraw();
check(count()>2,'not enough labels');
trigger.click();redraw();check(!count(),'toggle off');trigger.click();
el('#finder').click();check(el('#list').querySelectorAll('button').length===82,'directory does not contain all parts');
search.value='ESP32';index();el('#list button').click();redraw();check(selected===byName.B_U2,'search selection');
el('#detail button').click();check(solo,'isolate');
let inspected=new Set();
for(let i=0;i<82;i++){
 redraw();inspected.add(selected.n);
 check(solo&&count()===1&&ids.includes(selected.id),'no highlighted face for '+selected.n);
 let p=ids.indexOf(selected.id),box=c.getBoundingClientRect();
 check(hit({clientX:box.left+(p%c.width+.5)*box.width/c.width,clientY:box.top+(Math.floor(p/c.width)+.5)*box.height/c.height})===selected,'hit testing');
 el('#detail .row button:last-child').click();
}
check(inspected.size===82,'skip in part stepping');
el('#reset').click();redraw();
let views=0;
for(let i=0;i<3;i++)for(let k=1;k<=6;k++)for(let a of [0,86,199]){
 el('#stage').value=k;selectMode(i);pan.value=a;tilt.value=3*a;redraw();
 let boxes=[];check(count()>0,'empty labels in mode '+i+' at step '+k);
 for(let p of parts){const {g,btn}=pins[p.id-1];if(btn.hidden){check(getComputedStyle(btn).display==='none','hidden pin leaks');continue}
   const box=btn.getBoundingClientRect(),holder=c.getBoundingClientRect();
   check(!boxes.some(b=>box.left<b.right&&box.right>b.left&&box.top<b.bottom&&box.bottom>b.top),'label overlap');
   boxes.push(box);
   const dot=g.lastChild;check(hit({clientX:holder.left+(+dot.getAttribute('cx')),clientY:holder.top+(+dot.getAttribute('cy'))})===p,'leader mismatch '+p.n);
 }
 views++;
}
el('#reset').click();redraw();let r=c.getBoundingClientRect(),point=ids.indexOf(byName.B_device.id);
let ev={isPrimary:true,button:0,clientX:r.left+(point%c.width+.5)*r.width/c.width,clientY:r.top+(Math.floor(point/c.width)+.5)*r.height/c.height};
c.setPointerCapture=()=>{};c.onpointerdown(ev);c.onpointerup(ev);check(selected===byName.B_device,'click hit');
document.body.innerHTML='<h1>PASS · 82 parts · '+views+' views · clicks, search, mobile layout and leader positions</h1>';
}catch(err){document.body.innerHTML='<h1>FAIL '+err.message+'</h1>'}
"""
(out/'test.html').write_text(src.replace('</script>',checks+'</script>'))
