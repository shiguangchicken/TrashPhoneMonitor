"""Export the assembly as indexed meshes, with a power-path isolation view."""
from model import build, D, Z
OUT=D/"release"
from pathlib import Path
from base64 import b64encode
import json
import numpy as np

def pack(a,dtype):
    return b64encode(np.asarray(a,dtype=dtype).tobytes()).decode()
from labels import catalog
labels=catalog(D)
parts=[]
for g,n,s,_ in build("Mi10"):
    c=["b99a71","e7e5dd","f8f5ed"][g] if n.startswith(("P","T","2020")) else "343f4b"
    if n=="B_device":c="213044"
    if n.endswith(("60T","20T","tube","drive")):c="d5b789"
    pts,idx=s.tessellate(.12,.19)
    xyz=np.array([p.toTuple() for p in pts])
    tri=xyz[idx]
    norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-10)
    normal=np.zeros_like(xyz)
    for k in range(3):np.add.at(normal,np.array(idx)[:,k],norm)
    normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-8)
    v=np.hstack([np.rint(xyz*50),np.rint(normal*1000)])
    assert np.abs(v).max()<32767 and len(xyz)<65536
    circuit=n in ("B_USB","B_board","B_Hslip","B_Vslip","B_elbow")
    circuit=n.startswith(('B_','btn_','port_','W1_')) and n!='B_device'
    if n.startswith('T'):c='f8f5ed'
    if n.startswith('2020'):c='708188'
    if n.startswith('P'):c='e7e5dd'
    if n=='P01_base':c='394956'
    if n in ('T06_top','T02_lid','T03_Hclip'):c='b99a71'
    if n=='port_C':c='101d29'
    if n=='W1_tail':c='d77826'
    if n.startswith('btn_'):c='344451'
    if circuit and n.startswith('B_'):c="e88132" if "slip" in n else "338677"
    parts.append([g,n,c,int(circuit),pack(v,'<i2'),pack(idx,'<u2')])
assert len(parts)==len(labels)==90 and set(labels)=={row[1] for row in parts}
html=Path(__file__).with_name('review.in.html').read_text().replace('@@MESH@@',json.dumps(parts,separators=(',',':'))).replace('@@Z@@',str(Z)).replace('@@LABELS@@',json.dumps(labels,ensure_ascii=False))
(OUT/'review.html').write_text(html)
print(len(html),len(parts))
