"""Export the assembly as indexed meshes, with a power-path isolation view."""
from layout import build, OUT, Z
from pathlib import Path
from base64 import b64encode
import json
import numpy as np

def pack(a,dtype):
    return b64encode(np.asarray(a,dtype=dtype).tobytes()).decode()
parts=[]
for g,n,s,c in build('Mi10'):
    pts,idx=s.tessellate(.12,.19)
    xyz=np.array([p.toTuple() for p in pts])
    tri=xyz[idx]
    norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-10)
    normal=np.zeros_like(xyz)
    for k in range(3):np.add.at(normal,np.array(idx)[:,k],norm)
    normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-8)
    v=np.hstack([np.rint(xyz*100),np.rint(normal*1000)])
    assert np.abs(v).max()<32767 and len(xyz)<65536
    circuit=n.startswith(('lead_in','plug_in','inlet','PD_sink','feed_','pad_','ring_','brush_','pickup_','post_','bus','source_','short_lead','elbow','phone_USB'))
    parts.append([g,n,c,int(circuit),pack(v,'<i2'),pack(idx,'<u2')])
html=Path(__file__).with_name('review.in.html').read_text().replace('@@MESH@@',json.dumps(parts,separators=(',',':'))).replace('@@Z@@',str(Z))
(OUT/'review.html').write_text(html)
print(len(html),len(parts))
