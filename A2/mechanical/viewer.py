"""Export the assembly as indexed meshes, with a power-path isolation view."""
from model import build, D, Z
OUT=D/"release"
from pathlib import Path
from base64 import b64encode
import json
import numpy as np

def pack(a,dtype):
    return b64encode(np.asarray(a,dtype=dtype).tobytes()).decode()
parts=[]
for g,n,s,_ in build("Mi10"):
    c=["b99a71","e7e5dd","f8f5ed"][g] if n.startswith("P") else "343f4b"
    if n=="B_device":c="213044"
    if n in ("P09_pinion20","P05_sun100","P17_Vjournal","P16_Vdrive"):c="d5b789"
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
    if circuit:c="e88132" if "slip" in n else "338677"
    parts.append([g,n,c,int(circuit),pack(v,'<i2'),pack(idx,'<u2')])
html=Path(__file__).with_name('review.in.html').read_text().replace('@@MESH@@',json.dumps(parts,separators=(',',':'))).replace('@@Z@@',str(Z))
(OUT/'review.html').write_text(html)
print(len(html),len(parts))
